"""The parser & language config is read with the csv module, as pandas read it.

Every GUI reads NLP_default_package_language_config.csv when it opens; importing pandas only for that
one row cost about a second per window.
"""

import importlib.util
import os
from unittest import mock

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
HEADER = (
    "Parser & annotators,Parsers,Basic functions (tokenizer/lemmatizer),Corpus language,Language encoding,"
    "Export Json,CoreNLP memory,CoreNLP document length,CoreNLP sentence-length limit\n"
)
CASES = {
    "saved by the Setup GUI": HEADER
    + 'Stanza,"Dependency parser, Constituency parser",Stanza,English,utf-8,0.0,0.0,0.0,0.0\n',
    "whole numbers": HEADER + "Stanford CoreNLP,Neural Network,Stanza,English,utf-8,1,8,90000,100\n",
    "with a BOM": "﻿" + HEADER + "spaCy,Dependency parser,spaCy,Italian,utf-8,0,4,90000,100\n",
    "a short row": HEADER + "Stanza,Dependency parser,Stanza,English\n",
    "an empty field": HEADER + "Stanza,,Stanza,English,utf-8,0,4,90000,100\n",
    "header only": HEADER,
}


def _pandas_reading(pd, path):
    """What read_NLP_package_language_config returned when it read the file with pandas."""
    try:
        d = pd.read_csv(path, encoding="utf-8", on_bad_lines="skip")
        return (
            False,
            d.iat[0, 0],
            d.iat[0, 1].split(","),
            d.iat[0, 2],
            d.iat[0, 3],
            d.iat[0, 4],
            int(d.iat[0, 5]),
            int(d.iat[0, 6]),
            int(d.iat[0, 7]),
            int(d.iat[0, 8]),
        )
    except Exception:
        # the fallback is Stanza since 1.6.51 (it was Stanford CoreNLP, which needs Java)
        return (
            True,
            "Stanza",
            ["Dependency parser", "Constituency parser"],
            "Stanza",
            "",
            "utf-8",
            0,
            4,
            90000,
            100,
        )


@pytest.fixture
def config_util(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("config_util_real", os.path.join(_SRC, "config_util.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "GUI_IO_util", mock.MagicMock(configPath=str(tmp_path)))
    monkeypatch.setattr(module, "mb", mock.MagicMock())
    return module


@pytest.mark.parametrize("case", CASES)
def test_reads_what_pandas_read(config_util, tmp_path, case):
    path = tmp_path / "NLP_default_package_language_config.csv"
    path.write_text(CASES[case], encoding="utf-8")
    got = config_util.read_NLP_package_language_config()
    got = got[:5] + got[6:]  # leave out the display text built from the others
    try:
        pd, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
    try:
        expected = _pandas_reading(pd, path)
    finally:
        _real_pandas.swap_out(saved)
    assert got == expected


def test_missing_config_warns_once_per_process(config_util, monkeypatch):
    """With no config file a window read it 3 to 5 times and warned each time."""
    monkeypatch.setattr(config_util.sys, "argv", ["style_analysis_main.py"])
    for _ in range(4):
        assert config_util.read_NLP_package_language_config()[0] is True
    assert config_util.mb.showwarning.call_count == 1


def test_missing_config_does_not_warn_in_the_setup_gui(config_util, monkeypatch):
    """The Parser & language setup GUI shows its own message about the missing file."""
    monkeypatch.setattr(config_util.sys, "argv", [os.path.join("src", "NLP_setup_package_language_main.py")])
    assert config_util.read_NLP_package_language_config()[0] is True
    assert config_util.mb.showwarning.call_count == 0


def test_unreadable_config_falls_back_to_stanza(config_util, tmp_path):
    """A config the reader cannot use gives Stanza, which needs no Java, not Stanford CoreNLP."""
    (tmp_path / "NLP_default_package_language_config.csv").write_text(HEADER, encoding="utf-8")
    error, package, parsers = config_util.read_NLP_package_language_config()[:3]
    assert error is True
    assert package == "Stanza"
    assert parsers == ["Dependency parser", "Constituency parser"]


@pytest.mark.parametrize(
    ("language", "package"),
    [("English", "BERT"), ("Chinese", "Stanford CoreNLP"), ("", "Stanza"), ("Italian", "Stanza")],
)
def test_default_coref_package(config_util, language, package):
    """fastcoref for English (28 s against Stanza's 13+ minutes on 100 documents); CoreNLP for Chinese; else Stanza."""
    assert config_util.default_coref_package(language) == package
