"""The old fixed layout moves left as the grid layout does (Cora, 4 Dec), without changing relative positions.

GUI_IO_util builds Tk at import (stubbed in conftest), so the function and its constants are read from the source."""

import ast
import os

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "GUI_IO_util.py")
_NAMES = {"legacy_x", "help_button_x_coordinate", "labels_x_coordinate", "_GRID_LEFT_MARGIN", "_HELP_COLUMN_WIDTH"}


def _g():
    source = open(_SRC, encoding="utf-8").read()
    ns = {}
    for node in ast.parse(source).body:
        targets = [t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)]
        if getattr(node, "name", None) in _NAMES or any(t in _NAMES for t in targets):
            exec(ast.get_source_segment(source, node), ns)
    return ns


def test_legacy_x_shifts_left_and_keeps_the_content_s_spacing():
    g = _g()
    x, help_x, labels_x = g["legacy_x"], g["help_button_x_coordinate"], g["labels_x_coordinate"]
    assert x(help_x) == g["_GRID_LEFT_MARGIN"]
    assert x(labels_x) - x(help_x) == g["_HELP_COLUMN_WIDTH"]
    assert x(700) - x(400) == 300  # right of the ⓘ, every x moves by the same amount
    assert x(0) >= 0
