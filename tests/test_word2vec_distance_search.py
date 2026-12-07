"""Word2Vec's "Select distance file" (#1535, #1536): search a previously computed distance csv for keyword pairs.

The GUI let users pick the file but nothing read it. The search keeps the pairs that contain a keyword, closest
first: highest cosine similarity, or smallest Euclidean distance.
"""

import importlib.util
import os
import sys
from unittest.mock import MagicMock

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture
def mod():
    try:
        real, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
    spec = importlib.util.spec_from_file_location("w2v_dist_real", os.path.join(_SRC, "word2vec_distances_util.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("charts_util", MagicMock())
    spec.loader.exec_module(module)
    yield module, real
    _real_pandas.swap_out(saved)


def _cos(pd):
    return pd.DataFrame(
        {
            "Word_1": ["good", "good", "novel", "family"],
            "Word_2": ["novel", "family", "family", "home"],
            "Word_1_2": ["good_novel", "good_family", "novel_family", "family_home"],
            "Cosine similarity": [0.14, 0.03, 0.30, 0.50],
        }
    )


def test_cosine_pairs_with_a_keyword_highest_first(mod):
    m, pd = mod
    out = m.search_distance_table(_cos(pd), ["family"])
    assert out["Word_1_2"].tolist() == ["family_home", "novel_family", "good_family"]


def test_euclidean_pairs_smallest_first_and_several_keywords(mod):
    m, pd = mod
    df = _cos(pd).rename(columns={"Cosine similarity": "n-dimensional Euclidean distance"})
    out = m.search_distance_table(df, ["good", "home"])
    assert out["Word_1_2"].tolist() == ["good_family", "good_novel", "family_home"]


def test_not_a_distance_file(mod):
    m, pd = mod
    with pytest.raises(ValueError, match="Word_1"):
        m.search_distance_table(pd.DataFrame({"Word": ["a"], "Neighbour 1": ["b"]}), ["a"])
