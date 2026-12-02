"""OK alerts no longer hold up the analysis (docs/future-work.md §6.4).

GUI_IO_util.message_box_widget waited until its popup closed, and its countdown ran timeout/500 seconds
(timeout/1500 for "Started/Finished running"): a "2000 ms" alert held a RUN for 4 s. An OK alert now returns at
once and closes after timeout; Yes/No questions still wait. Needs a display (skipped on CI).
"""

import importlib.util
import os
import sys
import time
import tkinter as tk
from unittest import mock

import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture
def gui_io(monkeypatch):
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"no display: {exc}")
    root.withdraw()
    monkeypatch.delenv("NLP_SILENT", raising=False)
    spec = importlib.util.spec_from_file_location("GUI_IO_util_real", os.path.join(_SRC, "GUI_IO_util.py"))
    module = importlib.util.module_from_spec(spec)
    stubbed = {}
    for _ in range(30):
        try:
            spec.loader.exec_module(module)
            break
        except ModuleNotFoundError as e:
            stubbed[e.name] = mock.MagicMock()
            monkeypatch.setitem(sys.modules, e.name, stubbed[e.name])
    yield module, root
    root.destroy()


def _pump(root, seconds):
    end = time.time() + seconds
    while time.time() < end:
        root.update()
        time.sleep(0.02)


def _popups(root):
    return [w for w in root.winfo_children() if isinstance(w, tk.Toplevel) and w.winfo_exists()]


def test_ok_alert_returns_at_once_and_closes_after_its_timeout(gui_io):
    module, root = gui_io
    start = time.time()
    assert module.message_box_widget(root, "Title", "Started running X", timeout=2000) == ""
    assert time.time() - start < 1
    assert len(_popups(root)) == 1
    _pump(root, 1.2)
    assert len(_popups(root)) == 1  # still counting down
    _pump(root, 1.5)
    assert _popups(root) == []  # closed after 2 s, not 4/1.3


def test_each_countdown_closes_its_own_alert(gui_io):
    module, root = gui_io
    module.message_box_widget(root, "Short", "short", timeout=1000)
    module.message_box_widget(root, "Long", "long", timeout=3000)
    _pump(root, 1.6)
    assert [w.title() for w in _popups(root)] == ["Long"]
    _pump(root, 2)
    assert _popups(root) == []
