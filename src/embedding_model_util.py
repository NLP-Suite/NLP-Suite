"""The sentence-embedding model setting, shared by BERTopic, semantic similarity, BERT word embeddings and the text
classifier's Meaning (sentence embeddings) features.

Unset (the default), each tool uses the model it always used, so its output does not change. Set in the Parser &
language setup ("Embedding model"), all four use the chosen model: one of CHOICES, or any Hugging Face
sentence-transformers model ID typed in. Stored in config/NLP_embedding_model_config.csv (one header line, one
value line); a missing or blank file means unset.

Word sense induction (WSI) is not covered: it rebuilds words from BERT's "##" word pieces, so it needs a BERT
WordPiece model and keeps bert-base-uncased.

No third-party imports, so a GUI can read the setting at open. Tested in tests/test_embedding_model_util.py.
"""

import csv
import os

CONFIG_FILE = "NLP_embedding_model_config.csv"
HEADER = "Embedding model"

# each tool's model when none is chosen. bge-small replaced all-MiniLM-L6-v2 in 1.6.57 (Cora, 9 Dec): better on
# sentence similarity, topic clustering and classification, at about twice the time (docs/reference.md, Embeddings
# and topics); word embeddings keep all-distilroberta-v1
TOOL_DEFAULTS = {
    "BERTopic": "BAAI/bge-small-en-v1.5",
    "semantic similarity": "BAAI/bge-small-en-v1.5",
    "word embeddings": "sentence-transformers/all-distilroberta-v1",
    "text classifier": "BAAI/bge-small-en-v1.5",
}

DEFAULT_LABEL = "Each tool's own model"

# (Hugging Face ID, what it is). All open (no sign-in), Apache 2.0 or MIT, checked 3 Dec 2026.
CHOICES = [
    ("sentence-transformers/all-MiniLM-L6-v2", "English, small and fast (80 MB)"),
    ("sentence-transformers/all-mpnet-base-v2", "English, better, slower (420 MB)"),
    ("BAAI/bge-small-en-v1.5", "English, 2023, small (130 MB)"),
    ("BAAI/bge-base-en-v1.5", "English, 2023 (440 MB)"),
    ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "50+ languages, small (470 MB)"),
    ("sentence-transformers/paraphrase-multilingual-mpnet-base-v2", "50+ languages, better (1.1 GB)"),
    ("sentence-transformers/all-distilroberta-v1", "English (330 MB)"),
]
_SEPARATOR = " - "


def label_for(model_id):
    """The menu label for a model ID (None: the default label)."""
    if not model_id:
        return DEFAULT_LABEL
    for mid, what in CHOICES:
        if mid == model_id:
            return mid + _SEPARATOR + what
    return model_id


def labels():
    return [DEFAULT_LABEL] + [label_for(mid) for mid, _ in CHOICES]


def model_id_from_label(label):
    """The model ID a menu label (or a typed-in ID) stands for; None for the default."""
    label = (label or "").strip()
    if not label or label == DEFAULT_LABEL:
        return None
    return label.split(_SEPARATOR, 1)[0].strip()


def _path(config_dir):
    return os.path.join(config_dir, CONFIG_FILE)


def read_choice(config_dir):
    """The chosen model ID, or None when unset."""
    try:
        with open(_path(config_dir), encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
    except OSError:
        return None
    if len(rows) < 2 or not rows[1]:
        return None
    return model_id_from_label(rows[1][0])


def save_choice(config_dir, label_or_id):
    """Save a menu label or model ID; the default label clears the choice."""
    model_id = model_id_from_label(label_or_id)
    os.makedirs(config_dir, exist_ok=True)
    with open(_path(config_dir), "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([[HEADER], [model_id or ""]])
    return model_id


def _config_dir():
    """The NLP Suite's config folder (GUI_IO_util.configPath); None where it is not known (a test's stub)."""
    import GUI_IO_util

    try:
        return GUI_IO_util.configPath
    except AttributeError:
        return None


def model_for(tool, config_dir=None):
    """The model the tool (a TOOL_DEFAULTS key) should load: the saved choice, else the tool's own."""
    if config_dir is None:
        config_dir = _config_dir()
    choice = read_choice(config_dir) if isinstance(config_dir, str) else None
    return choice or TOOL_DEFAULTS[tool]


def cache_folder_name(model_id):
    """The folder Hugging Face caches a model in (~/.cache/huggingface/hub/<this>)."""
    return "models--" + model_id.replace("/", "--")


def english_only(model_id):
    """Whether a model knows English alone: every model of CHOICES for other languages says multilingual."""
    return "multilingual" not in str(model_id).lower()


def blocked_for_language(language, model_id):
    """Whether a tool should grey its BERT option for this corpus language: an English-only model on a language
    set and not English (batch 2 review question 7, Cora, 9 Dec)."""
    language = str(language or "").strip().lower()
    return bool(language) and language != "english" and english_only(model_id)
