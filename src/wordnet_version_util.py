"""The WordNet version setting: WordNet 3.0 (Princeton, 2006; the default) or Open English WordNet (2025).

Open English WordNet continues Princeton WordNet 3.0, which stopped in 2006: about 120,500 synsets against 117,700,
with words 3.0 lacks (emoji, hashtag) and revised hierarchies. Two differences change these tools' results (checked
on the 2025 release, 3 Dec 2026): many roles (worker, protester, the professions) moved from person.n.01 to
actor.n.02, so zooming in from "person" finds about 2,500 words instead of 11,600; and senses are not ordered by
frequency as in 3.0, so a word's first sense, which zoom out uses, can be a rare one (doctor.n.01 is a theologian).
Both are NLTK corpora with the same reader ("wordnet", "english_wordnet").

Read by the WordNet aggregation tools (semantic_aggregation_WordNet_util: zoom in/out, by sentence, also used by
SVO and the corpus profiler). Unset, they use WordNet 3.0 as before. SentiWordNet scores WordNet 3.0's synsets and
always uses 3.0. Set in the Parser & language setup ("WordNet"); stored in config/NLP_wordnet_config.csv.

No third-party imports, so a GUI can read the setting at open. Tested in tests/test_wordnet_version_util.py.
"""

import csv
import os

CONFIG_FILE = "NLP_wordnet_config.csv"
HEADER = "WordNet"

WORDNET_30 = "WordNet 3.0"
OEWN = "Open English WordNet"

_CORPUS = {WORDNET_30: "wordnet", OEWN: "english_wordnet"}
_LABELS = {
    WORDNET_30: "WordNet 3.0 (Princeton, 2006; default)",
    OEWN: "Open English WordNet (2025; newer words, revised hierarchies)",
}


def labels():
    return [_LABELS[WORDNET_30], _LABELS[OEWN]]


def label_for(version):
    return _LABELS.get(version, _LABELS[WORDNET_30])


def version_from_label(label):
    label = (label or "").strip()
    for version, text in _LABELS.items():
        if label in (version, text):
            return version
    return WORDNET_30


def _path(config_dir):
    return os.path.join(config_dir, CONFIG_FILE)


def read_choice(config_dir):
    try:
        with open(_path(config_dir), encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
    except OSError:
        return WORDNET_30
    if len(rows) < 2 or not rows[1]:
        return WORDNET_30
    return version_from_label(rows[1][0])


def save_choice(config_dir, label_or_version):
    version = version_from_label(label_or_version)
    os.makedirs(config_dir, exist_ok=True)
    with open(_path(config_dir), "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([[HEADER], [version]])
    return version


def _config_dir():
    """The NLP Suite's config folder (GUI_IO_util.configPath); None where it is not known (a test's stub)."""
    import GUI_IO_util

    try:
        return GUI_IO_util.configPath
    except AttributeError:
        return None


def nltk_corpus(config_dir=None):
    """The NLTK corpus name of the chosen WordNet: "wordnet" (3.0) or "english_wordnet"."""
    if config_dir is None:
        config_dir = _config_dir()
    version = read_choice(config_dir) if isinstance(config_dir, str) else WORDNET_30
    return _CORPUS[version]
