"""#1838: which config file the GUI selects after the INPUT/OUTPUT setup window closes.

open_NLP_setup_IO_main picked the newest csv in the config folder with max(glob(...)), which raised
"ValueError: max() arg is an empty sequence" when the folder held no csv file (a fresh copy, or the setup closed
without saving). The choice is now a helper: the newest csv if the setup just wrote it, else the current file.
"""

import ast
import datetime
import glob
import os
import time
from typing import Any

_SRC = os.path.join(os.path.dirname(__file__), "..", "src", "GUI_util.py")

# conftest stubs GUI_util (it opens a Tk window at import); the helper needs only glob, os and datetime
_tree = ast.parse(open(_SRC, encoding="utf-8").read())
_ns: dict[str, Any] = {"glob": glob, "os": os, "datetime": datetime}
exec(
    compile(ast.Module([n for n in _tree.body if getattr(n, "name", "") == "config_after_setup"], []), _SRC, "exec"),
    _ns,
)
config_after_setup = _ns["config_after_setup"]


def test_an_empty_config_folder_keeps_the_current_file(tmp_path):
    assert config_after_setup(str(tmp_path), "NLP_default_IO_config.csv") == "NLP_default_IO_config.csv"


def test_a_file_the_setup_just_wrote_is_selected(tmp_path):
    old = tmp_path / "NLP_default_IO_config.csv"
    old.write_text("x")
    os.utime(old, (time.time() - 3600, time.time() - 3600))
    new = tmp_path / "NLP_my_IO_config.csv"
    new.write_text("x")
    assert config_after_setup(str(tmp_path), str(old)) == str(new)


def test_an_old_file_does_not_replace_the_current_one(tmp_path):
    old = tmp_path / "NLP_other_IO_config.csv"
    old.write_text("x")
    os.utime(old, (time.time() - 3600, time.time() - 3600))
    assert config_after_setup(str(tmp_path), "current.csv") == "current.csv"
