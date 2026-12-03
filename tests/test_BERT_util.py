"""Tests for src/BERT_util.py, one file per module (folded from 2 files, 27 Nov 2026).

From test_BERT_sentiment_truncation.py:

BERT sentiment: sentences over 512 tokens are truncated, not passed whole (#1722).

The cardiffnlp roBERTa tokenizers set no length limit of their own, so truncation=True without
max_length let a 586-token sentence reach a model with 514 positions, and Shape of Stories (whose
default method is BERT) and the sentiment GUI's BERT option stopped with a tensor-size RuntimeError.

From test_BERT_word_embeddings.py:

BERT word embeddings (BERT_util.word_embeddings_BERT): which words, from which sentences.

The vector csv used to loop over the leftover `sentences` variable, so every document was written
with the LAST document's sentences. The Lemmatize option was a no-op, because an import inside the
loop replaced the lemmatizing pipeline with Stanza_functions_util's tokenize-only one.
"""

import sys
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

# stubbed only while BERT_util is imported: a lasting stub of statistics_txt_util (say) would
# replace the real module for every test collected after this one
_STUBS = (
    "transformers",
    "sentence_transformers",
    "torch",
    "contextualSpellCheck",
    "plotly",
    "plotly.express",
    "sklearn",
    "sklearn.feature_extraction",
    "sklearn.feature_extraction.text",
    "sklearn.metrics",
    "sklearn.metrics.pairwise",
    "sklearn.manifold",
    "word2vec_tsne_plot_util",
    "word2vec_distances_util",
    "IO_internet_util",
    "statistics_txt_util",
)
with patch.dict(sys.modules, {m: MagicMock() for m in _STUBS if m not in sys.modules}):
    import BERT_util


# ---- formerly tests/test_BERT_sentiment_truncation.py ----


def test_the_pipeline_is_capped_at_512_tokens():
    assert BERT_util.SENTIMENT_PIPELINE_KWARGS == {"truncation": True, "max_length": 512}


def test_sentiment_analysis_BERT_builds_the_pipeline_with_the_cap(tmp_path):
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    with patch.object(BERT_util, "pipeline") as pipeline, patch.object(BERT_util, "mb"):
        BERT_util.sentiment_analysis_BERT(str(empty), str(tmp_path), "out.csv", "", 1, "empty.txt", "some/model")
    _, kwargs = pipeline.call_args
    assert kwargs["truncation"] is True
    assert kwargs["max_length"] == 512


# ---- formerly tests/test_BERT_word_embeddings.py ----


def _doc(*sentences):
    """A Stanza-like doc: each sentence a list of (text, lemma) pairs."""
    return SimpleNamespace(
        sentences=[SimpleNamespace(words=[SimpleNamespace(text=t, lemma=lem) for t, lem in s]) for s in sentences]
    )


class TestStanzaWords:
    def test_every_sentence_not_just_the_last(self):
        doc = _doc([("It", "it"), ("rained", "rain")], [("We", "we"), ("left", "leave")])
        assert BERT_util.stanza_words(doc, lemmatize=False) == ["It", "rained", "We", "left"]

    def test_lemmas_when_lemmatizing(self):
        doc = _doc([("It", "it"), ("rained", "rain")], [("We", "we"), ("left", "leave")])
        assert BERT_util.stanza_words(doc, lemmatize=True) == ["it", "rain", "we", "leave"]

    def test_missing_lemma_falls_back_to_text(self):
        assert BERT_util.stanza_words(_doc([("Zyx", None)]), lemmatize=True) == ["Zyx"]


class TestCsvWordRows:
    def test_each_document_keeps_its_own_sentences(self):
        doc_sentences = [
            ("a.txt", [("Cats purr.", ["cats", "purr"])]),
            ("b.txt", [("Dogs bark.", ["dogs", "bark"]), ("Birds sing.", ["birds", "sing"])]),
        ]
        rows = list(BERT_util.csv_word_rows(doc_sentences, {"cats", "purr", "dogs", "bark", "birds", "sing"}))
        assert rows == [
            (1, "a.txt", 1, "Cats purr.", "cats"),
            (1, "a.txt", 1, "Cats purr.", "purr"),
            (2, "b.txt", 1, "Dogs bark.", "dogs"),
            (2, "b.txt", 1, "Dogs bark.", "bark"),
            (2, "b.txt", 2, "Birds sing.", "birds"),
            (2, "b.txt", 2, "Birds sing.", "sing"),
        ]

    def test_drops_words_that_were_not_embedded(self):
        doc_sentences = [("a.txt", [("The cat purrs.", ["The", "cat", "purrs", "."])])]
        rows = list(BERT_util.csv_word_rows(doc_sentences, {"cat", "purrs"}))
        assert [r[-1] for r in rows] == ["cat", "purrs"]


# ---- BERT word embeddings in context (#1671) ----
# Each word was encoded alone, as a one-word "sentence", so its vector was the same whatever the corpus. Now
# every sentence goes through the model once; a word's vector there is the mean of its subword pieces, and
# its embedding is the mean over all its occurrences in the corpus.


def _np():
    import _real_pandas

    try:
        _, saved = _real_pandas.swap_in()
    except ImportError:
        import pytest

        pytest.skip("numpy not installed")
    return saved


def test_stanza_word_pairs_keep_the_surface_word_beside_the_lemma():
    doc = _doc([("Banks", "bank"), ("closed", "close")])
    assert BERT_util.stanza_word_pairs(doc, lemmatize=True) == [("Banks", "bank"), ("closed", "close")]
    assert BERT_util.stanza_word_pairs(doc, lemmatize=False) == [("Banks", "Banks"), ("closed", "closed")]


def test_word_vector_is_the_mean_of_its_pieces():
    import _real_pandas

    saved = _np()
    try:
        import numpy as np

        sums, counts = {}, {}
        # <s> river bank ##s </s>: word 1 ("banks") is two pieces
        word_ids = [None, 0, 1, 1, None]
        tokens = np.array([[9.0, 9.0], [1.0, 0.0], [0.0, 2.0], [0.0, 4.0], [9.0, 9.0]])
        BERT_util.accumulate_word_vectors(word_ids, tokens, ["river", "bank"], sums, counts, keep={"river", "bank"})
        assert counts == {"river": 1, "bank": 1}
        assert sums["bank"].tolist() == [0.0, 3.0]
        assert sums["river"].tolist() == [1.0, 0.0]
    finally:
        _real_pandas.swap_out(saved)


def test_embedding_averages_every_occurrence_and_skips_unkept_words():
    import _real_pandas

    saved = _np()
    try:
        import numpy as np

        # a fake model: a word's vector depends on its neighbour, so "bank" differs by sentence
        def encode(batch):
            out = []
            for surfaces in batch:
                vecs = [[float(len(surfaces[i - 1])) if i else 0.0, 1.0] for i in range(len(surfaces))]
                out.append((list(range(len(surfaces))), np.array(vecs)))
            return out

        sentences = [(["river", "bank"], ["river", "bank"]), (["the", "bank"], ["the", "bank"])]
        emb = BERT_util.contextual_word_embeddings(encode, sentences, keep={"river", "bank"}, batch_size=1)
        assert set(emb) == {"river", "bank"}  # "the" is not kept (a stop word, say)
        assert emb["bank"].tolist() == [4.0, 1.0]  # (len("river") 5 + len("the") 3) / 2
    finally:
        _real_pandas.swap_out(saved)
