"""The 'SRL not available' message tells zip users SRL is not in the download (docs/future-work.md §5.1 #2).

The tools of the downloaded NLP Suite run on its python-env, where sys.frozen is False, so a sys.frozen test
gave zip users the from-source advice (run setup_SRL.py, which needs Anaconda and is not in the zip).
"""

import importlib.util
import os
import sys

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


def _load():
    spec = importlib.util.spec_from_file_location("SRL_util_real", os.path.join(_SRC, "SRL_util.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_zip_install_is_told_srl_is_not_included(monkeypatch):
    srl = _load()
    monkeypatch.setattr(sys, "frozen", False, raising=False)  # the zip's tools run unfrozen
    monkeypatch.setattr(srl, "_downloaded_build", lambda: True)
    assert "not included in the downloaded NLP Suite" in srl.availability_message()


def test_source_install_is_told_to_run_setup(monkeypatch):
    srl = _load()
    monkeypatch.setattr(srl, "_downloaded_build", lambda: False)
    message = srl.availability_message()
    assert "setup_SRL.py" in message and "not included in the downloaded" not in message
