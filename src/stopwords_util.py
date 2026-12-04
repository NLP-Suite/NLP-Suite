"""Which stopwords the NLP Suite removes: the user's own file, else the corpus language's list (#881, #272).

Every tool that removes stopwords read lib/wordLists/stopwords.txt, an English list, whatever the corpus language
(two read NLTK's English list). Now:

- a stopword file of the user's own, chosen in the Parser & language setup ("Stopwords"; stored in
  config/NLP_stopwords_config.csv), one word per line or separated by spaces, is used by every tool;
- otherwise an English corpus keeps exactly the list each tool used (stopwords.txt, or NLTK's for the two that
  used it), so English results do not change;
- a corpus in another language (the Parser & language setup's corpus language) gets spaCy's stopword list for
  that language: spaCy ships lists for about 75 languages without downloading a model (Stanza has none). A
  language spaCy has no list for falls back to the English list, with a message.

No third-party imports at module level (spaCy and NLTK only when a list is asked for). Tested in
tests/test_stopwords_util.py.
"""

import csv
import importlib
import os

CONFIG_FILE = "NLP_stopwords_config.csv"
HEADER = "Stopword file"
LANGUAGE_CONFIG_FILE = "NLP_default_package_language_config.csv"

DEFAULT_LABEL = "Default (the corpus language's list)"
OWN_FILE_LABEL = "My own file..."

_LIB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "wordLists", "stopwords.txt")
_cache = {}


def _config_dir():
    """The NLP Suite's config folder (GUI_IO_util.configPath); None where it is not known (a test's stub)."""
    import GUI_IO_util

    path = getattr(GUI_IO_util, "configPath", None)
    return path if isinstance(path, str) else None


def read_choice(config_dir=None):
    """The user's stopword file, or "" for the default."""
    config_dir = _config_dir() if config_dir is None else config_dir
    if not config_dir:
        return ""
    try:
        with open(os.path.join(config_dir, CONFIG_FILE), encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
    except OSError:
        return ""
    return rows[1][0].strip() if len(rows) > 1 and rows[1] else ""


def save_choice(config_dir, path):
    os.makedirs(config_dir, exist_ok=True)
    with open(os.path.join(config_dir, CONFIG_FILE), "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([[HEADER], [path or ""]])
    _cache.clear()
    return path or ""


def label_for(path):
    return OWN_FILE_LABEL[:-3] + ": " + os.path.basename(path) if path else DEFAULT_LABEL


def corpus_language(config_dir=None):
    """The first corpus language in the Parser & language setup ("English" when unset)."""
    config_dir = _config_dir() if config_dir is None else config_dir
    try:
        with open(os.path.join(config_dir or "", LANGUAGE_CONFIG_FILE), encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
    except OSError:
        return "English"
    value = (rows[0].get("Corpus language") or "").strip() if rows else ""
    return value.split(",")[0].strip() or "English"


def language_code(language):
    """ISO 639-1 code of a language name ("Italian" -> "it"); None if unknown."""
    import constants_util

    names = {name.lower(): code for code, name in constants_util.languages}
    return names.get(str(language).strip().lower())


def read_file(path):
    """The words of a stopword file: one per line or separated by spaces, lowercased; # starts a comment line."""
    with open(path, encoding="utf-8", errors="ignore") as f:
        lines = [line for line in f.read().splitlines() if not line.lstrip().startswith("#")]
    return {w.lower() for line in lines for w in line.split()}


def _lib_english():
    with open(_LIB_FILE, encoding="utf-8", errors="ignore") as f:
        return set(f.read().splitlines())


def _nltk_english():
    from nltk.corpus import stopwords

    return set(stopwords.words("english"))


def spacy_stopwords(code):
    """spaCy's stopword list for a language code, or None when spaCy has none."""
    try:
        module = importlib.import_module("spacy.lang." + code + ".stop_words")
    except ImportError:
        return None
    words = getattr(module, "STOP_WORDS", None)
    return {w.lower() for w in words} if words else None


def stopword_set(english="lib", config_dir=None, language=None):
    """The stopwords to remove. english: the list an English corpus keeps ("lib": stopwords.txt, the default;
    "nltk": NLTK's, for the tools that always used it)."""
    config_dir = _config_dir() if config_dir is None else config_dir
    own = read_choice(config_dir)
    language = corpus_language(config_dir) if language is None else language
    key = (own, english, language)
    if key in _cache:
        return set(_cache[key])
    if own:
        if os.path.isfile(own):
            words = read_file(own)
        else:
            print("The stopword file " + own + " was not found; using the default list.")  # noqa: T201
            words = None
    else:
        words = None
    if words is None:
        code = language_code(language)
        if code in (None, "en"):
            if code is None and language.lower() != "english":
                print("No stopword list for " + language + "; using the English one.")  # noqa: T201
            words = _nltk_english() if english == "nltk" else _lib_english()
        else:
            words = spacy_stopwords(code)
            if words is None:
                print("spaCy has no stopword list for " + language + "; using the English one.")  # noqa: T201
                words = _nltk_english() if english == "nltk" else _lib_english()
    _cache[key] = frozenset(words)
    return set(words)
