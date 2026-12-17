"""NLP_SILENT also covers the timed alerts ("Started running ...") and the Yes/No reminders.

They go through GUI_IO_util.message_box_widget, which opened a window and waited out its countdown even in
silent mode, so a headless sweep showed a popup at every RUN and paused for it.
"""

import importlib.util
import os
from unittest import mock

import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture(scope="module")
def gui_io():
    pytest.importorskip("tkinter")
    # conftest replaces GUI_IO_util with a stub; load the real file under another name
    spec = importlib.util.spec_from_file_location("GUI_IO_util_real", os.path.join(_SRC, "GUI_IO_util.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("button_type", ["OK", "Yes-No", "Yes-No-Cancel"])
def test_silent_mode_prints_and_opens_no_window(gui_io, monkeypatch, capsys, button_type):
    monkeypatch.setenv("NLP_SILENT", "1")
    with mock.patch.object(gui_io.tk, "Toplevel", side_effect=AssertionError("opened a window")):
        answer = gui_io.message_box_widget(None, "Analysis start", "Started running X at 9:30.", button_type, 2000)
    assert answer == ""  # what a timeout answers: a reminder keeps its status
    assert "Started running X" in capsys.readouterr().out


def test_without_silent_mode_the_window_still_opens(gui_io, monkeypatch):
    monkeypatch.delenv("NLP_SILENT", raising=False)
    with mock.patch.object(gui_io.tk, "Toplevel", side_effect=RuntimeError("window")), pytest.raises(RuntimeError):
        gui_io.message_box_widget(None, "Analysis start", "Started running X.", "OK", 2000)


# --- the ⓘ fits a plain button's height; a gap after a button (future-work, UI overhaul #20) ---------------


def test_help_mark_keeps_the_mac_size_when_it_fits(gui_io):
    assert gui_io.help_mark_pixel_size(30, lambda px: px + 4) == 24


def test_help_mark_shrinks_to_a_short_windows_button(gui_io):
    # a 26 px button, a font whose line is 1.2 times its size: 21 px fits (25.2), 22 does not (26.4)
    assert gui_io.help_mark_pixel_size(26, lambda px: round(px * 1.2, 1)) == 21


def test_help_mark_never_below_the_smallest_size(gui_io):
    assert gui_io.help_mark_pixel_size(5, lambda px: px) == 10


def test_clear_x_leaves_the_gap(gui_io):
    assert gui_io.clear_x(560, 95) == 560 + 95 + gui_io.BUTTON_GAP
    assert gui_io.clear_x(560, 95, gap=0) == 655


# --- Watch videos only in a tool that has videos (future-work, UI overhaul #5, #17) --------------------------


def test_no_videos_means_no_widget(gui_io):
    assert not gui_io.has_videos({"No videos available": ""}, "No videos available")
    assert not gui_io.has_videos({}, [])


def test_one_or_more_videos(gui_io):
    assert gui_io.has_videos({"Setup": "https://example.org/v"}, "Setup")
    assert gui_io.has_videos({"A": "u", "B": "v"}, ["A", "B"])


# --- the Data tools menu opens GUIs; the chart list only chooses (future-work, UI overhaul #18) --------------


def test_data_tools_menu_leaves_out_the_gui_itself(gui_io):
    guis = [gui for _, gui in gui_io.data_tools_entries("wordclouds_main.py") if gui]
    assert "wordclouds_main.py" not in guis
    assert {"GIS_main.py", "data_visualization_main.py", "sample_corpus_main.py"} <= set(guis)


def test_data_tools_menu_has_a_separator_before_maps_and_wordclouds(gui_io):
    labels = [label for label, _ in gui_io.data_tools_entries("NER_main.py")]
    assert labels.index(None) == labels.index("Geographic maps") - 1


# --- sliders give values on their step, as tk.Scale did (future-work, UI overhaul #15) -----------------------


def test_whole_steps_give_whole_numbers(gui_io):
    assert gui_io.snap_to_step(4.4, 1, 1) == 4
    assert isinstance(gui_io.snap_to_step(4.6, 1, 1), int)
    assert gui_io.snap_to_step(61499.0, 40000, 1000) == 61000


def test_tenth_steps(gui_io):
    assert gui_io.snap_to_step(0.5300001, 0.0, 0.1) == 0.5
    assert gui_io.snap_to_step(0.96, 0.0, 0.1) == 1.0


# An ⓘ only where its help says more than the row's own labels (1.6.58, Cora, 8 Dec)


def test_a_help_that_repeats_its_label_adds_nothing(gui_io):
    assert not gui_io.help_adds(
        "Please, tick the checkbox if you wish to open output files." + gui_io.msg_Esc, "Open output files"
    )


def test_a_help_that_explains_adds(gui_io):
    help_text = (
        "Please, tick the checkbox if you wish to compute N-grams.\n\nN-grams frequencies are exported by "
        "document and by corpus in all case-sensitive variations."
    )
    assert gui_io.help_adds(help_text, "Compute N-grams")


def test_word_forms_count_as_shown(gui_io):
    assert not gui_io.help_adds("Please, tick to compute the computed counts.", "Computes counts")


def test_row_help_puts_the_mark_on_the_widgets_row(gui_io, monkeypatch):
    # the ⓘ goes with its row (batch 2 review question 8): placed at the row the widget is placed on
    marks, placed = [], []
    monkeypatch.setattr(
        gui_io, "place_help_button", lambda w, x, row, title, text: marks.append((row, text)) or row + 1
    )
    monkeypatch.setattr(gui_io, "_place_widget", lambda w, x, row, widget, **settings: placed.append(row) or row + 1)
    assert gui_io.placeWidget(None, 10, 4, "tick", row_help="What the tick does") == 5
    assert gui_io.placeWidget(None, 10, 5, "menu") == 6
    assert marks == [(4, "What the tick does")] and placed == [4, 5]


def test_an_help_mark_alone_on_its_row_is_an_orphan(gui_io, monkeypatch):
    class W:
        def __init__(self, help_text=None):
            self.help_text = help_text

    rows = {5: [(50, W("help")), (90, W())], 6: [(50, W("help"))], 7: [(90, W())]}
    monkeypatch.setattr(gui_io, "_grid_placements", rows)
    assert gui_io.orphan_help_rows() == [6]


def test_a_window_with_row_help_has_no_help_buttons():
    """A window gives each row its ⓘ with placeWidget(row_help=...) or with help_buttons, never both: help_buttons
    places marks by row order, so beside row_help it would put a second ⓘ on some rows and shift the rest."""
    src = os.path.join(os.path.dirname(__file__), "..", "src")
    both = []
    for name in sorted(os.listdir(src)):
        if name.endswith("_main.py"):
            with open(os.path.join(src, name), encoding="utf-8") as f:
                text = f.read()
            if "row_help=" in text and "def help_buttons(" in text:
                both.append(name)
    assert both == []


def test_required_column_widths_charges_a_span_to_its_last_column(gui_io):
    """The freeze pass's widths (batch 4, Q7): a widget's surplus over the columns it spans goes to its last
    column, so an indented row's column, not the margin or the ⓘ column, takes the wide rows' width."""
    # margin, ⓘ, x=120 (gap 14), x=140, filler: rows at x=120 span 2-3 and need 545; the bottom bar spans 0-4
    widths = gui_io.required_column_widths([18, 26, 14, 0, 0], [(2, 2, 545), (3, 1, 250), (0, 5, 574)])
    assert widths == [18, 26, 14, 531, 0]
    # a row ending in a column that already has room adds nothing
    assert gui_io.required_column_widths([10, 100], [(0, 2, 50)]) == [10, 100]


def test_pad_total_reads_grid_info_padding(gui_io):
    assert gui_io._pad_total(None) == 0
    assert gui_io._pad_total("4") == 8  # one number pads both sides
    assert gui_io._pad_total("0 12") == 12
    assert gui_io._pad_total((3, 5)) == 8


def test_a_hubs_buttons_are_as_wide_as_its_widest_label(gui_io):
    width = gui_io.hub_button_width(["Topic modeling", "Word embeddings"], len)
    assert width == len("Word embeddings") + gui_io.HUB_BUTTON_PAD
    assert gui_io.hub_button_width([], len) == gui_io.HUB_BUTTON_PAD


_PACKED_ROW_CHECK = """
import importlib.util, os, sys, tkinter as tk
from unittest import mock
sys.modules["IO_libraries_util"] = mock.MagicMock()  # installs packages at import: not wanted here
sys.path.insert(0, os.path.dirname(sys.argv[1]))
spec = importlib.util.spec_from_file_location("GUI_IO_util_real", sys.argv[1])
gui_io = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gui_io)
try:
    root = tk.Tk()
except tk.TclError:
    print("NO TK")
    sys.exit(0)
root.withdraw()
row = tk.Frame(root)
row.grid(row=0, column=0)
tick, label, menu = (tk.Label(row, text=t) for t in ("tick", "Scope", "menu"))
for w in (tick, label, menu):
    w.pack(side="left", padx=(0, 16))
gui_io._grid_done[0] = True
gui_io._apply_shown(lambda: False, (label, menu))
assert row.pack_slaves() == [tick], row.pack_slaves()
gui_io._apply_shown(lambda: True, (label, menu))
assert row.pack_slaves() == [tick, label, menu]  # back in their places, not after the others
assert [int(str(p)) for p in str(menu.pack_info()["padx"]).strip("()").replace(",", " ").split()] == [0, 16]  # with their pack options
gui_io._apply_shown(lambda: False, (tick, label, menu))
assert not row.winfo_manager()  # a row with nothing shown leaves the grid: it takes no room
gui_io._apply_shown(lambda: True, (tick, label, menu))
assert row.winfo_manager() == "grid"
print("OK")
"""


def test_show_when_hides_a_widget_packed_in_a_row_and_shows_it_in_its_place():
    # show_when hid only gridded widgets: one packed in a row frame (GIS distance's Scope) stayed shown (10 Dec).
    # In a process of its own: a Tk root made here and destroyed upsets the Tk tests that run later
    import subprocess
    import sys

    pytest.importorskip("tkinter")
    result = subprocess.run(
        [sys.executable, "-c", _PACKED_ROW_CHECK, os.path.join(_SRC, "GUI_IO_util.py")],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if "NO TK" in result.stdout:
        pytest.skip("no Tk")
    assert result.returncode == 0 and "OK" in result.stdout, result.stderr[-2000:]


_STATUS_ROOM_CHECK = """
import importlib.util, os, sys, tkinter as tk
from unittest import mock
sys.modules["IO_libraries_util"] = mock.MagicMock()
sys.path.insert(0, os.path.dirname(sys.argv[1]))
spec = importlib.util.spec_from_file_location("GUI_IO_util_real", sys.argv[1])
gui_io = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gui_io)
try:
    root = tk.Tk()
except tk.TclError:
    print("NO TK")
    sys.exit(0)
root.withdraw()  # as GUI_util builds a window: hidden until it is laid out
root.geometry("900x100")
footer = tk.Frame(root)
footer.pack(fill="x")
left = tk.Frame(footer, width=400, height=30)
left.pack(side="left")
corner = tk.Frame(root, width=200, height=30)  # Run and Close: the window's child, packed in the footer
corner.pack(in_=footer, side="right")
status = tk.Label(root, text="RUN is disabled: set the INPUT folder (Setup input/output configuration).")
status.place(in_=corner, relx=0.0, rely=0.5, anchor="e", x=-gui_io.BUTTON_GAP)
gui_io.fit_left_of(status, footer, corner)  # as GUI_util does it: before the window is shown
root.deiconify()
for _ in range(20):
    root.update()
gap = 2 * gui_io.BUTTON_GAP
# the footer is 900 wide: its buttons end at 400, Run and Close start at 700
assert (left.winfo_width(), corner.winfo_x()) == (400, 700), (left.winfo_width(), corner.winfo_x())
assert int(status.cget("wraplength")) == 700 - 400 - gap, status.cget("wraplength")
print("OK")
"""


def test_the_run_status_line_keeps_clear_of_the_footer_buttons_before_the_window_is_shown():
    # The line's room was measured only among footer widgets already on screen: measured as the window first
    # appeared, there were none, so it took the full 360 px and ran over Setup until its next refresh half a second
    # later (SVO on Windows, 10 Dec)
    import subprocess
    import sys

    pytest.importorskip("tkinter")
    result = subprocess.run(
        [sys.executable, "-c", _STATUS_ROOM_CHECK, os.path.join(_SRC, "GUI_IO_util.py")],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if "NO TK" in result.stdout:
        pytest.skip("no Tk")
    assert result.returncode == 0 and "OK" in result.stdout, result.stderr[-2000:]


# --- Shape of stories takes its sliders' recommended values without showing them (#580, 1.6.62) ----------


def test_slider_preset_is_what_accepting_the_preset_slider_gave(gui_io):
    assert gui_io.slider_preset(5, 1, 9) == 5
    assert isinstance(gui_io.slider_preset(7.0, 1, 9), int)  # numpy's whole numbers come back as int too
    assert gui_io.slider_preset(0, 1, 10) == 1  # a recommended 0 clusters: the slider stopped at 1
    assert gui_io.slider_preset(12, 1, 10) == 10
    assert gui_io.slider_preset(4.6, 1, 10) == 5


def test_shape_of_stories_asks_only_when_the_tick_says_so():
    import ast

    path = os.path.join(_SRC, "shape_of_stories_main.py")
    tree = ast.parse(open(path, encoding="utf-8").read())
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "ask_setting"]
    assert len(calls) == 3 and all(ast.unparse(c.args[0]) == "choose" for c in calls)
    assert "slider_widget" not in ast.unparse(tree).split("def ask_setting")[0]


# ---- 1.6.62: the popups in the tools' look keep their buttons, their order and their answers ---------------------


def test_message_box_buttons_keep_their_order_and_answers(gui_io):
    assert gui_io.message_box_buttons("OK") == [("OK", "OK")]
    assert gui_io.message_box_buttons("Yes-No") == [("Yes", "Yes"), ("No", "No")]
    assert gui_io.message_box_buttons("Yes-No-Cancel") == [("Yes", "Yes"), ("No", "No"), ("Cancel", "Cancel")]


def test_message_box_countdown_is_the_timeout_given(gui_io):
    assert gui_io.message_box_seconds("OK", 3000) == 3
    assert gui_io.message_box_seconds("OK", 200) == 1  # a message shows for at least a second
    assert gui_io.message_box_seconds("Yes-No", 10500) == 10


def test_the_popups_are_drawn_by_the_shared_helper():
    """The timed messages and reminders, the slider, the value and menu popups (GUI_IO_util), the paste window
    (GUI_util), the file picker (IO_files_util) and the download window (IO_internet_util) use GUI_theme_util.popup
    and its buttons, not a bare tk.Toplevel or tk.Button."""
    import ast

    wanted = {
        "GUI_IO_util.py": ["message_box_widget", "slider_widget", "enter_value_widget", "dropdown_menu_widget2"],
        "GUI_util.py": ["open_paste_text_popup"],
        "IO_files_util.py": ["select_path_from_list"],
        "IO_internet_util.py": ["download_box"],
    }
    for filename, names in wanted.items():
        tree = ast.parse(open(os.path.join(_SRC, filename), encoding="utf-8-sig").read())
        functions = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
        for name in names:
            source = ast.unparse(functions[name])
            assert "theme.popup(" in source, (filename, name)
            assert "Toplevel(" not in source and "tk.Button(" not in source and "tk.Tk(" not in source, (filename, name)
    download = ast.unparse(
        next(n for n in ast.walk(ast.parse(open(os.path.join(_SRC, "IO_internet_util.py"), encoding="utf-8").read()))
             if isinstance(n, ast.FunctionDef) and n.name == "download_box")
    )  # fmt: skip
    assert "lift" not in download and "focus_force" not in download  # #1725: raising it crashed the Mac
