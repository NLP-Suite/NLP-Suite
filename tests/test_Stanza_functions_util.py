"""ANEW, hedonometer, SentiWordNet and VADER lemmatize each word with its own Stanza pipeline run.

lemmatize_stanza_word_cached gives the same lemma as lemmatize_stanza_word(stanzaPipeLine(word)) and runs the pipeline
once per distinct word, not once per occurrence.

tokenize_stanza_text returns the words of every sentence, not only the last one's: it reassigned its list for each
sentence, so a paragraph or document came back as its last sentence's words (the file cleaner rewrote each paragraph as
its last sentence, the spell checkers checked only the last sentence, line statistics counted only its words).
"""

import importlib.util
import os
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
_PATH = os.path.join(_SRC, "Stanza_functions_util.py")


@pytest.fixture
def sfu():
    stubs = {
        name: MagicMock() for name in ("stanza",) if name not in sys.modules or isinstance(sys.modules[name], MagicMock)
    }
    with patch.dict(sys.modules, stubs):
        spec = importlib.util.spec_from_file_location("_sfu_lemma_cache", _PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    yield module


def _fake_pipeline(word):
    lemma = {"went": "go", "dogs": "dog"}.get(word, word)
    return SimpleNamespace(sentences=[SimpleNamespace(words=[SimpleNamespace(lemma=lemma, text=word)])])


def test_same_lemmas_one_pipeline_run_per_distinct_word(sfu):
    pipeline = MagicMock(side_effect=_fake_pipeline)
    words = ["went", "dogs", "went", "happy", "dogs", "went"]
    with patch.object(sfu, "stanzaPipeLine", pipeline):
        cached = [sfu.lemmatize_stanza_word_cached(w) for w in words]
    expected = ["go", "dog", "go", "happy", "dog", "go"]
    assert cached == [sfu.lemmatize_stanza_word(_fake_pipeline(w)) for w in words] == expected
    assert pipeline.call_count == 3


@pytest.mark.parametrize("tool", ["ANEW", "hedonometer", "SentiWordNet", "VADER"])
def test_sentiment_dictionaries_use_the_cached_lemma(tool):
    source = open(os.path.join(_SRC, f"sentiment_analysis_{tool}_util.py"), encoding="utf-8").read()
    assert "lemmatize_stanza_word(stanzaPipeLine(" not in source
    assert "lemmatize_stanza_word_cached(" in source


def _doc(*sentences):
    return SimpleNamespace(
        sentences=[SimpleNamespace(text=" ".join(s), words=[SimpleNamespace(text=w) for w in s]) for s in sentences]
    )


def test_tokenize_returns_every_sentences_words(sfu):
    doc = _doc(["Robert", "went", "to", "Italy", "."], ["He", "stayed", "."])
    assert sfu.tokenize_stanza_text(doc) == ["Robert", "went", "to", "Italy", ".", "He", "stayed", "."]
    assert sfu.tokenize_stanza_text(_doc(["police"])) == ["police"]
    assert sfu.tokenize_stanza_text(_doc()) == []


def test_sentences_tokenized_in_one_batch(sfu):
    """Hedonometer, ANEW and VADER ran the Stanza pipeline once per sentence to tokenize it (9,639 calls on 100
    documents). One bulk_process call gives the same tokens (checked on 349 real sentences) about 5 times faster."""
    pipeline = MagicMock()
    pipeline.bulk_process.side_effect = lambda texts: [_doc(t.split()) for t in texts]
    with patch.object(sfu, "stanzaPipeLine", pipeline):
        assert sfu.tokenize_stanza_sentences(["Robert went", "he stayed"]) == [["Robert", "went"], ["he", "stayed"]]
        assert sfu.tokenize_stanza_sentences([]) == []
    assert pipeline.bulk_process.call_count == 1
    pipeline.assert_not_called()


@pytest.mark.parametrize("tool", ["ANEW", "hedonometer", "VADER"])
def test_sentiment_dictionaries_tokenize_in_one_batch(tool):
    source = open(os.path.join(_SRC, f"sentiment_analysis_{tool}_util.py"), encoding="utf-8").read()
    assert "tokenize_stanza_text(stanzaPipeLine(s" not in source
    assert "tokenize_stanza_sentences(" in source


def test_hedonometer_looks_words_up_not_scans():
    """Each word was compared with all 10,222 lexicon records (17.8 s of the tool's own time on 100 documents)."""
    source = open(os.path.join(_SRC, "sentiment_analysis_hedonometer_util.py"), encoding="utf-8").read()
    assert 'for record in parsed_data["objects"]:' not in source


def test_a_document_is_annotated_once(sfu):
    """The corpus profiler sent each document's text through the same tokenize+lemma pipeline 5 times (once per
    section; counted on 20 documents, 4 Dec 2026). The documents are kept up to a word budget and reused."""
    calls = []

    def build():
        def pipeline(text):
            calls.append(text)
            return SimpleNamespace(num_words=len(text.split()), text=text)

        return pipeline

    cached = sfu.CachedPipeline(build, max_words=10)
    a, b = "one two three four", "five six seven eight"
    first = cached(a)
    assert cached(a) is first and cached(b) is cached(b)
    assert calls == [a, b]
    cached("nine ten eleven")  # past the budget: the oldest document is dropped
    cached(a)
    assert calls == [a, b, "nine ten eleven", a]
    cached("x")  # one word: not kept (single words have their own lemma cache)
    cached("x")
    assert calls.count("x") == 2
