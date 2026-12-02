"""reminders.csv is read and written with the csv module, as pandas did it (docs/future-work.md §6.3).

Every GUI reads reminders.csv when it opens, and importing pandas only for that cost about a second per
window. reminders.csv is the user's own file (the updater carries it over), so the csv version must read
what pandas read and write what pandas wrote.
"""

import importlib.util
import os
import sys
from unittest import mock

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")

# quoted commas and newlines, a short row, a row with an extra field (pandas skips it), a blank line, a BOM
MESSY = (
    "﻿Routine,Title,Message,Status\r\n"
    "*,Reset to ON all reminders,Turn ON all available reminders for all GUIs,ON\r\n"
    "*,Reset to OFF all reminders,Turn OFF all available reminders for all GUIs,OFF\r\n"
    'SVO,SVO system requirements,"Needs Java, CoreNLP\nand Gephi",ON\r\n'
    "GIS,Short row,Only a message\r\n"
    "GIS,Too long,a,ON,extra\r\n"
    "\r\n"
    'NGrams,"Quoted ""title""",Text,OFF\r\n'
)


@pytest.fixture
def reminders(tmp_path, monkeypatch):
    path = os.path.join(_SRC, "reminders_util.py")
    spec = importlib.util.spec_from_file_location("reminders_util_real", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "GUI_IO_util", mock.MagicMock(remindersPath=str(tmp_path)))
    monkeypatch.setattr(module, "mb", mock.MagicMock())
    monkeypatch.delenv("NLP_SILENT", raising=False)
    (tmp_path / "reminders.csv").write_bytes(MESSY.encode("utf-8"))
    return module, tmp_path / "reminders.csv"


@pytest.fixture
def real_pandas():
    try:
        pandas, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
    yield pandas
    _real_pandas.swap_out(saved)


def test_reads_what_pandas_read(reminders, real_pandas):
    module, path = reminders
    df = real_pandas.read_csv(path, encoding="utf-8", on_bad_lines="skip", keep_default_na=False)
    rows = module._read_reminders(str(path))
    assert list(rows[0].keys()) == list(df.columns)
    assert [list(r.values()) for r in rows] == df.values.tolist()


def test_writes_what_pandas_wrote(reminders, real_pandas, tmp_path):
    module, path = reminders
    df = real_pandas.read_csv(path, encoding="utf-8", on_bad_lines="skip", keep_default_na=False)
    df.to_csv(tmp_path / "pandas.csv", encoding="utf-8", index=False, header=True)
    module._write_reminders(str(tmp_path / "csv.csv"), module._read_reminders(str(path)))
    assert (tmp_path / "csv.csv").read_bytes() == (tmp_path / "pandas.csv").read_bytes()


def test_no_pandas_when_a_gui_opens(reminders):
    module, path = reminders
    with mock.patch.dict(sys.modules, {"pandas": None}):  # importing pandas now raises ImportError
        assert module.getReminders_list("SVO_main.py", silent=True) == [
            "Reset to ON all reminders",
            "Reset to OFF all reminders",
            "SVO system requirements",
        ]
        assert module.checkReminder("GIS_config.csv", ["Short row"], silent=True) == ""


def test_check_reminder_turns_off_and_saves(reminders, monkeypatch):
    module, path = reminders
    monkeypatch.setattr(module.GUI_IO_util, "message_box_widget", mock.MagicMock(return_value="no"))
    # answering No to "see this message again?" turns the reminder OFF in the file
    assert module.checkReminder("SVO_main.py", ["Reset to ON all reminders"]) == "ON"
    rows = module._read_reminders(str(path))
    assert rows[0]["Status"] == "OFF"
    assert rows[2]["Message"] == "Needs Java, CoreNLP\nand Gephi"
    assert len(rows) == 5  # the too-long row was dropped, as pandas dropped it on save


def test_routine_reminder_falls_back_to_all_routines(reminders):
    module, path = reminders
    rows = module._read_reminders(str(path))
    assert module._find_reminder(rows, "GIS", "Reset to ON all reminders") == 0
    assert module._find_reminder(rows, "GIS", "Short row") == 3
    assert module._find_reminder(rows, "SVO", "Short row") is None


def test_missing_reset_rows_are_added_not_an_error(reminders):
    module, path = reminders
    path.write_text("Routine,Title,Message,Status\n", encoding="utf-8")
    assert module.getReminders_list("GIS_main.py", silent=True) == [
        "Reset to ON all reminders",
        "Reset to OFF all reminders",
    ]
    assert len(module._read_reminders(str(path))) == 2


DUPLICATED = (
    "Routine,Title,Message,Status\r\n"
    "*,Reset to ON all reminders,Turn ON all available reminders for all GUIs,ON\r\n"
    "*,Reset to OFF all reminders,Turn OFF all available reminders for all GUIs,OFF\r\n"
    "SVO,Gephi,Gephi needs Java,ON\r\n"
    "*,Gephi,Gephi needs Java,ON\r\n"
)


def test_dropdown_lists_a_duplicated_reminder_once(reminders):
    module, path = reminders
    path.write_text(DUPLICATED, encoding="utf-8")
    assert module.getReminders_list("SVO_main.py", silent=True).count("Gephi") == 1


def test_switching_off_in_the_dropdown_stops_the_popup(reminders, monkeypatch):
    # docs/future-work.md §5.1 #16: the dropdown toggled the SVO row while the popup read the * row
    module, path = reminders
    path.write_text(DUPLICATED, encoding="utf-8")
    box = mock.MagicMock(return_value="yes")  # "Now this reminder is turned ON. Do you want to turn it OFF?"
    monkeypatch.setattr(module.GUI_IO_util, "message_box_widget", box)
    module.resetReminder("SVO_main.py", "Gephi")
    assert [r["Status"] for r in module._read_reminders(str(path)) if r["Title"] == "Gephi"] == ["OFF", "OFF"]
    box.reset_mock()
    assert module.checkReminder("SVO_main.py", ["Gephi"]) == "OFF"
    box.assert_not_called()
