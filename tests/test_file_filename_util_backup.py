"""backup_files: when a file cannot be backed up, say which and stop, so the tool does not modify it unbacked.

Its check compared the number of files with a counter that went up for every file whether the copy worked or not,
so it never fired; and the warning it would have shown called mb.warning, which does not exist. A failed backup
was silent and the spell-check, lemmatization or find-and-replace went on.
"""

import importlib.util
import os
from unittest import mock

import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture
def ffu(monkeypatch):
    spec = importlib.util.spec_from_file_location(
        "file_filename_util_real", os.path.join(_SRC, "file_filename_util.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "mb", mock.MagicMock(**{"askyesnocancel.return_value": True}))
    return module


def _corpus(tmp_path):
    for name in ("a.txt", "b.txt"):
        (tmp_path / name).write_text("text", encoding="utf-8")
    return [str(tmp_path / "a.txt"), str(tmp_path / "b.txt")]


def test_all_backed_up(ffu, tmp_path):
    docs = _corpus(tmp_path)
    with (
        mock.patch.object(ffu.IO_files_util, "getFileList", return_value=docs),
        mock.patch.object(ffu.IO_files_util, "make_directory", side_effect=lambda p: os.makedirs(p, exist_ok=True)),
    ):
        assert ffu.backup_files("", str(tmp_path), "Find and replace") is True
    assert sorted(os.listdir(tmp_path / "backup")) == ["a.txt", "b.txt"]
    ffu.mb.showwarning.assert_not_called()


def test_a_failed_backup_stops_and_names_the_file(ffu, tmp_path):
    docs = _corpus(tmp_path)
    real_copy = ffu.shutil.copy

    def copy(src, dst):
        if src.endswith("b.txt"):
            raise PermissionError("read-only")
        return real_copy(src, dst)

    with (
        mock.patch.object(ffu.IO_files_util, "getFileList", return_value=docs),
        mock.patch.object(ffu.IO_files_util, "make_directory", side_effect=lambda p: os.makedirs(p, exist_ok=True)),
        mock.patch.object(ffu.shutil, "copy", side_effect=copy),
    ):
        assert ffu.backup_files("", str(tmp_path), "Find and replace") is False
    msg = ffu.mb.showwarning.call_args.kwargs["message"]
    assert "b.txt" in msg and "read-only" in msg and "a.txt" not in msg
