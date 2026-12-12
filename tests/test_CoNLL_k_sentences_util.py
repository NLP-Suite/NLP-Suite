"""The repetition finder (CoNLL_k_sentences_util.k_sent) on a document of K sentences or fewer.

Its "Last K sentences" are then empty, and current pandas sums an empty text column to '', so int('') stopped every
advanced analysis of a 300-article corpus. Needs the real pandas; skipped without it (as in CI)."""

import csv
import importlib
import sys

import _real_pandas
import pytest

HEADER = ["ID", "Form", "Lemma", "POS", "NER", "Head", "DepRel", "Sentence ID", "Document ID", "Document"]


@pytest.fixture
def k_sentences():
    try:
        _, saved = _real_pandas.swap_in()
    except ImportError:
        pytest.skip("pandas not installed")
    names = ("CoNLL_k_sentences_util", "csv_words_util")
    before = {n: sys.modules.pop(n) for n in names if n in sys.modules}
    try:
        yield importlib.import_module("CoNLL_k_sentences_util")
    finally:
        for n in names:
            sys.modules.pop(n, None)
        sys.modules.update(before)
        _real_pandas.swap_out(saved)


def test_a_document_of_k_sentences_or_fewer(k_sentences, tmp_path, monkeypatch):
    rows = [["1", "Dogs", "dog", "NOUN", "O", "2", "nsubj", "1", "1", "short.txt"],
            ["2", "bark", "bark", "VERB", "O", "0", "root", "1", "1", "short.txt"]]  # fmt: skip
    for sid in "123":
        rows.append(["1", "Cats", "cat", "NOUN", "O", "2", "nsubj", sid, "2", "long.txt"])
        rows.append(["2", "sleep", "sleep", "VERB", "O", "0", "root", sid, "2", "long.txt"])
    table = tmp_path / "conll.csv"
    with open(table, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([HEADER] + rows)
    files = k_sentences.IO_files_util
    monkeypatch.setattr(files, "make_output_subdirectory", lambda *a, **k: str(tmp_path))
    monkeypatch.setattr(files, "generate_output_file_name", lambda *a, **k: str(tmp_path / (a[4][-5:] + ".csv")))
    monkeypatch.setattr(k_sentences.charts_util, "plot", lambda *a, **k: None)
    _, written = k_sentences.k_sent(str(table), str(tmp_path), "Excel", "", 1, 1)
    with open(written[0], encoding="utf-8", newline="") as f:
        got = [
            (r["Document"], r["First/Last Sentences"], r["Words Count"], r["Nouns Count"]) for r in csv.DictReader(f)
        ]
    assert got == [("short.txt", "First", "2", "1"), ("short.txt", "Last", "0", "0"),
                   ("long.txt", "First", "2", "1"), ("long.txt", "Last", "2", "1")]  # fmt: skip
