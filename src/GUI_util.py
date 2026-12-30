# Written by Roberto Franzosi (help by Jack Hester, Feb 2019 and Karol Josh, March 2020)

import sys

# When the output goes to a file or pipe on Windows (a log, a launcher), Python writes it in cp1252, and a
# print of any character outside it -- an arrow, a dash, a place name like Zurich with its umlaut -- raised
# UnicodeEncodeError and stopped the tool (a GIS map run died this way). Replace such characters instead.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="backslashreplace")
    except (AttributeError, ValueError, OSError):  # None (no console) or not a text stream
        pass

# Creates a circular dependent imports
# if IO_libraries_util.install_all_Python_packages(GUI_util.window, "GUI_util", ['tkinter', 'os', 'subprocess', 'PIL']) == False:
#     sys.exit(0)
import tkinter as tk
from tkinter import ttk

import IO_libraries_util
import tk9_fonts_util

tk9_fonts_util.apply()  # before the first window: macOS + Tk 9 draws point sizes a third larger

# Load early so the pandas on_bad_lines kwarg works on every pandas version across the whole
# suite (GUI_util is imported at the top of essentially every script). No-op on pandas >= 1.3.

window = tk.Tk()


def _report_callback_exception(exc, val, tb, default=window.report_callback_exception):
    """An error that stops a Run: a file Windows reports as held by another program (Excel, #572) gets one dialog
    naming it; every other error is reported as before (its traceback in the terminal)."""
    import file_lock_util

    path = file_lock_util.held_by_another_program(val)
    if path:
        print("Stopped: " + path + " is open in another program.")  # noqa: T201
        file_lock_util.tell_user(path)
    else:
        default(exc, val, tb)


window.report_callback_exception = _report_callback_exception
# hidden while the GUI is built, so it opens once, laid out, instead of growing and shifting on screen (Cora, 7 Dec);
# GUI_bottom shows it, and so does this timer if a GUI never calls GUI_bottom
window.withdraw()
window.after(4000, lambda: window.deiconify() if window.state() == "withdrawn" else None)
# Disabled text dark enough to read: Tk's default grey is about 2:1 against the window background, under the 4.5:1
# WCAG asks for text (Cora, 7 Dec). #5f5f5f is about 5:1 on the light grey. ttk widgets take it from their style.
DISABLED_FOREGROUND = "#5f5f5f"
window.option_add("*disabledForeground", DISABLED_FOREGROUND)
for _style in ("TCombobox", "TEntry", "TCheckbutton", "TRadiobutton", "TLabel", "TButton", "TSpinbox"):
    ttk.Style(window).map(_style, foreground=[("disabled", DISABLED_FOREGROUND)])

# The window's chrome (header, I/O row, bottom bar, Run and Close) is CustomTkinter since 1.6.58; the tools' own rows
# are still Tk (future-work, UI overhaul). init() before the first CTk widget, which is run_button, below.
import GUI_theme_util as theme

theme.init()


def _pin_default_font_size(size=9):
    """Make text measure the same on every platform, so one set of coordinates fits all of them.

    The GUIs are laid out with absolute pixel coordinates (.place(x=, y=)) whose constants in
    GUI_IO_util were tuned on Windows. Tk takes its default UI font from the operating system, and the
    two do not agree: Windows uses roughly 9pt, macOS roughly 13pt. The same label is therefore about
    40% wider on a Mac, so a row that fits on Windows runs off the edge there -- which is why widget
    placement was never finished for the Mac and why keeping two sets of coordinates in step is
    endless: every new label would need measuring twice.

    Pinning the SIZE fixes the dominant term. The FAMILY is left alone, so each platform keeps its
    native typeface and the GUIs still look like they belong there; only the scale is made to agree.

    This does not make the platforms identical -- Mac buttons and menus carry thicker chrome whatever
    the font -- so some rows will still need attention. It removes the largest and most systematic
    difference, and leaves a smaller, checkable remainder.

    Silent on failure: a missing named font must not stop the Suite from starting.
    """
    try:
        import tkinter.font as tkfont

        for name in (
            "TkDefaultFont",
            "TkTextFont",
            "TkMenuFont",
            "TkHeadingFont",
            "TkIconFont",
            "TkSmallCaptionFont",
            "TkTooltipFont",
        ):
            try:
                tkfont.nametofont(name).configure(size=size)
            except Exception:
                pass  # not every named font exists on every Tk build
    except Exception:
        pass


if sys.platform == "darwin":
    _pin_default_font_size(11)


import os
import threading
import tkinter.messagebox as mb

# ----- Unattended / silent batch mode (set env var NLP_SILENT=1 before a tool sweep) -----------
# When on, interactive dialogs auto-answer with SAFE defaults so a sweep runs without pausing:
#   * yes/no & ok/cancel dialogs return their default= when one is given (yes/ok -> True), otherwise
#     False - a conservative fallback that NEVER auto-confirms a destructive delete/move and never
#     launches an optional side-step (geocoding, run-all-parsers, ...); the tool still runs its main job.
#   * file/directory pickers return '' / None, so an optional secondary-file prompt is skipped.
#   * value widgets (slider_widget, enter_value_widget) return their defaults and reminders are muted
#     (wired in GUI_IO_util and reminders_util, which read this same flag).
# Off by default -> normal interactive use is completely unaffected.
silent_mode = os.environ.get("NLP_SILENT", "").strip().lower() not in ("", "0", "false", "no", "off")

if silent_mode:
    import tkinter.filedialog as _fd

    def _silent_bool(*args, **kwargs):
        return str(kwargs.get("default", "")).lower() in ("yes", "ok", "y", "true", "1")

    def _silent_question(*args, **kwargs):
        return "yes" if str(kwargs.get("default", "")).lower() in ("yes", "ok") else "no"

    mb.askyesno = _silent_bool
    mb.askokcancel = _silent_bool
    mb.askretrycancel = _silent_bool
    mb.askquestion = _silent_question
    mb.askyesnocancel = _silent_bool  # never returns None (which would still block a 3-way)

    # info/warning/error popups are OK-only modals -> also block; turn them into console log lines
    def _silent_show(title=None, message=None, *a, **k):
        try:
            print("[NLP_SILENT] " + str(title) + ": " + str(message))
        except Exception:
            pass
        return "ok"

    mb.showinfo = _silent_show
    mb.showwarning = _silent_show
    mb.showerror = _silent_show
    _fd.askopenfilename = lambda *a, **k: ""
    _fd.askopenfilenames = lambda *a, **k: ()
    _fd.askdirectory = lambda *a, **k: ""
    _fd.asksaveasfilename = lambda *a, **k: ""
    _fd.askopenfile = lambda *a, **k: None
    _fd.asksaveasfile = lambda *a, **k: None

import config_util
import GUI_IO_util
import IO_files_util
import IO_internet_util
import window_header_util
import reminders_util
import run_disabled_reason_util
import run_script_util
import TIPS_util
import usage_util


def set_window_icon():
    # Give the window (title bar / taskbar / Dock) the NLP Suite icon instead of the bare default
    # "blank page" Tk icon. Tk 8.6 reads PNG natively, so this needs no PIL. iconphoto(True, ...)
    # applies to this root and every Toplevel spawned from it, so every GUI in the suite is covered.
    # The packaged .app / .exe carries its own icon from NLP_Suite.spec; this is the from-source path.
    global _window_icon
    try:
        _window_icon = tk.PhotoImage(file=GUI_IO_util.image_libPath + os.sep + "NLP_Suite_icon.png")
        window.iconphoto(True, _window_icon)  # keep the module ref so Tk doesn't GC the image
    except Exception:
        pass  # icon is cosmetic; skip silently if the file or PNG support is unavailable


_window_icon = None


set_window_icon()

y_multiplier_integer = 1
noLicenceError = False

# track that a window (another GUI) was opened
try:
    os.environ["NLP_SUITE_OPEN_WINDOWS"] = str(int(os.environ["NLP_SUITE_OPEN_WINDOWS"]) + 1)
except KeyError:
    os.environ["NLP_SUITE_OPEN_WINDOWS"] = "1"


# gather GUI info from external file
# def set_window(size, label, config, config_option):
def set_window(size, label, config, config_option):
    global GUI_size, GUI_label, config_filename, config_input_output_numeric_options

    label = window_header_util.window_title(label)
    GUI_size, GUI_label, config_filename, config_input_output_numeric_options = size, label, config, config_option
    # window.geometry(GUI_size)
    # window.title(GUI_label)
    window.geometry(size)
    window.title(label)

    # Automatically update the window title when the input directory changes.
    # Shows the selected folder name next to the GUI label for all NLP Suite GUIs.
    def _update_title_on_input_change(*args):
        import os

        dir_path = input_main_dir_path.get()
        if dir_path and os.path.isdir(dir_path):
            folder_name = os.path.basename(os.path.normpath(dir_path))
            window.title(window_header_util.with_corpus(GUI_label, folder_name))
        else:
            window.title(GUI_label)

    input_main_dir_path.trace_add("write", _update_title_on_input_change)


# insert side bar
# To connect a vertical scrollbar to such a widget, you have to do two things:
# Set the widget’s yscrollcommand callbacks to the set method of the scrollbar.
# Set the scrollbar’s command to the yview method of the widget.
# solution? https://gist.github.com/novel-yet-trivial/3eddfce704db3082e38c84664fc1fdf8
# NOT THIS SIMPLE; SCROLL BAR DOES NOT SCROLL
# https://stackoverflow.com/questions/3085696/adding-a-scrollbar-to-a-group-of-widgets-in-tkinter
# scrollbar = tk.Scrollbar(window)
# scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
# listbox = tk.Listbox(window, yscrollcommand=scrollbar.set)
# for line in range(1000):
#   # listbox.insert(tk.END, "This is line number " + str(line))
#   listbox.insert(tk.END)
# #listbox.pack(side=tk.LEFT, fill=tk.BOTH)
# scrollbar.config(command=listbox.yview)


def clear(e):
    charts_package_options_widget.set("Excel")
    videos_dropdown_field.set("Watch videos")
    tips_dropdown_field.set("Open TIPS files")
    data_tools_options_widget.set("Data tools")
    setup_menu.set("Setup")


window.bind("<Escape>", clear)


def bind_escape_reset(win, reset_fn=None):
    """Generalized <Escape> handler for a GUI. Binds Escape so it first runs an optional
    GUI-specific reset (reset_fn, which clears that GUI's own checkboxes/dropdowns/columns)
    and then the standard clear() that resets the shared bottom dropdowns. Use this instead
    of hand-binding <Escape> so the standard reset is never accidentally dropped and every
    GUI clears consistently. reset_fn takes no arguments."""

    def _on_escape(e=None):
        if reset_fn is not None:
            try:
                reset_fn()
            except Exception as ex:
                print("bind_escape_reset: GUI-specific reset failed:", ex)
        clear(e)

    win.bind("<Escape>", _on_escape)
    return _on_escape


# IO widgets

### TODO Roby commented
# config_filename =''
config_input_output_numeric_options = []
config_input_output_alphabetic_options = []

setup_IO_menu_var = tk.StringVar()
# https://stackoverflow.com/questions/42222626/tkinter-option-menu-widget-add-command-lambda-does-not-produce-expected-command
###
setup_IO_menu = tk.OptionMenu(window, setup_IO_menu_var, "Default I/O configuration", "Select any I/O csv config file")

IO_setup_var = tk.StringVar()
IO_setup_brief_display_area = None

select_inputFilename_button = tk.Button()
select_input_main_dir_button = tk.Button()
select_input_secondary_dir_button = tk.Button()
select_output_dir_button = tk.Button()

inputFilename = tk.StringVar()
inputFilename.set("")
input_main_dir_path = tk.StringVar()
input_main_dir_path.set("")
input_secondary_dir_path = tk.StringVar()
input_secondary_dir_path.set("")
output_dir_path = tk.StringVar()
output_dir_path.set("")

# config_filename_selected_config
config_filename_selected_config = tk.StringVar()
config_filename_selected_config.set("")

release_version_var = tk.StringVar()
GitHub_release_version_var = tk.StringVar()

open_csv_output_checkbox = tk.IntVar()
charts_package_options_widget = tk.StringVar()
charts_type_options_widget = tk.StringVar()
data_transformation_options_widget = tk.StringVar()

videos_dropdown_field = tk.StringVar()
tips_dropdown_field = tk.StringVar()
reminders_dropdown_field = tk.StringVar()
setup_menu = tk.StringVar()
data_tools_options_widget = tk.StringVar()

# RUN and CLOSE keep their large size on a row of their own, under the bottom row (Cora, 7 Dec): in the bottom row
# they were taller than the dropdowns beside them and left it ragged (future-work, UI overhaul #20)
run_button = theme.run_button(window)

# Anonymous, opt-in usage tracking (see usage_util; a no-op unless a PostHog key is configured).
# GUI_top records which GUI this process is, so a RUN click can be attributed to it.
_usage_script_name = ""


def _track_run_click(event):
    # Count only a completed click on an enabled RUN: released inside the button, not on a disabled one.
    inside = 0 <= event.x < event.widget.winfo_width() and 0 <= event.y < event.widget.winfo_height()
    # a pressed button is "active" when released, so test for "disabled" rather than "normal"
    if inside and str(run_button.cget("state")) != "disabled":
        usage_util.track_run_clicked(_usage_script_name)


run_button.bind("<ButtonRelease-1>", _track_run_click, add="+")


# A tool's own condition for Run (1.6.58): a function returning why Run cannot start yet ("Tick an analysis"),
# or "" when it can. Asked twice a second beside the I/O check, so Run is grey with the reason beside it instead
# of starting and warning, or running nothing (Cora, 8 Dec: N-grams ran with nothing ticked).
run_requirement = None
_run_held = False  # Run disabled by run_requirement (not by the I/O)
# the state Run goes back to when run_requirement lets go: what the I/O checks last set, or Run's own state when the
# requirement took hold. It went back to normal, so a window whose options were filled in after its I/O check had
# greyed Run showed it red with no folder chosen (File classifier, 10 Dec)
_run_state_unheld = "normal"


def tool_run_reason():
    """run_requirement's answer, "" without one or when it fails (a window still being built)."""
    if run_requirement is None:
        return ""
    try:
        return str(run_requirement() or "")
    except Exception:  # noqa: BLE001 (its widgets may not exist yet while the window opens)
        return ""


def show_run_status(beside=None):
    """Say why RUN is disabled in a line beside it, in place of the popups some GUIs showed at open (UI overhaul #9).

    RUN is enabled and disabled by GUI_util and by each GUI's own callbacks, so the line follows the button's
    state rather than any one of them. A click on the disabled RUN still gives the full message.
    """
    status = tk.Label(
        window,
        text="",
        foreground=theme.TEXT,
        background=window.cget("background"),
        cursor="hand2",
        justify="right",
        wraplength=360,
    )
    if beside is not None:  # just left of the RUN and CLOSE corner, on their row
        status.place(in_=beside, relx=0.0, rely=0.5, anchor="e", x=-GUI_IO_util.BUTTON_GAP)
        if footer is not None and footer.winfo_exists():  # measured again once laid out, and when the window grows
            GUI_IO_util.fit_left_of(status, footer, beside)
    else:
        status.place(relx=1.0, rely=1.0, anchor="se", x=-24, y=-6)
    status.bind("<Button-1>", lambda e: _explain_disabled_run_message())

    def update():
        global _run_held, _run_state_unheld
        try:
            why = tool_run_reason()
            state = str(run_button.cget("state"))
            if why and state != "disabled":
                _run_state_unheld = state  # set by the tool itself, not through _set_run_state
                run_button.configure(state="disabled")
                _run_held = True
            elif not why and _run_held:
                _run_held = False
                run_button.configure(state=_run_state_unheld)
            disabled = str(run_button.cget("state")) == "disabled"
            if _run_held:
                text = why
            else:
                text = run_disabled_reason_util.short(last_missing_IO, last_input_problem) if disabled else ""
            if status.cget("text") != text:
                status.configure(text=text)
            if text and beside is not None:
                status.configure(wraplength=_status_room(beside))
            window.after(500, update)
        except tk.TclError:  # the window was closed
            return

    update()


_STATUS_MIN_ROOM = 300  # width kept free in the footer for the "RUN is disabled" line: three lines at most


def _status_room(beside):
    """The width the "RUN is disabled" line may take left of Run: up to the footer's buttons on the left, at most 360.
    At a fixed 360 it ran over Open TIPS files in a narrow window (File classifier, 10 Dec)."""
    if footer is not None and footer.winfo_exists():
        return GUI_IO_util.room_left_of(footer, beside)
    return 360


def _set_run_state(state):
    """Run's state from the I/O checks, kept grey while the tool's own condition holds it (run_requirement):
    set normal, it showed red until the next status check greyed it again."""
    global _run_held, _run_state_unheld
    _run_state_unheld = str(state)
    if str(state) == "normal" and tool_run_reason():
        _run_held = True
        state = "disabled"
    run_button.configure(state=state)


def enable_run():
    """Turn Run on from a window's own code, as the I/O checks do: grey at once while run_requirement holds it. Set
    with run_button.configure, Run showed red for half a second at opening beside "Tick an option" (semantic
    aggregation, 16 Dec)."""
    _set_run_state("normal")


def _explain_disabled_run_message():
    mb.showinfo(
        title="Why Run is disabled",
        message=run_disabled_reason_util.reason(last_missing_IO, last_input_problem),
    )


def _explain_disabled_run(event):
    # A disabled Tk button ignores clicks: say why RUN is disabled, not nothing (future-work, UI overhaul #8)
    inside = 0 <= event.x < event.widget.winfo_width() and 0 <= event.y < event.widget.winfo_height()
    if inside and str(run_button.cget("state")) == "disabled":
        _explain_disabled_run_message()


run_button.bind("<ButtonRelease-1>", _explain_disabled_run, add="+")

# license agreement GUI
agreement_checkbox_var = tk.IntVar()
agreement_checkbox = tk.Checkbutton()

# Trace and update the checkbox configuration to inform user of selection
label = None
checkbox = None
onText = None
offText = None
# answer = True when you do not wish to enter I/O information on the IO_setup_main GUI; changed below
answer = True
run_button_state = "disabled"
y_multiplier_integer_SV = 0

# tracer when the checkbox has a separate label widget (label_local) attached to the checkbox widget (checkbox_local)
# For the labels to change the text with the ON/OFF value of the checkbox the command=lambda must be included in the definition of the tk.button
#   For example (see the example in this script):
#   create_Excel_chart_output_label = tk.Checkbutton(window, variable= create_chart_output_checkbox, onvalue=1, offvalue=0,command=lambda: trace_checkbox(create_Excel_chart_output_label,  create_chart_output_checkbox, "Automatically compute Excel charts", "NOT automatically compute Excel charts"))
#   The next line must always be included to display te label the first time the GUI is opened
#   create_Excel_chart_output_label.configure(text="Automatically open output Excel charts for inspection")


def trace_checkbox(label_local, checkbox_local, local_onText, local_offText):
    if checkbox_local.get() == 1:
        label_local.config(text=local_onText)
    else:
        label_local.config(text=local_offText)


# tracer when the checkbox has a separate label widget (label_local) attached to the checkbox widget (checkbox_local)
# an example is in geocoder_Google_Earth and file_handling; here are the lines from file_handling
#   matching_checkbox = tk.Checkbutton(window, variable=matching_var, onvalue=1, offvalue=0, command=lambda: GUI_util.trace_checkbox_NoLabel(matching_var, matching_checkbox, "Exact match", "Partial match"))
#   matching_checkbox.config(text="Exact match",state='disabled')
# checkbox_var and checkbox_text are the var and checkbox widgets
# onText, offText the texts to be displayed on 1 or 0

# For the labels to change the text with the ON/OFF value of the checkbox the command=lambda must be included in the definition of the tk.button
#   For example (see the example in geocoder_Google_eart_GUI or in WordNet_GUI):
#   geoCodedFile_checkbox = tk.Checkbutton(window, variable=geoCodedFile_var, onvalue=1, offvalue=0, command=lambda: GUI_util.trace_checkbox_NoLabel(geoCodedFile_var, geoCodedFile_checkbox, "File contains geocoded data with Latitude and Longitude", "File does NOT contain geocoded data with Latitude and Longitude"))
#   The next line must always be included to display the label the first time the GUI is opened
#   geoCodedFile_checkbox.config(text="File does NOT contain geocoded data with Latitude and Longitude")


def trace_checkbox_NoLabel(checkbox_var, checkbox_text, onText, offText):
    if checkbox_var.get() == 1:
        checkbox_text.config(text=onText)
    else:
        checkbox_text.config(text=offText)


# designed by Jamie Martin
# font Gotham for NLP
# RGB red is #b10a0a


def tk_image_from_pil(pil_image):
    """Build a tkinter.PhotoImage from a PIL image WITHOUT PIL.ImageTk / the _imagingtk
    C bridge. The bundled portable Python (python-build-standalone) statically embeds
    Tcl/Tk, so _imagingtk cannot attach to it and ImageTk.PhotoImage crashes with
        invalid command name "PyImagingPhoto"
    Tk 8.6 decodes PNG natively, so we hand Tk base64-encoded PNG bytes through the
    built-in PhotoImage(data=...). PIL is used only to decode/resize, which never touches
    _imagingtk. Keep a reference to the returned image (Tk does not)."""
    import base64
    import io

    if pil_image.mode not in ("RGB", "RGBA", "L", "LA", "P"):
        pil_image = pil_image.convert("RGBA")
    buffer = io.BytesIO()
    pil_image.save(buffer, format="PNG")
    return tk.PhotoImage(data=base64.b64encode(buffer.getvalue()))


header_version_label = None  # the version line under the logo; display_release fills it in


SETUP_PARSER = "Setup NLP package (parsers & annotators) and corpus language"


def uses_parser(scriptName):
    import NLP_menu_tools_util

    return NLP_menu_tools_util.uses_parser(os.path.dirname(os.path.abspath(__file__)), scriptName)


def parser_summary():
    """ "Stanza · English", from the parser and language setting; "Choose parser & language" when there is none."""
    import NLP_menu_tools_util

    try:
        _error, package, _parsers, _basics, language, *_rest = config_util.read_NLP_package_language_config()
    except Exception:  # noqa: BLE001 (an unreadable setting: the tool itself says so at Run)
        return "Choose parser & language"
    return NLP_menu_tools_util.setup_status_lines("", "", package, language, "")[1] or "Choose parser & language"


def _parser_menu(parent):
    """The header's parser and language, a menu whose one entry opens their setup, as the Setup menu's first entry
    does. Read again whenever the window gets the focus back, as after that setup window closes."""

    def pick(_entry):
        setup_menu.set(SETUP_PARSER)

    menu = theme.menu_button(parent, ["Change parser & language…"], title=parser_summary(), command=pick)
    menu.configure(fg_color=theme.FIELD_HOVER, border_width=0, hover_color="#dcdce0", font=theme.font(12), height=26)

    def refresh(_event=None):
        if menu.winfo_exists():
            menu.configure(text=theme.menu_text(parser_summary()))

    window.bind("<FocusIn>", refresh, add="+")
    GUI_IO_util.hover_over_widget(
        window,
        None,
        None,
        menu,
        False,
        False,
        None,
        "The NLP package and corpus language this tool will use. Set once for every tool.",
    )
    return menu


def display_header(scriptName=""):
    """The top of every window (1.6.58): the logo with the version under it, and beside them the tool's name and
    one line on where help is. It replaces the five-line "Welcome to this Python 3 script" text (future-work, UI
    overhaul #1) and the logo and version .place'd over it."""
    global header_version_label, header_frame
    import customtkinter as ctk

    # the pilot's window colour, before any "transparent" CTk widget resolves it; a window on the old fixed layout
    # has no cards, so its Tk widgets take the same colour (they are made after this, in the tool's own code)
    window.configure(background=theme.WINDOW_BG)
    if not GUI_IO_util.grid_layout_enabled:
        for widget_class in ("Label", "Checkbutton", "Radiobutton", "Frame", "Canvas", "Scale", "Message"):
            window.option_add("*" + widget_class + ".background", theme.WINDOW_BG)
            window.option_add("*" + widget_class + ".highlightBackground", theme.WINDOW_BG)
        for widget_class in ("Checkbutton", "Radiobutton"):
            window.option_add("*" + widget_class + ".activeBackground", theme.WINDOW_BG)
        for widget_class in ("Entry", "Text", "Listbox", "Button", "Menubutton", "Spinbox"):
            window.option_add("*" + widget_class + ".highlightBackground", theme.WINDOW_BG)
        style = ttk.Style(window)
        for ttk_style in ("TFrame", "TLabel", "TCheckbutton", "TRadiobutton", "TScale", "TLabelframe", "TNotebook"):
            style.configure(ttk_style, background=theme.WINDOW_BG)
    header = ctk.CTkFrame(window, fg_color="transparent")
    brand = ctk.CTkFrame(header, fg_color="transparent")
    brand.grid(row=0, column=0, rowspan=2, sticky="nw", padx=(0, 18))
    try:
        from PIL import Image

        logo = Image.open(GUI_IO_util.image_libPath + os.sep + "logo.png")
        logo = logo.crop(logo.getbbox())  # logo.png has a wide transparent border
        width = 66
        image = ctk.CTkImage(logo, size=(width, round(logo.height * width / logo.width)))
        ctk.CTkLabel(brand, image=image, text="").pack(anchor="w")
    except (OSError, ImportError, ValueError) as e:  # the logo is the only picture here: say so and go on
        print("The NLP Suite logo could not be shown:", e)  # noqa: T201 (a note; the window works without it)
    header_version_label = ctk.CTkLabel(
        brand, text="", font=theme.font(11), text_color=theme.MUTED, height=16, anchor="w"
    )
    header_version_label.pack(anchor="w")
    # the column as wide as the longest line the version check can write, so the title beside it does not move when
    # "(checking…)" becomes "(up to date)" or "(1.6.60 available)" (Cora, 7 Dec)
    widest = header_version_label.cget("font").measure("8.8.88 (8.8.88 available)")
    header.grid_columnconfigure(0, minsize=widest + 18)
    title = GUI_label if "GUI_label" in globals() else window.title()
    import NLP_menu_tools_util

    description = NLP_menu_tools_util.description_for_script(scriptName)
    hint = (
        "" if os.path.basename(scriptName) in GUI_IO_util.HUB_SCRIPTS else "Point at any \u24d8 for help on its line."
    )
    text = "  ".join(part for part in (description, hint) if part)
    if "NLP_menu_main" in scriptName:  # the familiar pilot's menu: what to do here, not the suite's full name
        title, text = "Pick a tool", "Set up once on the left, then search or browse the tools on the right."
    title_row = ctk.CTkFrame(header, fg_color="transparent")
    title_row.grid(row=0, column=1, sticky="sew")
    header.grid_columnconfigure(1, weight=1)  # the title's row reaches the right edge, for the parser chip
    title_label = theme.label(title_row, title, bold=True, size=20)
    title_label.pack(side="left", anchor="s")
    line_row = ctk.CTkFrame(header, fg_color="transparent")
    line_row.grid(row=1, column=1, sticky="new")
    line = theme.label(line_row, text, muted=True, size=13)
    line.configure(wraplength=900, justify="left")
    line.pack(side="left", anchor="n")
    # the parser and language at the top right, a soft chip as in the pilot (outlined beside the title it looked
    # like a second title, Cora, 8 Dec); on the line under the title when the title leaves no room beside it, so
    # the window is no wider (SVO's fills its window)
    if uses_parser(scriptName):
        menu = _parser_menu(header)
        header.update_idletasks()
        on_title = title_label.winfo_reqwidth() + menu.winfo_reqwidth() + 24 <= line.winfo_reqwidth()
        menu.pack(in_=title_row if on_title else line_row, side="right", anchor="n", padx=(24, 0))
        menu.lift()
    if GUI_IO_util.grid_layout_enabled:
        header.grid(row=0, column=0, padx=theme.PAD, pady=(theme.PAD - 4, 12), sticky="ew")
    else:
        # a GUI on the old fixed layout places its first row at y=90: the header fits above it
        header.place(x=theme.PAD, y=12)
    header_frame = header
    return header


header_frame = None  # the header display_header made (the menu lays its panel under it)


setup_close_command = None  # a setup tool's own close step, for the footer's Close
# a setup tool's (save, changed): the footer shows Save where the tools have Run, red while changed() is true and
# grey once saved, in place of the question on closing (Cora, 7 Dec)
setup_save: tuple | None = None
io_card = None  # the white card of the I/O row (grid layout)
options_card = None  # the white card the tool's rows go in (grid layout)
footer = None  # Read Me .. Setup on the left, Run and Close on the right, under the cards


def build_cards(with_io_card):
    """The familiar pilot's layout (Cora, 7 Dec): on a light grey window, a white card for the I/O row and one for
    the tool's options, with the bottom bar under them. The tools' rows are laid in the options card by
    GUI_IO_util.placeWidget (grid_container); their Tk widgets take the card's white from the option database,
    set here before any of them is made."""
    global io_card, options_card, footer
    window.configure(background=theme.WINDOW_BG)
    window.grid_columnconfigure(0, weight=1)
    for widget_class in ("Label", "Checkbutton", "Radiobutton", "Frame", "Canvas", "Scale", "Message", "LabelFrame"):
        window.option_add("*" + widget_class + ".background", theme.CARD)
        window.option_add("*" + widget_class + ".highlightBackground", theme.CARD)
    for widget_class in ("Checkbutton", "Radiobutton"):
        window.option_add("*" + widget_class + ".activeBackground", theme.CARD)
    for widget_class in ("Entry", "Text", "Listbox", "Button", "Menubutton", "Spinbox"):
        window.option_add("*" + widget_class + ".highlightBackground", theme.CARD)
    window.option_add("*Menubutton.background", theme.CARD)
    window.option_add("*Toplevel.background", theme.CARD)
    style = ttk.Style(window)
    for ttk_style in ("TFrame", "TLabel", "TCheckbutton", "TRadiobutton", "TScale", "TLabelframe", "TNotebook"):
        style.configure(ttk_style, background=theme.CARD)
    row = 1
    if with_io_card:
        io_card = theme.card(window)
        io_card.grid(row=row, column=0, sticky="ew", padx=theme.PAD, pady=(0, 12))
        row += 1
    options_card = theme.card(window)
    options_card.grid(row=row, column=0, sticky="nsew", padx=theme.PAD, pady=(0, 12))
    GUI_IO_util.grid_container = getattr(options_card, "body")  # noqa: B009 (CTkFrame declares no body)
    footer = tk.Frame(window, background=theme.WINDOW_BG)
    footer.grid(row=row + 1, column=0, sticky="ew", padx=theme.PAD, pady=(0, theme.PAD))


def display_logo():
    # Necessary to avoid creating a circular dependent import
    from IO_libraries_util import install_all_Python_packages

    if install_all_Python_packages(window, "GUI_util", ["tkinter", "os", "subprocess", "PIL"]) == False:
        return  # PIL not installed; skip logo rather than exiting the whole app

    try:
        from PIL import Image

        # https://stackoverflow.com/questions/17504570/creating-simply-image-gallery-in-python-tkinter-pil
        # https://stackoverflow.com/questions/76616042/attributeerror-module-pil-image-has-no-attribute-antialias
        image_list = [GUI_IO_util.image_libPath + os.sep + "logo.png"]
        for x in image_list:
            img = tk_image_from_pil(Image.open(x).resize((85, 50), Image.LANCZOS))  # Image.ANTIALIAS))
            logo = tk.Label(window, width=85, height=50, anchor="nw", image=img)
            logo.image = img
            # the logo has some white spaces to its left; better cutting this so that it can be aligned with HELP? buttons
            # The logo stays .place'd -- it floats above the grid in the top-left corner, and giving it a
            # grid cell would push the intro down. (place coexists with grid; pack does not.) Align it with
            # the ? HELP column's left edge, minus the ~12px of built-in whitespace on the logo's left, so
            # the mark sits flush above the ? HELP buttons: the reduced grid margin, or the legacy x for a
            # GUI that opted out of grid and still places ? HELP at help_button_x_coordinate.
            # both layouts start at the same left margin (GUI_IO_util.legacy_x shifts the old fixed one)
            logo.place(x=max(GUI_IO_util._GRID_LEFT_MARGIN - 12, 2), y=6)
    except Exception:
        pass  # Logo is cosmetic; skip silently if PIL/ImageTk is unavailable or incompatible


# define the variable local_release_version
local_release_version = "0.0.0"  # stored in lib\release_version.txt
GitHub_newest_release = "0.0.0"


def get_local_release_version():
    release_version_file = GUI_IO_util.libPath + os.sep + "release_version.txt"
    local_release_version = "0.0.0"
    if os.path.isfile(release_version_file):
        with open(release_version_file, encoding="utf-8", errors="ignore") as file:
            local_release_version = file.read()
    return local_release_version


# also called from exit_window in NLP_setup_update_util
def get_GitHub_release_version(silent=True):
    """The newest release on GitHub, or '0.0.0'. Asks GitHub at most once per session (IO_internet_util)."""
    GitHub_newest_release = IO_internet_util.fetch_GitHub_release_version()
    if GitHub_newest_release != "0.0.0":
        GitHub_release_version_var.set(GitHub_newest_release)
    return GitHub_newest_release


parse_release_version = window_header_util.parse_release_version


def check_GitHub_release(local_release_version: str, silent=False, GitHub_newest_release=None):
    if GitHub_newest_release is None:
        GitHub_newest_release = get_GitHub_release_version()
    if GitHub_newest_release is None or GitHub_newest_release == "0.0.0":  # when not connected to internet
        return
    local_parsed = parse_release_version(local_release_version)
    GitHub_parsed = parse_release_version(GitHub_newest_release)
    # (0,0,0) means we could not parse one of them -- stay quiet rather than prompt on garbage
    if local_parsed == (0, 0, 0) or GitHub_parsed == (0, 0, 0):
        return
    # tuple comparison IS the major -> minor -> patch cascade the old nested ifs spelled out by hand
    if not local_parsed < GitHub_parsed:
        return
    # update is carried out on CLOSE, in NLP_setup_update_util.py
    import NLP_setup_self_update_util

    zip_install = NLP_setup_self_update_util.is_zip_install(GUI_IO_util.NLPPath)
    # current-stable announces a release about an hour before its zips are built: don't send zip users to
    # a download that isn't there yet (git checkouts can pull at once)
    if zip_install and not NLP_setup_self_update_util.release_download_ready(GitHub_newest_release):
        print("NLP Suite " + GitHub_newest_release.strip() + " is announced but its download is not ready yet.")
        return
    result = mb.askyesno(
        "NLP Suite Outdated",
        NLP_setup_self_update_util.outdated_message(local_release_version, GitHub_newest_release, zip_install),
    )
    if result:
        url = "https://github.com/NLP-Suite/NLP-Suite/blob/current-stable/CHANGELOG.md"
        IO_libraries_util.open_url("NLP Suite GitHub", url)


# get the release version available on GitHub
## GitHub_newest_release = get_GitHub_release_version()


def display_release():
    # first digit for major upgrades
    # second digit for new features
    # third digit for bug fixes and minor changes to current version
    # must also change the Release version in readMe on GitHub

    # global local_release_version
    local_release_version = get_local_release_version()
    # release_version_file = GUI_IO_util.libPath + os.sep + "release_version.txt"
    #
    # if os.path.isfile(release_version_file):
    #     with open(release_version_file,'r', encoding='utf-8', errors='ignore') as file:
    #         local_release_version = file.read()
    #
    release_version_var.set(local_release_version)

    local_shown = str(release_version_var.get().replace("\n", ""))
    # the release on GitHub is checked on a thread (below): until it answers, the label says it is checking
    # one line without the word "Version", a size smaller than the window's text
    if header_version_label is None or not header_version_label.winfo_exists():
        return local_release_version, os.environ.get(IO_internet_util.GITHUB_RELEASE_ENV, "0.0.0")
    release_lb = header_version_label
    release_lb.configure(text=window_header_util.label(local_shown), text_color=window_header_util.colour(local_shown))
    GUI_IO_util.hover_over_widget(
        window,
        None,
        None,
        release_lb,
        False,
        False,
        None,
        "The NLP Suite release on your machine, and the newest release on GitHub when it is newer.\n"
        "Without internet the newest release cannot be checked.",
    )
    # Ask GitHub on a thread, so the window can be used at once (on a blocked network the check took up to
    # about 30 s). The thread touches no Tk; the main thread picks up its answer.
    answer = {}

    def ask_GitHub():
        answer["release"] = IO_internet_util.fetch_GitHub_release_version()

    asking = threading.Thread(target=ask_GitHub, daemon=True)
    asking.start()

    def show_answer():
        if asking.is_alive():
            window.after(200, show_answer)
            return
        GitHub_newest_release = answer.get("release", "0.0.0")
        try:
            release_lb.configure(
                text=window_header_util.label(local_shown, GitHub_newest_release),
                text_color=window_header_util.colour(local_shown, GitHub_newest_release),
            )
        except tk.TclError:  # the window was closed before GitHub answered
            return
        # check and display a possible warning message
        if GitHub_newest_release != "0.0.0":
            GitHub_release_version_var.set(GitHub_newest_release)
            check_GitHub_release(local_release_version, GitHub_newest_release=GitHub_newest_release)
        else:
            # no popup: the label top-left already says the check could not be made
            print("The newest NLP Suite release on GitHub could not be checked (no internet).")

    window.after(50, show_answer)
    # the release on GitHub, if this session already knows it (it is shown when the thread answers)
    return local_release_version, os.environ.get(IO_internet_util.GITHUB_RELEASE_ENV, "0.0.0")


def selectFile_set_options(
    window, IsInputFile, checkCoNLL, inputFilename, input_main_dir_path, title, fileType, extension
):
    currentFilename = inputFilename.get()
    if len(currentFilename) > 0:
        initialFolder = os.path.dirname(inputFilename.get())
    else:
        initialFolder = ""
    # get the file
    filename = IO_files_util.selectFile(
        window, IsInputFile, checkCoNLL, title, fileType, extension, None, initialFolder
    )
    if len(filename) == 0:
        return
        # filename=currentFilename
    else:
        inputFilename.set(filename)
        input_main_dir_path.set("")


# changeVar is the name of the IO FIELD (.get()) that needs to be displayed
# changeVar1 is the name of the IO BUTTON that needs to be disabled in the case of mutuallyexclusive options
# title is the name that will appear when selecting the directory, e.g., "Select Stanford CoreNLP directory"
def selectDirectory_set_options(window, input_main_dir_path, output_dir_path, title, inputMainDir=False):
    initialFolder = ""
    if "INPUT" in title.upper():  # "Select input files directory" (sentence case since 1.6.60)
        if inputMainDir:
            if len(input_main_dir_path.get()) > 0:
                initialFolder = input_main_dir_path.get()
        elif len(input_secondary_dir_path.get()) > 0:
            initialFolder = input_secondary_dir_path.get()
    elif len(output_dir_path.get()) > 0:
        initialFolder = output_dir_path.get()
    # get the directory
    directoryName = IO_files_util.selectDirectory(title, initialFolder)
    if directoryName == "":
        directoryName = initialFolder
    if "INPUT" in title.upper():  # "Select input files directory" (sentence case since 1.6.60)
        if inputMainDir == True:
            # if there is no filename it would give an error
            try:
                inputFilename.set("")  # inputFilename
            except Exception:
                pass
            input_main_dir_path.set(directoryName)
        else:
            input_secondary_dir_path.set(directoryName)
            # The RUN button state is computed ONCE, at GUI build time, from the config csv. Without this
            # re-check the button stayed disabled for the whole session whenever the secondary directory
            # was missing from the config file -- even right after the user selected one on this very GUI.
            revalidate_run_button_secondary_dir()
    else:  # OUTPUT
        if (GUI_IO_util.NLPPath + "\\") in directoryName.replace("/", "\\"):
            mb.showwarning(
                title="Warning",
                message="You have selected an output directory for your scripts that is inside the NLP Suite directory.\n\nPlease, select a different directory and try again.",
            )
            return
        output_dir_path.set(directoryName)


# configuration_type is the value displayed on the GUI: Default I/O configuration,GUI-specific I/O configuration
# called every time the IO configuration is changed default or GUI-specific
def display_IO_setup(window, IO_setup_display_brief, config_filename, config_input_output_alphabetic_options, *args):
    y_multiplier_integer = 1
    silent = False
    missing_IO = ""
    if len(config_input_output_alphabetic_options[0]) == 0:  # the csv file is a wrong file
        return missing_IO

    if IO_setup_display_brief:
        choice = config_util.config_file_choice(config_filename)
        if choice == "setup":
            # Cancel, as the dialog says: open the I/O setup on the current config to choose a new input/output,
            # then go on below with it. (Not through the open_setup_IO_GUI branch: its changed_setup_IO_config
            # comes back here with the menu still on "csv config file" and would reopen this dialog.)
            config_filename = config_filename_selected_config.get()
            if os.path.split(config_filename)[0] == "":
                config_filename = GUI_IO_util.configPath + os.sep + config_filename
            if open_NLP_setup_IO_main(config_input_output_numeric_options, config_filename):
                return missing_IO, config_filename_selected_config.get()
            config_filename = config_filename_selected_config.get()
        if choice == "restricted":
            return missing_IO
        date_hover_over_label, IO_setup_display_string, config_input_output_alphabetic_options, missing_IO = (
            set_IO_brief_values(config_filename, y_multiplier_integer)
        )
    # the full options must always be displayed, even when the brief option is selected;
    #   the reason is that the IO widgets filename, inputDir, and outputDir are used in all GUIs
    return missing_IO


def get_file_type(config_input_output_numeric_options):
    file_type = ""
    if config_input_output_numeric_options[0] != 0:
        # 1 for CoNLL file
        # 2 for TXT file
        # 3 for csv file
        # 4 for any type of file
        # 5 for txt or html
        # 6 for txt or csv
        if config_input_output_numeric_options[0] == 1:
            file_type = "CoNLL"
        elif config_input_output_numeric_options[0] == 2:
            file_type = "txt"
        elif config_input_output_numeric_options[0] == 3:
            file_type = "csv"
        elif config_input_output_numeric_options[0] == 4:
            file_type = "any type"
        elif config_input_output_numeric_options[0] == 5:
            file_type = "txt or HTML"
        elif config_input_output_numeric_options[0] == 6:
            file_type = "txt or csv"
    return file_type


def check_fileName(scriptName, file_type, config_input_output_numeric_options):
    err_msg = ""
    if inputFilename.get() == "":
        err_msg = "The script '" + scriptName + "' requires a " + file_type + " FILE in input.\n\n"
    elif inputFilename.get().endswith("csv"):
        if config_input_output_numeric_options[0] == 1:
            import CoNLL_util  # here, not at the top: it imports GUI_util

            if not CoNLL_util.is_CoNLL_table(inputFilename.get()):
                err_msg = (
                    "The script '" + scriptName + "' requires a " + file_type + " FILE in input.\n\n"
                    "Although the input file is a csv file, it is not a CoNLL file.\n\n"
                )
        elif config_input_output_numeric_options[0] == 2:
            err_msg = (
                "The script '" + scriptName + "' requires a " + file_type + " FILE in input.\n\n"
                "But the input file is a csv file.\n\n"
            )
    elif inputFilename.get().endswith("txt"):
        if config_input_output_numeric_options[0] == 1 or config_input_output_numeric_options[0] == 3:
            err_msg = (
                "The script '" + scriptName + "' requires a " + file_type + " FILE in input.\n\n"
                "But the input file is a txt file.\n\n"
            )
    elif inputFilename.get().endswith("html"):
        if config_input_output_numeric_options[0] != 4 and config_input_output_numeric_options[0] != 5:
            err_msg = (
                "The script '" + scriptName + "' requires a " + file_type + " FILE in input.\n\n"
                "But the input file is a HTML file.\n\n"
            )
    return err_msg


# The I/O values still missing as of the last activateRunButton call. Kept so that a value the user
# supplies with a GUI button (rather than in the config csv) can clear its own "missing" line and let the
# RUN button come back to life -- see revalidate_run_button_secondary_dir.
last_missing_IO = ""
# activateRunButton's message about the input file or directory, when it disabled RUN for it ("" otherwise)
last_input_problem = ""


# Called when the user selects a secondary INPUT directory with the GUI button.
# Only the secondary directory needs this: input filename, input dir and output dir all come from the
# config csv, which is edited through the NLP_setup_IO_main GUI (that path already re-checks RUN).
def revalidate_run_button_secondary_dir():
    global last_missing_IO
    if input_secondary_dir_path.get() == "":
        return
    if "secondary" not in last_missing_IO.lower():
        return
    # drop the secondary-directory line; the RUN button can only be re-enabled if NOTHING else is missing
    last_missing_IO = config_util.remove_missing_IO_line(last_missing_IO, "secondary")
    if last_missing_IO == "":
        try:
            _set_run_state("normal")
        except tk.TclError:
            pass


# config_filename can be either the Default value or the GUI_specific value depending on setup_IO_menu_var.get()
def activateRunButton(config_filename, IO_setup_display_brief, scriptName, missing_IO, silent=False):
    # global run_button_state, answer
    global last_missing_IO, last_input_problem
    last_missing_IO = missing_IO
    last_input_problem = ""
    run_button_state = "normal"
    err_msg = ""

    # both input filename and dir are valid options but both are missing.
    # Compute the RUN state NOW (silent=True -> no modal) so RUN is disabled immediately, but DEFER the
    # "missing I/O" warning + Setup-I/O prompt to fire via window.after, AFTER the GUI is mapped. A modal
    # shown during GUI construction blocks macOS from finishing the window layout, so the user would see a
    # half-built GUI behind the popup (harmless-looking on Windows, broken-looking on Mac).
    run_button_state, _open_ignored = config_util.check_missing_IO(
        window, config_filename, scriptName, IO_setup_display_brief, missing_IO, silent=True
    )
    # Other GUIs say why RUN is disabled in the line under RUN (show_run_status), not in a popup on opening;
    # the menu has no such line and keeps its warnings.
    if missing_IO != "" and not silent and scriptName == "NLP_menu_main.py":

        def _deferred_missing_IO(cf=config_filename, mio=missing_IO):
            _state, open_setup_IO_GUI = config_util.check_missing_IO(
                window, cf, scriptName, IO_setup_display_brief, mio, silent=False
            )
            if open_setup_IO_GUI:
                setup_IO_configuration_options(IO_setup_display_brief, scriptName, True, open_setup_IO_GUI=False)

        window.after(400, _deferred_missing_IO)
    if missing_IO != "":
        run_button_state = "disabled"
    else:
        # filename option only
        if config_input_output_numeric_options[0] != 0 and config_input_output_numeric_options[1] == 0:
            file_type = get_file_type(config_input_output_numeric_options)
            err_msg = check_fileName(scriptName, file_type, config_input_output_numeric_options)

        # directory option only
        elif config_input_output_numeric_options[0] == 0 and config_input_output_numeric_options[1] != 0:
            if inputFilename.get() != "":
                err_msg = "The script '" + scriptName + "' requires a DIRECTORY in input.\n\n"

        # both filename and directory are valid options
        elif config_input_output_numeric_options[0] != 0 and config_input_output_numeric_options[1] != 0:
            if inputFilename.get() != "":
                file_type = get_file_type(config_input_output_numeric_options)
                err_msg = check_fileName(scriptName, file_type, config_input_output_numeric_options)

        if (
            (config_input_output_numeric_options[0] == 0 and inputFilename.get() != "")
            or (config_input_output_numeric_options[1] == 0 and input_main_dir_path.get() != "")
            or err_msg != ""
        ):
            if "setup_IO_main" in scriptName:
                RUN_msg = ""
            # similar messages are displayed in config_util.check_missing_IO
            elif scriptName == "NLP_menu_main.py":
                RUN_msg = "\n\nThe RUN button in ALL GUIs will be disabled, and you will not be able to run any algorithm, until the expected I/O options are entered."
            else:
                RUN_msg = "\n\nThe RUN button is disabled until the expected I/O options are entered."
            # Deferred (window.after) for the same reason as the missing-I/O warning above: no modal
            # during build, or macOS can't finish laying out the window behind it.
            if scriptName == "NLP_menu_main.py":
                window.after(400, lambda m=err_msg + RUN_msg: mb.showwarning(title="Warning", message=m))
            run_button_state = "disabled"
            last_input_problem = err_msg or "the input is not the kind this tool expects (a file or a directory)"

    # in menu__main the RUN button should be normal to allow users to see specific GUIs but warning should be given
    if scriptName == "NLP_menu_main.py":
        run_button_state = "normal"
    _set_run_state(run_button_state)
    # if the run button is disabled, check if a GUI-specific config file is available that may contain the required information
    # if run_button_state=='disabled':
    #     #@@@
    #     temp_config_filename = scriptName.replace('main.py', 'config.csv')
    #     # check to see if there is a GUI-specific config file, i.e., a CoNLL table file, and set it to the setup_IO_menu_var
    #     if os.path.isfile(os.path.join(GUI_IO_util.configPath, temp_config_filename)):
    #         config_input_output_alphabetic_options, missing_IO, config_file_exists = \
    #             config_util.read_config_file(temp_config_filename, config_input_output_numeric_options)
    #         #@@
    #         if missing_IO=='': # no point in switching to the GUI_specific config if IO values are missing
    #             setup_IO_menu_var.set('GUI-specific I/O configuration')
    #             run_button.configure(state='normal')
    #             mb.showwarning(title='Warning',
    #                    message="Since a GUI-specific " + temp_config_filename + " file is available, the I/O configuration will be automatically set to GUI-specific I/O configuration.")
    #             # reset the IO display
    #             set_IO_brief_values(temp_config_filename, y_multiplier_integer)

    return run_button_state, missing_IO  # err_msg


# GUI top widgets ALL IO widgets
#    input filename, input dir, secondary input dir, output dir
# __________________________________________________________________________________________________________________


def set_IO_brief_values(config_filename, y_multiplier_integer):
    global config_input_output_alphabetic_options, IO_setup_brief_display_area
    missing_IO = ""
    if config_filename != "":
        config_input_output_alphabetic_options, missing_IO, config_file_exists = config_util.read_config_file(
            config_filename, config_input_output_numeric_options
        )

    date_hover_over_label = "CONFIG csv FILE: " + config_filename

    if len(config_input_output_alphabetic_options[0]) == 0:  # the I/O config csv file is a wrong file
        return

    # checking inputFilename -----------------------------------------------------
    if config_input_output_alphabetic_options[0][1] != "":  # check that there is a file path
        try:
            config_input_output_alphabetic_options[0][5]
        except Exception:
            mb.showwarning(
                title="Warning",
                message="The config file\n"
                + config_filename
                + "\nis not an expected I/O configuration file with the following header values:\n I/O configuration label\n Path\n Sort order\n Item separator character(s)\n Date format\n Date positionan.\n\nPlease, select an expected I/O file and try again.",
            )
            return "", "", config_input_output_alphabetic_options, missing_IO
        # date label already added in NLP_setup_IO_main
        # remove the date portion (e.g., (Date: mm-dd-yyyy, _, 4) from filename since it will be used in ALL GUIs
        inputFilename.set(
            IO_files_util.open_file_removing_date_from_filename(
                window, config_input_output_alphabetic_options[0][1], False
            )
        )
        input_main_dir_path.set("")
        file_date_label = ""
        if str(config_input_output_alphabetic_options[0][4]) != "":  # date format available
            date_hover_over_label = (
                date_hover_over_label
                + "\nThe input file has a date embedded in the filename with the following values:\n"
                "Date format: "
                + str(config_input_output_alphabetic_options[0][4])
                + " Date character(s) separator: "
                + str(config_input_output_alphabetic_options[0][3])
                + " Date position: "
                + str(config_input_output_alphabetic_options[0][5])
            )
        else:
            date_hover_over_label = (
                date_hover_over_label + "\nThe input file does not have a date embedded in the filename"
            )
            # # remove the date portion (e.g., (Date: mm-dd-yyyy, _, 4) from filename
            # config_input_output_alphabetic_options[0][1] = IO_files_util.open_file_removing_date_from_filename(window,config_input_output_alphabetic_options[0][1],False)

    # checking input directory  -----------------------------------------------------
    if config_input_output_alphabetic_options[1][1] != "":  # check that there is a dir path
        try:
            config_input_output_alphabetic_options[1][5]
        except Exception:
            mb.showwarning(
                title="Warning",
                message="The config file "
                + config_filename
                + " is not an expected I/O configuration file with the following header values: I/O configuration label	Path, Sort order, Item separator character(s), Date format, Date positionan.\n\nPlease, select an expected I/O file.",
            )
            return "", "", config_input_output_alphabetic_options, missing_IO
        # date label already added in NLP_setup_IO_main
        # remove date in input_main_dir_path since it will be used in ALL GUIs
        input_main_dir_path.set(
            IO_files_util.open_directory_removing_date_from_directory(
                window, config_input_output_alphabetic_options[1][1], False
            )
        )
        if input_main_dir_path.get() != "":
            inputFilename.set("")
        dir_date_label = ""
        if str(config_input_output_alphabetic_options[1][4]) != "":  # date format available
            date_hover_over_label = (
                date_hover_over_label
                + "\nThe txt files in the input directory contain a date embedded in the filenames with the following values:\n"
                + "Date format: "
                + str(config_input_output_alphabetic_options[1][4])
                + " Date character(s) separator: "
                + str(config_input_output_alphabetic_options[1][3])
                + " Date position: "
                + str(config_input_output_alphabetic_options[1][5])
            )
        else:  # no date available
            date_hover_over_label = (
                date_hover_over_label
                + "\nThe txt files in the input directory do not contain a date embedded in the filename"
            )
            # remove the date portion (e.g., (Date: mm-dd-yyyy, _, 4) from dir name
            config_input_output_alphabetic_options[1][1] = IO_files_util.open_directory_removing_date_from_directory(
                window, config_input_output_alphabetic_options[1][1], False
            )

    # checking input secondary directory  -----------------------------------------------------
    # The secondary dir carries no date options, it just needs to reach the GUI label and the tools that
    # read GUI_util.input_secondary_dir_path. Without this, a config csv that DOES hold a secondary
    # directory still displayed an empty row and the user had to re-select the same directory by hand.
    try:
        input_secondary_dir_path.set(config_input_output_alphabetic_options[2][1])
    except (IndexError, TypeError):
        pass

    # lay out the display brief widget
    IO_setup_display_string = ""
    # check filename config_input_output_numeric_options[0] != 0:
    if config_input_output_alphabetic_options[0][1] != "":
        # if config_input_output_alphabetic_options[0][1]!='': # str(config_input_output_alphabetic_options[0][1])!='':
        # head is path, tail is filename
        head, tail = os.path.split(config_input_output_alphabetic_options[0][1])
        IO_setup_display_string = "INPUT FILE: " + str(tail)
    # else:
    # check input directory config_input_output_numeric_options[1]!=0:
    if config_input_output_alphabetic_options[1][1] != "":
        IO_setup_display_string = "INPUT DIR: " + str(
            os.path.basename(os.path.normpath(config_input_output_alphabetic_options[1][1]))
        )
        temp_str = IO_setup_display_string.replace("INPUT DIR: ", "")
        # temp_str=temp_str.replace("Date: ","Date ")
        # temp_str=temp_str.replace("(Date: ","_")
        # temp_str=temp_str.replace(")","")
        # # temp_str=temp_str.replace(" _ "," ")
        # temp_str=temp_str.replace(" _ ","_")
        # # replace blanks in the filename or inputdir with - or it will break the argparse code in NLP_setup_IO_main
        # temp_str=temp_str.replace(" ","-")
        #
        # config_filename_selected_config.set(temp_str)
    # both filename [1] and input Dir [2] are empty
    if (config_input_output_alphabetic_options[0][1] == "") and (config_input_output_alphabetic_options[1][1] == ""):
        IO_setup_display_string = "INPUT FILE:\nINPUT DIR:"

    output_dir_path.set(config_input_output_alphabetic_options[3][1])

    # IO_setup_display_string = IO_setup_display_string + "\nOUTPUT DIR: " + str(os.path.basename(os.path.normpath(config_input_output_alphabetic_options[3][1])))
    IO_setup_display_string = (
        IO_setup_display_string + "\nOUTPUT DIR: " + str(os.path.basename(config_input_output_alphabetic_options[3][1]))
    )
    # If the display area already exists (i.e. this is a re-entry after opening the Setup I/O GUI, not the
    # first build), update its text IN PLACE and return early. The fall-through below re-creates and
    # re-places the widget, which re-lays the window and snaps it back to its original size -- the reflow
    # bug Evan found. This applies on every platform (originally gated to macOS; extended to Windows here).
    if IO_setup_brief_display_area is not None:
        try:
            update_display_area(
                IO_setup_display_string,
                IO_setup_brief_display_area,
            )
            return (
                date_hover_over_label,
                IO_setup_display_string,
                config_input_output_alphabetic_options,
                missing_IO,
            )
        except tk.TclError:
            pass

    # re-lay the widget to display the correct hover-over info
    IO_setup_brief_display_area = _make_paths_box()
    if io_card is not None and io_card.winfo_exists():  # the card lays it out (_IO_card)
        update_display_area(IO_setup_display_string, IO_setup_brief_display_area)
        return date_hover_over_label, IO_setup_display_string, config_input_output_alphabetic_options, missing_IO
    y_multiplier_integer = 0
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.setup_IO_brief_coordinate,
        y_multiplier_integer,
        IO_setup_brief_display_area.frame,
        False,
        False,
        False,
        False,
        90,
        GUI_IO_util.setup_IO_brief_coordinate,
        date_hover_over_label,
    )
    update_display_area(IO_setup_display_string, IO_setup_brief_display_area)
    # update_display_area(IO_setup_display_string)

    return date_hover_over_label, IO_setup_display_string, config_input_output_alphabetic_options, missing_IO


def open_paste_text_popup():
    out_dir = output_dir_path.get()
    if not out_dir or not os.path.isdir(out_dir):
        import tkinter.messagebox as mb

        mb.showwarning(
            "Warning",
            "No output directory has been set.\n\n"
            "Please set up an output directory first (via Setup input/output configuration) and try again.",
        )
        return

    import GUI_theme_util as theme

    popup = theme.popup(window, "Paste text for quick test run")  # the tools' look (1.6.62)
    popup.geometry("700x450")
    popup.resizable(True, True)
    popup.transient(window)
    popup.grab_set()
    body = getattr(popup, "body")  # noqa: B009 (set by theme.popup)

    theme.popup_text(body, "Paste or type your text below, then click 'Use this text'.", width=660).pack(
        side="top", fill="x", pady=(0, 10)
    )

    test_file = os.path.join(out_dir, "_test_text.txt")

    def use_text():
        content = text_widget.get("1.0", "end-1c").strip()
        if not content:
            import tkinter.messagebox as mb

            mb.showwarning("Warning", "No text entered.\n\nPlease paste or type some text and try again.")
            return
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(content)
        inputFilename.set(test_file)
        input_main_dir_path.set("")
        popup.destroy()
        import tkinter.messagebox as mb

        mb.showinfo(
            "Quick test text",
            "Text saved to _test_text.txt and set as input file.\n\nYou can now click Run to process it.",
        )

    def clear_text():
        text_widget.delete("1.0", "end")

    btn_frame, _buttons = theme.popup_buttons(
        body, [("Use this text", use_text), ("Clear", clear_text), ("Cancel", popup.destroy)]
    )
    btn_frame.pack(side="bottom", fill="x", pady=(10, 0))

    text_frame = tk.Frame(body, background=theme.BUTTON_BORDER, padx=1, pady=1)  # a thin border, as the fields have
    text_frame.pack(side="top", fill="both", expand=True)

    scrollbar = tk.Scrollbar(text_frame)
    scrollbar.pack(side="right", fill="y")

    text_widget = tk.Text(
        text_frame,
        wrap="word",
        yscrollcommand=scrollbar.set,
        background=theme.CARD,
        foreground=theme.TEXT,
        relief="flat",
        borderwidth=0,
        highlightthickness=0,
        padx=8,
        pady=6,
    )
    text_widget.pack(side="left", fill="both", expand=True)
    scrollbar.config(command=text_widget.yview)

    if os.path.exists(test_file):
        with open(test_file, encoding="utf-8", errors="ignore") as f:
            prev_text = f.read()
        if prev_text.strip():
            text_widget.insert("1.0", prev_text)

    text_widget.focus_set()


def openConfigFile(config_filename):

    head, tail = os.path.split(config_filename)
    if head == "":
        IO_files_util.openFile(window, GUI_IO_util.configPath + os.sep + config_filename)
    else:
        IO_files_util.openFile(window, config_filename)


# this is the Setup INPUT/OUTPUT configuration
def IO_config_setup_brief(window, y_multiplier_integer, config_filename, scriptName, silent):
    """The I/O row (1.6.58, CTk): Setup INPUT/OUTPUT configuration, the configuration menu with a ↗ for its csv,
    Paste text…, and the INPUT and OUTPUT paths, each with its own ↗ (they were four unlabelled ↗ buttons at the
    right of the row, future-work, UI overhaul #3, #19)."""
    global IO_setup_brief_display_area
    import customtkinter as ctk

    if io_card is not None and io_card.winfo_exists():
        return _IO_card(config_filename, scriptName)

    IO_setup_button = theme.button(
        window,
        "Setup input/output configuration",
        command=lambda: setup_IO_configuration_options(True, scriptName, silent=True, open_setup_IO_GUI=True),
    )
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_coordinate,
        y_multiplier_integer,
        IO_setup_button,
        True,
        False,
        False,
        False,
        90,
        GUI_IO_util.labels_x_coordinate,
        "Press the Setup input/output configuration button to select the file and/or directory to be used in input and the directory to be used in output.\n"
        "The selected options will apply to the configuration (default or selected config) selected in the dropdown menu for configuration.\nYou will also be asked if you want to setup a new config file for a new corpus.",
    )

    if GUI_IO_util.grid_layout_enabled:  # a gap between the button and the configuration menu
        IO_setup_button.grid_configure(padx=(0, GUI_IO_util.BUTTON_GAP))
    setup_IO_menu_var.set("Default I/O configuration")
    io_configuration_menu_x = GUI_IO_util.IO_configuration_menu
    if sys.platform == "darwin" and not GUI_IO_util.grid_layout_enabled:
        window.update_idletasks()
        io_configuration_menu_x = max(
            io_configuration_menu_x,
            GUI_IO_util.labels_x_coordinate + IO_setup_button.winfo_reqwidth() + 5,
        )
    # the configuration menu and the ↗ that opens its csv, side by side
    config_holder = ctk.CTkFrame(window, fg_color="transparent")
    config_menu = theme.menu_button(
        config_holder, ["Default I/O configuration", "Select any I/O csv config file"], setup_IO_menu_var
    )
    config_menu.pack(side="left")
    GUI_IO_util.hover_over_widget(
        window,
        None,
        None,
        config_menu,
        False,
        False,
        None,
        "Use the dropdown menu to select the input/output configuration you want to use to run the algorithms behind this GUI.\nThe default configuration is the one that applies to ALL GUIs in the NLP Suite. Select the option 'Select any I/O csv config file' to select any of the available config files stored in the config subdirectory.\n"
        "To setup a new I/O configuration (e.g., for a new corpus), click on the button 'Setup input/output configuration.'",
    )
    theme.open_button(
        config_holder,
        lambda: openConfigFile(config_filename_selected_config.get()),
        "Open the csv file this configuration is saved in (in the config folder of the NLP Suite)",
    ).pack(side="left", padx=(2, 0))
    # sameY, and no hover-over of placeWidget's own: the menu and the ↗ have theirs
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, io_configuration_menu_x, y_multiplier_integer, config_holder, True, True
    )

    if config_filename_selected_config.get() == "":
        config_filename = "NLP_default_IO_config.csv"
    config_filename_selected_config.set(config_filename)
    # a window where text can be pasted for a quick test, in place of an input file ("…": it opens a window)
    openTextWidget_button = theme.button(window, "Paste text…", command=open_paste_text_popup)
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.setup_pop_up_text_widget,
        y_multiplier_integer,
        openTextWidget_button,
        True,
        False,
        False,
        False,
        90,
        GUI_IO_util.read_button_x_coordinate,
        "Click to open a text-entry widget where you can paste text for a quick test run, instead of setting up a full I/O configuration.",
    )
    if GUI_IO_util.grid_layout_enabled:
        openTextWidget_button.grid_configure(padx=(0, GUI_IO_util.BUTTON_GAP))

    date_hover_over_label, IO_setup_display_string = "", ""
    if config_input_output_numeric_options != [0, 0, 0, 0]:
        values = set_IO_brief_values(config_filename, y_multiplier_integer)
        if values:
            date_hover_over_label, IO_setup_display_string = values[0], values[1]
    if IO_setup_brief_display_area is None or not IO_setup_brief_display_area.winfo_exists():
        IO_setup_brief_display_area = _make_paths_box()
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.setup_IO_brief_coordinate,
        y_multiplier_integer,
        IO_setup_brief_display_area.frame,
        True,
        False,
        False,
        False,
        90,
        GUI_IO_util.setup_IO_brief_coordinate,
        date_hover_over_label,
    )
    update_display_area(IO_setup_display_string, IO_setup_brief_display_area)
    if not GUI_IO_util.grid_layout_enabled:
        window.update_idletasks()
        paste_x = int(openTextWidget_button.place_info().get("x", 0))
        box_x = int(IO_setup_brief_display_area.frame.place_info().get("x", 0))
        clear_x = GUI_IO_util.clear_x(paste_x, openTextWidget_button.winfo_reqwidth())
        if box_x < clear_x:
            IO_setup_brief_display_area.frame.place_configure(x=clear_x)


# each control's own help, shown on pointing at it: the card had an ⓘ holding all four (Cora, 8 Dec: why does
# input/output need an ⓘ)
_IO_SETUP_HELP = "Pick the input file or folder and the output folder."
_IO_MENU_HELP = (
    "The default I/O configuration is shared by every tool. Pick any other saved I/O csv config file to work on "
    "another corpus in this tool."
)
_IO_PASTE_HELP = "Paste text for a quick test run, instead of a corpus."


IO_PATHS_GAP = 16  # between Paste text… and the INPUT line when they share a row


def _IO_card(config_filename, scriptName):
    """The I/O row of the grid layout, in its own card (the familiar pilot): Setup INPUT/OUTPUT
    configuration, the configuration menu and its ↗, Paste text…, and the INPUT and OUTPUT lines side by side: on
    the same row when the window is already wide enough for them, else under the buttons (Cora, 8 Dec: stacked, they
    left the card of a wide window mostly empty)."""
    global IO_setup_brief_display_area
    import customtkinter as ctk

    body = getattr(io_card, "body")  # noqa: B009 (CTkFrame declares no body)
    body.grid_columnconfigure(3, weight=1)  # the room left, at the right
    buttons = ctk.CTkFrame(body, fg_color="transparent")
    buttons.grid(row=0, column=1, sticky="w")
    setup_button = theme.button(
        buttons,
        "Setup input/output configuration",
        command=lambda: setup_IO_configuration_options(True, scriptName, silent=True, open_setup_IO_GUI=True),
    )
    setup_button.pack(side="left", padx=(0, 8))
    theme.Tooltip(setup_button, _IO_SETUP_HELP)
    setup_IO_menu_var.set("Default I/O configuration")
    config_menu = theme.menu_button(
        buttons, ["Default I/O configuration", "Select any I/O csv config file"], setup_IO_menu_var
    )
    config_menu.pack(side="left")
    theme.Tooltip(config_menu, _IO_MENU_HELP)
    theme.open_button(
        buttons,
        lambda: openConfigFile(config_filename_selected_config.get()),
        "Open the csv file this configuration is saved in (in the config folder of the NLP Suite)",
    ).pack(side="left", padx=(2, 8))
    paste_button = theme.button(buttons, "Paste text\u2026", command=open_paste_text_popup)
    paste_button.pack(side="left")
    theme.Tooltip(paste_button, _IO_PASTE_HELP)

    if config_filename_selected_config.get() == "":
        config_filename = "NLP_default_IO_config.csv"
    config_filename_selected_config.set(config_filename)
    IO_setup_display_string = ""
    values = set_IO_brief_values(config_filename, 0)
    if values:
        IO_setup_display_string = values[1]
    box = IO_setup_brief_display_area
    if not isinstance(box, theme.PathsBox) or box.frame.master is not body:
        if box is not None and box.winfo_exists():
            box.frame.destroy()  # one made by set_IO_brief_values before the card's existed
        # stacked to begin with: the window takes its width from this first layout, and two long paths side by side
        # made it ~140 px wider (SVO, 10 Dec); place_paths puts them side by side where the room is already there
        box = IO_setup_brief_display_area = theme.PathsBox(body, side_by_side=False)
    # each line as wide as its text, not the card: a shaded line across a wide window is mostly empty (Cora, 7 Dec)
    box.frame.grid(row=1, column=1, columnspan=2, sticky="w", pady=(8, 0))
    update_display_area(IO_setup_display_string, box)

    def place_paths(_event=None):
        # all on one row; else the two lines stacked beside the buttons; else side by side under them; else stacked
        # under them. Only a width the window already has is used: the paths never widen it.
        if not box.frame.winfo_exists():
            return
        beside = body.winfo_width() - buttons.winfo_x() - buttons.winfo_reqwidth() - IO_PATHS_GAP
        under = body.winfo_width() - buttons.winfo_x()
        choices = ((True, 0, beside), (False, 0, beside), (True, 1, under), (False, 1, under))
        side_by_side, row = next(((sbs, r) for sbs, r, room in choices if box.width(sbs) <= room), (False, 1))
        if (box.side_by_side, box.frame.grid_info().get("row")) == (side_by_side, row):
            return
        box.arrange(side_by_side)
        if row == 0:
            box.frame.grid(row=0, column=2, columnspan=1, sticky="w", padx=(IO_PATHS_GAP, 0), pady=0)
        else:
            box.frame.grid(row=1, column=1, columnspan=2, sticky="w", padx=0, pady=(8, 0))

    body.bind("<Configure>", place_paths, add="+")
    box.frame.bind("<Configure>", place_paths, add="+")


def _make_paths_box():
    """The INPUT and OUTPUT lines (GUI_theme_util.PathsBox): stacked, or side by side in a GUI still laid out by
    pixel, whose rows are 40 px apart."""
    if io_card is not None and io_card.winfo_exists():
        # stacked in the card to begin with: the window takes its width from this first layout, and two long paths
        # side by side made it ~140 px wider (SVO, 10 Dec); _IO_card's place_paths sets them side by side where
        # the room is already there
        return theme.PathsBox(getattr(io_card, "body"), side_by_side=False)  # noqa: B009 (CTkFrame declares no body)
    return theme.PathsBox(window, side_by_side=True)


def _io_path_lines(display_string):
    """What the INPUT/OUTPUT lines show (their labels in capitals, as before 1.6.60: Cora, 16 Dec), read from the path variables; display_string (as the tools write it, e.g.
    "INPUT DIR: corpus\nOUTPUT DIR: out") only says whether the input is a file or a folder."""
    first = display_string.split("\n")[0]
    if "INPUT FILE" in first and "INPUT DIR" not in first:
        input_line = (
            "INPUT FILE",
            inputFilename.get(),
            lambda: IO_files_util.open_file_removing_date_from_filename(window, inputFilename.get(), True),
            "Open the input file",
        )
    else:
        input_line = (
            "INPUT DIR",
            input_main_dir_path.get(),
            lambda: IO_files_util.open_directory_removing_date_from_directory(window, input_main_dir_path.get(), True),
            "Open the input folder",
        )
    output_line = (
        "OUTPUT DIR",
        output_dir_path.get(),
        lambda: IO_files_util.openExplorer(window, output_dir_path.get()),
        "Open the output folder",
    )
    return [input_line, output_line]


def update_display_area(IO_setup_display_string, IO_setup_brief_display_area):
    """Show the I/O in the brief I/O row: the paths box (1.6.58), or the old text box of a full I/O layout."""
    IO_setup_var.set(IO_setup_display_string)
    if isinstance(IO_setup_brief_display_area, theme.PathsBox):
        IO_setup_brief_display_area.set_lines(_io_path_lines(str(IO_setup_display_string)))
        return
    # a disabled Text must be made normal to be written
    IO_setup_brief_display_area.configure(state="normal")
    IO_setup_brief_display_area.delete(0.1, tk.END)
    IO_setup_brief_display_area.insert("end", str(IO_setup_display_string))
    IO_setup_brief_display_area.configure(state="disabled")


def IO_config_setup_full(window, y_multiplier_integer):

    # global so that they are recognized wherever they are used (e.g., select_input_secondary_dir_button in shape_of_stories_GUI)
    global \
        select_inputFilename_button, \
        select_input_main_dir_button, \
        select_input_secondary_dir_button, \
        select_output_dir_button
    # built in the options card (1.6.58), so their light surfaces sit on its white
    parent = GUI_IO_util.grid_container if GUI_IO_util.grid_container is not None else window
    if config_input_output_numeric_options[0] > 0:
        # buttons are set to normal or disabled in selectFile_set_options
        if config_input_output_numeric_options[0] == 1:  # single CoNLL file
            # buttons are set to normal or disabled in selectFile_set_options
            select_inputFilename_button = theme.button(
                parent,
                width=230,
                text="Select input CoNLL table",
                command=lambda: selectFile_set_options(
                    window,
                    True,
                    True,
                    inputFilename,
                    input_main_dir_path,
                    "Select input CoNLL table (csv file)",
                    [("CoNLL csv file", ".csv")],
                    ".csv",
                ),
            )
        elif config_input_output_numeric_options[0] == 2:  # single txt file:
            # buttons are set to normal or disabled in selectFile_set_options
            select_inputFilename_button = theme.button(
                parent,
                width=230,
                text="Select input txt file",
                command=lambda: selectFile_set_options(
                    window,
                    True,
                    False,
                    inputFilename,
                    input_main_dir_path,
                    "Select input txt file",
                    [("text file", ".txt")],
                    ".txt",
                ),
            )
        elif config_input_output_numeric_options[0] == 3:  # single csv file:
            # buttons are set to normal or disabled in selectFile_set_options
            select_inputFilename_button = theme.button(
                parent,
                width=230,
                text="Select input csv file",
                command=lambda: selectFile_set_options(
                    window,
                    True,
                    False,
                    inputFilename,
                    input_main_dir_path,
                    "Select input csv file",
                    [("csv file", ".csv")],
                    ".csv",
                ),
            )
        if config_input_output_numeric_options[0] == 4:  # any type file (used in NLP.py)
            # buttons are set to normal or disabled in selectFile_set_options
            select_inputFilename_button = theme.button(
                parent,
                width=230,
                text="Select input file (any type)",
                command=lambda: selectFile_set_options(
                    window,
                    True,
                    False,
                    inputFilename,
                    input_main_dir_path,
                    "Select input file (any file type: pdf, docx, html, txt, csv, conll); switch extension type below near File name:",
                    [
                        ("txt file", "*.txt"),
                        ("csv file", "*.csv"),
                        ("pdf file", "*.pdf"),
                        ("docx file", "*.docx"),
                        ("rtf file", "*.rtf"),
                        ("HTML file", "*.html"),
                        ("CoNLL table", "*.conll"),
                    ],
                    "*.*",
                ),
            )
        if config_input_output_numeric_options[0] == 5:  # txt/html
            # buttons are set to normal or disabled in selectFile_set_options
            select_inputFilename_button = theme.button(
                parent,
                width=230,
                text="Select input file (txt, html)",
                command=lambda: selectFile_set_options(
                    window,
                    True,
                    False,
                    inputFilename,
                    input_main_dir_path,
                    "Select input file (txt, html); switch extension type below near File name:",
                    [("txt file", "*.txt"), ("HTML file", "*.html")],
                    "*.*",
                ),
            )
        if config_input_output_numeric_options[0] == 6:  # txt/csv
            # buttons are set to normal or disabled in selectFile_set_options
            select_inputFilename_button = theme.button(
                parent,
                width=230,
                text="Select input file (txt, csv)",
                command=lambda: selectFile_set_options(
                    window,
                    True,
                    False,
                    inputFilename,
                    input_main_dir_path,
                    "Select input file (txt, csv); switch extension type below near File name:",
                    [("txt file", "*.txt"), ("csv file", "*.csv")],
                    "*.*",
                ),
            )

        # place the Select INPUT file widget
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, select_inputFilename_button, True
        )

        # setup a button to open Windows Explorer on the selected input file
        openInputFile_button = theme.open_button(
            parent,
            command=lambda: IO_files_util.open_file_removing_date_from_filename(window, inputFilename.get(), True),
        )
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window,
            GUI_IO_util.IO_configuration_menu,
            y_multiplier_integer,
            openInputFile_button,
            True,
            False,
            True,
            False,
            90,
            GUI_IO_util.IO_configuration_menu,
            "Open input file",
        )

        inputFile_lb = theme.value_field(parent, inputFilename, width=0, display=theme.short_IO_path)
        date_label = ""
        if "(Date: " in str(inputFilename.get()):
            date_label = "The input file has a date embedded in the filename"
        # place widget with hover-over info
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window,
            GUI_IO_util.entry_box_x_coordinate,
            y_multiplier_integer,
            inputFile_lb,
            False,
            False,
            False,
            False,
            90,
            GUI_IO_util.about_button_x_coordinate,
        )
        theme.add_field_hover(inputFile_lb, date_label)  # on the field's own hover, under the whole path

    # primary INPUT directory ______________________________________________
    if config_input_output_numeric_options[1] == 1:  # main directory input
        # buttons are set to normal or disabled in selectFile_set_options
        select_input_main_dir_button = theme.button(
            parent,
            width=230,
            text="Select input files directory",
            command=lambda: selectDirectory_set_options(
                window, input_main_dir_path, output_dir_path, "Select input files directory", True
            ),
        )
        # select_input_main_dir_button.config(state="normal")
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, select_input_main_dir_button, True
        )

        # setup a button to open Windows Explorer on the selected main input directory
        openDirectory_button = theme.open_button(
            parent,
            command=lambda: IO_files_util.open_directory_removing_date_from_directory(
                window, input_main_dir_path.get(), True
            ),
        )
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window,
            GUI_IO_util.IO_configuration_menu,
            y_multiplier_integer,
            openDirectory_button,
            True,
            False,
            True,
            False,
            90,
            GUI_IO_util.IO_configuration_menu,
            "Open input files directory",
        )

        inputMainDir_lb = theme.value_field(parent, input_main_dir_path, width=0, display=theme.short_IO_path)
        date_label = ""
        if "(Date: " in str(input_main_dir_path.get()):
            date_label = "The input directory contains txt files with a date embedded in the filename"
        # place widget with hover-over info
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window,
            GUI_IO_util.entry_box_x_coordinate,
            y_multiplier_integer,
            inputMainDir_lb,
            False,
            False,
            False,
            False,
            90,
            GUI_IO_util.about_button_x_coordinate,
        )
        theme.add_field_hover(inputMainDir_lb, date_label)  # on the field's own hover, under the whole path

    # secondary INPUT directory ______________________________________________
    if config_input_output_numeric_options[2] == 1:  # secondary directory input
        # buttons are set to normal or disabled in selectFile_set_options
        select_input_secondary_dir_button = theme.button(
            parent,
            width=230,
            text="Select input secondary directory",
            command=lambda: selectDirectory_set_options(
                window, input_main_dir_path, input_secondary_dir_path, "Select input secondary txt directory"
            ),
        )
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, select_input_secondary_dir_button, True
        )

        # setup a button to open Windows Explorer on the selected secondary input directory
        openDirectory_button = theme.open_button(
            parent,
            command=lambda: IO_files_util.openExplorer(window, input_secondary_dir_path.get()),
        )
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window,
            GUI_IO_util.IO_configuration_menu,
            y_multiplier_integer,
            openDirectory_button,
            True,
            False,
            True,
            False,
            90,
            GUI_IO_util.IO_configuration_menu,
            "Open input files SECONDARY directory",
        )

        inputSecondaryDir_lb = theme.value_field(parent, input_secondary_dir_path, width=0, display=theme.short_IO_path)
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window, GUI_IO_util.entry_box_x_coordinate, y_multiplier_integer, inputSecondaryDir_lb
        )

    # OUTPUT directory ______________________________________________
    if config_input_output_numeric_options[3] == 1:  # output directory
        # buttons are set to normal or disabled in selectFile_set_options
        select_output_dir_button = theme.button(
            parent,
            width=230,
            text="Select output files directory",
            command=lambda: selectDirectory_set_options(
                window, input_main_dir_path, output_dir_path, "Select output files directory"
            ),
        )
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, select_output_dir_button, True
        )

        # setup a button to open Windows Explorer on the selected input directory
        # current_y_multiplier_integer4=y_multiplier_integer-1
        openDirectory_button = theme.open_button(
            parent,
            command=lambda: IO_files_util.openExplorer(window, output_dir_path.get()),
        )
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window,
            GUI_IO_util.IO_configuration_menu,
            y_multiplier_integer,
            openDirectory_button,
            True,
            False,
            True,
            False,
            90,
            GUI_IO_util.IO_configuration_menu,
            "Open output files directory",
        )

        outputDir_lb = theme.value_field(parent, output_dir_path, width=0, display=theme.short_IO_path)
        y_multiplier_integer = GUI_IO_util.placeWidget(
            window, GUI_IO_util.entry_box_x_coordinate, y_multiplier_integer, outputDir_lb
        )


def _setup_save_button(frame, save, changed, close):
    """Save in a setup window's footer, beside Close: red while there are changes to save, grey once there are
    none. It saves and closes the window (1.6.58, Cora 10 Dec). changed() is asked twice a second, as the setups'
    choices are spread over many widgets and variables. No "Saved" beside it: once saved, the window is gone, and
    the label, given its text after the window was sized, pushed Close past a narrow window's edge."""
    import NLP_menu_tools_util

    reason = theme.label(frame, "", muted=True, size=12)  # set_run_state's, never shown
    button = theme.run_button(
        frame, command=lambda: NLP_menu_tools_util.setup_save_and_close(changed, save, close) or refresh()
    )
    button.configure(text="Save")
    button.grid(row=0, column=1, padx=(0, GUI_IO_util.BUTTON_GAP))

    def refresh():
        if not button.winfo_exists():
            return
        try:
            is_changed = bool(changed())
        except Exception:  # noqa: BLE001 (a setup still opening: its state is not built yet, so nothing to save)
            theme.set_run_state(button, reason, " ")  # grey, and nothing written beside it
            return
        why = "" if is_changed else " "  # grey, and nothing written beside it
        theme.set_run_state(button, reason, why)

    def poll():
        refresh()
        if button.winfo_exists():
            button.after(500, poll)

    poll()
    GUI_IO_util.hover_over_widget(
        window,
        None,
        None,
        button,
        False,
        False,
        None,
        "Save the choices made here, for every NLP Suite tool, and close this window.",
    )


def _setup_close_asking(setup_save, close):
    """A setup window's Close: straight away when nothing is unsaved, else asking Save, Don't save or Cancel."""
    import NLP_menu_tools_util

    save, changed = setup_save

    def ask():
        return mb.askyesnocancel(
            title="Unsaved changes", message="Save your changes before closing?\n\nNo closes without saving them."
        )

    return lambda: NLP_menu_tools_util.setup_close(changed, ask, save, close)


def config_after_setup(config_dir, current, window_s=30):
    """The config file to select after NLP_setup_IO_main closes: the newest csv in config_dir if it was written in
    the last window_s seconds (the setup just saved it), otherwise current, also when config_dir holds no csv file
    (#1838: max() of the empty list raised ValueError)."""
    import datetime
    import glob

    files = glob.glob(os.path.join(config_dir, "*.csv"))
    if not files:
        return current
    latest = max(files, key=os.path.getmtime)
    written = datetime.datetime.fromtimestamp(os.path.getmtime(latest))
    if datetime.datetime.now() - datetime.timedelta(seconds=window_s) > written:
        return current
    return latest


def open_NLP_setup_IO_main(config_input_output_numeric_options, config_filename):
    global config_filename_selected_config
    # blanks or multiple fields in the config_filename will break the argparse algorithm
    error_found = False
    if " " in config_filename:
        mb.showwarning(
            title="Warning",
            message="The config file\n\n"
            + config_filename
            + "\n\ncontains blanks. The argparse algorithm in NLP_setup_IO_main will break.\n\nPlease, remove all blanks from the selected config filename and try again.",
        )
        error_found = True
    if not error_found:
        run_script_util.run_script(
            "NLP_setup_IO_main.py",
            "--config_option",
            str(config_input_output_numeric_options).replace("[", "").replace("]", ""),
            "--config_filename",
            config_filename,
        )

        # the setup may have saved a new config file: select it (#1838: also when the folder has none)
        config_filename_selected_config.set(config_after_setup(GUI_IO_util.configPath, config_filename))
        config_filename = config_filename_selected_config.get()

    return error_found


# called when clicking on the IO configuration button
def setup_IO_configuration_options(IO_setup_display_brief, scriptName, silent, open_setup_IO_GUI):
    global last_missing_IO  # set when a restricted config file disables RUN
    global config_input_output_numeric_options, config_input_output_alphabetic_options
    # @@@
    config_filename = ""
    missing_IO = ""
    if open_setup_IO_GUI:  # open the NLP_setup_IO_main GUI to setup a new I/O configuration
        config_filename = config_filename_selected_config.get()
        head, tail = os.path.split(config_filename)
        if head == "":
            config_filename = GUI_IO_util.configPath + os.sep + config_filename
        # @@@
        # blanks in the config_filename will break the argparse algorithm
        error_found = open_NLP_setup_IO_main(config_input_output_numeric_options, config_filename)
        if error_found:
            return missing_IO, config_filename
        config_filename = config_filename_selected_config.get()
        changed_setup_IO_config(scriptName, IO_setup_display_brief, silent=False, open_setup_IO_GUI=False)
        open_setup_IO_GUI = False
    elif "Default" in setup_IO_menu_var.get():  # GUI_util.GUI_util.setup_IO_menu_var.get()
        config_filename = "NLP_default_IO_config.csv"
    elif "csv config file" in setup_IO_menu_var.get():
        # get any I/O csv config file
        config_filename = IO_files_util.selectFile(
            window,
            True,
            False,
            "Select input csv I/O config file; Press CANCEL to setup new I/O configuration options",
            [("csv file", ".csv")],
            ".csv",
            None,
            GUI_IO_util.configPath,
        )
        choice = config_util.config_file_choice(config_filename)
        if choice == "setup":
            # Cancel, as the dialog says: open the I/O setup on the current config to choose a new input/output,
            # then go on below with it. (Not through the open_setup_IO_GUI branch: its changed_setup_IO_config
            # comes back here with the menu still on "csv config file" and would reopen this dialog.)
            config_filename = config_filename_selected_config.get()
            if os.path.split(config_filename)[0] == "":
                config_filename = GUI_IO_util.configPath + os.sep + config_filename
            if open_NLP_setup_IO_main(config_input_output_numeric_options, config_filename):
                return missing_IO, config_filename_selected_config.get()
            config_filename = config_filename_selected_config.get()
        if choice == "restricted":
            mb.showwarning(
                title="Warning",
                message="The selected I/O configuration file\n\n"
                + config_filename
                + '\n\nis not an expected I/O file.\n\nIt is one of three restricted files:\n license_config.csv\n NLP_default_package_language_config.csv\n NLP_setup_external_software_config.csv.\n\nThe Run button will be disabled.\n\nPlease, selected an expected I/O config file and try again.\n\nAlternatively, click on the "Select input/output configuration" button to setup a new I/O csv config file.',
            )
            missing_IO = "Wrong I/O csv config file\n"
            last_missing_IO = missing_IO
            run_button_state = "disabled"
            _set_run_state(run_button_state)
            return missing_IO, config_filename
    config_filename_selected_config.set(config_filename)
    # @@@
    # 2 arguments are passed to python NLP_setup_IO_main.py:
    #   1. config_input_output_numeric_options (i.e., the list of GUI specific IO options setup in every _main [1,0,0,1])
    #       when passing a default config, this list will be checked in IO_setup_main against the GUI specific IO list
    #       if you have a specific GUI requiring only input Dir, rather than filename, and the default option specifies an inputfile
    #       a warning will be raised
    #   2. temp_config_filename, either as default or GUI-specific config

    missing_IO = ""
    config_input_output_alphabetic_options = []
    # GUIs with _ALL_ in the scriptName are designated as having a set of clickable buttons for various options but have no run options
    #   so no IO info should be displayed (unless they explicitly set non-zero IO config)
    if (
        "_ALL_" not in scriptName or config_input_output_numeric_options != [0, 0, 0, 0]
    ) and "package_language" not in scriptName:
        try:
            # Build the DISPLAY template with a permissive file type, but keep it in a LOCAL list: this
            # used to assign [6,1,0,1] to the global config_input_output_numeric_options, clobbering the
            # calling GUI's own options for the rest of the session. The 3rd item going to 0 is what hurt:
            # it zeroed the "secondary INPUT directory" flag, so the NLP_setup_IO_main GUI opened below
            # never showed the secondary-directory row, and a GUI that needs one (file_classifier,
            # corpus_checker_PCACE_data) could only be unblocked by hand-editing the config csv.
            template_numeric_options = [6, 1, 0, 1]
            config_input_output_alphabetic_options = config_util.get_template_config_csv_file(
                template_numeric_options, ""
            )
            missing_IO = display_IO_setup(
                window, IO_setup_display_brief, config_filename, config_input_output_alphabetic_options
            )
        except Exception:
            pass
        if missing_IO != "":
            open_setup_IO_GUI = True
    if (
        "NLP_setup_IO_main" not in scriptName
    ):  # if the NLP_setup_IO_main is already opened, you do not want to open it again
        # changed_setup_IO_config(scriptName, IO_setup_display_brief, silent=False)
        if not silent and missing_IO != "":
            mb.showwarning(
                title="Warning",
                message='Since required Input/Output (I/O) information is missing for the "'
                + str(setup_IO_menu_var.get())
                + '", for your convenience the NLP Suite will open the "NLP_setup_IO_main" GUI where you can enter the required I/O information.\n\nThe Run button in the current GUI will be disabled until you enter the required I/O information.',
            )
        # open_setup_IO_GUI is True when
        #   1. there are missing_IO values
        #   2. user clicks on the Setup INPUT/OUTPUT configuration button
        #   false otherwise
        if open_setup_IO_GUI:
            error_found = open_NLP_setup_IO_main(config_input_output_numeric_options, config_filename)
            if error_found:
                return missing_IO, config_filename
            config_filename = config_filename_selected_config.get()
            changed_setup_IO_config(scriptName, IO_setup_display_brief, silent=False, open_setup_IO_GUI=False)
            open_setup_IO_GUI = False
            if "NLP_menu_main" not in scriptName and "package_language" not in scriptName:
                IO_setup_display_brief = True
        missing_IO = display_IO_setup(
            window, IO_setup_display_brief, config_filename, config_input_output_alphabetic_options
        )
        # if not 'NLP_menu_main' in scriptName:
        #     IO_setup_display_brief=True
        # missing_IO=display_IO_setup(window, IO_setup_display_brief, temp_config_filename, config_input_output_numeric_options, scriptName,silent)
    return missing_IO, config_filename


def display_about_release_team_cite_buttons(scriptName):
    """The menu's About, Release history, NLP Suite team and How to cite (1.6.58): plain links at the right of the
    header, as in the familiar pilot, not a row of buttons under it."""
    if "NLP_menu_main" not in scriptName:
        return
    import customtkinter as ctk

    links = ctk.CTkFrame(window, fg_color="transparent")
    for text, command, place in (
        ("About", GUI_IO_util.about, "About page"),
        ("Release history", GUI_IO_util.release_history, "Release history page"),
        ("NLP Suite team", GUI_IO_util.list_team, "Team page"),
        ("How to cite", GUI_IO_util.cite_NLP, "How to Cite page"),
    ):
        link = ctk.CTkButton(
            links,
            text=text,
            width=0,
            height=28,
            font=theme.font(14),
            fg_color="transparent",
            hover_color=theme.FIELD_HOVER,
            text_color=theme.TEXT,
            corner_radius=6,
            command=command,
        )
        link.pack(side="left", padx=(6, 0))
        theme.Tooltip(
            link, "Open the " + place + " of the NLP Suite on GitHub (you must be connected to the internet)."
        )
    links.place(relx=1.0, x=-theme.PAD, y=40, anchor="ne")


global IO_setup_config_SV
IO_setup_config_SV = ""


# __________________________________________________________________________________________________________________


# scriptName is typically blank; it is the name of the calling script; for now it is only used by IO_setup_main
#   it can be used for handling GUIs with special treatment (e.g., IO_setup_main which does not have a RUN button)
#   for consistency, it should also be used for NLP_main that for now relies on a previous approach based on config (i.e., NLP_config.csv)
# silent is set to True in those GUIs where the selected default I/O configuration does not confirm to the expected input
#   For example, you need a csv file but the default is a Directory, e.g., data_manager_main
def GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName, silent=False):
    # config_filename='NLP_default_IO_config.csv'

    import IO_libraries_util

    # global so that they are recognized wherever they are used (e.g., select_input_secondary_dir_button in shape_of_stories_GUI)
    global select_inputFilename_button, select_input_main_dir_button, select_input_secondary_dir_button, select_output_dir_button
    # global config_input_output_alphabetic_options

    # Usage tracking: deferred so the one-time consent question appears over the finished GUI, not before it.
    global _usage_script_name
    _usage_script_name = scriptName
    window.after(1000, lambda: usage_util.track_gui_opened(scriptName))

    # Fresh grid: clear the per-row column bookkeeping so this GUI's placeWidget calls start from an
    # empty layout and no state leaks in from an earlier build in the same process.
    GUI_IO_util._reset_grid_layout()
    # A few dense GUIs keep the original absolute .place layout (see GUI_IO_util.GRID_OPT_OUT, which names
    # per GUI whether it opts out on all platforms or macOS only). This must be set BEFORE any placeWidget
    # call, so every widget in this GUI is laid out the same way.
    GUI_IO_util.grid_layout_enabled = not GUI_IO_util.grid_opt_out(scriptName)

    # No header when opening the license agreement GUI
    if config_filename != "license_config.csv":
        display_header(scriptName)
        display_about_release_team_cite_buttons(scriptName)
    if GUI_IO_util.grid_layout_enabled:
        build_cards(config_input_output_numeric_options != [0, 0, 0, 0] and IO_setup_display_brief)

    y_multiplier_integer = 0

    # __________________________________________________________________________________________________________________
    # INPUT options widgets
    # config_input_output_alphabetic_options contains the .get() value for each IO widget
    #   e.g.,  ['C:/Program Files (x86)/NLP_backup/WordNet-3.0', '', '', '', '', 'C:/Program Files (x86)/NLP_backup/Output']
    # config_input_output_alphabetic_options will contain the specific user SAVED values for the script

    # there should only be one case of
    #   config_input_output_numeric_options = [0,0,0,0]
    #   in NLP_GUI (NLP_config.csv) since no IO lines are displayed

    # file input file option ______________________________________________
    #   1 for CoNLL file,
    #   2 for txt file,
    #   3 for csv file,
    #   4 for any type file
    #   5 for txt, html (used in annotator)
    #   6 for txt, csv (used in SVO)

    if "NLP_menu_main" not in scriptName and config_input_output_numeric_options != [0, 0, 0, 0]:
        if not IO_setup_display_brief:
            IO_config_setup_full(window, y_multiplier_integer)
        else:
            IO_config_setup_brief(window, y_multiplier_integer, config_filename, scriptName, silent)

    if inputFilename.get().endswith("_test_text.txt") and os.path.isfile(inputFilename.get()):
        import tkinter.messagebox as mb

        keep = mb.askyesno(
            "Quick test text still active",
            "The input file is currently set to the quick-test text file:\n\n"
            + inputFilename.get()
            + "\n\nThis was pasted in a previous session via the paste-text button. "
            "It will remain in effect for this GUI unless you clear it."
            "\n\nDo you want to keep using this test text?\n\n"
            "Click Yes to keep using it.\n"
            "Click no to clear it and revert to your I/O configuration.",
        )
        if not keep:
            inputFilename.set("")

    old_license_file = os.path.join(GUI_IO_util.libPath, "LICENSE-NLP-1.0.txt")
    if os.path.isfile(old_license_file):
        # rename the file to the new standard
        os.rename(old_license_file, os.path.join(GUI_IO_util.libPath, "LICENSE-NLP-Suite-1.0.txt"))

    if os.path.isfile(os.path.join(GUI_IO_util.libPath, "LICENSE-NLP-Suite-1.0.txt")) and (
        IO_libraries_util.check_inputPythonJavaProgramFile("license_GUI.py")
    ):
        if not os.path.isfile(GUI_IO_util.configPath + os.sep + "license_config.csv"):
            run_script_util.run_script("license_GUI.py")
    else:
        # The error message is displayed at the end of the script after the whole GUI has been displayed
        global noLicenceError
        noLicenceError = True

    setup_IO_menu_var.trace_add(
        "write", lambda x, y, z: changed_setup_IO_config(scriptName, IO_setup_display_brief, open_setup_IO_GUI=True)
    )


# GUI bottom buttons widgets (ReadMe, Videos, TIPS, RUN, CLOSE)
# silent is set to True in those GUIs where the selected default I/O configuration does not confirm to the expected input
#   For example, you need a csv file but the default is a Directory, e.g., data_manager_main


def get_hover_over_info(package_display_area_value):

    if package_display_area_value != "":
        NLP_current_settings = "Current NLP settings - " + package_display_area_value
    else:
        NLP_current_settings = (
            "There are no currently selected options. You will not be able to run many of the NLP algorithms."
        )
    hover_over_x_coordinate = GUI_IO_util.read_button_x_coordinate

    hover_over_info = (
        "Select: "
        "1. 'Setup NLP package (parsers & annotators) and corpus language' to select NLP package (spaCy, CoreNLP, Stanza) and corpus language; "
        + "  2. 'Setup external software' to download/install all external software.\n"
        + NLP_current_settings
    )
    return hover_over_x_coordinate, hover_over_info


def display_setup_hover_over(y_multiplier_integer):
    global y_multiplier_integer_SV, setup_menu_lb

    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()

    hover_over_x_coordinate, hover_over_info = get_hover_over_info(package_display_area_value)

    # lay the setup widget; it is rebuilt after each Setup choice, so the old one goes
    if setup_menu_lb is not None and setup_menu_lb.winfo_exists():
        setup_menu_lb.destroy()
    setup_menu_lb = theme.menu_button(
        window,
        ["Setup NLP package (parsers & annotators) and corpus language", "Setup external software"],
        title="Setup",
        command=setup_menu.set,
    )
    if reminder_titles:
        menu = getattr(setup_menu_lb, "menu")  # noqa: B009 (CTkButton declares no menu)
        menu.add_separator()
        menu.add_cascade(label="Reminders", menu=reminders_menu(menu, setup_script_name))

    if y_multiplier_integer_SV == 0:
        y_multiplier_integer_SV = y_multiplier_integer
    # place widget with hover-over info
    # TODO SETUP button
    add_to_bottom_bar(setup_menu_lb, hover_over_info)

    # y_multiplier_integer=y_multiplier_integer-1
    return (
        y_multiplier_integer,
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    )


def setup_parsers_annotators(y_multiplier_integer, scriptName):
    global setup_menu_lb
    package_display_area_value_new = ""
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()

    (
        y_multiplier_integer,
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        encoding_var,
        export_json,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = display_setup_hover_over(y_multiplier_integer)

    if setup_menu.get() == "Setup NLP package (parsers & annotators) and corpus language":
        run_script_util.run_script("NLP_setup_package_language_main.py")
        # this will display the correct hover-over info after the python call, in case options were changed
        (
            y_multiplier_integer,
            error,
            package,
            parsers,
            package_basics,
            language,
            package_display_area_value_new,
            encoding_var,
            export_json,
            memory_var,
            document_length_var,
            limit_sentence_length_var,
        ) = display_setup_hover_over(y_multiplier_integer)
        setup_menu.set("Setup")
        # unfortunately the next lines do not Enter/Leave the previous Setup
        # hover_over_x_coordinate, hover_over_info = get_hover_over_info(package_display_area_value)
        # GUI_IO_util.hover_over_widget(window, hover_over_x_coordinate, y_multiplier_integer_SV, setup_menu_lb, False,
        #                               False, 90, hover_over_info)
    if setup_menu.get() == "Setup external software":
        run_script_util.run_script("NLP_setup_external_software_main.py")

    # currently not used
    if setup_menu.get() == "I/O configuration":
        missing_IO, config_filename = setup_IO_configuration_options(False, scriptName, True, open_setup_IO_GUI=False)

    setup_menu.set("Setup")
    return (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        package_display_area_value_new,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    )


# the video names are set in each GUI with these commands
#   videos_lookup = {'Setup NLP package & language options': 'https://www.youtube.com/watch?v=-F8C22F_T_E_###'}
#   videos_options = 'Setup NLP package & language options'
# or, when no videos are avilable
#   videos_lookup = {'No videos available': ''}
#   videos_options = 'No videos available'
def watch_video(videos_lookup, scriptName):
    if videos_lookup == {""} or videos_dropdown_field.get() == "No videos available":
        mb.showinfo(title="videos Warning", message="There are no videos available for this GUI.")
        return
    if videos_dropdown_field.get() != "Watch videos":
        if not IO_internet_util.check_internet_availability_warning(scriptName):
            return
        # open the browser directly: fetching the whole page first, only to test that it exists, had no
        # timeout and hung the window on a stalled connection; the browser
        # reports a missing page or a dead connection itself
        import webbrowser

        webbrowser.open(videos_lookup[videos_dropdown_field.get()])


# called via setup_IO_menu_var.trace
# setup_IO_menu_var contains 'Default I/O configuration', 'GUI-specific I/O configuration'


def changed_setup_IO_config(scriptName, IO_setup_display_brief, silent=False, open_setup_IO_GUI=False):
    global IO_setup_config_SV, config_filename, config_input_output_alphabetic_options
    config_filename = config_filename_selected_config.get()
    # if setup_IO_menu_var.get() == 'Default I/O configuration' or setup_IO_menu_var.get() == '':
    #     config_filename = 'NLP_default_IO_config.csv'

    missing_IO, config_filename = setup_IO_configuration_options(
        IO_setup_display_brief, scriptName, silent, open_setup_IO_GUI=False
    )

    # if setup_IO_menu_var.get() != IO_setup_config_SV:
    #     IO_setup_config_SV = setup_IO_menu_var.get()
    #     # must pass config_filename and not temp_config_filename since the value is recomputed in display_IO_setup
    #     missing_IO = display_IO_setup(window, IO_setup_display_brief, config_filename, config_input_output_alphabetic_options)
    if (
        "license" not in config_filename
        and "package_language" not in config_filename
        and "external_software" not in config_filename
    ):
        missing_IO = display_IO_setup(
            window, IO_setup_display_brief, config_filename, config_input_output_alphabetic_options
        )
        activateRunButton(config_filename, IO_setup_display_brief, scriptName, missing_IO, silent)


# function not used
def get_config_filename_from_IO_values():
    # date label added in NLP_setup_IO_main
    config_filename = inputFilename.get()
    config_filename = input_main_dir_path.get()
    # filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = config_util.get_date_options(
    #     config_filename, config_input_output_numeric_options)
    return config_filename


bottom_bar = None
reminder_titles = []
setup_script_name = ""
setup_menu_lb = None


def add_to_bottom_bar(widget, hover_text):
    """Pack a widget at the right end of the bottom bar, with its hover-over help."""
    widget.pack(in_=bottom_bar, side=tk.LEFT, padx=(0, GUI_IO_util.BUTTON_GAP))
    widget.lift(bottom_bar)
    GUI_IO_util.hover_over_widget(window, None, None, widget, False, False, None, hover_text)


def reminders_menu(parent, scriptName):
    """This tool's reminders, each opening that reminder to read it again and turn it on or off, as the old
    "Open reminders" dropdown did."""
    menu = tk.Menu(parent, tearoff=0)
    for title in reminder_titles:
        menu.add_command(label=title, command=lambda title=title: reminders_util.resetReminder(scriptName, title))
    return menu


def GUI_bottom(
    config_filename,
    config_input_output_numeric_options,
    y_multiplier_integer,
    readMe_command,
    videos_lookup,
    videos_options,
    TIPS_lookup,
    TIPS_options,
    IO_setup_display_brief,
    scriptName="",
    silent=False,
    package_display_area_value="",
):
    # global config_input_output_alphabetic_options
    # config_input_output_alphabetic_options = config_util.get_template_config_csv_file(config_input_output_numeric_options,
    #                                                                       config_input_output_alphabetic_options)

    # No bottom lines (README, TIPS, RUN, CLOSE) displayed when opening the license agreement GUI
    if config_filename == "license_config.csv":
        return

    # for those GUIs (e.g., style analysis) that simply
    #   display options for opening more specialized GUIs
    #   do NOT display the next two sets of widgets
    #   since there is no output to display
    # if config_input_output_numeric_options!=[0,0,0,0] and config_filename!='NLP_default_IO_config.csv':

    # "IO_setup_main" has no Excel display
    # GUIs that serve only as frontend GUIs for more specialized GUIs should NOT display Open ooutput and Excel tickboxes
    #   that is the case, for instance, in narrative_analysis_ALL_main
    #   that is the case, for instance, in narrative_analysis_ALL_main
    #   in this case config_input_output_numeric_options = [0,0,0,0]
    if (
        config_input_output_numeric_options != [0, 0, 0, 0]
        and "NLP_menu_main" not in scriptName
        and "NLP_setup_" not in scriptName
    ):
        # open output csv files widget defined above since it is used earlier
        # The output row: Open output files, the chart menus (where the tool charts) and Data tools. In the grid
        # layout it is one row at the foot of the options card, under a rule, the controls side by side (the familiar
        # pilot); on the old fixed layout each control keeps its x.
        in_card = GUI_IO_util.grid_layout_enabled and options_card is not None and options_card.winfo_exists()
        import customtkinter as ctk

        card_body = getattr(options_card, "body") if in_card else window  # noqa: B009 (CTkFrame declares no body)
        output_parent = ctk.CTkFrame(card_body, fg_color="transparent") if in_card else window
        output_x = [
            GUI_IO_util.labels_x_coordinate,
            GUI_IO_util.open_TIPS_x_coordinate,
            GUI_IO_util.open_reminders_x_coordinate,
            GUI_IO_util.open_setup_x_coordinate,
        ]

        def place_output(widget, x, help_text, last=False):
            nonlocal y_multiplier_integer
            if in_card:
                widget.pack(side="left", padx=(0, 18 if widget is open_csv_output_label else 8))
                GUI_IO_util.hover_over_widget(window, None, None, widget, False, False, None, help_text)
            else:
                y_multiplier_integer = GUI_IO_util.placeWidget(
                    window, x, y_multiplier_integer, widget, not last, False, False, False, 90, x, help_text
                )

        open_csv_output_label = theme.checkbox(output_parent, "Open output files", variable=open_csv_output_checkbox)
        open_csv_output_checkbox.set(1)
        place_output(
            open_csv_output_label,
            output_x[0],
            "Untick the checkbox to NOT open automatically all files created in output by the algorithms",
        )
        charts_package_options_widget.set("Excel")
        charts_type_options_widget.set("Bar chart")
        data_transformation_options_widget.set("No transformation")
        makes_charts = os.path.basename(scriptName) not in GUI_IO_util.NO_CHART_GUIS
        if makes_charts:
            charts_package_menu_lb = theme.menu_button(
                output_parent,
                ["No charts", "Excel", "Python Plotly (dynamic)", "Python Plotly (static)"],
                charts_package_options_widget,
            )
            place_output(
                charts_package_menu_lb,
                output_x[1],
                "Select the package you wish to use to visualize charts: Excel or Plotly (dynamic/static).\nSelect the 'No charts' option if you do not wish to compute and visualize charts.",
            )
            # chart types only; the "(Open GUI)" entries are in Data tools (future-work, UI overhaul #18)
            charts_type_menu_lb = theme.menu_button(
                output_parent, ["Bar chart", "Line chart", "Pie chart"], charts_type_options_widget
            )
            place_output(
                charts_type_menu_lb,
                output_x[2],
                "Charts can be visualized automatically as bar, line, or pie charts. Select your preferred option.\nMany more chart types are available in the specialized GUI data_visualization_main.py.\nOpen that GUI and select the csv file and variable you wish to chart.",
            )
            data_transformation_menu_lb = theme.menu_button(
                output_parent,
                ["No transformation", "Normalize by document size", "Ln", "Log", "Square root", "Z score"],
                data_transformation_options_widget,
            )
            place_output(
                data_transformation_menu_lb,
                output_x[3],
                "Select the type of data transformation you wish to apply in plotting charts.\nAll charts involving multiple documents are automatically normalized by document size.",
            )

            def run_data_transformation(*args):
                if "Normalize" in data_transformation_options_widget.get():
                    mb.showwarning(
                        title="Warning",
                        message="All charts involving multiple documents are automatically normalized by document size",
                    )

            data_transformation_options_widget.trace_add("write", run_data_transformation)

        # a menu of actions, not a value: each entry opens a GUI (future-work, UI overhaul #18)
        data_tools = GUI_IO_util.data_tools_entries(os.path.basename(scriptName))
        data_tools_guis = {label: gui for label, gui in data_tools if label is not None}
        data_tools_menu_lb = theme.menu_button(
            output_parent,
            [label for label, gui in data_tools],
            title="Data tools",
            command=lambda label: run_script_util.run_script(data_tools_guis[label]),
        )
        place_output(
            data_tools_menu_lb,
            GUI_IO_util.run_button_x_coordinate if makes_charts else GUI_IO_util.open_TIPS_x_coordinate,
            "Open the GUI for data sampling (corpus sampling), manipulation, statistics or visualization, "
            "or the Geographic maps or Wordclouds GUI.",
            last=True,
        )
        if in_card:
            rule = ctk.CTkFrame(card_body, fg_color=theme.CARD_BORDER, height=1)
            GUI_IO_util.place_card_row(rule, y_multiplier_integer, sticky="ew", pady=(10, 4))
            GUI_IO_util.place_card_row(output_parent, y_multiplier_integer + 0.5, pady=(4, 2))
            y_multiplier_integer += 1
    # else:
    #     y_multiplier_integer += 1

    # def warning_message(*args):
    #     if charts_package_options_widget.get()!='Excel':
    #         mb.showwarning(title='Warning',
    #                        message="The 'Python Plotly' option to draw charts is still under development. By and large working well, but... little improvements are under way.")
    #         charts_package_options_widget.set('Plotly')
    # charts_package_options_widget.trace_add('write',warning_message)

    # The bottom bar: Read Me, Watch videos, Open TIPS files and Setup side by side from the left edge, in one
    # frame, so a tool without videos has no gap (Cora, 7 Dec). The widgets keep the window as parent and are only
    # packed inside the frame, so they are raised above it, as RUN and CLOSE are.
    global bottom_bar, setup_script_name
    setup_script_name = scriptName
    if footer is not None and footer.winfo_exists():  # the grid layout: the footer row under the cards
        bottom_bar = tk.Frame(window, background=theme.WINDOW_BG)
        bottom_bar.pack(in_=footer, side=tk.LEFT)
        bottom_bar.lift()
    else:
        bottom_bar = tk.Frame(window, background=window.cget("background"))
        GUI_IO_util.place_bottom_left(bottom_bar, y_multiplier_integer)

    readme_button = theme.button(window, "Read Me", command=readMe_command)
    add_to_bottom_bar(
        readme_button,
        "Press the Read Me button to get general information about what the algorithms behind this GUI are meant to "
        "do.\nPoint at or click any ⓘ to get more specific information about what you can do at each line of the GUI.",
    )

    # Watch videos: one colour in every tool, and no widget in a tool without videos (Cora, 7 Dec). The red/black
    # colour only said whether a tool had videos, and 41 tools showed a full-size "No videos available" menu
    # (future-work, UI overhaul #17).
    if GUI_IO_util.has_videos(videos_lookup, videos_options):
        videos_dropdown_field.set("Watch videos")
        # a menu of actions: it keeps its label, and a pick sets the variable the tools trace, as the Tk menu did
        videos_menu_lb = theme.menu_button(
            window,
            [videos_options] if isinstance(videos_options, str) else list(videos_options),
            title="Watch videos",
            command=videos_dropdown_field.set,
        )
        add_to_bottom_bar(videos_menu_lb, "Use the dropdown menu to select the video to watch.")
        videos_dropdown_field.trace_add("write", lambda x, y, z: watch_video(videos_lookup, scriptName))

    # TIPS in black like the rest: red only said that a tool had TIPS, and every tool has
    tips_dropdown_field.set("Open TIPS files")
    tips_menu_lb = theme.menu_button(
        window,
        [TIPS_options] if isinstance(TIPS_options, str) else list(TIPS_options),
        title="Open TIPS files",
        command=tips_dropdown_field.set,
    )
    add_to_bottom_bar(tips_menu_lb, "Use the dropdown menu to select the TIPS file to display.")
    TIPS_util.trace_open_tips(tips_dropdown_field, tips_menu_lb, TIPS_lookup)

    reminders_util.checkReminder(
        "*", reminders_util.title_options_NLP_Suite_reminders, reminders_util.message_NLP_Suite_reminders
    )

    # Reminders are popups with a "don't show again" switch; this tool's list, to read one again or turn it back
    # on, is in the Setup menu, not a menu of its own in the bottom bar (Cora, 7 Dec). Where there is no Setup
    # menu (the NLP menu, the setup windows) it is a small Reminders menu in the bar.
    global reminder_titles
    reminder_titles = reminders_util.getReminders_list(scriptName, True)
    reminders_error = reminder_titles is None  # a faulty lib/reminders.csv: said after the window is built, below
    reminder_titles = reminder_titles or []
    has_setup_menu = (
        "NLP_menu_main" not in scriptName
        and "package_language" not in config_filename
        and "external_software" not in config_filename
    )
    if not has_setup_menu and reminder_titles:
        reminders_button = theme.menu_button(
            window,
            reminder_titles,
            title="Reminders",
            command=lambda title: reminders_util.resetReminder(scriptName, title),
        )
        add_to_bottom_bar(reminders_button, "Read a reminder of this tool again, or turn it on or off.")

    # do not lay Setup widget in NLP_menu_main and in NLP_setup_package_language_main

    # TODO SETUP button (same as EXCEL)
    y_multiplier_integer_SV = y_multiplier_integer
    # do not display the setup widget when calling from a setup GUI or from NLP_menu_main
    if has_setup_menu:
        # window.nametowidget(setup_menu_lb)
        # error, package, parsers, package_basics, language, package_display_area_value, encoding_var, export_json_var, memory_var, document_length_var, limit_sentence_length_var = config_util.read_NLP_package_language_config()
        setup_parsers_annotators(y_multiplier_integer, scriptName)

    # there is no RUN button when setting up IO information in any of the NLP_setup scripts
    #   or in any of the GUIs that are ALL options GUIs (except for narrative_analysis where we use checkboxes instead of buttons))
    # TODO RUN button
    # RUN and CLOSE: in the bottom-right corner, on a row of their own under Read Me .. Setup (Cora, 7 Dec). Both
    # sit in one frame pinned to the right edge; the buttons keep the window as parent (run_button is made before
    # any GUI is) and are only managed inside the frame, so they are raised above it.
    run_close_row = y_multiplier_integer_SV + 1
    in_footer = footer is not None and footer.winfo_exists()
    run_close_frame = tk.Frame(window, background=window.cget("background"))
    # not in the NLP menu either, where the tool browser's own Open button does what RUN did (UI overhaul #14)
    if ("narrative_analysis" in scriptName) or (
        "NLP_setup_" not in scriptName and "ALL_main" not in scriptName and "NLP_menu_main" not in scriptName
    ):
        run_button.grid(in_=run_close_frame, row=0, column=0, padx=(0, GUI_IO_util.BUTTON_GAP))
        run_button.lift(run_close_frame)
        GUI_IO_util.hover_over_widget(
            window,
            None,
            None,
            run_button,
            False,
            False,
            None,
            "Click on the button to run the algorithm(s) behind the selected option(s)",
        )

    # TODO CLOSE button
    def _close_window():

        # global local_release_version, GitHub_newest_release

        # local_release_version = local_release_version.strip('\n')
        # GitHub_release_version = GitHub_release_version_var.get()
        # GitHub_release_version = GitHub_release_version.strip('\n')
        # GitHub_release_version = GitHub_release_version.strip('\r')

        # hitting the CLOSE button updates the NLP Suite when a newer release is out (exit_window checks GitHub)
        import NLP_setup_update_util

        NLP_setup_update_util.exit_window()

    # do not display CLOSE button for the 3 NLP_setup GUIs; the CLOSE is handled in those GUIs
    # a setup tool closes by its own step, which asks to save its changes: it hands it over in setup_close_command
    if "NLP_setup_" not in scriptName or setup_close_command is not None:
        close_command = setup_close_command if setup_close_command is not None else _close_window
        if setup_save is not None and setup_close_command is not None:
            # with unsaved changes, Close asks once whether to save them (1.6.58, Cora 10 Dec)
            close_command = _setup_close_asking(setup_save, setup_close_command)
        close_button = theme.button(window, "Close", command=close_command, width=92)
        close_button.configure(height=34, font=theme.font(14))
        close_button.grid(in_=run_close_frame, row=0, column=2)
        close_button.lift(run_close_frame)
        GUI_IO_util.hover_over_widget(
            window,
            None,
            None,
            close_button,
            False,
            False,
            None,
            "When a new release of the NLP Suite is out, pressing the CLOSE button offers to download and install it. The new release is used the next time you open the NLP Suite."
            "\nYou must be connected to the internet for the auto update to work.",
        )

    if setup_save is not None:
        save, changed = setup_save
        _setup_save_button(run_close_frame, save, changed, setup_close_command or _close_window)

    if run_close_frame.grid_slaves():
        if in_footer:  # Run and Close at the right of the bottom bar's row (the familiar pilot)
            run_close_frame.pack(in_=footer, side=tk.RIGHT)  # pyright: ignore[reportArgumentType] (in_footer: not None)
            run_close_frame.lift()  # above the footer, then Run and Close above their frame again
            for button in run_close_frame.grid_slaves():
                button.lift()
        else:
            GUI_IO_util.place_bottom_right(run_close_frame, run_close_row)

    if not GUI_IO_util.grid_layout_enabled and "NLP_setup_" not in scriptName:
        # an opted-out GUI keeps its hand-tuned size, measured without the RUN/CLOSE row: one row (40 px) more
        try:
            tuned_width, tuned_height = (int(v) for v in GUI_size.split("+")[0].split("x"))
            height = GUI_IO_util.fit_height(tuned_height + 40, window.winfo_screenheight())
            window.geometry("%dx%d" % (tuned_width, height))
        except (ValueError, tk.TclError):
            pass  # keep the hand-tuned geometry

    # An opted-out GUI (GUI_IO_util.GRID_OPT_OUT) is absolutely .place'd -- nothing to finalize, and its
    # window keeps its hand-tuned size (plus the RUN/CLOSE row). Everything below is grid-only.
    if GUI_IO_util.grid_layout_enabled:
        # Every widget is placed by now, so every x-coordinate this GUI uses is known: turn them into
        # columns and give each widget the span its x-coordinate implied.
        GUI_IO_util.finalize_grid_layout(window)

        # Size the window to what the layout actually needs.
        #
        # This is the half of the fix that matters on a Mac. Every GUI's size was hand-measured on
        # Windows, where Tk's default font is ~9pt; macOS gives it ~13pt, so the same labels come out
        # roughly 40% wider and the right-hand end of each row falls outside a window that was never told
        # to grow. Grid knows exactly how wide the content is, so ask it and widen the window to match
        # instead of clipping. Never shrink below the hand-tuned size -- GUIs leave room for widgets that
        # only appear once an option is ticked -- and never exceed the screen.
        try:
            window.update_idletasks()
            tuned_width, tuned_height = (int(v) for v in GUI_size.split("+")[0].split("x"))
            width = min(max(window.winfo_reqwidth(), tuned_width), window.winfo_screenwidth() - 20)
            # Height: drive it from what grid actually needs (+ a small uniform margin), NOT the stale
            # hand-tuned height. Those hand-tuned values were measured for the old .place layout, where the
            # Read Me..CLOSE bar was .place'd at the window's bottom edge. Under grid that bar is the LAST
            # gridded row, so keeping the (usually taller) hand-tuned floor left a variable empty gap below
            # it -- large on short GUIs, none on tall ones. reqheight already includes the bar, so
            # reqheight + a fixed margin gives every GUI the same breathing room under its bottom row.
            # (Width keeps its floor: that is the Mac clipping fix and doesn't cause this.)
            # 30, not 12: the strip under the bottom row holds the "RUN is disabled: ..." line (show_run_status)
            # 0 with the cards (1.6.58): the footer has its own margin, and the reason sits beside Run
            in_cards = footer is not None and footer.winfo_exists()
            _BOTTOM_MARGIN = 0 if in_cards else 30
            height = GUI_IO_util.fit_height(window.winfo_reqheight() + _BOTTOM_MARGIN, window.winfo_screenheight())
            if in_cards:
                # as wide as its widest row, not the old hand-tuned width (it was a bit wide, Cora 7 Dec), and left
                # to follow its content: an option that shows more rows grows the window instead of clipping them
                width = min(window.winfo_reqwidth(), window.winfo_screenwidth() - 20)
                # with room for the "RUN is disabled" line between the footer's buttons: in a narrow window it
                # ran over Open TIPS files, then past the footer (File classifier, 10 Dec)
                if run_button.winfo_manager():
                    room = footer.winfo_reqwidth() + _STATUS_MIN_ROOM  # pyright: ignore[reportOptionalMemberAccess]
                    if room > width:  # a floor, so the window still follows its content above it
                        window.minsize(min(room, window.winfo_screenwidth() - 20), 0)
                if width < window.winfo_reqwidth() or height < window.winfo_reqheight():
                    window.geometry("%dx%d" % (width, height))
                else:
                    window.geometry("")
            else:
                window.geometry("%dx%d" % (width, height))
        except Exception:
            pass  # keep the hand-tuned geometry if anything about the measurement fails

    # laid out and sized: show it (it was hidden while it was built), with Run already grey if the tool's own
    # condition holds it: shown red, it turned grey half a second later (Cora, 8 Dec)
    if run_button.winfo_manager():
        _set_run_state(run_button.cget("state"))
    window.update_idletasks()
    window.deiconify()

    # Any message should be displayed after the whole GUI has been displayed
    if run_button.winfo_manager():  # GUIs without a RUN button (setup and ALL GUIs) have nothing to explain
        show_run_status(beside=run_close_frame)

    # although the release version appears in the top part of the GUI,
    #   it is run here otherwise a message will be displayed with an incomplete GUI
    display_release()

    if noLicenceError == True:
        mb.showwarning(
            title="Fatal error",
            message="The licence agreement file 'LICENSE-NLP-Suite-1.0.txt' could not be found in the 'lib' subdirectory of your main NLP Suite directory\n"
            + GUI_IO_util.NLPPath
            + "\n\nYour copy of the NLP Suite is incomplete. Please, download the NLP Suite again from https://github.com/NLP-Suite/NLP-Suite/releases.\n\nThe NLP Suite will now exit.",
        )
        sys.exit()

    # GUI_bottom
    if config_filename_selected_config.get() == "":
        config_filename = "NLP_default_IO_config.csv"
        config_filename_selected_config.set(config_filename)

    # @@@
    # if 'Default' in setup_IO_menu_var.get():  # GUI_util.setup_IO_menu_var.get()
    #     # temp_config_filename = 'NLP_default_IO_config.csv'
    #     config_filename = 'NLP_default_IO_config.csv'
    #     config_filename_selected_config.set(config_filename)

    # else:
    # config_filename = get_config_filename_from_IO_values()
    # config_filename_selected_config
    # global config_input_output_alphabetic_options
    # config_filename = config_util.get_config_filename_from_alphabetic_options(config_input_output_alphabetic_options)

    # avoid tracing again since tracing is already done at the bottom of those scripts
    if scriptName != "SVO_main.py" and scriptName != "parsers_annotators_main.py":
        setup_menu.trace_add("write", lambda x, y, z: setup_parsers_annotators(y_multiplier_integer, scriptName))

    # 8/27
    missing_IO = ""
    config_input_output_alphabetic_options, missing_IO, config_file_exists = config_util.read_config_file(
        config_filename, config_input_output_numeric_options
    )
    # config_util.read_config_file(temp_config_filename, config_input_output_numeric_options)
    # print(config_input_output_numeric_options, config_input_output_alphabetic_options)
    # run_button_state, missing_IO = activateRunButton(temp_config_filename, IO_setup_display_brief, scriptName, missing_IO, silent)
    run_button_state, missing_IO = activateRunButton(
        config_filename, IO_setup_display_brief, scriptName, missing_IO, silent
    )

    # GUI front end is used for those GUIs that do not have any code to run functions but the buttons just open other GUIs
    if "GUI front end" not in reminder_titles:
        # recompute the options since a new line has been added
        message = reminders_util.message_GUIfrontend
    else:
        message = ""

    # this will now display the error message
    if reminders_error == True:
        reminders_util.checkReminder(scriptName, reminders_util.reminder_options_GUIfrontend, message)

    title_options = reminders_util.getReminders_list(scriptName)
    result = reminders_util.checkReminder(
        "*", reminders_util.title_options_IO_configuration, reminders_util.message_IO_configuration
    )
    if result != None:
        title_options = reminders_util.getReminders_list(scriptName)

    # check_GitHub_release(local_release_version)
    window.protocol("WM_DELETE_WINDOW", _close_window)

    return package_display_area_value
