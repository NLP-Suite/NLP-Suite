"""Sample corpus (sample_corpus_main): by date in the filename (#1175, #987) and by Document ID, two options the
GUI offered that RUN answered with "not available yet".
"""

import datetime as dt

import pytest

from sample_corpus_util import date_matches, document_paths

D = dt.date(1899, 12, 18)


@pytest.mark.parametrize(
    "part, comparator, value, expected",
    [
        ("year", "=", 1899, True),
        ("year", "<>", 1899, False),
        ("year", ">=", 1900, False),
        ("year", "<", 1900, True),
        ("month", "=", 12, True),
        ("day", "<=", 17, False),
        ("Entire date", ">", dt.date(1899, 12, 1), True),
        ("Entire date", "=", dt.date(1899, 12, 18), True),
    ],
)
def test_compare_a_part_of_the_date(part, comparator, value, expected):
    assert date_matches(D, part, comparator, value) is expected


def test_distance_around_a_date():
    target = dt.date(1900, 1, 10)
    assert date_matches(D, "Entire date", "=", target, distance=30, distance_type="day")  # 23 days apart
    assert not date_matches(D, "Entire date", "=", target, distance=7, distance_type="day")
    assert date_matches(D, "Entire date", "<>", target, distance=7, distance_type="day")
    assert date_matches(D, "Entire date", "=", dt.date(1901, 6, 1), distance=2, distance_type="year")


def test_document_paths_from_hyperlinks_and_names(tmp_path):
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    for name in ("a.txt", "b.txt"):
        (corpus / name).write_text("x")
    elsewhere = tmp_path / "old" / "a.txt"  # the path the csv was written with, since moved
    docs = ['=hyperlink("' + str(elsewhere) + '")', "b.txt", "b.txt", "missing.txt"]
    found, not_found = document_paths(docs, str(corpus))
    assert found == [str(corpus / "a.txt"), str(corpus / "b.txt")]
    assert not_found == ["missing.txt"]
