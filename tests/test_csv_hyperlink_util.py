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


# ---- #1566: the tables of the charts by document also lacked the Document ID before the Document -------------------


def test_document_ids_are_read_from_the_table_the_charts_came_from(tmp_path):
    p = tmp_path / "in.csv"
    p.write_text(
        'Document ID,Document,Form\n1,"=hyperlink(""/c/a.txt"")",x\n2,/c/b.txt,y\n1,/c/a.txt,z\n', encoding="utf-8"
    )
    assert hl.document_ids(str(p)) == {"/c/a.txt": "1", "/c/b.txt": "2"}
    q = tmp_path / "no_ids.csv"
    q.write_text("Document,Form\n/c/a.txt,x\n", encoding="utf-8")
    assert hl.document_ids(str(q)) == {}


def test_the_document_id_goes_before_the_document_and_the_document_is_a_link(tmp_path):
    p = tmp_path / "chart.csv"
    p.write_text("Document,Adjective (JJ)\n/c/a.txt,181\n/c/b.txt,4\n", encoding="utf-8")
    assert hl.link_documents(str(p), {"/c/a.txt": "1", "/c/b.txt": "2"})
    assert p.read_text(encoding="utf-8").splitlines() == [
        "Document ID,Document,Adjective (JJ)",
        '1,"=hyperlink(""/c/a.txt"")",181',
        '2,"=hyperlink(""/c/b.txt"")",4',
    ]


def test_a_table_that_has_the_document_id_keeps_it(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("Document ID,Document,Lemma\n1,/c/a.txt,may\n", encoding="utf-8")
    assert hl.link_documents(str(p), {"/c/a.txt": "7"})
    assert p.read_text(encoding="utf-8").splitlines() == [
        "Document ID,Document,Lemma",
        '1,"=hyperlink(""/c/a.txt"")",may',
    ]


def test_without_ids_only_the_links_are_added(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("Document,N\n/c/a.txt,3\n", encoding="utf-8")
    assert hl.link_documents(str(p), {})
    assert p.read_text(encoding="utf-8").splitlines() == ["Document,N", '"=hyperlink(""/c/a.txt"")",3']
