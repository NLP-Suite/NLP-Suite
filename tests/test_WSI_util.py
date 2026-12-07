"""Tests for src/WSI_util.py.

Split from test_WSI.py (23 Nov 2026), whose docstring was:

Word sense induction (WSI_classes / WSI_util): the helpers that pick WHICH vector and WHICH k.

The keyword's vector used to be read one position too early: the model input starts with [CLS], the
wordpiece list does not, so position token_i held the PREVIOUS wordpiece. Senses were induced from the
word before the keyword. The k-means range also dropped its maximum, and a single keyword missing
from the corpus aborted the run.
"""

import sys
from unittest.mock import MagicMock

for _mod in (
    "sklearn",
    "sklearn.metrics",
    "sklearn.cluster",
    "sklearn.metrics.pairwise",
    "torch",
    "torch.nn",
    "transformers",
    "tqdm",
):
    sys.modules.setdefault(_mod, MagicMock())


import WSI_util  # noqa: E402


class TestParseKeywords:
    def test_comma_separated_lowercased(self):
        assert WSI_util.parse_keywords(" Bank, river ,BANK,, ") == ["bank", "river"]

    def test_csv_dictionary_file(self, tmp_path):
        # the "Select dictionary file" button puts the csv PATH into the keywords widget
        f = tmp_path / "words.csv"
        f.write_text("Bank,finance\nSpring\n\nbank\n", encoding="utf-8")
        assert WSI_util.parse_keywords(str(f)) == ["bank", "spring"]


class TestSplitFoundMissing:
    def test_splits_in_input_order(self):
        sents = [(0, "we sat on the bank", "a.txt"), (1, "spring came early", "b.txt")]
        assert WSI_util.split_found_missing(sents, ["spring", "gaze", "bank"]) == (["spring", "bank"], ["gaze"])

    def test_whole_words_only(self):
        sents = [(0, "the banker left", "a.txt")]
        assert WSI_util.split_found_missing(sents, ["bank"]) == ([], ["bank"])


def test_a_rare_keyword_is_skipped_not_fatal(monkeypatch, tmp_path):
    """A keyword too rare to cluster stopped the whole run with an uncaught ValueError, after its error box,
    and the other keywords got nothing (tool sweep, 4 Dec 2026: "book" on a 100-document corpus). Now it is
    skipped, the others are clustered, and one warning names the skipped words."""
    import WSI_classes

    class FakeClusterer:
        def __init__(self, *a):
            pass

        def get_batches(self, seq, batch_size):
            return seq, None, None, None

        def get_embeddings(self, data, *a):
            return data, False

        def group_wordpiece(self, embeddings, w, do_wordpiece):
            return embeddings

        def cluster_embeddings(self, data, k_range, w, lamb=10000):
            if w == "book":
                raise WSI_classes.TooFewOccurrences(w, len(data), 2)
            return {"k": 2}

    warned = []
    monkeypatch.setattr(WSI_util, "Clusterer", FakeClusterer)
    monkeypatch.setattr(WSI_util, "_bert_first_download_alert_wsi", lambda: None)
    monkeypatch.setattr(WSI_util.mb, "showwarning", lambda **k: warned.append(k["message"]))
    monkeypatch.setattr(WSI_util.np, "save", lambda *a: None)
    monkeypatch.setattr(WSI_util, "tqdm", lambda items, **k: items)  # stubbed in this file
    sents = [(0, "the bank of the river"), (1, "a bank loan"), (2, "one book")]
    kept = WSI_util.get_centroids(sents, ["bank", "book"], str(tmp_path), (2, 3))
    assert kept == ["bank"]
    assert len(warned) == 1 and '"book"' in warned[0]
