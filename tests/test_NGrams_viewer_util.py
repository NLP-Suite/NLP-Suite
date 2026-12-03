"""N-grams VIEWER (#1489, #482): how often each search word or phrase occurs per period of the dates in the filenames.

The VIEWER showed "temporarily disconnected" since 2024. NGrams_viewer_util.viewer_table is the pure part: dated
texts in, one row per period and search term out, with the count, the words in the period and the count per 10,000
words (periods with more text are not favoured), zeros included so every term has a value in every period.
"""

import datetime as dt
import importlib.util
import os

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
_spec = importlib.util.spec_from_file_location("ngrams_viewer_real", os.path.join(_SRC, "NGrams_viewer_util.py"))
v = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v)


def test_periods():
    d = dt.date(1899, 12, 18)
    assert v.period_label(d, "year") == "1899"
    assert v.period_label(d, "quarter") == "1899-Q4"
    assert v.period_label(d, "month") == "1899-12"
    assert v.period_label(d, "group of years", number_of_years=10, first_year=1891) == "1891-1900"
    assert v.period_label(dt.date(1901, 1, 1), "group of years", number_of_years=10, first_year=1891) == "1901-1910"


def test_count_exact_partial_case_and_phrases():
    text = "The lynching. A lynched man; mob violence, Mob  violence and the mob."
    assert v.count_term(text, "mob", case_sensitive=True, exact=True) == 2  # "Mob" is another word
    assert v.count_term(text, "mob", case_sensitive=False, exact=True) == 3
    assert v.count_term(text, "lynch", case_sensitive=True, exact=True) == 0
    assert v.count_term(text, "lynch", case_sensitive=True, exact=False) == 2
    assert v.count_term(text, "mob violence", case_sensitive=False, exact=True) == 2  # any spacing between words


def test_table_per_period_with_zeros_and_rate():
    docs = [
        (dt.date(1899, 3, 1), "mob mob crowd"),
        (dt.date(1899, 11, 2), "crowd and more words here today"),
        (dt.date(1901, 5, 5), "mob"),
    ]
    rows = v.viewer_table(docs, ["mob", "crowd"], "year")
    assert [(r["Period"], r["Search word(s)"], r["Frequency"], r["Words in period"]) for r in rows] == [
        ("1899", "mob", 2, 9),
        ("1899", "crowd", 2, 9),
        ("1901", "mob", 1, 1),
        ("1901", "crowd", 0, 1),
    ]
    assert rows[0]["Frequency per 10,000 words"] == round(2 / 9 * 10000, 2)


def test_search_words_split_on_commas():
    assert v.search_terms(" mob violence, lynch ,, crowd, lynch ") == ["mob violence", "lynch", "crowd"]
