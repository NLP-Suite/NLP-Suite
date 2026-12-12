"""SVO with spaCy (spaCy_util.extractSVO) on documents that name no place, person, organization or date.

A column with no entity at all is numeric to pandas, and writing text into none of its rows raised "Invalid value for
dtype float64": one such document stopped SVO on a whole corpus. Needs the real pandas; skipped without it (as in CI)."""

import importlib
import sys
from types import SimpleNamespace as NS

import _real_pandas
import pytest


@pytest.fixture
def spacy_util():
    try:
        _, saved = _real_pandas.swap_in()
    except ImportError:
        pytest.skip("pandas not installed")
    before = {n: sys.modules.pop(n) for n in ("spaCy_util",) if n in sys.modules}
    try:
        yield importlib.import_module("spaCy_util")
    finally:
        sys.modules.pop("spaCy_util", None)
        sys.modules.update(before)
        _real_pandas.swap_out(saved)


def _token(text, dep, pos, ent="", iob="O"):
    return NS(text=text, dep_=dep, pos_=pos, ent_type_=ent, ent_iob_=iob, head=NS(dep_="ROOT"))


class _Sentence(list):
    text = "a sentence"


def _svo(spacy_util, *sentences):
    doc = NS(sents=[_Sentence(s) for s in sentences])
    return spacy_util.extractSVO(doc, 1, "", "folder", "doc.txt", False)


def test_a_document_with_no_entity(spacy_util):
    df = _svo(
        spacy_util, [_token("dogs", "nsubj", "NOUN"), _token("chase", "ROOT", "VERB"), _token("cats", "dobj", "NOUN")]
    )
    assert df[["Subject (S)", "Verb (V)", "Object (O)"]].values.tolist() == [["dogs", "chase", "cats"]]
    assert df[["Location", "Person", "Organization", "Time"]].isna().all(axis=None)


def test_a_document_with_no_svo(spacy_util):
    assert len(_svo(spacy_util, [_token("Hello", "intj", "INTJ")])) == 0


def test_entities_end_with_a_semicolon(spacy_util):
    df = _svo(
        spacy_util,
        [
            _token("Ann", "nsubj", "PROPN", "PERSON", "B"),
            _token("left", "ROOT", "VERB"),
            _token("Rome", "dobj", "PROPN", "GPE", "B"),
        ],
        [_token("dogs", "nsubj", "NOUN"), _token("bark", "ROOT", "VERB")],
    )
    assert df["Person"].tolist()[0] == "Ann;" and df["Location"].tolist()[0] == "Rome;"
    assert df["Person"].isna().tolist() == [False, True]
    assert df["Time"].isna().all()
