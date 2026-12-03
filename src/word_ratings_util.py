"""Word-rating lists (Brysbaert concreteness, Winter iconicity): read them and look words up.

The lists rate real words that pandas would read as missing values ("null", "none", "nan", "NA"), so they are
read with only empty cells as missing, and the lookup skips a missing or blank word instead of failing on it.
Tested in tests/test_word_ratings_util.py.
"""


def read_ratings_csv(path):
    """The ratings csv as a DataFrame, with "null", "nan", "none", "NA"... kept as words (only empty cells are
    missing)."""
    import pandas as pd

    return pd.read_csv(path, encoding="utf-8", on_bad_lines="skip", keep_default_na=False, na_values=[""])


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return float("nan")


def ratings_lookup(words, *value_columns):
    """{lower-case word: (value, ...)} from a column of words and one or more columns of values. Missing or blank
    words are skipped; a value that is not a number becomes NaN."""
    lookup = {}
    for word, *values in zip(words, *value_columns, strict=True):
        if not isinstance(word, str) or not word.strip():
            continue
        lookup[word.strip().lower()] = tuple(_number(v) for v in values)
    return lookup
