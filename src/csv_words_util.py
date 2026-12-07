"""Read a csv without losing the words pandas takes for missing values.

pandas' read_csv turns the cells None, NA, null, NULL, nan and NaN into missing values. In the NLP Suite's tables
those are often words: the token "None" in a CoNLL table, "null" in a noun list, "nan" (grandmother). read_csv here
keeps them as text in a column of words, and still reads them as missing in a column whose other values are all
numbers (an R export writes NA for a missing number). Empty cells are missing, as before, and so are spreadsheet
codes that are never words (#N/A, N/A, n/a, <NA>...).

Options the caller passes win: keep_default_na=True gives pandas' own behaviour back, and with dtype given the
columns are left as read. Tested in tests/test_csv_words_util.py.

pandas is imported when a csv is read, not when this module is imported: GUIs import it at open (1.6.50 keeps
pandas out of a window's opening).
"""

# pandas' default missing-value strings that can be words in a text (checked against pandas 2.3 and 3.1)
WORD_LIKE_NA = ("None", "NA", "null", "NULL", "nan", "NaN")
# the rest of pandas' defaults: never words
NOT_WORDS_NA = [
    "",
    "#N/A",
    "#N/A N/A",
    "#NA",
    "-1.#IND",
    "-1.#QNAN",
    "-NaN",
    "-nan",
    "1.#IND",
    "1.#QNAN",
    "<NA>",
    "N/A",
    "n/a",
]


def _numbers_with_word_na(column):
    """The column as numbers when every value that is not a word-like NA is a number; otherwise None."""
    import pandas as pd

    is_na_word = column.isin(WORD_LIKE_NA)
    if not is_na_word.any():
        return None
    rest = column[~is_na_word & column.notna()]
    if rest.empty:  # nothing but None/NA/null: words, not a column of numbers
        return None
    numbers = pd.to_numeric(rest, errors="coerce")
    if numbers.isna().any():
        return None
    return pd.to_numeric(column.where(~is_na_word), errors="coerce")


def words_kept(df):
    """Columns of numbers that hold word-like NAs become numbers again; columns of words keep them."""
    import pandas as pd

    for name in df.columns:
        column = df[name]
        if pd.api.types.is_numeric_dtype(column) or pd.api.types.is_bool_dtype(column):
            continue
        numbers = _numbers_with_word_na(column)
        if numbers is not None:
            df[name] = numbers
    return df


def read_csv(*args, **kwargs):
    """pandas.read_csv, keeping None, NA, null and nan as words in text columns (see the module docstring)."""
    import pandas as pd

    if "keep_default_na" not in kwargs and "na_values" not in kwargs:
        kwargs["keep_default_na"] = False
        kwargs["na_values"] = NOT_WORDS_NA
        fix = "dtype" not in kwargs and "converters" not in kwargs
    else:
        fix = False
    result = pd.read_csv(*args, **kwargs)
    if not fix:
        return result
    try:
        is_table = isinstance(result, pd.DataFrame)
    except TypeError:  # pandas replaced by a test double
        return result
    if is_table:
        return words_kept(result)

    def chunks():
        for chunk in result:
            yield words_kept(chunk)

    return chunks()
