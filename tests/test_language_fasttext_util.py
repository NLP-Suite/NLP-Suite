"""fastText language identification, one more row in the language detection tool."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import language_fasttext_util as lf  # noqa: E402


def test_text_is_joined_into_one_line():
    assert lf.one_line("Nobody laughed.\n\nShe said so.\t ") == "Nobody laughed. She said so."


def test_no_text_no_language():
    assert lf.detect(" \n ") == (None, 0.0)


@pytest.mark.parametrize(
    "text, code",
    [
        ("The police killed three protesters.\nNobody laughed.", "en"),
        ("La police a tué trois manifestants.", "fr"),
        ("Die Polizei hat drei Demonstranten getötet.", "de"),
    ],
)
def test_languages(text, code):
    if "fast_langdetect" in sys.modules and not hasattr(sys.modules["fast_langdetect"], "__file__"):
        pytest.skip("fast_langdetect is stubbed in this run")
    pytest.importorskip("fast_langdetect")
    found, probability = lf.detect(text)
    assert found == code and 0.5 < probability <= 1.0
