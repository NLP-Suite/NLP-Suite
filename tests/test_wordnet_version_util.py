"""The WordNet version setting: WordNet 3.0 (2006, the default) or Open English WordNet (2025).

The WordNet aggregation tools (zoom in/out, by sentence; also used by SVO and the corpus profiler) read the
setting. Unset, they use WordNet 3.0 as before. SentiWordNet scores WordNet 3.0's synsets and is not affected.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import wordnet_version_util as wv  # noqa: E402


def test_unset_is_wordnet_3(tmp_path):
    assert wv.read_choice(str(tmp_path)) == wv.WORDNET_30
    assert wv.nltk_corpus(str(tmp_path)) == "wordnet"


def test_open_english_wordnet_is_saved_and_read(tmp_path):
    wv.save_choice(str(tmp_path), wv.label_for(wv.OEWN))
    assert wv.read_choice(str(tmp_path)) == wv.OEWN
    assert wv.nltk_corpus(str(tmp_path)) == "english_wordnet"


def test_back_to_wordnet_3(tmp_path):
    wv.save_choice(str(tmp_path), wv.label_for(wv.OEWN))
    wv.save_choice(str(tmp_path), wv.label_for(wv.WORDNET_30))
    assert wv.nltk_corpus(str(tmp_path)) == "wordnet"


def test_an_unknown_value_is_wordnet_3(tmp_path):
    (tmp_path / wv.CONFIG_FILE).write_text("WordNet\nsomething else\n", encoding="utf-8")
    assert wv.read_choice(str(tmp_path)) == wv.WORDNET_30


def test_labels_name_both_versions():
    labels = wv.labels()
    assert len(labels) == 2 and labels[0].startswith("WordNet 3.0")
    assert all(wv.version_from_label(label) in (wv.WORDNET_30, wv.OEWN) for label in labels)


def test_without_a_known_config_folder_it_is_wordnet_3(monkeypatch):
    monkeypatch.setattr(wv, "_config_dir", lambda: None)
    assert wv.nltk_corpus() == "wordnet"
