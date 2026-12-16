"""A file open in Excel (#572, and the crash in #1561): one dialog naming the file, and only for a file another program
holds, never for other PermissionErrors."""

import importlib.util
import os
import sys

import pytest

import file_lock_util as fl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _error(path, winerror=None):
    error = PermissionError(13, "Permission denied", path)
    if winerror is not None:
        error.winerror = winerror  # type: ignore[attr-defined]  # set by Windows
    return error


def test_a_sharing_violation_names_the_file(tmp_path):
    f = tmp_path / "NLP_CoNLL.csv"
    f.write_text("a\n", encoding="utf-8")
    assert fl.held_by_another_program(_error(str(f), winerror=32)) == str(f)


def test_errno_13_on_windows_is_probed_and_only_a_held_file_counts(tmp_path):
    f = tmp_path / "NLP_CoNLL.csv"
    f.write_text("a\n", encoding="utf-8")
    assert fl.held_by_another_program(_error(str(f)), probe=lambda p: 33, platform="win32") == str(f)
    # access denied (a read-only file, a folder the user may not write to) is not called a file open in Excel
    assert fl.held_by_another_program(_error(str(f)), probe=lambda p: 5, platform="win32") is None
    assert fl.held_by_another_program(_error(str(f)), probe=lambda p: 0, platform="win32") is None


def test_other_systems_and_other_errors_go_on_as_before(tmp_path):
    f = tmp_path / "x.csv"
    f.write_text("a\n", encoding="utf-8")
    assert fl.held_by_another_program(_error(str(f)), probe=lambda p: 32, platform="darwin") is None
    assert fl.held_by_another_program(ValueError("x")) is None
    assert fl.held_by_another_program(_error(str(tmp_path / "missing.csv"), winerror=32)) is None
    assert fl.held_by_another_program(_error(str(tmp_path), winerror=32)) is None  # a folder
    assert fl.held_by_another_program(PermissionError(13, "Permission denied")) is None  # no file named


def test_an_error_raised_reading_gets_the_files_name():
    with pytest.raises(PermissionError) as raised, fl.naming("C:/out/NLP_CoNLL.csv"):
        raise PermissionError(13, "Permission denied")
    assert raised.value.filename == "C:/out/NLP_CoNLL.csv"


def test_the_dialog_names_the_file_and_what_to_do():
    shown = []
    fl.tell_user("C:/out/NLP_CoNLL.csv", showwarning=lambda **k: shown.append(k))
    assert len(shown) == 1
    assert "C:/out/NLP_CoNLL.csv" in shown[0]["message"] and "Close the file" in shown[0]["message"]


def _real_IO_csv_util():
    spec = importlib.util.spec_from_file_location("IO_csv_util_real", os.path.join(ROOT, "src", "IO_csv_util.py"))
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def test_reading_a_csv_leaves_the_file_as_it_was(tmp_path):
    """get_csv_data rewrote the file without its NUL bytes on every read: it changed users' files, and failed on a file
    open in Excel even when only reading it."""
    io_csv = _real_IO_csv_util()
    f = tmp_path / "t.csv"
    raw = b"\xef\xbb\xbfID,Form\r\n1,a\x00b\r\n2,c\n"
    f.write_bytes(raw)
    mtime = os.path.getmtime(f)
    data, headers = io_csv.get_csv_data(str(f), True)
    assert headers == ["ID", "Form"] and data == [["1", "ab"], ["2", "c"]]
    assert f.read_bytes() == raw and os.path.getmtime(f) == mtime


@pytest.mark.skipif(sys.platform != "win32", reason="Windows locks files; other systems do not")
def test_windows_a_really_locked_csv_is_recognized(tmp_path):
    """A part of the file locked, as Excel locks a csv it has open: reading it fails, and the error names the file
    held by another program."""
    import msvcrt

    io_csv = _real_IO_csv_util()
    f = tmp_path / "NLP_CoNLL.csv"
    f.write_text("ID,Form\n1,a\n", encoding="utf-8")
    with open(f, "r+b") as holder:
        msvcrt.locking(holder.fileno(), msvcrt.LK_NBLCK, 10)  # type: ignore[attr-defined]  # Windows only
        try:
            with pytest.raises(PermissionError) as raised:
                io_csv.get_csv_data(str(f), True)
            assert fl.held_by_another_program(raised.value) == str(f)
        finally:
            holder.seek(0)
            msvcrt.locking(holder.fileno(), msvcrt.LK_UNLCK, 10)  # type: ignore[attr-defined]


def test_other_errors_say_what_the_system_said_not_that_the_file_is_open(tmp_path):
    """The old messages said "a file with the same name is already open ... close the Excel file" for any error."""
    f = tmp_path / "out.csv"
    f.write_text("a", encoding="utf-8")
    text = fl.could_not(str(f), PermissionError(13, "Permission denied", str(f)))
    if sys.platform != "win32":
        assert "Excel" not in text and "Permission denied" in text and str(f) in text
    missing = fl.could_not(str(tmp_path / "gone.csv"), FileNotFoundError(2, "No such file or directory"), "read")
    assert missing.startswith("Could not read the file") and "Excel" not in missing


def test_a_held_file_gets_the_close_it_message(tmp_path):
    f = tmp_path / "out.csv"
    f.write_text("a", encoding="utf-8")
    error = PermissionError(13, "Permission denied")
    error.winerror = 32  # type: ignore[attr-defined]
    assert "Close the file in that program" in fl.could_not(str(f), error)


class _Frame:
    """A table whose to_csv fails as a file open in Excel (winerror 32) a given number of times, or as a folder the
    user may not write to."""

    def __init__(self, held_times=0, denied=False):
        self.held_times, self.denied, self.writes = held_times, denied, 0

    def to_csv(self, path, **kwargs):
        error = PermissionError(13, "Permission denied", path)
        if self.denied:
            raise error
        if self.held_times:
            self.held_times -= 1
            error.winerror = 32  # type: ignore[attr-defined]
            raise error
        self.writes += 1


def _df_to_csv(monkeypatch, tmp_path, frame, retry=True):
    io_csv = _real_IO_csv_util()
    asked, warned = [], []
    monkeypatch.setattr(io_csv.mb, "askretrycancel", lambda **k: asked.append(k) or retry)
    monkeypatch.setattr(io_csv.mb, "showwarning", lambda **k: warned.append(k))
    out = tmp_path / "NLP_out.csv"
    out.write_text("old", encoding="utf-8")
    return io_csv.df_to_csv(None, frame, str(out), headers=["a"]), asked, warned, str(out)


def test_writing_a_file_open_in_excel_asks_to_retry_and_writes_once_closed(monkeypatch, tmp_path):
    frame = _Frame(held_times=1)
    result, asked, warned, out = _df_to_csv(monkeypatch, tmp_path, frame)
    assert result == out and frame.writes == 1 and len(asked) == 1 and warned == []
    assert out in asked[0]["message"]


def test_writing_cancelled_gives_no_file(monkeypatch, tmp_path):
    result, asked, _, _ = _df_to_csv(monkeypatch, tmp_path, _Frame(held_times=5), retry=False)
    assert result == "" and len(asked) == 1


def test_a_folder_the_user_may_not_write_to_is_one_message_not_a_loop(monkeypatch, tmp_path):
    """Any error with "Permission" in it was taken for a file open in Excel, asked about again and again."""
    result, asked, warned, out = _df_to_csv(monkeypatch, tmp_path, _Frame(denied=True))
    assert result == "" and len(warned) == 1 and out in warned[0]["message"]
    if sys.platform != "win32":
        assert asked == []
