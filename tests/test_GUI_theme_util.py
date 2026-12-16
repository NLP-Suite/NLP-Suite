"""GUI_theme_util: the CTk look Cora chose on 7 Dec (familiar layout, red on Run only), before any window uses it."""

import importlib.util
import os
import sys

import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
spec = importlib.util.spec_from_file_location("GUI_theme_util_real", os.path.join(_SRC, "GUI_theme_util.py"))
assert spec is not None and spec.loader is not None
theme = importlib.util.module_from_spec(spec)
spec.loader.exec_module(theme)


def test_contrast_ratio_matches_wcag():
    # plain comparisons: pytest.approx needs the real numpy, which conftest stubs
    assert abs(theme.contrast_ratio("#000000", "#ffffff") - 21) < 1e-9
    assert abs(theme.contrast_ratio("#ffffff", "#ffffff") - 1) < 1e-9
    assert abs(theme.contrast_ratio("#777777", "#ffffff") - 4.48) < 0.01


@pytest.mark.parametrize(
    "text, surface",
    [
        ("TEXT", "CARD"),
        ("TEXT", "WINDOW_BG"),
        ("TEXT", "FIELD"),
        ("MUTED", "CARD"),
        ("MUTED", "WINDOW_BG"),
        ("MUTED", "FIELD"),
        ("TIP_TEXT", "TIP_BG"),
    ],
)
def test_text_is_readable_where_it_sits(text, surface):
    assert theme.contrast_ratio(getattr(theme, text), getattr(theme, surface)) >= 4.5  # WCAG AA, normal text


def test_run_is_the_only_red_and_reads_white():
    assert theme.contrast_ratio("#ffffff", theme.RUN) >= 4.5
    assert theme.contrast_ratio("#ffffff", theme.RUN_HOVER) >= 4.5
    reds = [n for n, v in vars(theme).items() if isinstance(v, str) and v.startswith("#") and _is_red(v)]
    assert sorted(reds) == ["RUN", "RUN_HOVER"]
    assert theme.contrast_ratio(theme.ACCENT, theme.CARD) >= 3  # a tick must show on the card (WCAG 1.4.11)


def _is_red(hex_colour):
    r, g, b = (int(hex_colour[i : i + 2], 16) for i in (1, 3, 5))
    return r > 120 and r > 2 * max(g, b)


def _tip(widget_top):
    return dict(tip_w=300, tip_h=80, screen_w=1440, screen_h=900, widget_top=widget_top)


def test_menu_text_and_tooltip_placement():
    assert theme.menu_text("Excel") == "Excel"  # the chevron is drawn after it, not written
    # room below: where asked; off the right edge: pulled back; no room below: above the widget
    assert theme.clamp_tooltip(100, 200, **_tip(170)) == (100, 200)
    assert theme.clamp_tooltip(1300, 200, **_tip(170)) == (1132, 200)
    assert theme.clamp_tooltip(100, 860, **_tip(830)) == (100, 744)


def test_paths_are_shown_as_folder_and_place():
    home = os.path.join(os.sep, "Users", "jane")
    assert theme.shorten_path(os.path.join(home, "Documents", "corpus"), home) == (
        "corpus",
        os.path.join("~", "Documents"),
    )
    assert theme.shorten_path(os.path.join(os.sep, "data", "corpus"), home) == ("corpus", os.path.join(os.sep, "data"))


def test_a_long_path_does_not_widen_the_window():
    # the I/O row: folder name and place each cut in the middle (1.6.58, Cora 10 Dec: "ellipses")
    name = "Fall 2026 newspaper corpus, cleaned and deduplicated"
    assert len(theme.middle_ellipsis(name, theme.PATH_NAME_CHARS)) == theme.PATH_NAME_CHARS
    assert theme.middle_ellipsis("corpus_txt", theme.PATH_NAME_CHARS) == "corpus_txt"
    assert theme.PATH_NAME_CHARS <= 24 and theme.PATH_WHERE_CHARS <= 32
    # the INPUT/OUTPUT setup window: the path shortened, its date settings kept whole
    long = "/Users/you/Documents/school/QTM 446/final project/data/newspaperArticles"
    shown = theme.short_IO_path(long + "  (Date: mm-dd-yyyy, _, 4)")
    assert shown.endswith("newspaperArticles  (Date: mm-dd-yyyy, _, 4)") and "\u2026" in shown
    assert len(shown) == theme.SETUP_PATH_CHARS + len("  (Date: mm-dd-yyyy, _, 4)")
    assert theme.short_IO_path("/Users/you/NLP_output") == "/Users/you/NLP_output"
    assert theme.short_IO_path("") == ""


def test_no_customtkinter_or_tk_root_at_import():
    assert "customtkinter" not in vars(theme)


def _real_tk():
    if sys.platform.startswith("linux") and not os.environ.get("DISPLAY"):
        pytest.skip("no display")
    if "customtkinter" in sys.modules and not isinstance(sys.modules["customtkinter"], type(sys)):
        pytest.skip("customtkinter is stubbed in this run")
    try:
        import customtkinter  # noqa: F401
    except ImportError:
        pytest.skip("customtkinter not installed")
    import tkinter as tk

    try:
        return tk.Tk()
    except tk.TclError as e:
        pytest.skip(f"no Tk: {e}")


def test_every_widget_builds_and_run_says_why_it_is_disabled():
    root = _real_tk()
    try:
        import tkinter as tk

        c = theme.card(root)
        c.pack()
        var = tk.StringVar(value="Excel")
        menu = theme.menu_button(c.body, ["Excel", "Plotly", None, "No charts"], var)
        var.set("Plotly")  # set by a tool's own code: the button follows
        assert menu.cget("text") == "Plotly"
        menu.menu.invoke(1)
        assert var.get() == "Plotly"
        menu.set_values(["Bar chart", None, "Pie chart"])
        assert menu.menu.index("end") == 2 and menu.menu.entrycget(0, "label") == "Bar chart"
        menu.menu.invoke(2)
        assert var.get() == "Pie chart" and menu.cget("text") == "Pie chart"
        box = theme.checkbox(c.body, "Open output files")
        box.select()
        assert box.var.get() == 1
        tip = theme.Tooltip(theme.info(c.body, "help"), "help")
        tip.toggle_pinned()
        assert tip.pinned and tip.tip is not None
        tip.toggle_pinned()
        assert not tip.pinned and tip.tip is None
        theme.path_line(c.body, "INPUT DIR", os.path.expanduser(os.path.join("~", "corpus")))
        bar, run, reason = theme.run_close_bar(root)
        theme.set_run_state(run, reason, "Set the Input files directory")
        assert run.cget("state") == "disabled" and reason.cget("text") == "Set the Input files directory"
        theme.set_run_state(run, reason, "")
        assert run.cget("state") == "normal" and run.cget("fg_color") == theme.RUN
        root.update_idletasks()
    finally:
        root.destroy()


def test_a_menu_widens_to_a_longer_value_set_by_code():
    # Tcl runs a variable's newest trace first: the width was measured before the text changed, so a longer
    # value was clipped under the chevron (Word2Vec's "Do not plot word vectors", 1.6.58)
    root = _real_tk()
    try:
        import tkinter as tk

        var = tk.StringVar(value="Plot")
        menu = theme.menu_button(root, ["Plot", "Do not plot word vectors"], var)
        var.set("Do not plot word vectors")
        assert menu.cget("width") == menu.cget("font").measure("Do not plot word vectors") + 40
    finally:
        root.destroy()


def test_the_paths_lay_out_side_by_side_or_stacked():
    root = _real_tk()
    try:
        box = theme.PathsBox(root, side_by_side=True)
        box.frame.pack()
        home = os.path.expanduser("~")
        box.set_lines([("INPUT DIR", os.path.join(home, "corpus"), None, ""), ("OUTPUT DIR", home, None, "")])
        root.update_idletasks()
        assert {int(line.grid_info()["row"]) for line in box.lines} == {0}
        assert box.width(True) > box.width(False) > 0  # side by side needs both widths, stacked the longer
        box.arrange(False)
        assert [int(line.grid_info()["row"]) for line in box.lines] == [0, 1] and not box.side_by_side
    finally:
        root.destroy()


# the menu of ticks (1.6.58): one menu in place of a menu, +, Reset and Show; run() reads the same list as before
SWITCH = {"Case insensitive": "Case sensitive (default)"}


def test_ticked_options_make_the_list_run_reads():
    chosen = theme.tick_list(
        ["Case insensitive", "Lemmatize", "Hapax"], {"Lemmatize"}, SWITCH, kept=["Exact match (default)"]
    )
    # a switch left off stands for its default; entries no tick shows are kept, first
    assert chosen == ["Exact match (default)", "Case sensitive (default)", "Lemmatize"]
    chosen = theme.tick_list(["Case insensitive", "Lemmatize"], {"Case insensitive"}, SWITCH, kept=[])
    assert chosen == ["Case insensitive"]


def test_ticks_read_back_from_the_list():
    ticked = theme.ticked_in(["Case insensitive", "Lemmatize"], ["Case sensitive (default)", "Lemmatize", "Other"])
    assert ticked == {"Lemmatize"}


def test_the_label_names_what_is_ticked():
    assert theme.tick_summary([]) == "None ticked"
    assert theme.tick_summary(["Lemmatize"]) == "Lemmatize"
    # parentheses dropped; past two names, a count
    assert (
        theme.tick_summary(["Exclude punctuation (word N-grams only)", "Lemmatize"]) == "Exclude punctuation, Lemmatize"
    )
    assert theme.tick_summary(["A", "B", "C", "D"]) == "A, B +2 more"


def test_the_label_with_nothing_ticked_can_say_defaults():
    assert theme.tick_summary([], empty="Defaults") == "Defaults"


def test_a_stepper_steps_within_its_bounds():
    assert theme.step_value("2", 1) == 3
    assert theme.step_value("0", -1) == 0  # never below low
    assert theme.step_value("5", 1, high=5) == 5
    assert theme.step_value("abc", 1) == 1  # not a number counts as low


def test_tooltip_fit_widens_then_scrolls_a_help_taller_than_the_screen():
    """Sentiment's Algorithm help was 1,278 px tall on a 956 px screen: its top and bottom were cut off (9 Dec)."""
    assert theme.tooltip_fit(500, 380, 1470, 956) == (380, 0)  # fits: unchanged
    assert theme.tooltip_fit(1278, 380, 1470, 956) == (760, 940)  # wider, and at most the screen less margins
    assert theme.tooltip_fit(1278, 380, 600, 700) == (564, 684)  # a narrow screen: as wide as it allows


def test_a_text_field_is_as_wide_as_its_characters_plus_padding():
    assert theme.entry_width(30, 8) == 30 * 8 + 2 * theme.ENTRY_PAD
    assert theme.entry_width(0, 8) == 8 + 2 * theme.ENTRY_PAD  # never zero wide


def test_a_whole_number_field_takes_digits_only():
    # a number field took letters, and only Run said why it waited (Cora, 10 Dec)
    assert theme.whole_number_text("") and theme.whole_number_text("250")
    assert not any(theme.whole_number_text(text) for text in ("25a", "-1", "2.5"))
    root = _real_tk()
    try:
        import tkinter as tk

        var = tk.StringVar()
        field = theme.text_field(root, var, 8, digits=True)
        field.insert("end", "12")
        field.insert("end", "x")
        assert var.get() == "12"
        steps = tk.IntVar(value=3)
        stepper = theme.stepper(root, steps, low=1)
        stepper.entry.insert("end", "k")
        assert stepper.entry.get() == "3"
    finally:
        root.destroy()


def test_all_ticks_every_option_of_a_tick_menu():
    root = _real_tk()
    try:
        chosen = []
        menu = theme.tick_menu(root, ["A", "B", "C"], chosen, defaults=[])
        menu.invoke()  # opens the popup
        root.update_idletasks()
        popup = [w for w in menu.winfo_children() if w.winfo_class() == "Toplevel"][0]
        buttons = [w for w in popup.winfo_children()[0].winfo_children()[-1].winfo_children()]
        next(b for b in buttons if b.cget("text") == "All").invoke()
        assert chosen == ["A", "B", "C"]
    finally:
        root.destroy()
