"""WordNet in the corpus language, through the Open Multilingual WordNet (OMW) in NLTK (#722, #948).

The OMW links wordnets of about 30 languages to Princeton WordNet 3.0's synsets, so the WordNet aggregation
tools can read words in those languages: zoom out finds an Italian word's synset ("cane" -> dog.n.01) and climbs
WordNet's (English-named) hierarchy as before; zoom in lists the Italian words under a category. NLTK's
"omw-2.0" data (29 MB download) is fetched the first time a non-English corpus uses WordNet. The OMW is linked
to WordNet 3.0, so a non-English corpus always uses 3.0, even when Open English WordNet is chosen.

The language is the corpus language of the Parser & language setup. A language without an OMW wordnet keeps
English WordNet, as before. No third-party imports. Tested in tests/test_wordnet_language_util.py.
"""

import corpus_language_util

ENGLISH = "eng"

# ISO 639-1 -> the OMW's language code, for the wordnets in NLTK's omw-2.0
OMW = {
    "ar": "arb",
    "bg": "bul",
    "ca": "cat",
    "da": "dan",
    "el": "ell",
    "es": "spa",
    "eu": "eus",
    "fi": "fin",
    "fr": "fra",
    "gl": "glg",
    "he": "heb",
    "hr": "hrv",
    "id": "ind",
    "is": "isl",
    "it": "ita",
    "ja": "jpn",
    "lt": "lit",
    "ms": "zsm",
    "nb": "nob",
    "nl": "nld",
    "nn": "nno",
    "no": "nob",
    "pl": "pol",
    "pt": "por",
    "ro": "ron",
    "sk": "slk",
    "sl": "slv",
    "sq": "als",
    "sv": "swe",
    "th": "tha",
    "zh": "cmn",
}


def omw_code(language):
    """The OMW code for a language name: "eng" for English, None for a language the OMW does not cover."""
    code = corpus_language_util.language_code(language)
    if code == "en" or str(language).strip().lower() == "english":
        return ENGLISH
    return OMW.get(code)


def wordnet_language(config_dir=None):
    """(OMW code to use, corpus language). A language the OMW does not cover falls back to "eng"."""
    language = corpus_language_util.corpus_language(config_dir)
    return omw_code(language) or ENGLISH, language
