"""IO_csv_util.remove_hyperlinks: the same table as before, with each document's name looked up once, not once per row
(a million disk checks per N-grams run on 300 articles). Needs the real pandas; skipped without it (as in CI)."""

import csv
import importlib
import sys

import _real_pandas
import pytest


@pytest.fixture
def csv_util():
    try:
        _, saved = _real_pandas.swap_in()
    except ImportError:
        pytest.skip("pandas not installed")
    names = ("IO_csv_util", "IO_files_util", "csv_words_util")
    before = {n: sys.modules.pop(n) for n in names if n in sys.modules}
    try:
        yield importlib.import_module("IO_csv_util")
    finally:
        for n in names:
            sys.modules.pop(n, None)
        sys.modules.update(before)
        _real_pandas.swap_out(saved)


def test_each_document_is_looked_up_once(csv_util, tmp_path, monkeypatch):
    docs = [tmp_path / "a.txt", tmp_path / "b, c.txt"]
    for d in docs:
        d.write_text("x", encoding="utf-8")
    cells = ['=hyperlink("' + str(d) + '")' for d in docs] + ["no such file.txt", ""]
    rows = [[str(i), cells[i % 4]] for i in range(40)]
    table = tmp_path / "t.csv"
    with open(table, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([["n", "Document"]] + rows)
    lookup, calls = csv_util.IO_files_util.getFilename, []
    monkeypatch.setattr(csv_util.IO_files_util, "getFilename", lambda v: calls.append(v) or lookup(v))
    ok, path = csv_util.remove_hyperlinks(str(table))
    with open(path, encoding="utf-8", newline="") as f:
        got = [r["Document"] for r in csv.DictReader(f)]
    assert ok and got == [[str(docs[0]), str(docs[1]), "no such file.txt", ""][i % 4] for i in range(40)]
    assert len(calls) == 4
