"""5.1: the first open of a new version imports the heavy libraries once, in the background."""

import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import first_open_warmup_util as fw  # noqa: E402


def test_needed_only_for_the_app_once_per_version(tmp_path):
    d = str(tmp_path)
    assert fw.needed(d, "1.6.53", frozen=True, environ={})
    assert not fw.needed(d, "1.6.53", frozen=False, environ={})  # a source checkout
    assert not fw.needed(d, "1.6.53", frozen=True, environ={"NLP_SILENT": "1"})  # sweeps, checks
    assert not fw.needed(str(tmp_path / "missing"), "1.6.53", frozen=True, environ={})
    (tmp_path / "NLP_first_open_1.6.53.txt").write_text("x")
    assert not fw.needed(d, "1.6.53", frozen=True, environ={})
    assert fw.needed(d, "1.6.54\n", frozen=True, environ={})  # an update runs it again


def test_the_background_script_imports_and_writes_the_marker(tmp_path):
    cmd = fw.command(sys.executable, str(tmp_path), "9.9.9")
    cmd = cmd[:4] + ["json", "no_such_module_xyz"]  # stdlib only: the real list is heavy
    subprocess.run(cmd, check=True, timeout=60)
    assert os.path.exists(fw.marker_path(str(tmp_path), "9.9.9"))


def test_start_does_nothing_when_not_needed(tmp_path):
    assert fw.start(sys.executable, str(tmp_path), "1.0", frozen=False) is None
    assert fw.start("", str(tmp_path), "1.0", frozen=True) is None
