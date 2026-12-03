"""t-SNE word maps on a tiny vocabulary (#1534): perplexity must stay below the number of words.

One short article with stopwords removed and a minimum count of 5 left fewer than 30 words, and scikit-learn
stopped with "perplexity must be less than n_samples". Since 1.6.39 the perplexity is capped; with fewer than two
words there is no map to draw at all, which now says so instead of failing.
"""

import importlib.util
import os
import sys
from unittest.mock import MagicMock, patch

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
with patch.dict(
    sys.modules,
    {"sklearn": MagicMock(), "sklearn.manifold": MagicMock(), "plotly": MagicMock(), "plotly.express": MagicMock()},
):
    _spec = importlib.util.spec_from_file_location("tsne_real", os.path.join(_SRC, "word2vec_tsne_plot_util.py"))
    tsne = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(tsne)


def test_perplexity_below_the_number_of_words():
    assert tsne.tsne_perplexity(2) == 1.0
    assert tsne.tsne_perplexity(12) == 11.0
    assert tsne.tsne_perplexity(31) == 30.0
    assert tsne.tsne_perplexity(5000) == 30.0  # scikit-learn's default


def test_no_map_for_fewer_than_two_words():
    assert tsne.tsne_perplexity(1) is None
    assert tsne.tsne_perplexity(0) is None
