# import GUI_util
# import IO_libraries_util
# if not IO_libraries_util.install_all_Python_packages(GUI_util.window,"GUI_IO_util", ['tkinter', 'os']):
#     sys.exit(0)
import os
import sys
import tkinter as tk
from tkinter import ttk
import tkinter.messagebox as mb
import tkinter.font as tkfont

import IO_libraries_util
import tk9_fonts_util

tk9_fonts_util.apply()  # its popups are built at Tk 8.6 font sizes too (macOS + Tk 9)

# import IO_internet_util
# import webbrowser

NLP_Suite_website_name = "NLP Suite GitHub"
# HELP messages

introduction_main = 'Welcome to this Python 3 script.\nFor brief general information about this script, click on the "Read Me" button.\nFor brief information on specific lines, point at or click any ⓘ.\nFor longer information on various aspects of the script, click on the "Open TIPS files" button and select the pdf help file to view.\nAfter selecting an option, click on "RUN" (the RUN button is disabled until all I/O information has been entered).   Click on "CLOSE" to exit.'
# msg_fileButtonDisabled="\n\nIf the Select INPUT file button is greyed out because you previously selected an INPUT directory but you now wish to use a file as input, click on the Select INPUT directory button and press ESCape to make all INPUT options available."
# msg_dirButtonDisabled="\n\nIf the Select INPUT directory button is greyed out because you previously selected an INPUT file but you now wish to use a directory as input, click on the Select INPUT file button and press ESCape to make all INPUT options available."

# location of this src python file
# one folder UP, the NLP folder
# subdirectory of script directory where config files are saved
# subdirectory of script directory where lib files are saved
# subdirectory of script directory where Google maps lib files are saved
# subdirectory of script directory where Excel lib files are saved
# subdirectory of script directory where lib files are saved
# subdirectory of script directory where lib files are saved
# subdirectory of script directory where lib files are saved
# subdirectory of script directory where gender names are saved
# global TIPSPath
# subdirectory of script directory where reminders file is saved

if getattr(sys, "frozen", False):
    # PyInstaller bundle: exe is at dist/NLP_Suite/NLP_Suite.exe
    # Data dirs (src, lib, config, etc.) are siblings of the exe
    scriptPath = os.path.join(os.path.dirname(sys.executable), "src")
    NLPPath = os.path.dirname(sys.executable)
else:
    scriptPath = os.path.dirname(os.path.abspath(__file__))
    NLPPath = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + os.sep + os.pardir)

# ROBUSTNESS: NLPPath MUST be the folder that actually contains lib/ (and config/). Some portable
# layouts anchor the guesses above on the src/ folder instead of the app root, so every resource -- and
# the first-run defaults -- resolve under src/ (src/lib/sampleData, src/NLP_output: Evan's Mac/Windows
# bug, requiring a reconfigure every release). Self-correct: if the current NLPPath has no lib/ but a
# nearby candidate does, use that. This is a NO-OP for the known-good dev (source) and standard frozen
# layouts (where NLPPath already contains lib/), so it can only fix a wrong guess, never break a right one.
if not os.path.isdir(os.path.join(NLPPath, "lib")):
    _here = os.path.dirname(os.path.abspath(__file__))
    _cands = [os.path.dirname(_here), _here, os.path.dirname(NLPPath)]
    if getattr(sys, "frozen", False):
        _exe = os.path.dirname(os.path.abspath(sys.executable))
        _cands += [_exe, os.path.dirname(_exe)]
    for _cand in _cands:
        try:
            if _cand and os.path.isdir(os.path.join(_cand, "lib")):
                NLPPath = os.path.normpath(_cand)
                break
        except Exception:
            pass
configPath = os.path.join(NLPPath, "config")
libPath = os.path.join(NLPPath, "lib")
image_libPath = os.path.join(NLPPath, "lib" + os.sep + "images")
Google_heatmaps_libPath = os.path.join(NLPPath, "lib" + os.sep + "sampleHeatmap")
Excel_charts_libPath = os.path.join(NLPPath, "lib" + os.sep + "sampleCharts")
sampleData_libPath = os.path.join(NLPPath, "lib" + os.sep + "sampleData")
sentiment_libPath = os.path.join(NLPPath, "lib" + os.sep + "sentimentLib")
iconicity_libPath = os.path.join(NLPPath, "lib" + os.sep + "iconicityLib")
concreteness_libPath = os.path.join(NLPPath, "lib" + os.sep + "concretenessLib")
CoreNLP_enhanced_dependencies_libPath = os.path.join(NLPPath, "lib" + os.sep + "CoreNLP_enhanced_dependencies")
wordLists_libPath = os.path.join(NLPPath, "lib" + os.sep + "wordLists")
namesGender_libPath = os.path.join(NLPPath, "lib" + os.sep + "namesGender")
GISLocations_libPath = os.path.join(NLPPath, "lib" + os.sep + "GIS")
TIPSPath = os.path.join(NLPPath, "TIPS")
videosPath = os.path.join(NLPPath, "videos")
remindersPath = os.path.join(NLPPath, "reminders")


# The function places and displays a message for each ? HELP button in the GUIs
HELP_MARK = "\u24d8"  # ⓘ, in place of the "? HELP" button that started every row (future-work, UI overhaul #2)


BUTTON_GAP = 10  # px between a button and the widget right of it


def room_left_of(footer, beside, cap=360, floor=120):
    """The width a line placed just left of `beside` (Run and Close, packed in `footer`) may take before it reaches
    the footer's other buttons: at most `cap`, at least `floor`. GUI_util's "RUN is disabled" line."""
    room = cap
    left = [w for w in footer.pack_slaves() if w is not beside and w.winfo_ismapped()]
    if left:
        right_edge = max(w.winfo_rootx() + w.winfo_width() for w in left)
        room = min(room, beside.winfo_rootx() - right_edge - 2 * BUTTON_GAP)
    return max(room, floor)


def fit_left_of(label, footer, beside):
    """Keep `label` (wrapped) clear of the footer's other buttons: now, and again whenever `beside` is laid out or
    moves. Measured once, as the window first appeared, nothing was laid out yet, so the line took its full width
    over Setup until its next refresh half a second later (SVO, 10 Dec); a window that grows moves it too."""

    def refit(_event=None):
        try:
            if label.winfo_exists():
                label.configure(wraplength=room_left_of(footer, beside))
        except tk.TclError:  # the window is closing
            pass

    refit()
    beside.bind("<Configure>", refit, add="+")
    beside.bind("<Map>", refit, add="+")


_heading_font = None


def heading_font():
    """The font of section headings and notebook tabs: the window's own font, bold. Headings were red bold Courier in
    a few tools, unlike every other text (future-work, UI overhaul #10)."""
    global _heading_font
    if _heading_font is None:
        _heading_font = tkfont.nametofont("TkDefaultFont").copy()
        _heading_font.configure(weight="bold")
    return _heading_font


def snap_to_step(value, lower, step):
    """A slider value rounded to its step from the lower bound: whole numbers when the step is whole."""
    snapped = lower + round((float(value) - lower) / step) * step
    if float(step).is_integer() and float(lower).is_integer():
        return int(round(snapped))
    return round(snapped, 10)


def slider_preset(value, lower, upper, step=1):
    """What a slider preset to `value` gives when its OK is pressed at once: the value held between the bounds (the
    slider stops at its ends) and on the step. Used where the recommended value is taken without showing the slider
    (Shape of stories, 1.6.62), so that it gives what accepting the slider did."""
    held = min(max(float(value), float(lower)), float(upper)) if float(upper) >= float(lower) else float(lower)
    return snap_to_step(held, lower, step)


def Slider(parent, from_, to, step=1, length=120):
    """A slider with its value shown beside it, in place of tk.Scale (future-work, UI overhaul #15): a frame whose
    get() gives the value on the step (a whole number for whole steps), as tk.Scale did, and whose
    configure(state=) greys it out. A plain frame given these methods, not a subclass, so the smoke test's stand-in
    tkinter (whose Frame is a function) builds it too. The slider is CustomTkinter's (1.6.58), in the pilot's colours."""
    import customtkinter as ctk

    import GUI_theme_util as theme

    frame = tk.Frame(parent)
    value_lb = tk.Label(frame, width=len(str(to)) + 1, anchor="e")
    scale = ctk.CTkSlider(
        frame,
        from_=from_,
        to=to,
        width=length,
        height=16,
        button_color=theme.ACCENT,
        button_hover_color=theme.ACCENT_HOVER,
        progress_color=theme.ACCENT,
        fg_color=theme.FIELD_HOVER,
    )
    frame_configure, frame_cget = frame.configure, frame.cget
    label_options = ("foreground", "fg", "text", "state")  # options a frame lacks: the hover code reads and sets them

    def get():
        return snap_to_step(scale.get(), from_, step)

    def show(_value=None):
        snapped = get()
        if scale.get() != snapped:
            scale.set(snapped)
        value_lb.configure(text=str(snapped))

    def set_value(value):
        scale.set(value)
        show()

    def configure(cnf=None, **kw):
        state = kw.pop("state", None)
        if state is not None:
            scale.configure(state="disabled" if state == "disabled" else "normal")
            value_lb.configure(state=state)
        label_kw = {k: kw.pop(k) for k in list(kw) if k in label_options}
        if label_kw:
            value_lb.configure(**label_kw)
        if cnf or kw:
            return frame_configure(cnf, **kw)

    def cget(key):
        return value_lb.cget(key) if key in label_options else frame_cget(key)

    scale.configure(command=show)
    scale.pack(side=tk.LEFT)
    value_lb.pack(side=tk.LEFT)
    # on the instance, so they shadow tk.Frame's own methods for this frame only
    for name, method in (
        ("get", get),
        ("set", set_value),
        ("configure", configure),
        ("config", configure),
        ("cget", cget),
    ):
        setattr(frame, name, method)
    show()
    return frame


_DATA_TOOLS = (
    ("Data/corpus sampling", "sample_corpus_main.py"),
    ("Data manipulation", "data_manipulation_main.py"),
    ("Data statistics", "statistics_csv_main.py"),
    ("Data visualization", "data_visualization_main.py"),
    (None, None),
    ("Geographic maps", "GIS_main.py"),
    ("Wordclouds", "wordclouds_main.py"),
)


def data_tools_entries(script_name):
    """The Data tools menu of a GUI: (label, GUI) pairs, (None, None) for a separator, without the GUI itself."""
    return [(label, gui) for label, gui in _DATA_TOOLS if gui != script_name]


def has_videos(videos_lookup, videos_options):
    """Whether a tool has any video to show: GUIs pass {"No videos available": ""} and that string when it has none."""
    if not videos_lookup:
        return False
    options = [videos_options] if isinstance(videos_options, str) else list(videos_options)
    return any(option and option != "No videos available" for option in options)


def clear_x(left_x, left_width, gap=BUTTON_GAP):
    """The first x right of a widget at left_x, left_width wide, that leaves gap px free."""
    return int(left_x) + int(left_width) + gap


_HELP_MARK_MAX_PX = 24  # what 18 pt gave on a Mac, where it looked right


def help_mark_pixel_size(row_height, linespace_for, largest=_HELP_MARK_MAX_PX, smallest=10):
    """The largest ⓘ font size in pixels, at most `largest`, whose line fits in row_height (a plain button's height).

    A fixed 18 pt was taller than a button on Windows, so every row grew and windows were up to 15% taller
    (future-work, UI overhaul #20). linespace_for(px) is the line height Tk gives a font of px pixels."""
    for px in range(largest, smallest - 1, -1):
        if linespace_for(px) <= row_height:
            return px
    return smallest


_help_mark_font = None


def _help_mark_font_for(parent):
    """The ⓘ's font, sized once per process to the window's text: a line at most 2 px taller than a label's, and
    never taller than a plain button. Sized to the button alone it was larger than the labels beside it (Cora,
    7 Dec)."""
    global _help_mark_font
    if _help_mark_font is None:
        probe = tk.Button(parent, text="? HELP")
        button_height = probe.winfo_reqheight()
        probe.destroy()
        default_font = tkfont.nametofont("TkDefaultFont")
        family = default_font.actual("family")
        text_height = default_font.metrics("linespace")
        row_height = min(button_height, text_height + 2) if isinstance(text_height, int) else button_height
        if isinstance(row_height, int):
            px = help_mark_pixel_size(
                row_height, lambda size: tkfont.Font(family=family, size=-size).metrics("linespace")
            )
        else:  # a Tk that measures nothing (the smoke test's fake Tk): the size that looks right on a Mac
            px = _HELP_MARK_MAX_PX
        _help_mark_font = (family, -px)
    return _help_mark_font


_pinned_help = None  # the ⓘ tooltip a click keeps open; one at a time


_HELP_BOILERPLATE = (
    "please tick checkbox checkboxes click button buttons select selected selecting wish want widget option options "
    "menu dropdown open opens opened display displayed the and for you your this that with will can are from into "
    "use used using want available tool tools gui guis script run any all one see"
).split()


def _words(text):
    import re

    return [w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in _HELP_BOILERPLATE]


def help_adds(help_text, row_text, enough=5):
    """Whether a row's help says something its widgets' own text does not (1.6.58: an ⓘ only where it adds,
    Cora, 8 Dec). The help's words, less the boilerplate ("Please, tick the checkbox if you wish to") and the
    standard endings every row repeats (ESCape, the small open button), against the row's labels: at least
    `enough` words the row does not show (compared on their first five letters, so compute/computes match)."""
    for ending in (msg_Esc, msg_openFile, msg_openExplorer, msg_save_uponClose):
        help_text = help_text.replace(ending, "")
    shown = {w[:5] for w in _words(row_text)}
    novel = {w[:5] for w in _words(help_text)} - shown
    return len(novel) >= enough


def orphan_help_rows():
    """The grid rows holding an ⓘ and nothing else: a help_buttons line with no row of its own, which moves every ⓘ
    below it one row off its widgets (batch 2 review question 8). The layout gate fails on any."""
    rows = []
    for row, items in sorted(_grid_placements.items()):
        marks = [w for _x, w in items if getattr(w, "help_text", None) is not None]
        if marks and len(marks) == len(items):
            rows.append(row)
    return rows


def prune_help_marks():
    """Drop the ⓘ of each grid row whose help adds nothing to its widgets' text (help_adds), and of the "Open
    another tool" row, whose help still describes the tick it replaced. The widgets keep their hover help."""
    for items in list(_grid_placements.values()):
        marks = [(x, w) for x, w in items if getattr(w, "help_text", None) is not None]
        if not marks:
            continue
        others = [w for x, w in items if getattr(w, "help_text", None) is None]
        texts = []
        for w in others:
            try:
                texts.append(str(w.cget("text")))
            except Exception:  # noqa: BLE001, S112 (a widget with no text option: a frame, an entry)
                continue
        more_tools_row = any(getattr(w, "more_tools", False) for w in others)
        for x, mark in marks:
            if more_tools_row or not help_adds(mark.help_text, " ".join(texts)):
                items.remove((x, mark))
                mark.destroy()


_help_texts_cache = {}


# what a window leaves free under it: the title bar, and Windows' taskbar (about 40-48 px at any scale)
SCREEN_HEIGHT_RESERVE = 80


def fit_height(height, screen_height):
    """A window's height, no taller than the screen leaves room for (10 Dec): at 150 % on a 1080p laptop
    Windows gives the DPI-unaware Suite a 1280x720 screen, and the menu's 670 px put its bottom row (Read Me
    .. Close) behind the taskbar."""
    return max(1, min(height, screen_height - SCREEN_HEIGHT_RESERVE))


def help_texts(path=None):
    """lib/help_text.json (1.6.58): every window's row help, keyed window -> row. Read once."""
    import json

    path = path or os.path.join(libPath, "help_text.json")
    if path not in _help_texts_cache:
        with open(path, encoding="utf-8") as f:
            _help_texts_cache[path] = json.load(f)
    return _help_texts_cache[path]


def help_text(window, row, texts=None, **values):
    """The help of a window's row from lib/help_text.json, so the copy lives in one file, not in the code (Cora,
    9 Dec). A text is a string or a list of paragraphs (joined by a blank line). {msg_Esc} and the other shared
    msg_ strings of this module fill in by name; anything else, e.g. {outputDirMsg}, is passed in values."""
    entry = (texts if texts is not None else help_texts())[window][row]
    text = "\n\n".join(entry) if isinstance(entry, list) else entry
    fields = {name: value for name, value in globals().items() if name.startswith("msg_")}
    fields.update(values)
    return text.format_map(fields)


# The shared help strings, filled into rows' help by name ({msg_Esc}); their text is in lib/help_text.json
# ("shared"), each filled with the ones above it.
msg_openExplorer = help_text("shared", "msg_openExplorer")
msg_openFile = help_text("shared", "msg_openFile")
msg_Esc = help_text("shared", "msg_Esc")
msg_IO_config = help_text("shared", "msg_IO_config")
msg_IO_setup = help_text("shared", "msg_IO_setup")
msg_save_uponClose = help_text("shared", "msg_save_uponClose")
msg_CoreNLP = help_text("shared", "msg_CoreNLP")
msg_Mallet = help_text("shared", "msg_Mallet")
msg_CoNLL = help_text("shared", "msg_CoNLL")
msg_corpusData = help_text("shared", "msg_corpusData")
msg_anyData = help_text("shared", "msg_anyData")
msg_anyFile = help_text("shared", "msg_anyFile")
msg_txtFile = help_text("shared", "msg_txtFile")
msg_csvFile = help_text("shared", "msg_csvFile")
msg_csv_txtFile = help_text("shared", "msg_csv_txtFile")
msg_txt_htmlFile = help_text("shared", "msg_txt_htmlFile")
msg_outputDirectory = help_text("shared", "msg_outputDirectory")
msg_outputFilename = help_text("shared", "msg_outputFilename")
msg_openOutputFiles = help_text("shared", "msg_openOutputFiles")
msg_multipleDocsCoNLL = help_text("shared", "msg_multipleDocsCoNLL")


def help_mark(parent, text_title, text_info):
    """The ⓘ after a row's label: its help shows on hover, and a click keeps it open until the ⓘ or the help is
    clicked again, or another ⓘ is (1.6.58: no popup, Cora, 7 Dec). The caller places it."""
    import GUI_theme_util

    mark = tk.Label(
        parent,
        text=HELP_MARK,
        foreground=GUI_theme_util.MUTED,
        cursor="hand2",
        font=_help_mark_font_for(parent),
        borderwidth=0,
        pady=0,
    )
    tip = GUI_theme_util.Tooltip(mark, text_info)
    setattr(mark, "help_text", text_info)  # noqa: B010 (read by prune_help_marks)

    def toggle(_event=None):
        global _pinned_help
        if _pinned_help is not None and _pinned_help is not tip:
            _pinned_help.unpin()
        tip.toggle_pinned()
        _pinned_help = tip if tip.pinned else None

    mark.bind("<Button-1>", toggle)
    return mark


def place_help_button(window, x_coordinate, y_coordinate, text_title, text_info):
    # In the cards layout (1.6.58) the I/O row has its card with its own ⓘ, and the output row's controls each
    # have their hover help, as in the familiar pilot: their ⓘ in the options card would sit on empty rows
    if grid_container is not None and text_info in (msg_IO_setup, msg_openOutputFiles):
        return y_coordinate + 1
    # An ⓘ, not a button: hovering shows the row's help at once, a click opens it in a window as before.
    help_button = help_mark(window, text_title, text_info)
    # its help is its own tooltip (help_mark), not placeWidget's hover-over: with both, a hover opened two tooltips
    # of the same text, one over the other (no_hover_over_widget was False until 9 Dec)
    y_multiplier_integer = placeWidget(
        window,
        x_coordinate,
        y_coordinate,
        help_button,
        False,
        True,
        True,
        False,
        90,
        help_button_x_coordinate,
        text_info,
    )

    # y_multiplier_integer = placeWidget(window,x_coordinate,y_coordinate,help_button,False,False,True)
    return y_multiplier_integer


# The function displays the info for any bottom (e.g., ? HELP and ReadMe) in the GUIs
def display_help_button_info(text_title, text_info):
    mb.showinfo(title=text_title, message=text_info)


_tooltip_window = None  # module-level reference to the current tooltip Toplevel
_dismiss_bound_windows = set()  # windows already wired to dismiss the tooltip on focus-out


def display_widget_info(window, e, x_coordinate, y_coordinate, x_coordinate_hover_over, text_info):
    global _tooltip_window
    # Destroy any existing tooltip first
    if _tooltip_window is not None:
        try:
            _tooltip_window.destroy()
        except Exception:
            pass
        _tooltip_window = None

    # Create a Toplevel tooltip window (floats above, does not steal mouse events)
    _tooltip_window = tk.Toplevel(window)
    _tooltip_window.wm_overrideredirect(True)  # no window decorations
    _tooltip_window.wm_attributes("-topmost", True)  # stay on top

    # wraplength keeps a long one-line message from running off the right edge: it wraps to
    # multiple lines within (roughly) the main window's width instead of one very wide line.
    try:
        win_w = window.winfo_width()
    except Exception:
        win_w = 0
    wrap = win_w - 60 if win_w and win_w > 260 else 700

    tooltip_lb = tk.Label(
        _tooltip_window,
        text=text_info,
        # the same dark tooltip as the ⓘ (GUI_theme_util.TIP_BG, TIP_TEXT), in the window's own font
        foreground="#f2f3f5",
        background="#24262b",
        anchor="w",
        justify="left",
        relief="flat",
        borderwidth=0,
        padx=10,
        pady=7,
        wraplength=min(wrap, 520),
    )
    tooltip_lb.pack()

    # Position in screen coordinates relative to the main window
    win_x = window.winfo_rootx()
    win_y = window.winfo_rooty()

    # After packing, read the tooltip's ACTUAL size, then keep it fully ON-SCREEN: if it would
    # run off the right edge, shift it left; never let it start off the left edge either.
    _tooltip_window.update_idletasks()
    tip_w = _tooltip_window.winfo_reqwidth()
    tip_height = _tooltip_window.winfo_reqheight()
    screen_w = window.winfo_screenwidth()
    # Grid layout (see placeWidget): the caller could not know where the widget would end up, so it
    # passed None. Read the widget's real position now that Tk has laid the window out. y_coordinate
    # holds only the multi-line nudge computed in hover_over_widget, so ADD the widget's y to it.
    if x_coordinate_hover_over is None:
        try:
            x_coordinate_hover_over = e.widget.winfo_rootx() - win_x
            y_coordinate = y_coordinate + (e.widget.winfo_rooty() - win_y)
        except Exception:
            x_coordinate_hover_over, y_coordinate = 90, 90

    tip_x = win_x + x_coordinate_hover_over
    if tip_x + tip_w > screen_w - 10:
        tip_x = screen_w - tip_w - 10
    if tip_x < 10:
        tip_x = 10
    tip_y = win_y + y_coordinate - tip_height - 2  # 2px gap above widget

    _tooltip_window.wm_geometry(f"+{int(tip_x)}+{int(tip_y)}")

    # Safety net: guarantee the tooltip disappears even if <Leave>/<Button> never fire (e.g. a
    # pointer grab). Auto-hide THIS specific tooltip after a few seconds no matter what.
    _this_tip = _tooltip_window

    def _auto_hide(_w=_this_tip):
        global _tooltip_window
        try:
            _w.destroy()
        except Exception:
            pass
        if _tooltip_window is _w:
            _tooltip_window = None

    try:
        _this_tip.after(6000, _auto_hide)
    except Exception:
        pass

    # Kill the tooltip when the window loses focus -- e.g. you launch another GUI or open a dropdown
    # menu -- so a tooltip can never stay stuck on screen across GUIs. Bind ONCE per window.
    try:
        if window not in _dismiss_bound_windows:
            # FocusOut: leaving the window (launching another GUI). Button: any click anywhere -- events
            # on child widgets propagate to the toplevel bindtag, so this also covers custom-bound
            # tooltips (e.g. the welcome screen's ENTER button) that never go through hover_over_widget.
            window.bind("<FocusOut>", lambda e: delete_display_widget_lb(window, e, ""), add="+")
            window.bind("<Button>", lambda e: delete_display_widget_lb(window, e, ""), add="+")
            _dismiss_bound_windows.add(window)
    except Exception:
        pass


def delete_display_widget_lb(window, e, text_info):
    global _tooltip_window
    if _tooltip_window is not None:
        try:
            _tooltip_window.destroy()
        except Exception:
            pass
        _tooltip_window = None


# https://stackoverflow.com/questions/20399243/display-message-when-hovering-over-something-with-mouse-cursor-in-python
# called by place_widget which is called in every GUI
def _is_ctk(widget):
    """True for a CustomTkinter widget (or one of GUI_theme_util's subclasses of one)."""
    return any(cls.__module__.startswith("customtkinter") for cls in type(widget).__mro__)


def hover_over_widget(
    window,
    x_coordinate,
    y_coordinate,
    widget_name,
    no_hover_over_widget=False,
    whole_widget_red=False,
    x_coordinate_hover_over: int | None = 90,
    text_info="",
):
    if no_hover_over_widget:
        return
    if _is_ctk(widget_name):  # a CTk widget has no Tk colours to read or swap: the theme's tooltip
        if text_info:
            import GUI_theme_util

            GUI_theme_util.Tooltip(widget_name, text_info)
        return

    # Hovering shows the help, and nothing else (1.6.58): the text no longer turns red nor the background grey,
    # which flashed on the white options card; red is Run's alone (Cora, 7 Dec)
    if text_info == "":
        return
    number_of_lines = text_info.count("\n")
    nudge = {0: -20, 1: -25, 2: -30}.get(number_of_lines, 0)
    y_coordinate = nudge if y_coordinate is None else y_coordinate + nudge
    widget_name.bind(
        "<Enter>",
        lambda e: display_widget_info(window, e, x_coordinate, y_coordinate, x_coordinate_hover_over, text_info),
        add="+",
    )
    widget_name.bind("<Leave>", lambda e: delete_display_widget_lb(window, e, text_info), add="+")
    # Also dismiss the tooltip on a CLICK. Dropdown/OptionMenu widgets grab the pointer the moment
    # their menu opens, which swallows the <Leave> event -- without this the tooltip would stay stuck
    # on screen forever. add='+' so we never clobber the widget's own click behavior.
    if text_info != "":
        widget_name.bind("<Button>", lambda e: delete_display_widget_lb(window, e, text_info), add="+")


# ---------------------------------------------------------------------------------------------------
# GRID LAYOUT (ported from Coralynn Kelly-Cataldo's ctk/phase1-grid, WITHOUT the CustomTkinter reskin)
#
# The GUIs were laid out in absolute pixels (.place(x=, y=)) measured on Windows. Tk takes its default
# font from the operating system -- roughly 9pt on Windows against 13pt on macOS -- so the same label
# is about 40% wider on a Mac, and rows that fit here run off the edge there. Per-platform coordinate
# tables cannot fix that for good: every new label would have to be measured on two machines.
#
# Under grid, Tk computes positions from the widgets' own requested sizes, so each platform lays itself
# out correctly and the coordinate constants stop deciding anything. placeWidget keeps its signature,
# so no call site changes: the x-coordinate now names a column and y_multiplier_integer a row.
# ---------------------------------------------------------------------------------------------------

# A widget's legacy x-coordinate is kept verbatim and turned into a column only at the end, by
# finalize_grid_layout(). Assigning columns as widgets arrive cannot work: whether two x-coordinates
# deserve separate columns is only knowable once every x in the GUI is known.
# y_multiplier_integer is not always an integer: GUIs step by halves (1.5, 2.5, ...) to squeeze an
# extra line in, and display_release passes -0.9. Rounding those to whole rows merges lines that have
# to stay apart -- Python's round() sends BOTH 1.5 and 2.5 to 2, which piled three of sample_corpus's
# rows on top of one another. Scaling by 10 first gives every distinct multiplier its own row. Rows
# nothing lands in collapse to zero height, so the unused ones cost nothing.
# A GUI may opt out of grid and keep absolute .place layout; GUI_util.GUI_top sets this per GUI from
# its scriptName. Default True so every GUI is grid unless it asks otherwise.
grid_layout_enabled = True
# GUIs that fall back to the legacy absolute .place layout instead of grid, and on WHICH platforms.
# One registry keyed by scriptName -> scope, so each GUI states where it opts out right next to its name
# (no second set to keep in sync). Scope:
#   'all'    -> every platform. Layout too coupled to pixel positions for grid to reproduce: the dense
#               PC-ACE hub overlaps widgets on purpose and its content lives in .place'd notebook tabs;
#               NLP_menu .place's its CustomTkinter tool browser at a computed y; DB_SQL uses a 12-line Text box with a
#               hand-tuned row bump and right-edge-aligned buttons. All worked as-is on .place, so opting out is a no-op, not a regression.
#   'darwin' -> macOS only. Grid fits Windows, but its width-expansion (Mac's wider default font) overflows
#               the smaller Mac screen, so on Mac these keep the compact hand-tuned .place coordinates.
# To add a Windows-/Linux-only opt-out later, just use scope 'win32' / 'linux'.
# GUIs whose RUN makes no chart: GUI_bottom leaves out the chart package, chart type and data transformation
# menus, which did nothing there (future-work, UI overhaul #5). tests/test_no_chart_guis.py fails if one of these
# starts reading a chart setting, so the list cannot hide a menu a GUI uses.
NO_CHART_GUIS = {
    "charts_Excel_main.py",
    "data_manipulation_main.py",
    "file_manager_main.py",
    "file_matcher_main.py",
    "file_merger_main.py",
    "GIS_symbolic_main.py",
    "narrative_analysis_ALL_main.py",
    "wordclouds_main.py",
}


GRID_OPT_OUT = {
    "DB_PCACE_data_analysis_main.py": "all",
    "DB_PCACE_data_validation_main.py": "all",
    "NLP_menu_main.py": "all",
    "DB_SQL_main.py": "all",
    "charts_Excel_main.py": "darwin",
}


def grid_opt_out(scriptName):
    """True if scriptName should use the legacy .place layout on THIS platform (see GRID_OPT_OUT)."""
    scope = GRID_OPT_OUT.get(scriptName)
    return scope == "all" or scope == sys.platform


_GRID_ROW_SCALE = 10
_GRID_HEADER_ROWS = 10  # rows held above y_multiplier 0 for the intro/release header
# Left margin (left edge -> ? HELP column) in pixels. Deliberately tighter than the legacy ~50px: the
# reclaimed space becomes right-side breathing room for the four top I/O buttons. See finalize_grid_layout.
_GRID_LEFT_MARGIN = 18
# Span used by full-width (centerX) rows and by the intro header. Grid creates columns on demand and
# empty ones collapse to zero width, so a span past the last real column costs nothing.
_GRID_TOTAL_COLUMNS = 64
_HELP_COLUMN_WIDTH = 26  # the ⓘ column (place_help_button), with a small gap before the row's label
# No horizontal padding: the spacing between widgets comes from the per-column minimum widths that
# finalize_grid_layout derives from the legacy x-coordinates. Padding on top of those would be charged
# on both sides of every column -- ~220px across a GUI with 28 of them -- and push the last widgets on
# each row off the right edge.
_GRID_PAD_X = 0
_CARD_CELL_GAP = 10  # cards layout: the least space after a widget, now that the column gaps are cut (CARD_GAP_SCALE)


def _cell_padx():
    return (0, _CARD_CELL_GAP) if grid_container is not None else _GRID_PAD_X


_GRID_PAD_Y = 3

_grid_placements = {}  # row -> [(x, widget), ...] in placement order
_shown_when = []  # (condition, widgets) of show_when, applied once the grid is final
_grid_done = [False]


def shown(condition):
    """condition(), or True when it cannot be asked yet (its widgets are still being made)."""
    try:
        return bool(condition())
    except Exception:  # noqa: BLE001 (a tool's variable not made yet: show, as before)
        return True


def show_when(condition, variables, *widgets):
    """Show widgets only while condition() holds, asked again whenever one of variables changes (1.6.58, the
    pilot's rule: only the chosen method's options show, Cora, 8 Dec). A row whose widgets are all hidden loses
    its ⓘ too, so it takes no room. Grid layout only: a window on the old fixed layout keeps every widget."""
    if not grid_layout_enabled:
        return
    entry = (condition, widgets)
    _shown_when.append(entry)
    for variable in variables:
        variable.trace_add("write", lambda *_: _apply_shown_later(condition, widgets))


def _apply_shown_later(condition, widgets):
    """_apply_shown once Tk is idle: Tcl runs a variable's newest trace first, so a condition on a variable that
    another trace sets from this one (Topic modeling's Method menu sets MALLET_var) was asked before it was set."""
    try:
        widgets[0].after_idle(lambda: _apply_shown(condition, widgets))
    except (tk.TclError, AttributeError, IndexError):  # no widget to schedule on: apply now
        _apply_shown(condition, widgets)


def keep_together(first, *rest, gap=8, column_of=None):
    """Lay rest out right after first, in first's cell (1.6.58): each in a column of its own, the grid spread them
    to line up with other rows, so N-grams' +, Reset and Show sat far right of their menu (Cora, 8 Dec). A frame
    takes first's place in the grid and holds them all; show_when on any of them shows or hides it alone. With
    column_of, the group starts in that widget's column instead of first's (nearer the start of its row)."""
    if not grid_layout_enabled:
        return
    import customtkinter as ctk

    group = ctk.CTkFrame(_container(first.master), fg_color="transparent")
    at = None
    if column_of is not None:
        at = next((x for items in _grid_placements.values() for x, w in items if w is column_of), None)
    for items in _grid_placements.values():
        for i, (x, w) in enumerate(items):
            if w is first:
                items[i] = (at if at is not None else x, group)
        items[:] = [(x, w) for x, w in items if all(w is not r for r in rest)]
    group.grid(in_=_container(first.master), row=first.grid_info().get("row", 0), sticky="w", pady=_GRID_PAD_Y)
    setattr(group, "members", [first, *rest])  # noqa: B010 (read by _repack)
    setattr(group, "gap", gap)  # noqa: B010
    for w in (first, *rest):
        w.grid_forget()
        setattr(w, "_group_frame", group)  # noqa: B010 (read by _apply_shown)
        setattr(w, "_shown", True)  # noqa: B010
    _repack(group)


def _repack(group):
    """A kept-together group's shown members, in order; the group leaves the grid when none is shown."""
    members = getattr(group, "members")  # noqa: B009
    for w in members:
        w.pack_forget()
    visible = [w for w in members if getattr(w, "_shown", True)]
    for i, w in enumerate(visible):
        w.pack(in_=group, side="left", padx=(0 if i == 0 else getattr(group, "gap"), 0))  # noqa: B009
        w.lift()
    if visible and not group.winfo_manager():
        group.grid()
    elif not visible:
        group.grid_remove()


def hide(*widgets):
    """Never show widgets a tool still makes and places (a ↗ whose file field now has its own, 1.6.58)."""
    if not grid_layout_enabled:  # placed already: take them off the window
        for w in widgets:
            w.place_forget()
        return
    # out of the grid before finalize_grid_layout works out the columns, so they leave no gap
    for w in widgets:
        for items in _grid_placements.values():
            items[:] = [(x, v) for x, v in items if v is not w]
        w.grid_forget()


def _apply_shown(condition, widgets):
    if not _grid_done[0]:  # finalize_grid_layout grids every widget again: apply after it
        return
    show = shown(condition)
    groups = []
    for w in widgets:
        group = getattr(w, "_group_frame", None)
        if group is not None:  # a kept-together member: shown or not within its group
            setattr(w, "_shown", show)  # noqa: B010
            if group not in groups:
                groups.append(group)
    for group in groups:
        try:
            _repack(group)
        except tk.TclError:
            continue
    rows = []
    for w in widgets:
        row = _packed_row(w)
        if row is not None:  # packed in a row frame (theme.row_frame): shown or not within its row
            setattr(w, "_shown", show)  # noqa: B010
            if row not in rows:
                rows.append(row)
    for row in rows:
        try:
            _repack_row(row)
        except tk.TclError:
            continue
    for w in widgets:
        if getattr(w, "_group_frame", None) is not None or _packed_row(w) is not None:
            continue
        try:
            if show and not w.winfo_manager():
                w.grid()
            elif not show:
                w.grid_remove()
        except tk.TclError:
            continue  # destroyed by the tool since
    _sync_row_marks()


def _packed_row(w):
    """The row frame w is packed in, or None (1.6.58). Its children's order and pack options are noted the first
    time, while all are packed: show_when hid only gridded widgets, so a widget packed in a row (GIS distance's
    Scope and Location) stayed shown (10 Dec)."""
    row = getattr(w, "_pack_row", None)
    if row is not None:
        return row
    try:
        if w.winfo_manager() != "pack":
            return None
        row = w.nametowidget(w.pack_info()["in"])
    except (tk.TclError, KeyError, AttributeError):
        return None
    if getattr(row, "_pack_order", None) is None:
        order = []
        for child in row.pack_slaves():
            order.append((child, {k: v for k, v in child.pack_info().items() if k != "in"}))
            setattr(child, "_pack_row", row)  # noqa: B010
        setattr(row, "_pack_order", order)  # noqa: B010
    return row


def _repack_row(row):
    """A row frame's shown children, in their first order; the row leaves the grid while none is shown, so it
    takes no room and its ⓘ goes too (_sync_row_marks)."""
    order = getattr(row, "_pack_order")  # noqa: B009
    for child, _options in order:
        if child.winfo_exists():
            child.pack_forget()
    visible = [(c, o) for c, o in order if c.winfo_exists() and getattr(c, "_shown", True)]
    for child, options in visible:
        child.pack(in_=row, **options)
    if visible and not row.winfo_manager() and getattr(row, "_grid_removed", False):
        row.grid()
        setattr(row, "_grid_removed", False)  # noqa: B010
    elif not visible and row.winfo_manager() == "grid":
        row.grid_remove()
        setattr(row, "_grid_removed", True)  # noqa: B010


def _sync_row_marks():
    """The ⓘ of a row that has show_when widgets is shown only while one of them is."""
    controlled = {id(w) for _c, ws in _shown_when for w in ws}
    packed_rows = (getattr(w, "_pack_row", None) for _c, ws in _shown_when for w in ws)
    controlled |= {id(row) for row in packed_rows if row is not None}
    for items in _grid_placements.values():
        others = [w for _x, w in items if getattr(w, "help_text", None) is None]
        if not any(id(w) in controlled for w in others):
            continue
        visible = any(w.winfo_exists() and w.winfo_manager() for w in others)
        for _x, mark in items:
            if getattr(mark, "help_text", None) is None or not mark.winfo_exists():
                continue
            if visible and not mark.winfo_manager():
                mark.grid()
            elif not visible:
                mark.grid_remove()


_grid_centered = []  # [(row, widget), ...] for centerX rows
_grid_right = []  # [(row, widget), ...] pinned to the right edge (RUN and CLOSE, place_bottom_right)
_grid_left = []  # [(row, widget), ...] spanning the row from the left edge (the bottom bar, place_bottom_left)
_grid_full = []  # [(row, widget, sticky), ...] across the options card (its output row and rule, place_card_row)
_grid_columns = {}  # x -> column, built by finalize_grid_layout

# Where the grid layout lays the tool's rows (1.6.58): the white options card GUI_util.GUI_top makes, inside the
# window. A widget can be managed by any descendant of its parent (grid's in_), so the tools keep making their
# widgets with the window as parent. None: the window itself.
grid_container = None
CARD_GAP_SCALE = 0.7  # the share of each hand-tuned column gap the cards layout keeps (finalize_grid_layout)


def _container(window):
    return grid_container if grid_container is not None else window


# Each tool's name in every "Open another tool" menu (docs/copy-style.md): one name per tool, in sentence case, the
# tool list's where it has one. A window's menu is other_tools(script, ...), so a name is written once, here.
TOOL_NAMES = {
    "CoNLL_table_analyzer_main.py": "CoNLL table analyzer",
    "DB_PCACE_data_analysis_main.py": "PC-ACE table analyzer",
    "DB_PCACE_data_validation_main.py": "PC-ACE data validation",
    "DB_SQL_main.py": "SQL queries",
    "GIS_Google_Earth_main.py": "Google Earth Pro",
    "GIS_main.py": "Maps from texts (GIS)",
    "GIS_symbolic_main.py": "Symbolic space",
    "NER_main.py": "Named entity recognition (NER)",
    "NGrams_CoOccurrences_main.py": "N-grams & co-occurrences",
    "SRL_main.py": "Semantic role labeling (SRL)",
    "SVO_main.py": "Subject-verb-object (SVO)",
    "coreference_main.py": "Coreference resolution",
    "corpus_profiler_main.py": "Corpus profiler",
    "data_manipulation_main.py": "Data manipulation",
    "data_visualization_main.py": "Data visualization",
    "file_checker_converter_cleaner_main.py": "File checker, converter & cleaner",
    "file_checker_pre_processing_pipeline_main.py": "Pre-processing pipeline",
    "file_search_byWord_main.py": "Search by word",
    "file_spell_checker_main.py": "Spell checker",
    "file_splitter_main.py": "File splitter",
    "html_annotator_gender_main.py": "Gender annotator",
    "html_annotator_main.py": "HTML annotator",
    "knowledge_graphs_main.py": "Knowledge graphs",
    "narrative_analysis_ALL_main.py": "Narrative analysis",
    "nominalization_main.py": "Nominalization",
    "parsers_annotators_main.py": "Parsers & annotators",
    "semantic_aggregation_main.py": "WordNet, VerbNet & FrameNet",
    "semantic_analysis_main.py": "Semantic analysis",
    "sentiment_analysis_main.py": "Sentiment analysis",
    "sentiments_emotions_ALL_main.py": "Sentiments & emotions (all tools)",
    "shape_of_stories_main.py": "Shape of stories",
    "statistics_csv_main.py": "Statistics for csv files",
    "statistics_txt_main.py": "Corpus statistics",
    "style_analysis_main.py": "Style analysis",
    "topic_modeling_main.py": "Topic modeling",
    "word2vec_main.py": "Word embeddings (Word2Vec, BERT)",
    "wordclouds_main.py": "Word clouds",
}


def other_tools(*entries):
    """{name: script} for an "Open another tool" menu: each entry a script, named from TOOL_NAMES, or (name, script)
    where a window points to one use of a tool ("Parse your texts first (Parsers & annotators)")."""
    menu = {}
    for entry in entries:
        name, script = entry if isinstance(entry, tuple) else (TOOL_NAMES[entry], entry)
        menu[name] = script
    return menu


def more_tools(window, y_multiplier_integer, values, menu_var, flag_var, *, text_info=""):
    """The "Open another tool" menu (1.6.58), in place of a "GUIs available for more analyses" tick that only
    enabled a menu beside it (Cora, 8 Dec: two clicks to open a tool, and the tick did nothing on Run).

    values are the old menu's entries; their "(Open GUI)" is dropped from the labels. Picking one sets menu_var to
    the entry with flag_var (the old tick's variable) on for that moment, so the window's own trace on menu_var opens
    the tool as before. Returns the menu and the next row."""
    import GUI_theme_util as theme

    labels = {str(v).replace(" (Open GUI)", "").replace("(Open GUI)", "").strip(): v for v in values}

    def pick(label):
        flag_var.set(1)
        try:
            menu_var.set(labels[label])
        finally:
            flag_var.set(0)

    menu = theme.menu_button(tool_parent(window), list(labels), title="Open another tool", command=pick)
    setattr(menu, "more_tools", True)  # noqa: B010 (its row's ⓘ is dropped by prune_help_marks)
    y_multiplier_integer = placeWidget(
        window,
        labels_x_coordinate,
        y_multiplier_integer,
        menu,
        False,
        False,
        True,
        False,
        90,
        labels_x_coordinate,
        text_info or "Open another tool of the NLP Suite for related analyses. It opens at once, without Run.",
    )
    return menu, y_multiplier_integer


HUB_BUTTON_PAD = 32


def hub_button_width(labels, measure):
    """A hub's buttons share the widest label's width, so the descriptions beside them line up."""
    return max((int(measure(label)) for label in labels), default=0) + HUB_BUTTON_PAD


# the hubs whose tools are hub_rows: no row has an ⓘ, so the header gives no "Point at any ⓘ" (GUI_util)
HUB_SCRIPTS = {
    "file_handler_ALL_main.py",
    "file_search_ALL_main.py",
    "semantic_analysis_ALL_main.py",
    "sentiments_emotions_ALL_main.py",
    "syntactic_analysis_ALL_main.py",
}


def hub_rows(window, y_multiplier_integer, tools):
    """A hub's rows (1.6.58, batch 7): a button that opens a tool, and what the tool does beside it in grey, in
    place of a column of "(Open GUI)" buttons whose ⓘ said "click on the button to open the GUI". tools: (key,
    button label, script, description). No ⓘ: the description says it (Cora, 10 Dec). Returns the next row."""
    import GUI_theme_util as theme
    import run_script_util

    parent = tool_parent(window)
    width = hub_button_width([tool[1] for tool in tools], theme.font(13).measure)
    for _key, label, script, description in tools:
        row = theme.row_frame(parent)
        b = theme.button(row, label, lambda script=script: run_script_util.run_script(script), width=width)
        b.configure(anchor="w")
        b.pack(side="left", padx=(0, 16))
        theme.label(row, description, muted=True).pack(side="left")
        y_multiplier_integer = placeWidget(
            window,
            labels_x_coordinate,
            y_multiplier_integer,
            row,
        )
    return y_multiplier_integer


def tool_parent(window):
    """The parent a tool makes its CTk widgets in: the options card, so their corners take its white; the window
    in a GUI still laid out by pixel. (A Tk widget can keep the window as parent: grid's in_ puts it in the card.)"""
    return _container(window)


def legacy_x(x):
    """Where a GUI on the old fixed layout (grid opted out) places an x-coordinate: shifted left as the grid GUIs
    are (Cora, 4 Dec: the ⓘ is much narrower than "? HELP", so the GUI can move left). Everything moves by the
    grid's margin saving; what is right of the ⓘ moves also by the ⓘ column's saving. Relative positions within
    the content do not change, so the hand-tuned (and deliberately overlapping) PC-ACE layouts stay as they were."""
    margin_saving = help_button_x_coordinate - _GRID_LEFT_MARGIN
    if x <= help_button_x_coordinate:
        return max(int(x) - margin_saving, 2)
    column_saving = max(labels_x_coordinate - help_button_x_coordinate - _HELP_COLUMN_WIDTH, 0)
    return int(x) - margin_saving - column_saving


def _reset_grid_layout():
    """Start a fresh GUI with an empty layout.

    Each GUI is normally its own process, but the smoke test builds them all in one, and placements
    left behind by an earlier GUI would put this one's columns in the wrong places.
    """
    global grid_container
    grid_container = None
    _grid_placements.clear()
    _shown_when.clear()
    _grid_done[0] = False
    del _grid_centered[:]
    del _grid_right[:]
    del _grid_left[:]
    del _grid_full[:]
    _grid_columns.clear()


def _column_for_x(x):
    """Column for a legacy x-coordinate, using the map finalize_grid_layout built.

    Before finalize (and for a widget a GUI callback adds afterwards, e.g. the icon preview in
    GIS_Google_Earth) fall back to the nearest known x at or to the left of this one, so the widget
    still lands in the right region rather than at the far left.
    """
    if x in _grid_columns:
        return _grid_columns[x]
    to_the_left = [known for known in _grid_columns if known <= x]
    return _grid_columns[max(to_the_left)] if to_the_left else 0


def _pad_total(pad):
    """The pixels a grid padx (or ipadx, one side) adds: grid_info gives one number or a pair."""
    if pad in (None, ""):
        return 0
    if isinstance(pad, (tuple, list)):
        return sum(int(float(str(p))) for p in pad)
    parts = str(pad).split()
    total = sum(int(float(p)) for p in parts)
    return total if len(parts) > 1 else 2 * total


def required_column_widths(minsizes, spans):
    """Each column's width in a grid laid out at its requested size: left to right, a column is its minsize, or
    wider when a widget that ENDS in it needs more room than the columns it spans give it, so a spanning widget's
    surplus goes to its last column. spans: (first column, columnspan, width needed) of each widget."""
    widths = list(minsizes)
    starts = [0] * (len(widths) + 1)
    for column in range(len(widths)):
        end = starts[column] + widths[column]
        for first, span, needed in spans:
            if first + span - 1 == column:
                end = max(end, starts[first] + needed)
        widths[column] = end - starts[column]
        starts[column + 1] = end
    return widths


def finalize_grid_layout(window):
    """Assign every widget its column, now that all of the GUI's x-coordinates are known.

    Distinct x-coordinates, sorted, become consecutive columns. Two widgets sharing an x share a
    column -- which is what the absolute layout meant by placing them at the same x (the INPUT and
    OUTPUT display areas sit on top of each other and only one matters at a time). Each widget then
    spans to the next distinct x ON ITS ROW, so it owns exactly the horizontal space the absolute
    layout gave it, and its width is spread across that span instead of being charged to a single
    column that every other row also has to pay for.

    Crucially, each column also gets a MINIMUM width equal to the gap between its x-coordinate and the
    next one. Column order alone is not enough: it preserves which widget comes before which, but
    throws away the distances that were the whole point of hand-tuning the coordinates. Without the
    minimums every column shrinks to its widest occupant, the designed gaps vanish, and the layout
    collapses leftwards into a jumble -- with the ? HELP column flush against the window edge, because
    even the left margin was only ever a distance (x=50) and not a widget.

    With them, Windows reproduces the tuned layout almost exactly, since the minimums ARE the tuned
    coordinates. A column only exceeds its minimum where its content genuinely needs more room -- which
    is what happens on a Mac, where the bigger default font makes everything wider. That is the whole
    trick: the gaps stay fixed, the widgets are allowed to grow, and the window grows with them.

    Called by GUI_util.GUI_bottom once the GUI is built. Safe to call again.
    """
    if not _grid_placements:
        return
    prune_help_marks()
    window = _container(window)  # the columns are the options card's
    x_values = sorted({x for row_items in _grid_placements.values() for x, _ in row_items})
    # Column 0 is a spacer holding the left margin -- the first x-coordinate is a distance from the
    # window edge, so content starts at column 1.
    _grid_columns.clear()
    for column, x in enumerate(x_values):
        _grid_columns[x] = column + 1
    last_column = len(x_values) + 1

    # The tuned left margin is ~50px (the ? HELP column's x). Because a row spans a fixed total width,
    # that margin pushes the rightmost widgets -- the four small I/O buttons at the top -- hard against
    # the window's right edge, and on a width-constrained (DPI-clamped) screen the last one or two get
    # clipped. Shrinking the left margin slides every row left by the same amount and, since the window
    # never shrinks below its tuned width, opens exactly that much room on the right. Clamp to the GUI's
    # own first x so a GUI that already starts further left is never pushed right.
    left_margin = min(_GRID_LEFT_MARGIN, int(x_values[0]))
    try:
        window.grid_columnconfigure(0, minsize=left_margin)
        for i in range(len(x_values) - 1):
            gap = int(x_values[i + 1] - x_values[i])
            if grid_container is not None:
                # the cards layout (1.6.58): 70 % of the hand-tuned gap, which held whole windows at the width of
                # their rightmost hand-placed widget however little their rows need (Cora, 7 Dec)
                gap = int(gap * CARD_GAP_SCALE)
            if x_values[i] == help_button_x_coordinate:
                # the ⓘ column: its gap was sized for the old "? HELP" button, about 70 px wide
                gap = min(gap, _HELP_COLUMN_WIDTH)
            window.grid_columnconfigure(i + 1, minsize=gap)
        # the last column has no following x to measure against: let its content decide
        window.grid_columnconfigure(len(x_values), minsize=0)
        # an empty column after it takes whatever width the window has beyond the grid's, so the centred rows
        # (the welcome text) are centred on the window: centred on the columns alone, they sat up to 120 px
        # left of centre in the tools whose window is wider than their columns (Cora, 4 Dec)
        window.grid_columnconfigure(last_column, weight=1)
    except Exception:
        pass  # a minimum is an optimisation; the layout still works without it

    for row, row_items in _grid_placements.items():
        ordered = sorted(row_items, key=lambda placement: placement[0])
        for i, (x, widget) in enumerate(ordered):
            # the next DISTINCT x on this row -- widgets sharing an x share the cell, so they must not
            # cut each other's span down to zero
            next_x = next((other_x for other_x, _ in ordered[i + 1 :] if other_x > x), None)
            # the last widget of a row spans the empty, weighted column too: a row that grows once built (a long menu
            # value, a chosen file) then widens that column, not the columns it shares with the rows below, which
            # Tk widened evenly and so pushed every indented row right (Statistics csv's Log-likelihood, 10 Dec)
            end_column = _grid_columns[next_x] if next_x is not None else last_column + 1
            column = _grid_columns[x]
            try:
                widget.grid_configure(row=row, column=column, columnspan=max(1, end_column - column))
                if x == help_button_x_coordinate and end_column - column > 1:
                    # a wide widget in the ⓘ column (Read Me, in the bottom row) spans into the next column;
                    # Tk would spread its extra width over both and widen the ⓘ column in every row. Charge
                    # it to the next column, which is empty on that row, so the content sits close to the ⓘ.
                    needed = widget.winfo_reqwidth() - _HELP_COLUMN_WIDTH
                    current = int(window.grid_columnconfigure(column + 1)["minsize"])
                    if needed > current:
                        window.grid_columnconfigure(column + 1, minsize=needed)
            except Exception:
                pass  # a GUI may have destroyed or re-placed the widget since; layout is cosmetic
    for row, widget in _grid_centered:
        try:
            widget.grid_configure(row=row, column=0, columnspan=last_column + 1)
        except Exception:
            pass
    for row, widget in _grid_right:
        try:
            widget.grid_configure(row=row, column=0, columnspan=last_column + 1, sticky="e")
        except Exception:
            pass
    for row, widget in _grid_left:
        try:
            widget.grid_configure(row=row, column=0, columnspan=last_column + 1, sticky="w")
        except Exception:
            pass
    for row, widget, sticky in _grid_full:
        try:
            widget.grid_configure(row=row, column=0, columnspan=last_column + 1, sticky=sticky)
        except tk.TclError:
            pass  # destroyed by the GUI since
    _grid_done[0] = True
    if _shown_when:
        # the columns keep the widths they have with every widget shown: hiding a menu shrank its column, which
        # clipped a tick spanning it and moved the rows (Cora, 8 Dec: "Gender gues" cut off)
        # They are worked out from the widgets' requested widths, not read from grid_bbox: the window is withdrawn
        # while it is built, so the card is 1 px wide and Tk has squeezed the columns into it. With an indented
        # row (x=140) beside wide rows at x=120, the squeezed widths widened the margin and the ⓘ column, and
        # every row slid right (batch 4, Q7, 9 Dec)
        try:
            window.update_idletasks()
            minsizes = [int(window.grid_columnconfigure(c, "minsize") or 0) for c in range(window.grid_size()[0])]
            spans = []
            for slave in window.grid_slaves():
                info = slave.grid_info()
                spans.append(
                    (
                        int(info["column"]),
                        int(info["columnspan"]),
                        slave.winfo_reqwidth() + _pad_total(info.get("padx")) + 2 * _pad_total(info.get("ipadx")),
                    )
                )
            for column, width in enumerate(required_column_widths(minsizes, spans)):
                window.grid_columnconfigure(column, minsize=width)
        except tk.TclError:
            pass  # the window was closed while it was being built
    for condition, widgets in _shown_when:
        _apply_shown(condition, widgets)


def place_bottom_left(widget, y_multiplier_integer):
    """Lay a widget (the bottom bar: Read Me, Watch videos, TIPS, Setup) from the window's left edge across its row,
    so that what it holds sits side by side, with no gap where a tool lacks one of them (Cora, 7 Dec). It spans the
    columns in the grid layout, so its width does not move the columns of the rows above."""
    if not grid_layout_enabled:
        # in the bottom-left corner, on Run and Close's row (they are in the bottom-right one)
        widget.place(relx=0.0, rely=1.0, anchor="sw", x=_GRID_LEFT_MARGIN, y=-12)
        return
    row = _GRID_HEADER_ROWS + int(round(float(y_multiplier_integer) * _GRID_ROW_SCALE))
    _grid_left.append((row, widget))
    widget.grid(
        in_=_container(widget.master),
        row=row,
        column=0,
        columnspan=_GRID_TOTAL_COLUMNS,
        padx=(_GRID_LEFT_MARGIN, 0),
        pady=_GRID_PAD_Y,
        sticky="w",
    )
    widget.lift()


def place_card_row(widget, y_multiplier_integer, sticky="w", pady: int | tuple[int, int] = _GRID_PAD_Y):
    """Lay a widget across the options card at a row (grid layout only): the output row and the rule above it,
    which start where the rows' labels do, after the ⓘ column (1.6.58)."""
    row = _GRID_HEADER_ROWS + int(round(float(y_multiplier_integer) * _GRID_ROW_SCALE))
    _grid_full.append((row, widget, sticky))
    left = _GRID_LEFT_MARGIN + _HELP_COLUMN_WIDTH if sticky == "w" else 0
    widget.grid(
        in_=_container(widget.master),
        row=row,
        column=0,
        columnspan=_GRID_TOTAL_COLUMNS,
        padx=(left, 0),
        pady=pady,
        sticky=sticky,
    )
    widget.lift()


def place_bottom_right(widget, y_multiplier_integer):
    """Pin a widget (the RUN and CLOSE frame) to the window's right edge, on its own row under the bottom row in the
    grid layout and in the bottom-right corner in the old fixed layout (Cora, 7 Dec)."""
    if not grid_layout_enabled:
        widget.place(relx=1.0, rely=1.0, anchor="se", x=-_GRID_LEFT_MARGIN, y=-10)
        return
    row = _GRID_HEADER_ROWS + int(round(float(y_multiplier_integer) * _GRID_ROW_SCALE))
    _grid_right.append((row, widget))
    widget.grid(
        in_=_container(widget.master),
        row=row,
        column=0,
        columnspan=_GRID_TOTAL_COLUMNS,
        padx=(0, _GRID_LEFT_MARGIN),
        pady=_GRID_PAD_Y,
        sticky="e",
    )
    widget.lift()


# when a widget has hover-over effects, the parameter no_hover_over_widget is set to False
# widget_name is the name of the widget that needs to be placed in any of the GUI scripts as defined by tk.
def placeWidget(
    window,
    x_coordinate,
    y_multiplier_integer,
    widget_name,
    sameY=False,
    no_hover_over_widget=False,
    whole_widget_red=False,
    centerX=False,
    basic_y_coordinate=90,
    x_coordinate_hover_over=90,
    text_info="",
    *,
    row_help=None,
):
    """Place widget_name at x_coordinate on row y_multiplier_integer; returns the next row (the same row with sameY).

    row_help (1.6.58): the row's ⓘ help, placed on the row this widget is placed on, so it moves with the row. It
    replaces a window's help_buttons, which placed one ⓘ per row in order apart from the widgets: a row added or
    removed without its help line moved every ⓘ below it by one (Cora, 9 Dec, batch 2 review question 8). Give it
    on one widget of each row; a window that uses it has no help_buttons."""
    if row_help:
        place_help_button(window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", row_help)
    return _place_widget(
        window,
        x_coordinate,
        y_multiplier_integer,
        widget_name,
        sameY=sameY,
        no_hover_over_widget=no_hover_over_widget,
        whole_widget_red=whole_widget_red,
        centerX=centerX,
        basic_y_coordinate=basic_y_coordinate,
        x_coordinate_hover_over=x_coordinate_hover_over,
        text_info=text_info,
    )


def _place_widget(
    window,
    x_coordinate,
    y_multiplier_integer,
    widget_name,
    *,
    sameY,
    no_hover_over_widget,
    whole_widget_red,
    centerX,
    basic_y_coordinate,
    x_coordinate_hover_over,
    text_info,
):
    # A GUI can opt out of the grid layout (GUI_util sets grid_layout_enabled = False for it) and keep
    # the original absolute .place layout. The dense PC-ACE tools do: their legacy layout deliberately
    # OVERLAPS widgets (e.g. stacked data-type checkboxes), which grid cannot reproduce -- it has to
    # spread them, and by how much depends on exact per-machine widget metrics, so the same code that
    # fits here can run off the edge elsewhere. For those, absolute placement is the honest choice.
    if not grid_layout_enabled:
        x_coordinate = legacy_x(x_coordinate)
        y = basic_y_coordinate + 40 * y_multiplier_integer  # 40 = the legacy line-by-line increment
        if centerX:
            widget_name.place(relx=0.5, anchor=tk.CENTER, y=y)
        else:
            widget_name.place(x=x_coordinate, y=y)
        hover_over_widget(
            window,
            x_coordinate,
            y,
            widget_name,
            no_hover_over_widget,
            whole_widget_red,
            x_coordinate_hover_over,
            text_info,
        )
        if sameY == False:
            y_multiplier_integer = y_multiplier_integer + 1
        return y_multiplier_integer

    # The signature is unchanged from the absolute-coordinate version, so every call site -- including
    # the hand-tuned '+ 270' style offsets -- keeps working: x_coordinate is recorded as-is and becomes
    # a column in finalize_grid_layout, and y_multiplier_integer becomes the grid row.
    # basic_y_coordinate is accepted and ignored: grid derives the vertical position from the row.
    row = _GRID_HEADER_ROWS + int(round(float(y_multiplier_integer) * _GRID_ROW_SCALE))
    if centerX:
        _grid_centered.append((row, widget_name))
        widget_name.grid(
            in_=_container(window), row=row, column=0, columnspan=_GRID_TOTAL_COLUMNS, padx=6, pady=_GRID_PAD_Y
        )
    else:
        try:
            x = float(x_coordinate)
        except (TypeError, ValueError):
            x = 0.0
        _grid_placements.setdefault(row, []).append((x, widget_name))
        # Provisional: the real column is settled by finalize_grid_layout once every x is known. Grid
        # it now anyway so the widget is managed from the outset and anything that measures the window
        # mid-build sees a plausible layout.
        widget_name.grid(
            in_=_container(window), row=row, column=_column_for_x(x), padx=_cell_padx(), pady=_GRID_PAD_Y, sticky="w"
        )
    # above the card it is laid out in: a widget made before the card would be drawn under it
    widget_name.lift()
    # use the following command to change the color of any label to any value
    # widget_name.config(foreground='red')

    # when a widget has hover-over effects, the parameter no_hover_over_widget is set to False
    # The two None arguments are the widget's absolute x/y, which no longer exist at placement time
    # under grid; the tooltip resolves its own position from the live widget at hover time instead.
    hover_over_widget(window, None, None, widget_name, no_hover_over_widget, whole_widget_red, None, text_info)

    if sameY == False:
        y_multiplier_integer = y_multiplier_integer + 1
    return y_multiplier_integer


basic_y_coordinate = 90
y_step = 40  # the line-by-line increment on the GUI

# Widget coordinate constants. These were once split into a Mac block and a Windows block, but the
# grid layout (see placeWidget / finalize_grid_layout) derives pixel positions from the widgets'
# own sizes, so the per-platform split was redundant -- the numbers now only set column order and
# the gap between columns. One set (formerly the Windows values) serves both platforms.
about_button_x_coordinate = 230
release_history_button_x_coordinate = 400
team_button_x_coordinate = 570
cite_button_x_coordinate = 740

help_button_x_coordinate = 50
labels_x_coordinate = 120  # start point of all labels in the second column (first column after ? HELP)
labels_x_indented_coordinate = 140
labels_x_indented_indented_coordinate = 160

widget_width_extra_short = 10
widget_width_short = 50
widget_width_medium = 70
widget_width_long = 100
widget_width_extra_long = 120

add_button_width = 2
reset_button_width = 4
show_button_width = 4
OK_button_width = 3

# top line of widgets Windows
select_file_directory_button_width = 30
IO_button_name_width = 30
open_file_directory_button_width = 3
# the mark on the small buttons that open the selected file, folder or config in the computer's own app: they were
# blank, and said what they did only on hover (Cora, 7 Dec; a word would widen every I/O row, future-work #3)
OPEN_MARK = "\u2197"
IO_configuration_menu = 350  # position of menu of default and GUI specific IO options
setup_pop_up_text_widget = 560  # widget to eventually open a text widget to enter text
setup_IO_brief_coordinate = 610  # Position of text entry for Input and Output display
entry_box_x_coordinate = 400  # start point of all labels in the third column (second column after ? HELP)

# 4 small widgets to the right of top line Windows
# reference to IO_configuration_menu+
open_file_button_brief = (
    760  # the left-most button of the four buttons displayed on the far right of top line of every GUI
)
open_inputDir_button_brief = 800
open_outputDir_button_brief = 840
open_config_file_button_brief = 880

# top line of widgets Windows
read_button_x_coordinate = 50
watch_videos_x_coordinate = 170
open_TIPS_x_coordinate = 350
open_reminders_x_coordinate = 550
open_setup_x_coordinate = 750
open_IO_config_button = 820
open_NLP_package_language_config_button = 820
open_setup_external_software_button = 820
run_button_x_coordinate = 940
close_button_x_coordinate = 1050

# WINDOWS special internal GUI specific values WINDOWS -----------------------------------------------------------

# all + Reset Show are separeted by 35 points and 50 points

# Windows NLP_setup_package_language_main
all_widget_pos = 450
package_display_area_width = 80
language_widget_width = 70
plus_column = 920
reset_column = 960
show_column = 1020

memory_pos = 180
document_length_lb = all_widget_pos
document_length_pos = 590
sentence_length_lb = 680
sentence_length_pos = 800

# Windows NLP_setup_IO_main
date_format_coordinate = 530
date_char_sep_lb_coordinate = 620
date_char_sep_coordinate = 745
date_position_lb_coordinate = open_setup_x_coordinate  # 810
date_position_coordinate = open_setup_x_coordinate + 130  # 880

# Windows NLP_setup_external_software_main.py
missing_software_display_area_width = 85
download_install = 320
website_url_placement = 600

# Windows OK
countdownLabelOK1_X = 40
countdownLabelOK2_X = 230

# Windows Yes No reminder
countdownLabel1_X = 90
countdownLabel2_X = 280
no_reminder = 45

# Windows DB_SQL_main
SQLite_DB_file_width = 100
simplex_complex_files_dropdown = 390  # Complex/Simplex objects do you want to see? dropdowns
select_DB_table_field = 500

# Windows SVO_main
SVO_1st_column = 120

date_character_separator_label = 920
date_character_separator_menu = 1050
date_position_label = 1100
date_position_menu = 1160

# 120 labels_x_coordinate
filter_S = 230
open_S_dictionary = 320
SVO_2nd_column = 550  # filter & dictionary options for Verbs; now open_reminders_x_coordinate
# 550 open_reminders_x_coordinate
filter_V = 660
open_V_dictionary = 750
SVO_3rd_column = 940  # filter & dictionary options for Objects; now run_button_x_coordinate
# 940 run_button_x_coordinate
filter_O = 1050
open_O_dictionary = 1140

SVO_2nd_column_top = 400
SVO_3rd_column_top = 800

dictionary_S_width = 45
dictionary_V_width = 45
dictionary_O_width = 45

# Windows GIS_main.py
label_columns = 300
csv_file_width = 130
country_bias_width = 35
area_width = 50
area_pos = 800
restrict_pos = 1150

# Windows CoNLL_table_analyzer_main
combobox_position = 200
combobox_width = 50

# Windows narrative_analysis_ALL_main.py
narrative_analysis_2nd_column = 320
narrative_analysis_3rd_column = 510
narrative_analysis_4th_column = 740
narrative_analysis_5th_column = 980

# Windows wordclouds_main.py

wordcloud_title = labels_x_indented_coordinate + 120
wordclouds_font_lb = 870  # 270
wordclouds_font_menu = 910  # 310 wordclouds_collocation_pos

wordclouds_max_words_number = wordcloud_title
wordclouds_stopwords_pos = 340
wordclouds_lemmas_pos = 470
wordclouds_punctuation_pos = 590
wordclouds_lowercase_pos = 730
wordclouds_collocation_pos = 870
wordclouds_color_by_POS_tags = 1010

wordclouds_openImage_button = wordclouds_font_lb
wordclouds_selectedImage_width = 100
wordclouds_selectedImage_file_path = wordclouds_stopwords_pos
contour_only_pos = wordclouds_color_by_POS_tags

wordclouds_select_csv_field = wordcloud_title
wordclouds_color_checkbox_pos = wordclouds_punctuation_pos
wordclouds_RGB_lb = wordclouds_lowercase_pos  # 730
wordclouds_RGB = wordclouds_lowercase_pos + 100  # 800
wordclouds_add_button = wordclouds_color_by_POS_tags  # 1010
wordclouds_reset_button = wordclouds_color_by_POS_tags + 35
wordclouds_show_button = wordclouds_color_by_POS_tags + 85

# Windows: knowledge_graphs_main.py
confidence_level_entry_pos = 770
DBpedia_YAGO_ontology_width = 70
knowledge_sub_class_entry_width = 70
knowledge_bold_checkbox = open_TIPS_x_coordinate
knowledge_plus_button = labels_x_indented_coordinate
knowledge_reset_button = knowledge_plus_button + 35
knowledge_show_button = knowledge_reset_button + 50

# Windows: file_splitter_main.py
file_splitter_post_num_string_value_lb_pos = 500
file_splitter_post_num_string_value_pos = 900
file_splitter_split_mergedFile_separator_entry_begin_pos = 580
file_splitter_split_mergedFile_separator_entry_end_pos = 690
current_docLength_lb_pos = IO_configuration_menu
file_splitter_current_docLength_pos = 520
file_splitter_split_docLength_lb_pos = 650
file_splitter_split_docLength_pos = 830
file_splitter_lemmatize_pos = file_splitter_split_docLength_pos
file_splitter_first_occurrence_pos = 950

# Windows: html_annotator_gender_main.py
html_annotator_gender_annotator_dictionary_file_width = 100
html_annotator_gender_select_dictionary_file_button = 305
html_annotator_gender_select_dictionary_file_annotator = 370
html_annotator_gender_SS_folder_width = 110
html_annotator_gender_by_type_dropdown = 470
html_annotator_gender_firstName_entry_lb_pos = 660
html_annotator_gender_firstName_entry_pos = 770  # 790
html_annotator_gender_select_SS_folder = 1070

# Windows: html_annotator_main.py
html_annotator_add_dictionary_description = 420

html_annotator_openInputFile_button = 320
html_annotator_dictionary_width = 100
html_annotator_dictionary_file_button = 370

html_annotator_csv_field1_menu = 240
html_annotator_add_dictValue_button = 350
html_annotator_reset_dictValue_button = 380
html_annotator_show_keywords_button = 430

html_annotator_csv_field2_lb = 500
html_annotator_csv_field2_menu = 600
html_annotator_value_lb = 740
html_annotator_csv_field_value_menu = 870
html_annotator_color_palette_dict_lb = 1000
html_annotator_color_palette_dict_menu = 1080
html_annotator_bold_checkbox = 1180

# Windows: semantic_aggregation_main
WordNet_csv_file_width = 130
WordNet_keyWord_entry_width = 75
WordNet_dict_WordNet_filename_width = 80

WordNet_reset_pos = 430
WordNet_show_pos = 475
WordNet_noun_verb_menu_pos = 570
WordNet_keyWord_menu_pos = 690
WordNet_keyWord_entry_lb_pos = 830
WordNet_keyWord_entry_pos = 950
WordNet_OK_button_pos = IO_configuration_menu + open_config_file_button_brief

WordNet_extract_improper_nouns_pos = 650
WordNet_dict_WordNet_filename_pos = open_setup_x_coordinate
WordNet_dict_WordNet_filename_lb_pos = open_TIPS_x_coordinate

# Windows: style_analysis_main
style_ngrams_menu_pos = 260
style_ngrams_options_menu_pos = 260
style_add_ngrams_button_pos = 950
style_reset_ngrams_button_pos = 990
style_show_ngrams_button_pos = 1050

style_corpus_statistics_options_menu_pos = 490

style_corpus_text_options_menu_lb_pos = 950
style_corpus_options_menu_men_pos = 1050

style_complexity_readability_analysis_menu_pos = 750

style_vocabulary_analysis_menu_pos = 750

# Windows NGrams_Co_occurrences_Viewer
NGrams_Co_occurrences_Viewer_search_words_entry_pos = 260
NGrams_Co_occurrences_Viewer_CoOcc_Viewer_pos = NGrams_Co_occurrences_Viewer_search_words_entry_pos
NGrams_Co_occurrences_Viewer_date_options_pos = NGrams_Co_occurrences_Viewer_search_words_entry_pos
NGrams_Co_occurrences_Viewer_temporal_aggregation_lb_pos = open_reminders_x_coordinate  # 500
NGrams_Co_occurrences_Viewer_temporal_aggregation_menu_pos = open_reminders_x_coordinate + 100
NGrams_Co_occurrences_Viewer_viewer_options_menu_pos = NGrams_Co_occurrences_Viewer_date_options_pos
NGrams_Co_occurrences_Viewer_add_viewer_button_pos = NGrams_Co_occurrences_Viewer_temporal_aggregation_lb_pos  # 500
NGrams_Co_occurrences_Viewer_reset_viewer_button_pos = NGrams_Co_occurrences_Viewer_add_viewer_button_pos + 40  # 540
NGrams_Co_occurrences_Viewer_show_viewer_button_pos = NGrams_Co_occurrences_Viewer_reset_viewer_button_pos + 60  # 560

# Windows: data_visualization_1_main

visualization_csv_field_menu_pos = 280
visualization_add_button_pos = 1105
visualization_reset_button_pos = 1140
visualization_show_button_pos = 1190

visualization_csv_field_dynamic_network_lb_pos = setup_pop_up_text_widget
visualization_dynamic_network_field_pos = open_setup_x_coordinate  # 830

visualization_filename_label_lb_pos = 320  # IO_configuration_menu
visualization_filename_label_pos = 470  # open_reminders_x_coordinate

visualization_csv_field2_lb_pos = run_button_x_coordinate  # 920
visualization_csv_field2_menu_pos = visualization_csv_field2_lb_pos + 90  # 1020

visualization_K_sent_begin_lb = visualization_csv_field_menu_pos
visualization_K_sent_begin_pos = visualization_csv_field_menu_pos
visualization_K_sent_end_lb_pos = visualization_filename_label_lb_pos
visualization_K_sent_end_pos = visualization_filename_label_pos
visualization_split_pos = open_setup_x_coordinate
visualization_do_not_split_pos = visualization_csv_field2_menu_pos  # open_reminders_x_coordinate + 400

# Windows: shape_of_stories

shape_of_stories_sentiment_analysis_lb_pos = IO_configuration_menu
shape_of_stories_sentiment_analysis_menu_pos = setup_IO_brief_coordinate
shape_of_stories_memory_lb_pos = 820
shape_of_stories_memory_pos = 890

# Windows: parsers_annotators

parsers_annotators_parser_lb_pos = labels_x_indented_coordinate + 10  # 150
parsers_annotators_parser_menu_pos = open_TIPS_x_coordinate  # IO_configuration_menu
parsers_annotators_parser_open_CoNLL_pos = open_TIPS_x_coordinate
parsers_annotators_parser_annotator_pos = open_TIPS_x_coordinate
parsers_annotators_parser_manual_coref_edit_pos = 800
parsers_annotators_parser_openGUI_pos = 920

# Windows: file_search_byWord

file_search_byWord_widget_width = 100
file_search_byWord_selectedCsvFile_pos = 430
file_search_byWord_add_search_button_pos = setup_IO_brief_coordinate
file_search_byWord_reset_search_button_pos = setup_IO_brief_coordinate + 35
file_search_byWord_show_search_button_pos = setup_IO_brief_coordinate + 85
file_search_byWord_openInputFile_button_pos = IO_configuration_menu
file_search_byWord_keyword_value_pos = 430
file_search_byWord_extract_sentences_search_words_entry_pos = 430

# Windows Word2Vec
Word2Vec_vector_size_entry_pos = 260
Word2Vec_window_size_lb_pos = Word2Vec_vector_size_entry_pos
Word2Vec_window_size_entry_pos = Word2Vec_window_size_lb_pos + 220
Word2Vec_min_count_lb_pos = setup_pop_up_text_widget
Word2Vec_min_count_entry_pos = Word2Vec_min_count_lb_pos + 150
Word2Vec_top_words_pos = 800

# Windows statistics_csv

statistics_csv_reset_csv_button_pos = 420
statistics_csv_show_csv_button_pos = 480
statistics_csv_csv_field_lb_pos = 550
statistics_csv_csv_field_menu_pos = 620
statistics_csv_csv_groupBy_field_lb_pos = 180
statistics_csv_csv_groupBy_field_menu_pos = 280
statistics_csv_add_field2_button_pos = statistics_csv_csv_field_menu_pos  # 620
statistics_csv_csv_hover_over_field_lb_pos = 660
statistics_csv_csv_hover_over_field_menu_pos = 760

# Windows sentiment_analysis
sentiment_analysis_median_checkbox_pos = IO_configuration_menu
sentiment_analysis_SA_algorithm_menu_pos = IO_configuration_menu

# Windows file_merger

file_merger_merge_embed_filenames_inStringSeparators_pos = IO_configuration_menu
file_merger_merge_separator_entry_begin_pos = 560
file_merger_merge_separator_entry_end_pos = 640
file_merger_merge_embed_subdir_name_pos = 730
file_merger_character_separator_lb_pos = 890
file_merger_merge_character_separator_pos = 1020

# Windows file_matcher

file_matcher_openInputFile_button_pos = 220
file_matcher_selectedCsvFile_pos = 270
file_matcher_source_file_type_menu_pos = 490
file_matcher_target_file_type_menu_lb_pos = 650
file_matcher_target_file_type_menu_pos = 760
file_matcher_character_value_pos = 490
file_matcher_number_of_items_lb_pos = 650
file_matcher_number_of_items_value_pos = 760
file_matcher_include_exclude_pos = 880

# Windows coreference
coreference_corefed_txt_file_width = 130
coreference_CoRef_var_menu_pos = 270

# Windows NER

NER_NER_packages_menu_pos = 220
NER_NER_menu_pos = 220
NER_reset_NER_button_pos = 590
NER_NER_entry_lb_pos = 660
NER_NER_entry_pos = 720


def get_GUI_width(size_type=1):
    if sys.platform == "darwin":  # Mac OS
        if size_type == 1:  # for now we have one basic size
            return 1250
        if size_type == 2:
            return 1350
        if size_type == 3:
            return 1350
        if size_type == 4:
            return 1400
    elif sys.platform == "linux":  # for now we have two basic sizes
        if size_type == 1:
            return 1200  # increased from 1100 to account for the new SETUP widget on the last line of any GUI
        if size_type == 2:
            return 1200
        elif size_type == 3:
            return 1300
        elif size_type == 4:
            return 1300
    elif sys.platform == "win32":  # for now we have two basic sizes
        if size_type == 1:
            return 1200  # increased from 1100 to account for the new SETUP widget on the last line of any GUI
        if size_type == 2:
            return 1200
        elif size_type == 3:
            return 1300
        elif size_type == 4:
            return 1300


def about():
    url = "https://nlp-suite.github.io/NLP-Suite/reference/about/"
    IO_libraries_util.open_url(NLP_Suite_website_name, url)
    # check internet connection
    # if not IO_internet_util.check_internet_availability_warning("Check on GitHub what the NLP Suite is all about"):
    #     return


def release_history():
    # the wiki page NLP-Suite-Release-History does not exist; CHANGELOG.md is the release history
    url = "https://github.com/NLP-Suite/NLP-Suite/blob/current-stable/CHANGELOG.md"
    IO_libraries_util.open_url(NLP_Suite_website_name, url)


# The function displays the contributors to the development of the NLP Suite
def list_team():
    url = "https://nlp-suite.github.io/NLP-Suite/reference/about/the-nlp-suite-team/"
    IO_libraries_util.open_url(NLP_Suite_website_name, url)
    # check internet connection
    # if not IO_internet_util.check_internet_availability_warning("Check on GitHub the NLP Suite team"):
    #     return


def cite_NLP():
    # How to cite is its own page of the documentation site, not an anchor under About.
    url = "https://nlp-suite.github.io/NLP-Suite/reference/about/how-to-cite-the-nlp-suite/"
    IO_libraries_util.open_url(NLP_Suite_website_name, url)
    #
    # # check internet connection
    # if not IO_internet_util.check_internet_availability_warning("Check on GitHub the NLP Suite newest release version"):
    #     return


def GUI_settings(
    IO_setup_display_brief,
    GUI_width,
    GUI_height_brief,
    GUI_height_full,
    y_multiplier_integer,
    y_multiplier_integer_add,
    increment,
):
    # the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
    #   just change the next statement to True or False IO_setup_display_brief=True
    # GUI_height height of GUI with full I/O display

    if IO_setup_display_brief:
        GUI_height = GUI_height_brief  # - 40
        y_multiplier_integer = y_multiplier_integer  # IO BRIEF display
        increment = 0  # used in the display of HELP messages
    else:  # full display
        # GUI CHANGES add following lines to every special GUI
        # +3 is the number of lines starting at 1 of IO widgets
        # y_multiplier_integer=GUI_util.y_multiplier_integer+2
        GUI_height = GUI_height_full
        y_multiplier_integer = y_multiplier_integer + y_multiplier_integer_add  # IO FULL display
        increment = increment
    GUI_size = str(GUI_width) + "x" + str(GUI_height)
    return GUI_size, y_multiplier_integer, increment


from tkinter import Toplevel


def message_box_widget(window, message_title, message_text, buttonType="OK", timeout=3000):
    global yes_no_button
    yes_no_button = ""
    # unattended/silent mode (NLP_SILENT): print the message instead of opening a window that blocks for its
    # countdown, and answer as a timeout does ("": a reminder keeps its current status)
    if os.environ.get("NLP_SILENT", "").strip().lower() not in ("", "0", "false", "no", "off"):
        print("[NLP_SILENT] " + str(message_title) + ": " + str(message_text))
        return yes_no_button
    # if not 'Started' in message_text and not 'Finished' in message_text:
    #    if 'Started' in message_text or 'Finished' in message_text:
    #        return yes_no_button
    if buttonType != "OK":
        message_title = "Reminder: " + message_title
    # a window of its own, not a module global: OK alerts no longer wait (below), so several can be open,
    # and each countdown must close its own
    top_message = tk.Toplevel()
    top_message.title(message_title)

    # define the countdown func.
    def countdown(countdown_timer):
        if not top_message.winfo_exists():  # closed with OK or Yes/No
            return
        if countdown_timer <= 0:
            top_message.destroy()
        else:
            countdownLabel2.configure(text=f"{countdown_timer}")
            countdownLabel2.after(1000, lambda: countdown(countdown_timer - 1))

    # timer
    def wait_for_answer(button_type):
        global yes_no_button
        if button_type == "Yes":
            yes_no_button = "Yes"
            top_message.destroy()
        elif button_type == "No":
            yes_no_button = "No"
            top_message.destroy()
        elif button_type == "Cancel":
            top_message.destroy()

    if buttonType == "OK":
        mbox = tk.Message(top_message, width=600, text=message_text + "\n\n\n\n")
        top_message.attributes("-topmost", "true")
        mbox.pack()  # put the widget on the window
        top_message.update_idletasks()

        screen_height = top_message.winfo_height()

        button = tk.Button(
            top_message,
            text="OK",
            command=top_message.destroy,
            fg="red",
        )

        if sys.platform == "darwin":
            button.configure(padx=8, pady=2)

        button.place(x=5, y=screen_height - 35)

        # the countdown is the timeout given; it used to run timeout/500 s (timeout/1500 s for "Started/Finished
        # running") while showing timeout/1000
        seconds = max(1, round(timeout / 1000))

        countdownLabel1 = tk.Label(
            top_message,
            text="Countdown to automatic closing:",
        )
        countdownLabel2 = tk.Label(
            top_message,
            text=f"{seconds}",
            fg="red",
        )

        countdown_label_x = countdownLabelOK1_X
        countdown_value_x = countdownLabelOK2_X

        if sys.platform == "darwin":
            countdown_label_x = max(
                countdown_label_x,
                5 + button.winfo_reqwidth() + 10,
            )
            countdown_value_x = max(
                countdown_value_x,
                countdown_label_x + countdownLabel1.winfo_reqwidth() + 10,
            )

        countdownLabel1.place(
            x=countdown_label_x,
            y=screen_height - 35,
        )
        countdownLabel2.place(
            x=countdown_value_x,
            y=screen_height - 35,
        )

        countdown(seconds)

    elif buttonType == "Yes-No":
        mbox = tk.Message(top_message, width=600, text=message_text + "\n\n\n\n")
        top_message.attributes("-topmost", "true")
        mbox.pack()  # put the widget on the window
        top_message.update_idletasks()
        screen_height = top_message.winfo_height()

        Yes = tk.Button(
            top_message,
            text="Yes",
            command=lambda: wait_for_answer("Yes"),
            fg="red",
        )
        No = tk.Button(
            top_message,
            text="No",
            command=lambda: wait_for_answer("No"),
            fg="red",
        )

        question = tk.Label(
            top_message,
            text="Do you want to see this message again?",
            fg="red",
        )
        countdownLabel1 = tk.Label(
            top_message,
            text="Countdown to automatic closing:",
        )
        countdownLabel2 = tk.Label(
            top_message,
            text=f"{int(timeout / 1000)}",
            fg="red",
        )

        yes_x = 5
        no_x = no_reminder
        countdown_label_x = countdownLabel1_X
        countdown_value_x = countdownLabel2_X

        if sys.platform == "darwin":
            Yes.configure(padx=8, pady=2)
            No.configure(padx=8, pady=2)

            no_x = yes_x + Yes.winfo_reqwidth() + 8
            countdown_label_x = no_x + No.winfo_reqwidth() + 12
            countdown_value_x = countdown_label_x + countdownLabel1.winfo_reqwidth() + 10

        Yes.place(x=yes_x, y=screen_height - 35)
        No.place(x=no_x, y=screen_height - 35)
        question.place(x=5, y=screen_height - 60)
        countdownLabel1.place(
            x=countdown_label_x,
            y=screen_height - 35,
        )
        countdownLabel2.place(
            x=countdown_value_x,
            y=screen_height - 35,
        )

        countdown(int(timeout / 1000))

    elif buttonType == "Yes-No-Cancel":
        mbox = tk.Message(top_message, width=600, text=message_text + "\n\n\n\n")
        top_message.attributes("-topmost", "true")
        mbox.pack()  # put the widget on the window
        top_message.update_idletasks()
        screen_height = top_message.winfo_height()

        Yes = tk.Button(top_message, text="Yes", command=lambda: wait_for_answer("Yes"))
        No = tk.Button(top_message, text="No", command=lambda: wait_for_answer("No"))
        Cancel = tk.Button(top_message, text="Cancel", command=lambda: wait_for_answer("Cancel"))

        Yes.place(x=0, y=screen_height - 35)
        No.place(x=50, y=screen_height - 35)
        Cancel.place(x=100, y=screen_height - 35)
        # created before it is placed: it was placed first, which stopped this dialog with UnboundLocalError (9 Dec)
        question = tk.Label(top_message, text="Do you want to see this message again?", fg="red")
        countdownLabel1 = tk.Label(top_message, text="Countdown to automatic closing:")
        countdownLabel2 = tk.Label(top_message, text=f"{int(timeout / 1000)}", fg="red")

        countdownLabel1.place(x=200, y=screen_height - 35)
        countdownLabel2.place(x=410, y=screen_height - 35)
        question.place(x=10, y=screen_height - 60)
        countdown(int(timeout / 1000))

    if buttonType == "OK":
        # An OK alert only informs: show it and return, so the analysis starts (or the outputs open) at once
        # instead of after the countdown. It closes itself, or with OK, whenever the
        # event loop runs; while an analysis keeps the loop busy it stays on screen. Questions still wait.
        top_message.update()
        return yes_no_button
    top_message.wait_window()
    if yes_no_button != "":
        mbox.after_cancel(mbox)
    mbox.after(timeout, top_message.destroy)

    return yes_no_button


# creating popup combobox with search
# https://pythonguides.com/python-tkinter-search-box/
# left unfinished
def combobox_with_search_widget(item_names):
    ws = tk.Tk()
    ws.focus_force()
    ws.title("NLP Suite")
    ws.geometry("400x100")

    def search_items(search_value):
        # print (combo.get())
        print("search_value", search_value)
        # print('entry1', entry1.get())
        # print('search_variable',search_variable.get())
        # search_value =search_variable.get()
        if search_value == "" or search_value == " ":
            combo["values"] = item_names
        else:
            value_to_display = []
            for value in item_names:
                if search_value in value:
                    value_to_display.append(value)
            combo["values"] = value_to_display
            combo.set(combo["values"][0])

    # global combo
    combo = ttk.Combobox(ws, width=300, state="readonly")
    combo["values"] = item_names
    combo.pack()

    # global search_variable, entry1
    search_variable = tk.StringVar()
    entry1 = tk.Entry(ws, width=200, textvariable=search_variable)
    entry1.pack()
    # print('variable',search_variable.get())
    # print('entry1',entry1.get())

    button = tk.Button(ws, text="Search", command=lambda: search_items(entry1.get()))
    button.pack()
    # ws.destroy()

    ws.mainloop()
    return combo.get()


# creating popup menu in tkinter
def dropdown_menu_widget(window, textCaption, menu_values, default_value, callback):

    class App:
        def __init__(self, master):
            top = self.top = Toplevel()
            top.wm_title(textCaption)
            top.focus_force()
            self.menuButton = ttk.Combobox(top, width=len(textCaption) + 30)
            self.menuButton["values"] = menu_values
            self.menuButton.pack()  # put the widget on the window

            self.menuButton.grid(row=0, column=1)  # , sticky=W)
            self.callback = callback

            ok_button = tk.Button(self.top, text="OK", command=self.get_value)
            ok_button.grid(row=0, column=1)

        def get_value(self):
            val = self.menuButton.get()
            self.top.destroy()
            callback(val)

    App(window)


# modified dropdown_menu_widget that will stay open without command=lambda:
def dropdown_menu_widget2(window, textCaption, menu_values, default_value, callback):
    def get_value():
        global val
        val = menuButton.get()
        top.destroy()
        callback(val)
        # top.update()

    top = Toplevel()
    top.wm_title(textCaption)
    top.focus_force()
    menuButton = ttk.Combobox(top, width=len(textCaption) + 30)
    menuButton["values"] = menu_values
    menuButton.pack()  # put the widget on the window

    menuButton.grid(row=0, column=1)  # , sticky=W)
    callback = callback

    ok_button = tk.Button(top, text="OK", command=get_value)
    ok_button.grid(row=0, column=1)

    window.wait_window(top)

    return val


def slider_widget(window, textCaption, lower_bound, upper_bound, default_value):
    # unattended/silent mode (NLP_SILENT): skip the modal, return the recommended default
    if os.environ.get("NLP_SILENT", "").strip().lower() not in ("", "0", "false", "no", "off"):
        return default_value
    top = tk.Toplevel(window)
    l = tk.Label(top, text=textCaption)
    l.pack()  # put the widget on the window
    s = Slider(top, lower_bound, upper_bound)
    s.set(default_value)
    s.pack()  # put the widget on the window

    def get_value():
        global val
        val = s.get()
        top.destroy()
        top.update()

    def _delete_window():
        mb.showwarning(title="Invalid Operation", message="Please click OK to save your choice of parameter.")

    top.protocol("WM_DELETE_WINDOW", _delete_window)

    tk.Button(top, text="OK", command=lambda: get_value()).pack()
    window.wait_window(top)
    return val


# TODO
# 2 widgets max for now; should allow more, dynamically
# return a list; see comment at end of function
def enter_value_widget(masterTitle, textCaption, numberOfWidgets=1, defaultValue="", textCaption2="", defaultValue2=""):
    # unattended/silent mode (NLP_SILENT): skip the modal, return the default value(s)
    if os.environ.get("NLP_SILENT", "").strip().lower() not in ("", "0", "false", "no", "off"):
        return defaultValue, defaultValue2
    value1 = defaultValue
    value2 = defaultValue2
    masterTitle = masterTitle + " (Esc to quit)"

    # TODO should not restrict to 2; should have a loop
    if numberOfWidgets == 2:
        # TODO should have a list and break it up assigning values in a loop
        value2 = defaultValue2
    master = tk.Tk()
    master.focus_force()

    tk.Label(master, width=len(textCaption), text=textCaption).grid(row=0)
    # TODO should not restrict to 2; should have a loop
    if numberOfWidgets == 2:
        tk.Label(master, width=len(textCaption2), text=textCaption2).grid(row=1)

    master.title(masterTitle)
    # the width in tk.Entry determines the overall width of the widget;
    #   MUST be entered
    #   + 30 to add room for - [] and X in a widget window
    e1 = tk.Entry(master, width=len(masterTitle) + 30)
    e1.focus_force()

    # TODO 2 could be a larger number; should have a loop
    if numberOfWidgets == 2:
        e2 = tk.Entry(master, width=len(masterTitle) + 30)

    e1.grid(row=0, column=1)
    # TODO 2 could be a larger number; should have a loop
    if numberOfWidgets == 2:
        e2.grid(row=1, column=1)

    e1.insert(len(textCaption), defaultValue)  # display a default value
    # TODO 2 could be a larger number; should have a loop
    if numberOfWidgets == 2:
        e2.insert(len(textCaption2), defaultValue2)  # display a default value

    tk.Button(master, text="OK", command=master.quit).grid(row=3, column=0, sticky=tk.W, pady=4)

    def func(event):
        master.quit()

    master.bind("<Return>", func)
    master.bind("<Escape>", func)

    master.mainloop()
    value1 = str(e1.get())
    # TODO 2 could be a larger number; should have a loop
    if numberOfWidgets == 2:
        value2 = str(e2.get())
    master.destroy()
    # convert to list; value1 is checked for length in calling function
    #   so do not convert if empty or its length will be the length of ['']
    # if value1!='':
    #     value1=list(value1.split(" "))
    return value1, value2
