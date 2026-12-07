"""Tests for src/spaCy_util.py."""

import spaCy_util


def test_model_download_error_names_the_language_and_the_model():
    # #1440: the language arrived as a list, so the warning read "the language pack ['English']", with no reason
    text = spaCy_util.model_download_error(["English"], "en_core_web_sm", OSError("no network"))
    assert "English" in text and "['English']" not in text
    assert "en_core_web_sm" in text and "no network" in text
