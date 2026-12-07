"""spacy_model_util: real model names per language, the transformer choice, one cached load (future-work 12.2)."""

import ast
import os
import sys
import types

import pytest

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)

import spacy_model_util as m  # noqa: E402


@pytest.mark.parametrize(
    "lang,transformer,name",
    [
        ("en", False, "en_core_web_sm"),
        ("zh", False, "zh_core_web_sm"),
        ("de", False, "de_core_news_sm"),  # was de_core_web_sm, which does not exist
        ("es", False, "es_core_news_sm"),
        ("xx", False, "xx_ent_wiki_sm"),
        ("en", True, "en_core_web_trf"),
        ("ja", True, "ja_core_news_trf"),
        ("de", True, "de_core_news_sm"),  # de has only dep_news_trf, without NER
        ("EN", False, "en_core_web_sm"),
    ],
)
def test_model_name(lang, transformer, name):
    assert m.model_name(lang, transformer) == name


def test_every_offered_language_has_a_model():
    import NLP_package_languages_util

    # spaCy 3.8's small models (explosion/spacy-models compatibility.json)
    real = {"ca", "da", "de", "el", "en", "es", "fi", "fr", "hr", "it", "ja", "ko", "lt", "mk", "nb", "nl", "pl"}
    real |= {"pt", "ro", "ru", "sl", "sv", "uk", "zh"}
    for lang in NLP_package_languages_util.spacy_available_lang:
        name = m.model_name(lang)
        assert lang == "xx" or name.split("_")[0] in real, name


def test_package_checks():
    assert m.is_spacy("spaCy") and m.is_spacy("spaCy (transformer)") and not m.is_spacy("Stanza")
    assert m.is_transformer("spaCy (transformer)") and not m.is_transformer("spaCy")


def _fake_spacy(monkeypatch, loads):
    fake = types.SimpleNamespace(load=lambda name, **k: loads.append(name) or object())
    monkeypatch.setitem(sys.modules, "spacy", fake)
    monkeypatch.setattr(m, "_loaded", {})


def test_load_caches_and_fresh_does_not(monkeypatch):
    loads = []
    _fake_spacy(monkeypatch, loads)
    a = m.load("en", transformer=False)
    assert m.load("en", transformer=False) is a
    assert m.load("en", transformer=False, fresh=True) is not a
    assert loads == ["en_core_web_sm", "en_core_web_sm"]


def test_load_tells_once_when_no_transformer(monkeypatch):
    loads, told = [], []
    _fake_spacy(monkeypatch, loads)
    monkeypatch.setattr(m, "_told_no_transformer", set())
    m.load("de", transformer=True, notify=lambda t, msg: told.append(msg))
    m.load("de", transformer=True, notify=lambda t, msg: told.append(msg))
    assert loads == ["de_core_news_sm"] and len(told) == 1


def test_no_tool_compares_the_package_to_spaCy_exactly():
    """package == "spaCy" skipped "spaCy (transformer)": the parser and SVO ran nothing with it."""
    bad = []
    for f in os.listdir(SRC):
        if not f.endswith(".py") or f == "NLP_setup_package_language_main.py":
            continue
        tree = ast.parse(open(os.path.join(SRC, f), encoding="utf-8").read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Compare) and any(isinstance(o, ast.Eq) for o in node.ops):
                sides = [node.left, *node.comparators]
                names = [ast.unparse(s) for s in sides]
                if any(isinstance(s, ast.Constant) and s.value == "spaCy" for s in sides) and any(
                    "package" in n for n in names
                ):
                    bad.append(f"{f}:{node.lineno}")
    assert not bad, bad
