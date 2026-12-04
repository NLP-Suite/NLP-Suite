"""#1566: the by-document frequency table had plain paths in its Document column; they are hyperlinks again."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import csv_hyperlink_util as hl  # noqa: E402


def test_documents_become_hyperlinks(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("Document ID,Document,Lemma\n1,/c/a b.txt,may\n2,/c/b.txt,can\n", encoding="utf-8")
    assert hl.hyperlink_documents(str(p))
    assert p.read_text(encoding="utf-8").splitlines() == [
        "Document ID,Document,Lemma",
        '1,"=hyperlink(""/c/a b.txt"")",may',
        '2,"=hyperlink(""/c/b.txt"")",can',
    ]


def test_already_dressed_and_too_long_are_left_alone():
    assert hl.dress('=hyperlink("/c/a.txt")') == '=hyperlink("/c/a.txt")'
    long_path = "/c/" + "x" * 300 + ".txt"
    assert hl.dress(long_path) == long_path
    assert hl.dress("") == ""


def test_no_document_column_no_change(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("Lemma,Count\nmay,2\n", encoding="utf-8")
    assert not hl.hyperlink_documents(str(p))
    assert p.read_text(encoding="utf-8") == "Lemma,Count\nmay,2\n"


def test_undress():
    assert hl.undress('=hyperlink("/c/a b.txt")') == "/c/a b.txt"
    assert hl.undress("/c/a.txt") == "/c/a.txt"
