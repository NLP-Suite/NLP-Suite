"""Small helpers that behave the same on pandas 2 and pandas 3 (pandas 3 is planned for 1.6.52).

pandas is imported inside each function, so importing this module costs nothing at a GUI's start.
"""


def is_text_column(series):
    """True for a column of text: dtype "object" on pandas 2, "str" on pandas 3 (and on 2.3 with
    future.infer_string). dtype == "object" alone misses the pandas 3 case."""
    from pandas.api import types

    return types.is_object_dtype(series.dtype) or types.is_string_dtype(series.dtype)


def rows(df):
    """The rows of a DataFrame as lists, each value keeping its column's type. df.values.tolist() turns a frame
    with int and float columns into floats: MALLET's Topic # 0, 1, 2 came out as 0.0, 1.0, 2.0 in charts (#1417)."""
    return df.astype(object).values.tolist()


def order_column(series):
    """(values, kind) for the column that orders a time series (Mann-Kendall, change point): kind "number"
    (Sentence ID, a year: the numbers themselves), "date" (parsed dates), or (None, None) when it is neither.
    pandas 3 removed to_datetime's infer_datetime_format, so the old parse failed for every column; and pandas 2
    read numbers as nanoseconds after 1970 (the change point of a series by Sentence ID was "1970-01-01")."""
    import pandas as pd

    numbers = pd.to_numeric(series, errors="coerce")
    if len(series) and numbers.notna().all():
        return numbers, "number"
    try:
        return pd.to_datetime(series, format="mixed"), "date"
    except (ValueError, TypeError, OverflowError):
        return None, None
