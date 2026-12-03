"""Small helpers that behave the same on pandas 2 and pandas 3 (pandas 3 is planned for 1.6.52).

pandas is imported inside each function, so importing this module costs nothing at a GUI's start.
"""


def is_text_column(series):
    """True for a column of text: dtype "object" on pandas 2, "str" on pandas 3 (and on 2.3 with
    future.infer_string). dtype == "object" alone misses the pandas 3 case."""
    from pandas.api import types

    return types.is_object_dtype(series.dtype) or types.is_string_dtype(series.dtype)
