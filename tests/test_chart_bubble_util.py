"""Bubble chart data (#1560): numeric fields are plotted as numbers, not as text categories.

With every value cast to text, 200 documents' word counts became 200 equally spaced categories, each bubble the
same size, and Plotly Express put the first y category at the top, so the y-axis ran from small at the top to
large at the bottom.
"""

import importlib.util
import os

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
_spec = importlib.util.spec_from_file_location("chart_bubble_util_real", os.path.join(_SRC, "chart_bubble_util.py"))
bubble = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bubble)


@pytest.fixture
def pd():
    try:
        real, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
    yield real
    _real_pandas.swap_out(saved)


def test_numeric_fields_stay_numbers(pd):
    df = pd.DataFrame({"Words": [9000, 2000, 2000, 120], "Syllables": [12000, 2700, 2700, 150]})
    counts, numeric = bubble.bubble_data(df, "Words", "Syllables")
    assert numeric == {"Words": True, "Syllables": True}
    assert pd.api.types.is_numeric_dtype(counts["Words"]) and pd.api.types.is_numeric_dtype(counts["Syllables"])
    assert counts.set_index("Words")["Frequency"].to_dict() == {120: 1, 2000: 2, 9000: 1}


def test_text_fields_stay_categories_and_none_is_dropped(pd):
    df = pd.DataFrame({"NER": ["PERSON", "ORG", "PERSON", None], "Length": ["3", "10", "3", "4"]})
    counts, numeric = bubble.bubble_data(df, "NER", "Length")
    assert numeric == {"NER": False, "Length": True}
    assert sorted(counts["NER"]) == ["ORG", "PERSON"]
    assert counts.loc[counts["NER"] == "PERSON", "Frequency"].item() == 2


def test_category_order_is_numeric_then_alphabetical():
    assert bubble.category_order(["10", "2", "3"]) == ["2", "3", "10"]
    assert bubble.category_order(["b", "a", "b"]) == ["a", "b"]


def test_largest_bubble_grows_with_the_largest_count():
    # all pairs distinct: small dots, not 60-pixel blobs; a pair seen 10+ times: the full size
    assert bubble.size_max(1) == 12
    assert bubble.size_max(2) < bubble.size_max(5) < bubble.size_max(10) == 60
    assert bubble.size_max(500) == 60
