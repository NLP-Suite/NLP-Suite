"""Which spaCy model to load for a language, and one cached loader for every tool (future-work, Parsers).

Model names come from spaCy's own list (explosion/spacy-models, compatibility.json, spaCy 3.8): only English
and Chinese have "core_web" models; every other language's is "core_news" (de_core_news_sm). The tools used to
build lang + "_core_web_sm" for every language, so German, Spanish and the rest asked for models that do not
exist and their download failed.

"spaCy (transformer)" in the Parser & language setup picks the language's transformer pipeline where spaCy has
one with the same components as the small model (tagger, parser, NER); elsewhere the small model is used, and the
user is told once.
"""

import subprocess
import sys

# languages whose small model is a "core_web" model; every other language's is "core_news"
_WEB = {"en", "zh"}
# transformer pipelines with the small model's components (de, es, fr have only "dep_news_trf": no NER)
_TRANSFORMER = {
    "ca": "ca_core_news_trf",
    "da": "da_core_news_trf",
    "en": "en_core_web_trf",
    "ja": "ja_core_news_trf",
    "sl": "sl_core_news_trf",
    "uk": "uk_core_news_trf",
    "zh": "zh_core_web_trf",
}
TRANSFORMER_PACKAGE = "spaCy (transformer)"

_loaded = {}
_told_no_transformer = set()


def is_spacy(package):
    """True for both spaCy choices of the Parser & language setup ("spaCy", "spaCy (transformer)")."""
    return str(package or "").strip().lower().startswith("spacy")


def is_transformer(package):
    return str(package or "").strip().lower() == TRANSFORMER_PACKAGE.lower()


def model_name(lang, transformer=False):
    """The spaCy model for a two-letter language code: en -> en_core_web_sm, de -> de_core_news_sm,
    en with transformer -> en_core_web_trf. "xx" (multi-language) has only an entity model."""
    lang = str(lang or "en").strip().lower()
    if lang == "xx":
        return "xx_ent_wiki_sm"
    if transformer and lang in _TRANSFORMER:
        return _TRANSFORMER[lang]
    return lang + ("_core_web_sm" if lang in _WEB else "_core_news_sm")


def has_transformer(lang):
    return str(lang or "").strip().lower() in _TRANSFORMER


def setup_wants_transformer():
    """Whether the Parser & language setup's package is "spaCy (transformer)"."""
    try:
        import config_util

        return is_transformer(config_util.read_NLP_package_language_config()[1])
    except (ImportError, IndexError, OSError):
        return False


def load(lang, transformer=None, notify=None, fresh=False, **kwargs):
    """The spaCy pipeline for a language, loaded once per (model, options) and downloaded the first time.

    transformer=None follows the Parser & language setup. fresh=True returns a new pipeline that is not shared,
    for a caller that adds a component to it. notify(title, message) is called once per language
    when the transformer model is wanted but spaCy has none for it. Raises OSError when the model can be
    neither loaded nor downloaded; callers report it."""
    import spacy

    if transformer is None:
        transformer = setup_wants_transformer()
    lang = str(lang or "en").strip().lower()
    if transformer and not has_transformer(lang) and lang not in _told_no_transformer:
        _told_no_transformer.add(lang)
        if notify:
            notify(
                "spaCy (transformer)",
                "spaCy has no transformer model for this language with a named-entity recognizer; "
                "the small model " + model_name(lang) + " is used instead.",
            )
    name = model_name(lang, transformer)
    key = (name, tuple(sorted((k, tuple(v) if isinstance(v, list) else v) for k, v in kwargs.items())))
    if fresh or key not in _loaded:
        try:
            nlp = spacy.load(name, **kwargs)
        except OSError:
            # not installed yet: download once (a transformer model also installs spacy-curated-transformers),
            # behind a window that names it and closes by itself
            download(name)
            import importlib

            importlib.invalidate_caches()
            nlp = spacy.load(name, **kwargs)
        if fresh:
            return nlp
        _loaded[key] = nlp
    return _loaded[key]


# what a first download weighs, in MB; a model not listed is shown without a size
DOWNLOAD_MB = {"en_core_web_sm": 13, "en_core_web_trf": 460}


def download(name):
    """Install a spaCy model with spaCy's own downloader, behind IO_internet_util's progress window (when a GUI is
    open). Asks about the internet first. Raises OSError when it cannot be installed."""
    import IO_internet_util

    if not IO_internet_util.internet_needed("spaCy", True):
        raise OSError("spaCy could not download the model " + name + ": no internet connection")
    try:
        IO_internet_util.run_with_progress(
            lambda: subprocess.check_call([sys.executable, "-m", "spacy", "download", name]),
            IO_internet_util._default_window(),
            title="Model download",
            message=IO_internet_util.model_download_message('the spaCy model "' + name + '"', DOWNLOAD_MB.get(name)),
        )
    except (subprocess.CalledProcessError, OSError) as e:
        raise OSError("spaCy could not download the model " + name + ": " + str(e)) from e


def installed(name):
    """Whether a spaCy model package is installed (found without importing it)."""
    import importlib.util

    return importlib.util.find_spec(name) is not None
