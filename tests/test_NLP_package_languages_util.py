"""Stanza language names as the GUIs list them, and back to Stanza's codes.

The GUIs show display names, with variants after the language ("Chinese_Simplified"), but the PC-ACE lemmatizer
looked the selection up among Stanza's own names ("Simplified_Chinese"), missed, and lemmatized in English.
"""

import importlib.util
import os

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
_spec = importlib.util.spec_from_file_location(
    "NLP_package_languages_util_real", os.path.join(_SRC, "NLP_package_languages_util.py")
)
langs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(langs)

STANZA = {
    "en": "English",
    "zh-hans": "Simplified_Chinese",
    "zh-hant": "Traditional_Chinese",
    "grc": "Ancient_Greek",
    "it": "Italian",
}


def test_every_listed_name_has_its_code():
    codes = langs.stanza_display_codes(STANZA)
    for name in langs.stanza_display_names(STANZA.values()):
        assert name in codes
    assert codes["Chinese_Simplified"] == "zh-hans"
    assert codes["Greek_Ancient"] == "grc"
    assert codes["English"] == "en"


def test_no_resources_json_gives_no_codes():
    assert langs.stanza_display_codes({}) == {}
