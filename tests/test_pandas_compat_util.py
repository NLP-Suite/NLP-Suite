"""Helpers that behave the same on pandas 2 and pandas 3 (1.6.52, future-work 3.2).

pandas 3 stores text columns as the "str" dtype, not "object", so a test like dtype == "object" stops
recognising them: the statistics would then treat a text column as a number column.
"""

import importlib.util
import os

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
_spec = importlib.util.spec_from_file_location("pandas_compat_util_real", os.path.join(_SRC, "pandas_compat_util.py"))
compat = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(compat)


@pytest.fixture
def pd():
    try:
        real, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
    yield real
    _real_pandas.swap_out(saved)


@pytest.mark.parametrize("infer_string", [False, True])  # True: pandas 3's default, available on 2.3
def test_text_columns_are_text_on_pandas_2_and_3(pd, infer_string):
    with pd.option_context("future.infer_string", infer_string):
        df = pd.DataFrame({"word": ["a", "b"], "n": [1, 2], "x": [1.5, 2.5], "flag": [True, False]})
        assert compat.is_text_column(df["word"])
        assert not compat.is_text_column(df["n"])
        assert not compat.is_text_column(df["x"])
        assert not compat.is_text_column(df["flag"])
        if infer_string:
            assert df["word"].dtype != "object"  # what broke the old test


def test_rows_keep_each_columns_type(pd):
    # df.values upcast a frame of int and float columns to float: MALLET's Topic # 0, 1, 2 charted as 0.0, 1.0 (#1417)
    df = pd.DataFrame({"Topic #": [0, 1], "Weight": [0.25, 0.5], "Keywords": ["mob", "book"]})
    rows = compat.rows(df)
    assert rows == [[0, 0.25, "mob"], [1, 0.5, "book"]]
    assert type(rows[0][0]) is int


# order_column: the column that orders a time series. Both statistical tests parsed it with
# pd.to_datetime(..., infer_datetime_format=True): pandas 3 removed the argument, so every column, dates included,
# failed with "Could not parse dates" (Mann-Kendall wrote nothing); and under pandas 2 a numeric column such as
# Sentence ID was read as nanoseconds after 1970, so the change point was "1970-01-01".


def test_numbers_order_the_series_as_numbers(pd):
    values, kind = compat.order_column(pd.Series([3, 1, 2]))
    assert kind == "number" and list(values) == [3, 1, 2]


def test_numbers_written_as_text_are_numbers(pd):
    values, kind = compat.order_column(pd.Series(["10", "9", "11"]))
    assert kind == "number" and list(values) == [10, 9, 11]


def test_dates_are_parsed(pd):
    values, kind = compat.order_column(pd.Series(["2015-02-13", "2016-06-17", "2015-10-29"]))
    assert kind == "date"
    assert [d.strftime("%Y-%m-%d") for d in values] == ["2015-02-13", "2016-06-17", "2015-10-29"]


def test_text_that_is_neither_is_reported(pd):
    values, kind = compat.order_column(pd.Series(["spring", "summer", "fall"]))
    assert kind is None and values is None
