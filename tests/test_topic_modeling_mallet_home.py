"""MALLET_HOME is set from Setup's MALLET folder without popups (docs/future-work.md §5.2)."""

import os

import topic_modeling_mallet_util as mallet


def test_mallet_home_follows_setup_quietly(monkeypatch):
    monkeypatch.delenv("MALLET_HOME", raising=False)
    monkeypatch.setattr(mallet, "mb", None)  # any popup would fail
    assert mallet.set_MALLET_HOME("C:\\Mallet")
    assert mallet.set_MALLET_HOME("C:/mallet") is False  # same folder, other slashes and case
    assert mallet.set_MALLET_HOME("/opt/mallet-2.0.8")
    assert os.environ["MALLET_HOME"] == "/opt/mallet-2.0.8"
