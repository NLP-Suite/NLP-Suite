"""#1837: the rows of *_ungroup_stats.csv.

compute_csv_column_statistics_NoGroupBy built each row by printing a tuple of statistics and splitting the text
on commas. Under NumPy 2 the scalars print as np.int64(5), so the cells read "np.int645", and mode() is a whole
Series whose printout (index, values, Name, dtype) went into one cell, shifting the cells after it when a column
had several modes. The row now comes from the values themselves.
"""

import ast
import math
import os
from typing import Any

import _real_pandas
import pytest

# conftest stubs statistics_csv_util, and loading the real one drags in scipy, which cannot be imported twice
# beside the swapped numpy. The helpers need only math, so they are taken from the source and run on their own.
_SRC = os.path.join(os.path.dirname(__file__), "..", "src", "statistics_csv_util.py")


_tree = ast.parse(open(_SRC, encoding="utf-8").read())
_ns: dict[str, Any] = {"math": math}
exec(
    compile(
        ast.Module([n for n in _tree.body if getattr(n, "name", "") in ("_plain", "ungrouped_stats_row")], []),
        _SRC,
        "exec",
    ),
    _ns,
)
ungrouped_stats_row = _ns["ungrouped_stats_row"]


@pytest.fixture
def real_pd():
    try:
        pd, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
        return
    yield pd
    _real_pandas.swap_out(saved)


def test_a_row_has_one_plain_number_per_statistic(real_pd):
    s = real_pd.Series([1, 2, 2, 3, 7], name="Words")
    row = ungrouped_stats_row(s, 3)
    assert len(row) == 13
    assert row[:5] == [3, 15, 3.0, 2, 2.0]  # documents, sum, mean, mode, median
    assert row[6:8] == [1, 7]  # minimum, maximum
    assert all(type(v) in (int, float, str) for v in row)
    assert not any("np." in str(v) or "dtype" in str(v) for v in row)


def test_several_modes_share_one_cell(real_pd):
    s = real_pd.Series([1.5, 1.5, 4.0, 4.0, 9.0])
    row = ungrouped_stats_row(s, 1)
    assert len(row) == 13
    assert row[3] == "1.5; 4.0"


def test_too_few_values_for_skewness_give_empty_cells_not_nan_text(real_pd):
    row = ungrouped_stats_row(real_pd.Series([5, 5]), 1)
    assert len(row) == 13
    assert row[8] == "" and row[9] == ""  # skewness, kurtosis need 3 and 4 values


def _stats_headers():
    for node in _tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "STATS_HEADERS":
            return ast.literal_eval(node.value)
    raise AssertionError("statistics_csv_util has no STATS_HEADERS")


def test_the_sum_is_headed_sum_not_count():
    # the column held the sum of the values under the header "Count" (VADER's Sentence ID "Count" 7782),
    # in the ungrouped and the grouped statistics alike (their aggregation is pandas' "sum")
    headers = _stats_headers()
    assert headers[0] == "Sum"
    assert "Count" not in headers
    assert len(headers) == 12  # ungrouped_stats_row's values after the number of documents
    src = open(_SRC, encoding="utf-8").read()
    assert src.count('"Count",') == 0


def test_the_csv_is_read_once_not_once_per_column():
    # compute_csv_column_statistics_NoGroupBy read the whole csv again for each column (future-work, Found for 1.6.60)
    (func,) = [n for n in _tree.body if getattr(n, "name", "") == "compute_csv_column_statistics_NoGroupBy"]
    for loop in [n for n in ast.walk(func) if isinstance(n, ast.For)]:
        calls = [n for n in ast.walk(loop) if isinstance(n, ast.Call)]
        names = {getattr(c.func, "attr", getattr(c.func, "id", "")) for c in calls}
        assert "read_csv" not in names
        assert "get_csvfile_headers" not in names or "nDocs" in ast.unparse(loop)  # once, at the first numeric column
