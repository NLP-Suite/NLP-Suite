"""The look of the CustomTkinter windows (UI overhaul, step 2): colours, fonts and the widgets every tool window uses.

Decided by Cora on 7 Dec from the CTk pilots (branch ctk/pilot, pilot/ctk_shell_v2.py, the "familiar" pilot): each
window keeps the Tk window's rows, labels and button names, so people who know it still find everything; options sit
on a white card on a light grey window; red only on Run, the one main action (ticks and selected states near-black);
Run then Close at the right of the bottom row, with the reason Run is disabled written beside it; an ⓘ after the
label it explains, whose help shows on hover and stays when clicked (no popup); a ↗ beside each path it opens; menus
as outlined buttons with a small ▾ after the label.

Nothing uses this module yet: the conversion of GUI_util and the tools comes after (future-work, UI overhaul, steps
3-5). customtkinter is imported inside the functions that build widgets, so the colours and helpers can be imported
and tested without it (CI) and without a Tk root. Tested in tests/test_GUI_theme_util.py.
"""

from typing import Literal

import progress_window_util

# colours, light mode only (the menu has always set light); each text colour passes WCAG AA on what it sits on,
# checked in the tests
WINDOW_BG = "#f3f3f5"
CARD = "#ffffff"
CARD_BORDER = "#e0e0e4"
TEXT = "#1f1f1f"
MUTED = "#5f5f66"  # secondary text: "in ~/Documents", the version
DISABLED_TEXT = "#8a8a90"
FIELD = "#f1f1f3"  # the INPUT/OUTPUT lines, hover on outlined buttons
FIELD_HOVER = "#e6e6ea"
BUTTON_BORDER = "#c9c9ce"
ACCENT = "#2b2d33"  # ticks, selected states, links: near-black, so red stays Run's alone
ACCENT_HOVER = "#000000"
RUN = "#b10a0a"
RUN_HOVER = "#8f0808"
RUN_DISABLED = "#d6d6da"
RUN_DISABLED_TEXT = "#6b6b70"
TIP_BG = "#24262b"
TIP_TEXT = "#f2f3f5"

PAD = 20  # around the window's cards
ROW_PAD = 5  # above and below each option row
CORNER = 6
OPEN_MARK = "↗"  # ↗
INFO_MARK = "ⓘ"  # ⓘ


# ------------------------------------------------------------------------------------------- helpers (no Tk)


def _channel(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_colour):
    """WCAG relative luminance of a #rrggbb colour."""
    h = hex_colour.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast_ratio(a, b):
    """WCAG contrast ratio of two #rrggbb colours, from 1 to 21."""
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


CHEVRON_DROP = 1  # points the chevron sits below the button's middle, where CTk draws a label's lowercase letters


def add_chevron(button, colour=None, hover=None):
    """The ▾ of a menu, drawn as a vector on a small canvas at the button's right edge.

    A glyph at the label's size read as a dot, and an image is blurry on a Mac: Tk shows images at 1x and macOS
    scales them up for Retina, while lines on a canvas are drawn at the screen's resolution, as CTk draws its own
    borders (Cora, 8 Dec). The canvas takes the button's colour, and its hover colour while the pointer is on
    the button; a click on it is a click on the button."""
    import tkinter as tk

    face, over = button.cget("fg_color"), hover or button.cget("hover_color")
    if face == "transparent":
        face = button.cget("bg_color")
    mark = tk.Canvas(button, width=10, height=7, highlightthickness=0, borderwidth=0, background=face, cursor="")
    mark.create_line(1, 1.5, 5, 5.5, 9, 1.5, fill=colour or TEXT, width=1.5, capstyle="round", joinstyle="round")
    mark.place(relx=1.0, x=-11, rely=0.5, y=CHEVRON_DROP, anchor="e")
    mark.bind("<Button-1>", lambda e: button.invoke())
    for widget in (button, mark):
        widget.bind("<Enter>", lambda e: mark.configure(background=over), add="+")
        widget.bind("<Leave>", lambda e: mark.configure(background=face), add="+")
    return mark


def menu_text(label):
    """What a menu button shows: its label and the ▾ that says it opens a menu."""
    return str(label)  # str: an IntVar's menu gives a number


def clamp_tooltip(x, y, *, tip_w, tip_h, screen_w, screen_h, widget_top, margin=8):
    """Where to put a tooltip asked for at (x, y): kept on the screen, and above the widget when there is no room
    below it."""
    if y + tip_h > screen_h - margin:
        y = widget_top - tip_h - 6
    x = min(max(x, margin), max(margin, screen_w - tip_w - margin))
    y = max(y, margin)
    return x, y


def tooltip_fit(tip_h, wraplength, screen_w, screen_h, *, margin=8, widest=760):
    """How a tooltip too tall for the screen fits: (wraplength, max height). It widens to `widest` (or the screen
    less margins) first; max height is the screen less margins when it may still be too tall, or 0 when it fits."""
    room = screen_h - 2 * margin
    if tip_h <= room:
        return wraplength, 0
    return max(wraplength, min(widest, screen_w - 2 * margin - 20)), room


def shorten_path(path, home=None):
    """A path as the INPUT/OUTPUT lines show it: the folder's name, and where it is with ~ for the home folder."""
    import os

    home = os.path.expanduser("~") if home is None else home
    path = os.path.normpath(path)
    parent = os.path.dirname(path)
    if home and (parent == home or parent.startswith(home + os.sep)):
        parent = "~" + parent[len(home) :]
    return os.path.basename(path), parent


# A path is cut in the middle to these many characters, so where the corpus lives does not set a window's width
# (1.6.58: 40 and 48 let a deep folder widen a tool's window by 200 px; the full path shows on hover)
PATH_NAME_CHARS = 24  # the folder or file name, in bold, in a tool's I/O row
PATH_WHERE_CHARS = 32  # "in ~/Documents/...", after it
SETUP_PATH_CHARS = 48  # a whole path in the INPUT/OUTPUT setup window


def short_IO_path(text):
    """A path as the INPUT/OUTPUT setup window shows it: cut in the middle, its "  (Date: ...)" settings kept whole."""
    path, mark, date = text.partition("  (Date: ")
    return middle_ellipsis(path, SETUP_PATH_CHARS) + mark + date


def middle_ellipsis(text, limit=48):
    """text cut in the middle to at most limit characters, so both ends of a long path stay readable."""
    if len(text) <= limit:
        return text
    keep = limit - 1
    return text[: keep - keep // 2] + "\u2026" + text[len(text) - keep // 2 :]


# ------------------------------------------------------------------------------------------- widgets


_initialised = False


def init():
    """Once per process, before the first CTk widget: light mode, and no DPI awareness of CTk's own on Windows,
    which would make the whole process DPI-aware and rescale the Tk rows around the CTk ones (as NLP_menu_main
    found)."""
    global _initialised
    if _initialised:
        return
    import customtkinter as ctk

    ctk.deactivate_automatic_dpi_awareness()
    ctk.set_appearance_mode("light")
    _initialised = True


# One step smaller than the familiar pilot's sizes everywhere: its text read a little large (Cora, 7 Dec)
TEXT_STEP = -1


def font(size=13, weight: Literal["normal", "bold"] = "normal"):
    import customtkinter as ctk

    return ctk.CTkFont(size=size + TEXT_STEP, weight=weight)


def card(parent):
    """A white card with a thin border; options go in its .body (a grid, column 0 for the ⓘ)."""
    import customtkinter as ctk

    frame = ctk.CTkFrame(parent, fg_color=CARD, border_color=CARD_BORDER, border_width=1, corner_radius=10)
    body = ctk.CTkFrame(frame, fg_color="transparent")
    body.pack(fill="x", padx=14, pady=10)
    body.grid_columnconfigure(0, minsize=28)
    setattr(frame, "body", body)  # noqa: B010 (CTkFrame declares no such attribute)
    return frame


def row_frame(parent):
    """A transparent frame holding a label and its value side by side (pack them left), placed as one widget, so
    the grid keeps the value beside its label instead of in a column past the window's longest tick (1.6.58)."""
    import customtkinter as ctk

    return ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)


def label(parent, text, bold=False, muted=False, size=13):
    import customtkinter as ctk

    return ctk.CTkLabel(
        parent,
        text=text,
        font=font(size, "bold" if bold else "normal"),
        text_color=MUTED if muted else TEXT,
        anchor="w",
    )


def button(parent, text, command=None, width=0):
    """An outlined button (Read Me, Setup INPUT/OUTPUT configuration, Paste text…, Close)."""
    import customtkinter as ctk

    return ctk.CTkButton(
        parent,
        text=text,
        width=width,
        height=30,
        font=font(13),
        fg_color=CARD,
        border_width=1,
        border_color=BUTTON_BORDER,
        text_color=TEXT,
        text_color_disabled=DISABLED_TEXT,
        hover_color=FIELD,
        corner_radius=CORNER,
        command=command,
    )


def open_button(parent, command=None, tip=""):
    """The ↗ beside a path, which opens it."""
    import customtkinter as ctk

    b = ctk.CTkButton(
        parent,
        text=OPEN_MARK,
        width=30,
        height=26,
        font=font(13),
        fg_color="transparent",
        text_color=TEXT,
        hover_color=FIELD_HOVER,
        corner_radius=CORNER,
        command=command,
    )
    if tip:
        Tooltip(b, tip)
    return b


def checkbox(parent, text, variable=None, command=None, enabled=True):
    import tkinter as tk

    import customtkinter as ctk

    variable = variable if variable is not None else tk.IntVar(value=0)
    box = ctk.CTkCheckBox(
        parent,
        text=text,
        variable=variable,
        onvalue=1,
        offvalue=0,
        font=font(13),
        text_color=TEXT,
        text_color_disabled=DISABLED_TEXT,
        fg_color=ACCENT,
        hover_color=ACCENT_HOVER,
        border_color=DISABLED_TEXT,
        checkbox_width=16,
        checkbox_height=16,
        border_width=2,
        corner_radius=4,
        command=command,
        state="normal" if enabled else "disabled",
    )
    setattr(box, "var", variable)  # noqa: B010
    return box


def menu_button(parent, values, variable=None, title=None, command=None, *, placeholder="Choose"):
    """A menu as an outlined button with a ▾ after its label.

    Without title it shows the chosen value, kept in variable (a tk.StringVar, as the Tk OptionMenus used, so the
    tools' traces keep working); with title it keeps that label and each entry is an action (Open TIPS files,
    Setup). None in values is a separator. placeholder shows while the variable is empty."""
    import tkinter as tk

    import customtkinter as ctk

    if variable is None:
        variable = tk.StringVar(value=next((v for v in values if v is not None), ""))
    b = ctk.CTkButton(
        parent,
        anchor="w",
        text=menu_text(title or variable.get() or placeholder),
        width=0,
        height=30,
        font=font(13),
        fg_color=CARD,
        border_width=1,
        border_color=BUTTON_BORDER,
        text_color=TEXT,
        text_color_disabled=DISABLED_TEXT,
        hover_color=FIELD,
        corner_radius=CORNER,
    )
    menu = tk.Menu(b, tearoff=0)

    def pick(v):
        if title is None:
            variable.set(v)
        if command:
            command(v)

    def set_values(new_values):
        """Replace the entries (None a separator), as the tools rewrote a Tk OptionMenu's ["menu"]."""
        menu.delete(0, "end")
        for v in new_values:
            if v is None:
                menu.add_separator()
            else:
                menu.add_command(label=v, command=lambda v=v: pick(v))

    set_values(values)
    setattr(b, "set_values", set_values)  # noqa: B010
    if title is None:  # follow the variable, set by a pick or by the tool's own code
        variable.trace_add("write", lambda *_: b.configure(text=menu_text(variable.get() or placeholder)))
    b.configure(command=lambda: menu.tk_popup(b.winfo_rootx(), b.winfo_rooty() + b.winfo_height()))
    setattr(b, "var", variable)  # noqa: B010
    setattr(b, "menu", menu)  # noqa: B010
    add_chevron(b)

    def fit(*_):  # the label, then room for the chevron: CTk sizes a button to its text and drops trailing spaces
        # measured from the variable, not the button: Tcl runs the newest trace first, so this ran before the
        # trace that sets the text and sized the button to its previous value (a longer one was clipped)
        text = menu_text(title or variable.get() or placeholder)
        b.configure(width=b.cget("font").measure(text) + 40)

    fit()
    if title is None:
        variable.trace_add("write", fit)
    return b


def tick_list(options, ticked, switches=None, *, kept=()):
    """The list a tool's run() reads, from the ticks: the entries no tick shows (kept), then each ticked option in
    menu order; a switch left unticked stands for its default (switches: {tick label: default entry})."""
    switches = switches or {}
    chosen = list(kept)
    for option in options:
        if option in ticked:
            chosen.append(option)
        elif option in switches:
            chosen.append(switches[option])
    return chosen


def ticked_in(options, chosen):
    """The options ticked, read back from a list (after a tool's own code cleared or set it)."""
    return {option for option in options if option in chosen}


def tick_summary(labels, *, shown=2, empty="None ticked"):
    """A menu of ticks' label: what is ticked, without the parentheses; past two names, a count."""
    import re

    names = [re.sub(r"\s*\(.*?\)", "", label).strip() for label in labels]
    if not names:
        return empty
    if len(names) <= shown:
        return ", ".join(names)
    return f"{', '.join(names[:shown])} +{len(names) - shown} more"


def tick_menu(parent, options, chosen, *, switches=None, defaults=None, command=None, empty="None ticked"):
    """A menu of ticks, in place of a menu whose picks were added with +, cleared with Reset and listed with Show.

    chosen is the list the tool's run() reads; it is changed in place, so run() and the tool's Escape handler keep
    working. switches: {tick label: entry when unticked}, for an option whose opposite is the default ("Case
    insensitive" stands for "Case sensitive (default)"). defaults: chosen after Reset (by default, as it is now).
    empty: the label with nothing ticked ("Defaults" where the defaults still apply).
    The menu stays open while you tick; Reset, Done, Escape or a click outside closes it. refresh() reads the ticks
    back from chosen after the tool's own code changed it; set_options(new) replaces the options."""
    import tkinter as tk

    import customtkinter as ctk

    switches = switches or {}
    options = list(options)
    managed = set(options) | set(switches.values())
    defaults = list(chosen) if defaults is None else list(defaults)
    variables = {option: tk.IntVar(value=0) for option in options}
    b = ctk.CTkButton(
        parent,
        anchor="w",
        text="",
        width=0,
        height=30,
        font=font(13),
        fg_color=CARD,
        border_width=1,
        border_color=BUTTON_BORDER,
        text_color=TEXT,
        text_color_disabled=DISABLED_TEXT,
        hover_color=FIELD,
        corner_radius=CORNER,
    )
    add_chevron(b)
    tip = Tooltip(b, "")
    state: dict = {"popup": None}

    def label():
        ticked = [option for option in options if variables[option].get()]
        b.configure(text=menu_text(tick_summary(ticked, empty=empty)))
        b.configure(width=b.cget("font").measure(b.cget("text")) + 40)
        tip.text = "\n".join(ticked)

    def refresh():
        on = ticked_in(options, chosen)
        for option in options:
            variables[option].set(1 if option in on else 0)
        label()

    def write():
        kept = [entry for entry in chosen if entry not in managed]
        ticked = {option for option in options if variables[option].get()}
        chosen[:] = tick_list(options, ticked, switches, kept=kept)
        label()
        if command:
            command(list(chosen))

    def tick_all():
        for option in options:
            variables[option].set(1)
        write()

    def reset():
        chosen[:] = defaults
        refresh()
        if command:
            command(list(chosen))
        close()

    def close(_event=None):
        popup = state["popup"]
        if popup is not None:
            state["popup"] = None
            popup.grab_release()
            popup.destroy()

    def outside(event):
        popup = state["popup"]
        if popup is None:
            return
        x, y = event.x_root - popup.winfo_rootx(), event.y_root - popup.winfo_rooty()
        if not (0 <= x < popup.winfo_width() and 0 <= y < popup.winfo_height()):
            close()

    def open_popup():
        if state["popup"] is not None:
            close()
            return
        tip.hide()
        popup = tk.Toplevel(b)
        popup.wm_overrideredirect(True)
        popup.configure(background=BUTTON_BORDER)
        box = ctk.CTkFrame(popup, fg_color=CARD, corner_radius=0)
        box.pack(padx=1, pady=1)
        for option in options:
            checkbox(box, option, variable=variables[option], command=write).pack(anchor="w", padx=14, pady=(6, 0))
        foot = ctk.CTkFrame(box, fg_color="transparent")
        foot.pack(fill="x", padx=14, pady=12)
        button(foot, "Done", command=close).pack(side="right")
        button(foot, "Reset", command=reset).pack(side="right", padx=(0, 8))
        # Cora, 10 Dec: is All an option. Not where a tick is a switch: it stands for its opposite, so "all" means nothing
        if not switches:
            button(foot, "All", command=tick_all).pack(side="left")
        popup.update_idletasks()
        x, y = clamp_tooltip(
            b.winfo_rootx(),
            b.winfo_rooty() + b.winfo_height() + 2,
            tip_w=popup.winfo_reqwidth(),
            tip_h=popup.winfo_reqheight(),
            screen_w=b.winfo_screenwidth(),
            screen_h=b.winfo_screenheight(),
            widget_top=b.winfo_rooty(),
        )
        popup.wm_geometry(f"+{x}+{y}")
        popup.bind("<ButtonPress-1>", outside, add="+")
        popup.bind("<Escape>", close)
        state["popup"] = popup
        popup.lift()
        popup.focus_force()
        popup.grab_set()

    def set_options(new_options):
        """New options (a csv file's columns, when another file is chosen): what was ticked is cleared."""
        close()
        managed.difference_update(options)
        options[:] = list(new_options)
        managed.update(options)
        chosen[:] = [entry for entry in chosen if entry not in options]
        variables.clear()
        variables.update({option: tk.IntVar(value=0) for option in options})
        refresh()

    b.configure(command=open_popup)
    setattr(b, "refresh", refresh)  # noqa: B010
    setattr(b, "set_options", set_options)  # noqa: B010
    setattr(b, "close", close)  # noqa: B010
    setattr(b, "variables", variables)  # noqa: B010
    refresh()
    return b


def tick_refresh(menu):
    """Read a menu of ticks' ticks back from its list, after the tool's own code changed the list."""
    menu.refresh()


def step_value(text, delta, low=0, high=None):
    """A stepper's next value: what is typed, plus delta, kept within low and high; anything not a whole number
    counts as low."""
    try:
        value = int(str(text).strip())
    except ValueError:
        value = low
    value += delta
    if high is not None:
        value = min(value, high)
    return max(value, low)


def stepper(parent, variable, *, low=0, high=None):
    """A whole number with ▲ and ▼ beside it, and the arrow keys (1.6.58): in place of a 3-character Tk Entry
    (N-grams' -K and +K). Takes configure(state=...) as that Entry did; its width is ignored."""
    import tkinter as tk

    import customtkinter as ctk

    class Stepper(ctk.CTkFrame):
        def __init__(self):
            super().__init__(parent, fg_color=CARD, border_width=1, border_color=BUTTON_BORDER, corner_radius=CORNER)
            self.entry = ctk.CTkEntry(
                self,
                textvariable=variable,
                width=34,  # three digits (a number of topics)
                height=18,
                border_width=0,
                fg_color=CARD,
                text_color=TEXT,
                font=font(13),
                justify="center",
            )
            self.entry.pack(side="left", padx=(6, 0), pady=1)
            if low is None or low >= 0:
                digits_only(self.entry)
            # plain labels, not buttons: a CTk button keeps inner padding that set its two arrows apart (Cora)
            arrows = tk.Frame(self, background=CARD)
            arrows.pack(side="left", padx=(0, 4), pady=1)
            self.arrows = []
            # flat triangles drawn on a canvas, wider than tall (Cora: "like obtuse isosceles"); text glyphs are
            # as tall as they are wide
            for points, delta in (((4, 8, 12, 8, 8, 4), 1), ((4, 2, 12, 2, 8, 6), -1)):
                arrow = tk.Canvas(arrows, width=16, height=10, background=CARD, highlightthickness=0, borderwidth=0)
                arrow.create_polygon(*points, fill=TEXT, outline="", tags="mark")
                arrow.bind("<Button-1>", lambda e, d=delta: self.step(d))
                arrow.bind("<Enter>", lambda e, w=arrow: self._hover(w, FIELD_HOVER))
                arrow.bind("<Leave>", lambda e, w=arrow: self._hover(w, CARD))
                arrow.pack()
                self.arrows.append(arrow)
            self.entry.bind("<Up>", lambda e: self.step(1))
            self.entry.bind("<Down>", lambda e: self.step(-1))

        def _hover(self, arrow, colour):
            if str(self.entry.cget("state")) != "disabled":
                arrow.configure(background=colour)

        def step(self, delta):
            if str(self.entry.cget("state")) != "disabled":
                variable.set(step_value(self.entry.get(), delta, low, high))

        def get(self):
            return self.entry.get()

        def configure(self, require_redraw=False, **kwargs):  # pyright: ignore[reportIncompatibleMethodOverride]
            kwargs.pop("width", None)
            state = kwargs.pop("state", None)
            if state is not None:
                self.entry.configure(state=state, text_color=TEXT if state == "normal" else DISABLED_TEXT)
                for arrow in self.arrows:
                    arrow.itemconfigure("mark", fill=TEXT if state == "normal" else DISABLED_TEXT)
            if kwargs:
                super().configure(require_redraw=require_redraw, **kwargs)

        config = configure  # pyright: ignore[reportAssignmentType]

    return Stepper()


def value_field(parent, variable, width=420, display=None):
    """A read-only value on a light field (a path, a url, a list), in place of a disabled tk.Entry: it follows variable.

    With display, the field shows display(value) and the whole value on hover; the variable keeps the whole value
    (short_IO_path: a long path no longer widens the INPUT/OUTPUT setup window)."""
    import customtkinter as ctk

    if display is not None:
        field = ctk.CTkLabel(
            parent,
            text="",
            width=width,
            height=28,
            font=font(13),
            text_color=TEXT,
            fg_color=FIELD,
            corner_radius=CORNER,
            anchor="w",
            padx=10,
        )
        tip = Tooltip(field, "")
        setattr(field, "hover_extra", "")  # noqa: B010 (more to say on hover: add_field_hover)

        def show(*_):
            value = str(variable.get())
            field.configure(text=display(value))
            whole = value if display(value) != value else ""
            tip.text = "\n\n".join(part for part in (whole, getattr(field, "hover_extra")) if part)  # noqa: B009

        setattr(field, "refresh", show)  # noqa: B010
        variable.trace_add("write", show)
        show()
        return field
    return ctk.CTkLabel(
        parent,
        textvariable=variable,
        width=width,
        height=28,
        font=font(13),
        text_color=TEXT,
        fg_color=FIELD,
        corner_radius=CORNER,
        anchor="w",
        padx=10,
    )


def add_field_hover(field, text):
    """More to say on a value_field's hover (with display), under its whole value: the setup window's date notes."""
    setattr(field, "hover_extra", text)  # noqa: B010 (CTkLabel declares no such attribute)
    getattr(field, "refresh")()  # noqa: B009


def entry_width(chars, char_px):
    """A text field's width in pixels for a tk.Entry width in characters: the characters and the field's padding."""
    return max(int(chars), 1) * char_px + 2 * ENTRY_PAD


ENTRY_PAD = 10


def whole_number_text(text):
    """True for what a whole-number field may hold while typing: digits, or nothing yet."""
    return text == "" or text.isdigit()


def digits_only(entry):
    """Typing anything but a digit does nothing in entry (Cora, 10 Dec: a number field took letters, and Run only said
    why it waited)."""
    check = entry.register(whole_number_text)
    entry.configure(validate="key", validatecommand=(check, "%P"))


def text_field(parent, variable, width=20, *, digits=False):
    """A field to type in (a location, keywords, a title), in place of a tk.Entry: rounded and outlined like the menu
    buttons. width counts characters, as a tk.Entry's did. configure(state=...) and config(...) work as they did.
    digits: a whole number only (digits_only)."""
    import customtkinter as ctk

    f = font(13)
    entry = ctk.CTkEntry(
        parent,
        textvariable=variable,
        width=entry_width(width, f.measure("0")),
        height=30,
        font=f,
        fg_color=CARD,
        border_width=1,
        border_color=BUTTON_BORDER,
        text_color=TEXT,
        corner_radius=CORNER,
    )
    configure = entry.configure

    def configure_chars(require_redraw=False, **kwargs):
        if "width" in kwargs:  # a tk.Entry's width, in characters
            kwargs["width"] = entry_width(kwargs["width"], f.measure("0"))
        if kwargs.get("state") == "disabled":
            kwargs.setdefault("text_color", DISABLED_TEXT)
        elif kwargs.get("state") == "normal":
            kwargs.setdefault("text_color", TEXT)
        configure(require_redraw, **kwargs)

    setattr(entry, "configure", configure_chars)  # noqa: B010
    setattr(entry, "config", configure_chars)  # noqa: B010
    if digits:
        digits_only(entry)
    return entry


def combo(parent, values, variable, command=None, *, width=420):
    """A dropdown whose value can also be typed (Language, Embedding model), in place of a ttk.Combobox: a field and
    the same ▾ as every menu button, which lists values. A frame given get, set, bind and configure(values=, state=)
    as a ttk.Combobox had them, so the setup's code keeps working."""
    import tkinter as tk

    import customtkinter as ctk

    frame = ctk.CTkFrame(parent, fg_color=CARD, border_color=BUTTON_BORDER, border_width=1, corner_radius=CORNER)
    entry = ctk.CTkEntry(
        frame,
        textvariable=variable,
        width=width - 40,
        height=26,
        font=font(13),
        fg_color=CARD,
        border_width=0,
        text_color=TEXT,
        corner_radius=CORNER,
    )
    entry.pack(side="left", padx=(5, 0), pady=2)  # inside the frame's rounded border, not over it
    arrow = ctk.CTkButton(
        frame,
        text="",
        width=28,
        height=26,
        font=font(13),
        fg_color="transparent",
        text_color=TEXT,
        hover_color=FIELD,
        corner_radius=CORNER,
    )
    arrow.pack(side="right", padx=(0, 3), pady=1)
    add_chevron(arrow, hover=FIELD)
    menu = tk.Menu(frame, tearoff=0)

    def pick(v):
        variable.set(v)
        if command:
            command(v)

    def fill(new_values):
        menu.delete(0, "end")
        for v in new_values:
            menu.add_command(label=v, command=lambda v=v: pick(v))

    fill(values)
    arrow.configure(command=lambda: menu.tk_popup(frame.winfo_rootx(), frame.winfo_rooty() + frame.winfo_height()))
    frame_configure = frame.configure

    def configure(require_redraw=False, **kwargs):
        if "values" in kwargs:
            fill(kwargs.pop("values"))
        if "state" in kwargs:
            state = kwargs.pop("state")
            entry.configure(state=state)
            arrow.configure(state=state)
        if kwargs:
            frame_configure(require_redraw, **kwargs)

    def set_value(v):
        variable.set(v)

    for name, method in (
        ("configure", configure),
        ("get", variable.get),
        ("set", set_value),
        ("bind", entry.bind),
    ):
        setattr(frame, name, method)
    return frame


def info(parent, text):
    """The ⓘ after a label: its help shows on hover, and stays when the ⓘ is clicked (click again to close)."""
    import customtkinter as ctk

    mark = ctk.CTkLabel(parent, text=INFO_MARK, font=font(14), text_color=MUTED, width=18, cursor="hand2")
    tip = Tooltip(mark, text)
    mark.bind("<Button-1>", lambda e: tip.toggle_pinned())
    return mark


def path_line(parent, caption, path, command=None, tip=""):
    """An INPUT/OUTPUT line: INPUT DIR, the folder's name in bold, where it is, and a ↗ that opens it."""
    import customtkinter as ctk

    line = ctk.CTkFrame(parent, fg_color=FIELD, corner_radius=CORNER)
    label(line, caption, muted=True, size=12).pack(side="left", padx=(10, 8))
    name, where = shorten_path(path) if path else ("(none)", "")
    name_label = label(line, name, bold=True)
    name_label.pack(side="left")
    where_label = label(line, "  in " + where if where else "", muted=True, size=12)
    where_label.pack(side="left")
    setattr(line, "name", name_label)  # noqa: B010 (for a tool to show a new path)
    setattr(line, "where", where_label)  # noqa: B010
    open_button(line, command, tip).pack(side="right", padx=4, pady=2)
    return line


def run_button(parent, command=None):
    """Run: red when enabled, grey when disabled. The grey follows configure(state=...), which the tools call on
    GUI_util.run_button directly (about 80 places), so none of them has to know the colours."""
    import customtkinter as ctk

    class _RunButton(ctk.CTkButton):
        def configure(self, require_redraw=False, **kwargs):
            if "state" in kwargs and "fg_color" not in kwargs:
                kwargs["fg_color"] = RUN_DISABLED if str(kwargs["state"]) == "disabled" else RUN
            if kwargs.get("command"):  # every tool sets its Run here: one progress window for all of them (1.6.62)
                kwargs["command"] = progress_window_util.with_progress_window(kwargs["command"], parent)
            super().configure(require_redraw, **kwargs)

        def config(self, require_redraw=False, **kwargs):  # pyright: ignore[reportIncompatibleMethodOverride] (Tk alias the tools call)
            self.configure(require_redraw, **kwargs)

    return _RunButton(
        parent,
        text="Run",
        width=92,
        height=34,
        font=font(14, "bold"),
        fg_color=RUN,
        hover_color=RUN_HOVER,
        text_color_disabled=RUN_DISABLED_TEXT,
        corner_radius=CORNER,
        command=command,
    )


def set_run_state(run, reason_label, reason):
    """Run enabled when reason is "", else greyed with the reason written beside it."""
    run.configure(state="disabled" if reason else "normal", fg_color=RUN_DISABLED if reason else RUN)
    reason_label.configure(text=reason)


def run_close_bar(parent, run_command=None, close_command=None):
    """Run then Close, with the line that says why Run is disabled to their left. Returns (frame, run, reason)."""
    import customtkinter as ctk

    bar = ctk.CTkFrame(parent, fg_color="transparent")
    reason = ctk.CTkLabel(bar, text="", font=font(12), text_color=TEXT, wraplength=260, justify="right")
    reason.pack(side="left", padx=(0, 12))
    run = run_button(bar, run_command)
    run.pack(side="left", padx=(0, 8))
    button(bar, "Close", close_command, width=92).pack(side="left")
    return bar, run, reason


class Tooltip:
    """Help text beside a widget: shown on hover; pinned open by toggle_pinned() (a click on an ⓘ)."""

    def __init__(self, widget, text, wraplength=380):
        self.widget, self.text, self.wraplength = widget, text, wraplength
        self.tip = None
        self.pinned = False
        widget.bind("<Enter>", self.show, add="+")
        widget.bind("<Leave>", lambda e: None if self.pinned else self.hide(), add="+")

    def show(self, _event=None):
        if self.tip is not None or not self.text:  # nothing to say (an empty file_field)
            return
        import tkinter as tk

        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        w = self.widget
        screen_w, screen_h = w.winfo_screenwidth(), w.winfo_screenheight()
        text = tk.Label(
            self.tip,
            text=self.text,
            justify="left",
            wraplength=self.wraplength,
            background=TIP_BG,
            foreground=TIP_TEXT,
            padx=10,
            pady=7,
        )
        text.pack()
        self.tip.update_idletasks()
        # a help longer than the screen is tall (Sentiment's Algorithm row: 1,278 px on a 956 px screen) lost its top
        # and bottom: it widens first, then scrolls (9 Dec)
        wider, max_h = tooltip_fit(text.winfo_reqheight(), self.wraplength, screen_w, screen_h)
        if wider != self.wraplength:
            text.configure(wraplength=wider)
            self.tip.update_idletasks()
        if max_h and text.winfo_reqheight() > max_h:
            text.pack_forget()
            tk.Label(
                self.tip,
                text="Click the \u24d8 to keep this open, then scroll",
                justify="left",
                background=TIP_BG,
                foreground="#a9abb2",  # muted on the dark tooltip (MUTED is for the white card)
                padx=10,
                pady=4,
            ).pack(fill="x")
            canvas = tk.Canvas(
                self.tip,
                width=text.winfo_reqwidth(),
                height=max_h - 30,
                background=TIP_BG,
                highlightthickness=0,
                borderwidth=0,
            )
            canvas.pack()
            inner = tk.Label(
                canvas,
                text=self.text,
                justify="left",
                wraplength=wider,
                background=TIP_BG,
                foreground=TIP_TEXT,
                padx=10,
                pady=7,
            )
            canvas.create_window(0, 0, window=inner, anchor="nw")
            self.tip.update_idletasks()
            canvas.configure(scrollregion=(0, 0, inner.winfo_reqwidth(), inner.winfo_reqheight()))

            def scroll(event):
                step = -1 if event.delta > 0 else 1
                canvas.yview_scroll(step * (1 if abs(event.delta) < 120 else 3), "units")

            for target in (self.tip, canvas, inner):
                target.bind("<MouseWheel>", scroll)
            text.destroy()
        self.tip.bind("<Button-1>", lambda e: self.unpin())
        self.tip.update_idletasks()
        x, y = clamp_tooltip(
            w.winfo_rootx(),
            w.winfo_rooty() + w.winfo_height() + 6,
            tip_w=self.tip.winfo_reqwidth(),
            tip_h=self.tip.winfo_reqheight(),
            screen_w=screen_w,
            screen_h=screen_h,
            widget_top=w.winfo_rooty(),
        )
        self.tip.wm_geometry(f"+{x}+{y}")

    def hide(self, _event=None):
        if self.tip is not None:
            self.tip.destroy()
            self.tip = None

    def toggle_pinned(self):
        if self.pinned:
            self.unpin()
        else:
            self.pinned = True
            self.show()

    def unpin(self):
        self.pinned = False
        self.hide()


def _open_file(path):
    import IO_files_util

    IO_files_util.openFile(None, path)


def file_field(parent, variable, empty="No file chosen"):
    """The file a tool's own Select… button chose (1.6.58), shown as the INPUT and OUTPUT paths are: its name in
    bold and where it is, as wide as its text, "No file chosen" until there is one. In place of a read-only Tk Entry
    of fixed character width (130 for most csv files), an empty grey bar that also set many windows' width
    (Cora, 8 Dec). Takes configure(state=...)/config(...) and get() as that Entry did, so the tools' code is
    unchanged; Tk-only options (width, colours) are ignored."""
    import customtkinter as ctk

    ignored = ("width", "fg", "bg", "foreground", "background", "font", "relief", "textvariable", "justify")
    ignored += ("readonlybackground", "disabledforeground", "disabledbackground", "highlightthickness")

    class FileField(ctk.CTkFrame):
        def __init__(self):
            super().__init__(parent, fg_color=FIELD, corner_radius=CORNER, height=28)
            self.state = "normal"
            self.name = label(self, "", bold=True)
            self.name.pack(side="left", padx=(10, 0), pady=3)
            self.where = label(self, "", muted=True, size=12)
            self.where.pack(side="left", padx=(0, 10))
            self.tip = Tooltip(self, "")
            # its ↗ after the path, as on the INPUT and OUTPUT lines, only once there is a file to open
            self.opener = open_button(self, lambda: _open_file(variable.get()), "Open this file")

        def configure(self, require_redraw=False, **kwargs):  # pyright: ignore[reportIncompatibleMethodOverride]
            state = kwargs.pop("state", None)
            for k in ignored:
                kwargs.pop(k, None)
            if state is not None:
                self.state = str(state)
                self.refresh()
            if kwargs:
                super().configure(require_redraw, **kwargs)

        config = configure  # pyright: ignore[reportAssignmentType]

        def get(self):
            return variable.get()

        def refresh(self, *_):
            path = str(variable.get()).strip()
            colour = DISABLED_TEXT if self.state == "disabled" and not path else TEXT
            if path:
                name, where = shorten_path(path)
                self.name.configure(
                    text=middle_ellipsis(name, PATH_NAME_CHARS), text_color=colour, font=font(13, "bold")
                )
                self.where.configure(text=("  in " + middle_ellipsis(where, PATH_WHERE_CHARS)) if where else "")
                self.tip.text = path
                if not self.opener.winfo_manager():
                    self.opener.pack(side="left", padx=(0, 6))
            else:
                self.opener.pack_forget()
                self.name.configure(text=empty, text_color=MUTED, font=font(12))
                self.where.configure(text="")
                self.tip.text = ""

    field = FileField()
    variable.trace_add("write", field.refresh)
    field.refresh()
    return field


class PathsBox:
    """The INPUT and OUTPUT lines of a window: for each, its caption, the folder or file name in bold, where it is,
    and a ↗ that opens it (in place of the I/O text box and the four unlabelled ↗ buttons, future-work #3, #19).
    Stacked, or side by side for the windows still laid out by pixel, whose rows are 40 px apart."""

    def __init__(self, parent, side_by_side=False):
        import customtkinter as ctk

        self.frame = ctk.CTkFrame(parent, fg_color="transparent")
        self.side_by_side = side_by_side
        self.lines = []

    def winfo_exists(self):
        return self.frame.winfo_exists()

    def set_lines(self, lines):
        """lines: [(caption, path, open_command, tip)], path "" when it is not set."""
        import customtkinter as ctk

        for line in self.lines:
            line.destroy()
        self.lines = []
        for i, (caption, path, command, tip) in enumerate(lines):
            line = ctk.CTkFrame(self.frame, fg_color=FIELD, corner_radius=CORNER, height=28)
            label(line, caption, muted=True, size=12).pack(side="left", padx=(10, 8))
            if path:
                name, where = shorten_path(path)
                label(line, middle_ellipsis(name, PATH_NAME_CHARS), bold=True).pack(side="left")
                if where:
                    label(line, "  in " + middle_ellipsis(where, PATH_WHERE_CHARS), muted=True, size=12).pack(
                        side="left"
                    )
                open_button(line, command, tip).pack(side="right", padx=(8, 3), pady=1)
                Tooltip(line, path)
            else:
                label(line, "not set: use Setup input/output configuration", muted=True, size=12).pack(
                    side="left", padx=(0, 10)
                )
            self.lines.append(line)
        self.arrange(self.side_by_side)

    def arrange(self, side_by_side):
        """Lay the lines out side by side or stacked (each stacked line as wide as the longer)."""
        self.side_by_side = side_by_side
        for i, line in enumerate(self.lines):
            if side_by_side:
                line.grid(row=0, column=i, sticky="w", padx=(0 if i == 0 else 8, 0), pady=0)
            else:
                line.grid(row=i, column=0, sticky="ew", padx=0, pady=(0 if i == 0 else 3, 0))

    def width(self, side_by_side):
        """The width the lines need laid out that way, without laying them out."""
        widths = [line.winfo_reqwidth() for line in self.lines]
        if not widths:
            return 0
        return sum(widths) + 8 * (len(widths) - 1) if side_by_side else max(widths)


# Popups the NLP Suite draws itself (1.6.62): the timed messages and reminders, the sliders, the download window and
# the small windows that ask for a value, in the tools' look. A change of look only: each keeps its words, its answers
# and the order of its buttons. Not tkinter.messagebox (the system's own dialogs). The progress window
# (progress_window.py) is drawn the same way.
POPUP_TEXT_WIDTH = 520  # where a popup's text wraps
POPUP_BUTTON_HEIGHT = 34  # as GUI_util's Close
POPUP_BUTTON_WIDTH = 92


def popup(parent=None, title="NLP Suite"):
    """A tk.Toplevel on the window colour, its content to go in its .body, inside the tools' margin."""
    import tkinter as tk

    top = tk.Toplevel(parent) if parent is not None else tk.Toplevel()
    init()
    top.title(title)
    top.configure(background=WINDOW_BG)
    body = tk.Frame(top, background=WINDOW_BG)
    body.pack(fill="both", expand=True, padx=PAD, pady=PAD)
    setattr(top, "body", body)  # noqa: B010 (tk.Toplevel declares no such attribute)
    return top


def popup_text(parent, text, *, width=POPUP_TEXT_WIDTH, muted=False, bold=False, size=13):
    """A popup's text, wrapped at width, left-aligned; pack or grid it."""
    import customtkinter as ctk

    return ctk.CTkLabel(
        parent,
        text=text,
        font=font(size, "bold" if bold else "normal"),
        text_color=MUTED if muted else TEXT,
        anchor="w",
        justify="left",
        wraplength=width,
    )


def popup_buttons(parent, buttons, *, side: Literal["left", "right"] = "right"):
    """A row of the tools' outlined buttons, left to right in the order given as (text, command); returns the row
    (a frame to pack or grid) and the buttons. side: where they sit in the row."""
    import tkinter as tk

    row = tk.Frame(parent, background=WINDOW_BG)
    made = []
    holder = tk.Frame(row, background=WINDOW_BG)
    holder.pack(side=side)
    for i, (text, command) in enumerate(buttons):
        b = button(holder, text, command=command, width=POPUP_BUTTON_WIDTH)
        b.configure(height=POPUP_BUTTON_HEIGHT, font=font(14))
        b.pack(side="left", padx=(0 if i == 0 else 10, 0))
        made.append(b)
    return row, made


def popup_entry(parent, width=360):
    """A popup's text field, as the tools' fields look."""
    import customtkinter as ctk

    return ctk.CTkEntry(
        parent,
        width=width,
        height=30,
        font=font(13),
        text_color=TEXT,
        fg_color=CARD,
        border_color=BUTTON_BORDER,
        border_width=1,
        corner_radius=CORNER,
    )
