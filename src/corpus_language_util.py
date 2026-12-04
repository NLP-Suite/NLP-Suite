"""The corpus language set in the Parser & language setup, read without pandas or popups.

config_util.read_NLP_package_language_config warns when the config is missing; the tools that only need the
language (stopwords_util, wordnet_language_util) read the csv here and treat a missing one as English.
Tested in tests/test_stopwords_util.py and tests/test_wordnet_language_util.py.
"""

import csv
import os

LANGUAGE_CONFIG_FILE = "NLP_default_package_language_config.csv"


def config_dir():
    """The NLP Suite's config folder (GUI_IO_util.configPath); None where it is not known (a test's stub)."""
    import GUI_IO_util

    path = getattr(GUI_IO_util, "configPath", None)
    return path if isinstance(path, str) else None


def corpus_language(directory=None):
    """The first corpus language in the Parser & language setup ("English" when unset)."""
    directory = config_dir() if directory is None else directory
    try:
        with open(os.path.join(directory or "", LANGUAGE_CONFIG_FILE), encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
    except OSError:
        return "English"
    value = (rows[0].get("Corpus language") or "").strip() if rows else ""
    return value.split(",")[0].strip() or "English"


def language_code(language):
    """ISO 639-1 code of a language name ("Italian" -> "it"); None if unknown."""
    import constants_util

    wanted = str(language).strip().lower()
    names = {name.strip().lower(): code for code, name in reversed(constants_util.languages)}  # full names first
    parts = {}
    for code, name in constants_util.languages:
        # "Chinese_Simplified", "Norwegian Nynorsk; Nynorsk, Norwegian": a part names the language too
        for part in name.replace(";", ",").split(",") + [name.split("_")[0]]:
            parts.setdefault(part.strip().lower(), code)
    return names.get(wanted) or parts.get(wanted)
