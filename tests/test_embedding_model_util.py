"""One setting picks the sentence-embedding model for BERTopic, semantic similarity and BERT word embeddings.

Unset (the default), each tool keeps the model it always used, so outputs do not change. Set, the three tools use
the chosen model. The setting lives in config/NLP_embedding_model_config.csv.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import embedding_model_util as em  # noqa: E402


def test_unset_each_tool_keeps_its_own_model(tmp_path):
    assert em.model_for("BERTopic", str(tmp_path)) == "sentence-transformers/all-MiniLM-L6-v2"
    assert em.model_for("semantic similarity", str(tmp_path)) == "sentence-transformers/all-MiniLM-L6-v2"
    assert em.model_for("word embeddings", str(tmp_path)) == "sentence-transformers/all-distilroberta-v1"


def test_a_saved_choice_is_used_by_every_tool(tmp_path):
    em.save_choice(str(tmp_path), "BAAI/bge-small-en-v1.5")
    assert em.read_choice(str(tmp_path)) == "BAAI/bge-small-en-v1.5"
    for tool in em.TOOL_DEFAULTS:
        assert em.model_for(tool, str(tmp_path)) == "BAAI/bge-small-en-v1.5"


def test_choosing_the_default_label_clears_the_choice(tmp_path):
    em.save_choice(str(tmp_path), "BAAI/bge-small-en-v1.5")
    em.save_choice(str(tmp_path), em.DEFAULT_LABEL)
    assert em.read_choice(str(tmp_path)) is None
    assert em.model_for("word embeddings", str(tmp_path)) == "sentence-transformers/all-distilroberta-v1"


def test_labels_and_ids(tmp_path):
    assert em.model_id_from_label(em.DEFAULT_LABEL) is None
    label = em.label_for("sentence-transformers/all-mpnet-base-v2")
    assert label.startswith("sentence-transformers/all-mpnet-base-v2")
    assert em.model_id_from_label(label) == "sentence-transformers/all-mpnet-base-v2"
    # a model typed in by hand (any Hugging Face sentence-transformers ID) is kept as typed
    assert em.model_id_from_label("  intfloat/e5-base-v2 ") == "intfloat/e5-base-v2"
    assert em.label_for(None) == em.DEFAULT_LABEL


def test_a_damaged_or_blank_file_means_unset(tmp_path):
    (tmp_path / em.CONFIG_FILE).write_text("", encoding="utf-8")
    assert em.read_choice(str(tmp_path)) is None
    (tmp_path / em.CONFIG_FILE).write_text("Embedding model\n\n", encoding="utf-8")
    assert em.read_choice(str(tmp_path)) is None


def test_hugging_face_cache_folder_name():
    assert em.cache_folder_name("BAAI/bge-small-en-v1.5") == "models--BAAI--bge-small-en-v1.5"


def test_without_a_known_config_folder_each_tool_keeps_its_own_model(monkeypatch):
    monkeypatch.setattr(em, "_config_dir", lambda: None)
    assert em.model_for("BERTopic") == "sentence-transformers/all-MiniLM-L6-v2"
