"""Regression tests for the "By Document" chart shape (1.6.4 fixed it with no test).

Before 1.6.4 a multi-value distribution charted by Document drew the real series plus an empty 'Frequency_<group>'
one, and the per-document values showed only in the data sheet. Now the data's size picks the shape: a grouped
bar chart, the smaller dimension as coloured series; field totals when that would be illegible.
"""

import importlib.util
import os

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
_spec = importlib.util.spec_from_file_location("chart_shape_util_real", os.path.join(_SRC, "chart_shape_util.py"))
shape = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(shape)


@pytest.fixture
def pd():
    try:
        real, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
    yield real
    _real_pandas.swap_out(saved)


def _long(pd, n_docs, n_values):
    rows = []
    for d in range(n_docs):
        for v in range(n_values):
            rows.append({"Document": f"/corpus/doc{d}.txt", "Type": f"T{v}", "Frequency_Type": d + v + 1})
    return pd.DataFrame(rows)


def test_more_values_than_documents_one_series_per_document(pd):
    out = shape.choose_grouped_chart(_long(pd, 3, 5), "Document", "Type", "Frequency_Type")
    assert out["grouped"] and not out["too_big"]
    assert out["x_field"] == "Type"
    # legend labels are the documents' names, without path or extension, and no empty 'Frequency_' series
    assert [c for _, c in out["columns_list"]] == ["doc0", "doc1", "doc2"]
    assert list(out["chart_data"].columns) == ["Type", "doc0", "doc1", "doc2"]
    row = out["chart_data"].set_index("Type").loc["T4"]
    assert (row["doc0"], row["doc2"]) == (5, 7)


def test_more_documents_than_values_one_series_per_value(pd):
    out = shape.choose_grouped_chart(_long(pd, 20, 3), "Document", "Type", "Frequency_Type")
    assert out["grouped"]
    assert out["x_field"] == "Document"
    assert [c for _, c in out["columns_list"]] == ["T0", "T1", "T2"]


def test_too_many_for_a_grouped_chart_gives_totals_and_asks_for_a_heatmap(pd):
    data = _long(pd, 50, 30)
    out = shape.choose_grouped_chart(data, "Document", "Type", "Frequency_Type")
    assert not out["grouped"] and out["too_big"]
    assert out["columns_list"] == [["Type", "Count"]]
    totals = out["chart_data"].set_index("Type")["Count"]
    assert totals["T0"] == data[data["Type"] == "T0"]["Frequency_Type"].sum()


def test_one_document_gives_totals_without_a_heatmap(pd):
    out = shape.choose_grouped_chart(_long(pd, 1, 5), "Document", "Type", "Frequency_Type")
    assert not out["grouped"] and not out["too_big"]


def test_documents_with_the_same_name_get_distinct_labels(pd):
    data = pd.DataFrame(
        [
            {"Document": "/a/story.txt", "Type": "DATE", "Frequency_Type": 1},
            {"Document": "/b/story.txt", "Type": "DATE", "Frequency_Type": 2},
            {"Document": "/a/story.txt", "Type": "TIME", "Frequency_Type": 3},
        ]
    )
    out = shape.choose_grouped_chart(data, "Document", "Type", "Frequency_Type")
    assert sorted(c for _, c in out["columns_list"]) == ["story", "story (2)"]
