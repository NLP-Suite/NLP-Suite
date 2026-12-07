"""vocd-D gives the same value every time it is run on the same text.

vocd-D estimates D from the type/token ratio of many random samples of 35-50 tokens. The samples were drawn with
numpy's global, unseeded generator, so two runs on the same corpus differed by up to 4 points and the release
sweep had to ignore the column. The samples now come from a generator seeded inside _vocd.
"""

import importlib.util
import os
import sys

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")

TEXT = (
    "the cat sat on the mat and the dog lay by the door while rain fell on the roof of the old house "
    "where an old man read a long book about ships and the sea and storms that broke the masts of ships "
    "far from any port or town or harbour light"
).split()


@pytest.fixture
def ld():
    try:
        _pd, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas/numpy not available: {exc}")
    sys.path.insert(0, _SRC)
    spec = importlib.util.spec_from_file_location(
        "lexical_diversity_real", os.path.join(_SRC, "statistics_corpus_lexical_diversity_util.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yield module
    sys.path.remove(_SRC)
    _real_pandas.swap_out(saved)


def test_vocd_is_the_same_on_every_run(ld):
    first = ld._vocd(TEXT)
    for seed in (1, 2, 3):
        ld.np.random.seed(seed)  # numpy's global generator must not matter
        assert ld._vocd(TEXT) == first


def test_vocd_is_still_an_estimate_in_range(ld):
    assert 10 <= ld._vocd(TEXT) < 200


def test_vocd_of_a_short_text_is_zero(ld):
    assert ld._vocd(TEXT[:20]) == 0.0
