"""BERT word embeddings in context (#1671): a word's vector is the mean of its vectors in the corpus's own sentences.

Each word used to be encoded alone, so "bank" got one vector whatever the corpus meant by it. Now every sentence is
run through the model, the vectors of a word's pieces (sub-word tokens) are averaged into one vector per occurrence,
and the occurrences are averaged into the word's vector. Pieces are matched to words by character offsets, which
works for any tokenizer (BERT's ## pieces, RoBERTa's byte pairs).
"""

import os
import sys

import _real_pandas
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))


@pytest.fixture
def mod():
    try:
        _pd, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real numpy not available: {exc}")
    import importlib.util

    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
    spec = importlib.util.spec_from_file_location("bce_real", os.path.join(src, "bert_context_embeddings_util.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yield module
    _real_pandas.swap_out(saved)


def test_words_are_joined_with_their_character_spans(mod):
    text, spans = mod.join_words(["The", "bank", "closed"])
    assert text == "The bank closed"
    assert spans == [(0, 3), (4, 8), (9, 15)]


def test_pieces_are_matched_to_words_by_offsets(mod):
    spans = [(0, 3), (4, 8), (9, 15)]
    # [CLS] The ban ##k closed [SEP]: special tokens have (0, 0) offsets
    offsets = [(0, 0), (0, 3), (4, 7), (7, 8), (9, 15), (0, 0)]
    special = [True, False, False, False, False, True]
    assert mod.piece_words(offsets, spans, special) == [None, 0, 1, 1, 2, None]


def test_a_roberta_piece_with_its_leading_space_still_matches(mod):
    spans = [(0, 3), (4, 8)]
    offsets = [(0, 0), (0, 3), (3, 8), (0, 0)]  # " bank" starts at the space
    assert mod.piece_words(offsets, spans, [True, False, False, True]) == [None, 0, 1, None]


def test_vectors_are_averaged_over_pieces_then_over_occurrences(mod):
    np = mod.np
    acc = mod.Accumulator()
    # sentence 1: "bank" is two pieces, [1, 0] and [3, 0] -> occurrence vector [2, 0]
    acc.add(["the", "bank"], [None, 0, 1, 1, None], np.array([[9, 9], [5, 5], [1, 0], [3, 0], [9, 9]]), {"bank"})
    # sentence 2: "bank" is one piece, [0, 4]
    acc.add(["bank"], [None, 0, None], np.array([[9, 9], [0, 4], [9, 9]]), {"bank"})
    vectors = acc.vectors(normalize=False)
    assert list(vectors) == ["bank"]  # "the" was not asked for
    assert vectors["bank"].tolist() == [1.0, 2.0]  # mean of [2, 0] and [0, 4]
    assert acc.counts["bank"] == 2


def test_vectors_are_unit_length_when_normalized(mod):
    np = mod.np
    acc = mod.Accumulator()
    acc.add(["bank"], [0], np.array([[3.0, 4.0]]), {"bank"})
    assert np.allclose(acc.vectors()["bank"], [0.6, 0.8])


def test_a_word_cut_off_by_the_length_limit_gets_no_context_vector(mod):
    np = mod.np
    acc = mod.Accumulator()
    acc.add(["a", "b", "c"], [None, 0, 1, None], np.zeros((4, 2)), {"a", "b", "c"})
    assert set(acc.vectors()) == {"a", "b"}
