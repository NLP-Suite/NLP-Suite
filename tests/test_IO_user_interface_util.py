"""Outputs a run could not make are reported once, in a window, with the reason.

charts_util's all-charts function printed "WARNING: Bar chart for X: ..." to the console and went on: the user
saw fewer charts and no reason. It now collects the failures and shows them together.
"""

import importlib.util
import os
from unittest import mock

import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture
def ui(monkeypatch):
    spec = importlib.util.spec_from_file_location(
        "IO_user_interface_util_real", os.path.join(_SRC, "IO_user_interface_util.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "mb", mock.MagicMock())
    return module


def test_one_window_lists_every_failure(ui):
    ui.report_not_produced("Charts not made", [("Bar chart for Verb", "KeyError: 'Verb'"), ("Heatmap", "empty table")])
    assert ui.mb.showwarning.call_count == 1
    msg = ui.mb.showwarning.call_args.kwargs["message"]
    assert "Bar chart for Verb" in msg and "KeyError" in msg and "Heatmap" in msg and "empty table" in msg
    assert ui.mb.showwarning.call_args.kwargs["title"] == "Charts not made"


def test_nothing_when_nothing_failed(ui):
    ui.report_not_produced("Charts not made", [])
    assert ui.mb.showwarning.call_count == 0


def test_a_long_list_is_cut(ui):
    ui.report_not_produced("Charts not made", [(f"Bar chart for c{i}", "boom") for i in range(30)])
    msg = ui.mb.showwarning.call_args.kwargs["message"]
    assert "c0" in msg and "c29" not in msg and "and 20 more" in msg
