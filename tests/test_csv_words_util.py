"""The shared csv reader keeps words that pandas would read as missing values.

pandas reads None, NA, null, NULL, nan and NaN as missing by default, so a CoNLL or n-gram table lost the token
"None" ("None of them came") and the noun list lost "null". csv_words_util.read_csv keeps them as text, except in
a column whose other values are all numbers, where they still mean missing (an R export writes NA for a missing
number). Empty cells are missing as before.
"""

import io
import os
import sys

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture
def mod():
    try:
        pd, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
    import importlib.util

    spec = importlib.util.spec_from_file_location("csv_words_util_real", os.path.join(_SRC, "csv_words_util.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yield module, pd
    _real_pandas.swap_out(saved)


CSV = "Form,Count,Score\nNone,3,NA\nnull,2,1.5\nNA,1,\ndog,4,2\nnan,5,null\n"


def test_words_are_kept_in_a_text_column(mod):
    m, pd = mod
    df = m.read_csv(io.StringIO(CSV))
    assert list(df["Form"]) == ["None", "null", "NA", "dog", "nan"]


def test_a_number_column_still_reads_na_and_empty_as_missing(mod):
    m, pd = mod
    df = m.read_csv(io.StringIO(CSV))
    assert pd.api.types.is_numeric_dtype(df["Score"])
    assert df["Score"].isna().tolist() == [True, False, True, False, True]
    assert df["Count"].tolist() == [3, 2, 1, 4, 5]


def test_an_empty_cell_in_a_text_column_is_missing(mod):
    m, pd = mod
    df = m.read_csv(io.StringIO("Form,Lemma\nNone,\ncat,cat\n"))
    assert df["Form"].tolist() == ["None", "cat"]
    assert pd.isna(df["Lemma"].iloc[0])


def test_spreadsheet_error_codes_are_still_missing(mod):
    m, pd = mod
    df = m.read_csv(io.StringIO("Word,Value\ncat,#N/A\ndog,N/A\nNone,3\n"))
    assert df["Value"].isna().tolist() == [True, True, False]
    assert df["Word"].tolist() == ["cat", "dog", "None"]


def test_caller_options_win(mod):
    m, pd = mod
    df = m.read_csv(io.StringIO(CSV), keep_default_na=True)
    assert df["Form"].isna().sum() == 4  # pandas' own default, when asked for: None, null, NA, nan
    df = m.read_csv(io.StringIO(CSV), dtype=str)
    assert df["Score"].tolist()[0] == "NA"  # a caller's dtype is left alone


def test_a_column_of_only_none_is_words(mod):
    m, pd = mod
    df = m.read_csv(io.StringIO("Form,Count\nNone,1\nnull,2\n"))
    assert df["Form"].tolist() == ["None", "null"]


def test_chunks_pass_through(mod):
    m, pd = mod
    chunks = list(m.read_csv(io.StringIO(CSV), chunksize=2))
    assert [len(c) for c in chunks] == [2, 2, 1]
    assert chunks[0]["Form"].tolist() == ["None", "null"]
