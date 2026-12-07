"""Word-rating lists (concreteness, iconicity): every rated word is looked up, including null, nan and none.

The concreteness list rates "null", "none", "true" and "false", the iconicity list "null" and "none". pandas reads
"null" (and "nan", "NA"...) as missing, and under pandas 3 astype(str) keeps a missing value as a float NaN, so
"_w.strip()" raised and the modules' "except Exception: lookup = {}" emptied the whole dictionary: every document
scored 0 words found, with no message (the corpus profiler's concreteness and iconicity tables had 0 rows).
"""

import os
import sys

import _real_pandas
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import word_ratings_util as wr  # noqa: E402


def test_lookup_lowercases_and_strips_words():
    assert wr.ratings_lookup(["Apple ", "dog"], [4.5, 4.9]) == {"apple": (4.5,), "dog": (4.9,)}


def test_lookup_skips_missing_and_blank_words_instead_of_failing():
    nan = float("nan")
    assert wr.ratings_lookup([nan, "", None, "cat"], [1, 2, 3, 4.1]) == {"cat": (4.1,)}


def test_lookup_keeps_several_values_per_word_and_coerces_them():
    got = wr.ratings_lookup(["null", "zip"], ["5.6", "x"], [1.8, 2])
    assert got["null"] == (5.6, 1.8)
    assert got["zip"][1] == 2.0 and got["zip"][0] != got["zip"][0]  # "x" is not a number: NaN


@pytest.fixture()
def real_pandas():
    try:
        pd, saved = _real_pandas.swap_in()
    except ImportError:
        pytest.skip("pandas is not installed")
    yield pd
    _real_pandas.swap_out(saved)


def test_csv_words_null_nan_none_stay_words(tmp_path, real_pandas):
    path = tmp_path / "ratings.csv"
    path.write_text("word,rating\nnull,5.6\nnan,2\nnone,4.4\nNA,1\n,3\napple,4.5\n", encoding="utf-8")
    df = wr.read_ratings_csv(str(path))
    lookup = wr.ratings_lookup(df["word"], df["rating"])
    assert set(lookup) == {"null", "nan", "none", "na", "apple"}
    assert lookup["null"] == (5.6,)
