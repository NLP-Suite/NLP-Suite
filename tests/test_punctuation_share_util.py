"""#1573: ! and ? as a share of all punctuation marks, by document."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import punctuation_share_util as ps  # noqa: E402


def test_punctuation_tokens():
    assert all(ps.is_punctuation(t) for t in [".", "!", "?!", "...", "“", "—", ","])
    assert not any(ps.is_punctuation(t) for t in ["", "a", "don't", "3", "$"])


def test_counts():
    tokens = ["Run", "!", "Why", "?", "Well", ",", "no", "?!", "."]
    assert ps.count(tokens) == (2, 2, 5)


def test_shares_and_corpus_row():
    rows = ps.share_rows([(1, "a.txt", 2, 1, 10), (2, "b.txt", 0, 0, 0)])
    assert rows[0] == [1, "a.txt", 2, 1, 10, 20.0, 10.0]
    assert rows[1] == [2, "b.txt", 0, 0, 0, 0.0, 0.0]
    assert rows[2] == ["", "All documents", 2, 1, 10, 20.0, 10.0]
