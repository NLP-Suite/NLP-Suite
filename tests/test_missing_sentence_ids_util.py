"""#765: a row for every sentence of every document, so charts by sentence index show the sentences with no values.

The old loop counted each document's sentences by running Stanza's tokenizer on its text (about 0.3 s a
document); the CoNLL table already gives the count. It also added a zero row for the sentence before each gap,
which already had a row, and never added the sentences after a document's last value."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import missing_sentence_ids_util as ms  # noqa: E402

HEADER = ["Form", "Category", "Frequency", "Sentence ID", "Document ID", "Document"]


def _rows():
    return [
        ["police", "person", 2, 2, 1, "a.txt"],
        ["army", "group", 1, 2, 1, "a.txt"],
        ["crowd", "group", 1, 5, 1, "a.txt"],
        ["mob", "group", 1, 1, 2, "b.txt"],
    ]


def test_every_sentence_once_with_counts():
    out = ms.fill(_rows(), HEADER, {1: 6, 2: 3})
    assert [(r[4], r[3]) for r in out] == [
        (1, 1), (1, 2), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
        (2, 1), (2, 2), (2, 3),
    ]  # fmt: skip


def test_filler_rows():
    out = ms.fill(_rows(), HEADER, {1: 6, 2: 3})
    assert out[0] == ["", "", 0, 1, 1, "a.txt"]  # 0 in the frequency columns, blank elsewhere
    assert out[1] == _rows()[0] and out[2] == _rows()[1]  # the document's rows in their order


def test_without_a_count_up_to_the_last_value():
    out = ms.fill(_rows(), HEADER, {})
    assert [(r[4], r[3]) for r in out] == [(1, 1), (1, 2), (1, 2), (1, 3), (1, 4), (1, 5), (2, 1)]


def test_unsorted_input_and_header_positions():
    rows = list(reversed(_rows()))
    out = ms.fill(rows, HEADER, {1: 5, 2: 1})
    assert [(r[4], r[3]) for r in out] == [(1, 1), (1, 2), (1, 2), (1, 3), (1, 4), (1, 5), (2, 1)]
    assert ms.frequency_positions(["Form", "Frequency", "Mean score", "Number of words", "Sentence ID"]) == [1, 2, 3]


def test_counts_from_a_conll_table():
    header = ["ID", "Form", "Sentence ID", "Document ID"]
    conll = [[1, "a", 1, 1], [1, "b", 7, 1], [1, "c", 3, 2], ["", "", "", ""]]
    assert ms.counts_from_conll(conll, header) == {1: 7, 2: 3}
