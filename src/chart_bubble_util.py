"""The data of a bubble chart (Data visualization, Bubble chart): one bubble per distinct (x, y) pair, sized by
how many rows have it (#1560).

A field whose values are all numbers is kept numeric, so Plotly draws it on a scale; anything else is a text
category. Pure: it takes a pandas DataFrame and imports nothing, so it is tested with real pandas.
"""


def _numeric(series):
    try:
        return series.astype(float)
    except (TypeError, ValueError):
        return None


def bubble_data(df, x_col, y_col, color_col=None):
    """(counts, numeric): counts has x_col, y_col (, color_col) and Frequency; numeric maps each axis to True when
    its values are numbers. Rows with a missing or "None" value are dropped."""
    cols = [x_col, y_col] + ([color_col] if color_col else [])
    df = df[cols].dropna()
    df = df[(df[x_col].astype(str) != "None") & (df[y_col].astype(str) != "None")].copy()
    numeric = {}
    for col in (x_col, y_col):
        as_number = _numeric(df[col])
        numeric[col] = as_number is not None
        df[col] = as_number if as_number is not None else df[col].astype(str)
    if color_col:
        df[color_col] = df[color_col].astype(str)
    return df.groupby(cols).size().reset_index(name="Frequency"), numeric


def category_order(values):
    """Distinct text categories in numeric order when they are numbers, else alphabetical."""
    vals = list(dict.fromkeys(values))
    try:
        return sorted(vals, key=float)
    except (TypeError, ValueError):
        return sorted(vals)


def size_max(max_frequency):
    """The largest bubble's diameter in pixels: 12 when every (x, y) pair occurs once, up to 60 for a pair seen 10
    or more times. A fixed 60 made 200 near-unique documents a row of overlapping blobs (#1560)."""
    return int(min(60, 12 + (max_frequency - 1) * 48 / 9))
