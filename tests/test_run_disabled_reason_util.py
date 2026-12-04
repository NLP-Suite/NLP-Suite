"""What a click on a disabled RUN says: the missing I/O items, the input problem, or that no option is chosen."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import run_disabled_reason_util as r  # noqa: E402


def test_missing_io_items_are_listed():
    msg = r.reason("Input txt filename with path\nOutput files directory\n", "")
    assert "Input txt filename with path" in msg and "Output files directory" in msg
    assert "I/O" in msg


def test_an_input_problem_is_said():
    msg = r.reason("", "The script 'x_main.py' requires a csv FILE in INPUT.\n\nBut the input file is a txt file.\n\n")
    assert "requires a csv FILE in INPUT" in msg and msg.endswith(".")


def test_otherwise_choose_an_option():
    msg = r.reason("", "")
    assert "option" in msg


def test_missing_io_comes_first():
    msg = r.reason("Output files directory\n", "requires a csv FILE")
    assert msg.index("Output files directory") < msg.index("requires a csv FILE")


def test_file_or_directory_is_one_item():
    msg = r.reason("Input filename with path\nInput files directory\nOutput files directory\n", "")
    assert "Input filename with path, or Input files directory" in msg
    assert msg.count("\n    ") == 2


def test_it_names_the_button():
    assert "Setup INPUT/OUTPUT configuration button" in r.reason("Output files directory\n", "")


def test_short_line_for_missing_io():
    line = r.short("Input files directory\nOutput files directory\n", "")
    assert line == (
        "RUN is disabled: set the Input files directory; Output files directory (Setup INPUT/OUTPUT configuration)."
    )


def test_short_line_for_an_input_problem():
    line = r.short("", "The script 'x_main.py' requires a csv FILE in INPUT.\n\nBut the input file is a txt file.\n\n")
    assert line == "RUN is disabled: this tool requires a csv FILE in INPUT."


def test_short_line_otherwise():
    assert r.short("", "") == "RUN is disabled until you choose an option above."
