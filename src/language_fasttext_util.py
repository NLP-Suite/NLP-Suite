"""Language identification with fastText's 176-language model (lid.176, through the fast-langdetect package).

The language detection tool runs several detectors side by side (langdetect, spaCy, langid, Stanza), each a row in
its csv. fastText is one more row: a newer model (2017, Facebook AI) covering 176 languages against langdetect's 55
and langid's 97, and fast even on long texts. fast-langdetect bundles the compact model (under 1 MB), so nothing is
downloaded; it runs on fasttext-predict, which has wheels for every Python the NLP Suite uses (fastText itself was
archived in 2024 and has none for Python 3.13).

fastText reads one line at a time, so the text is joined into one line first. Tested in
tests/test_language_fasttext_util.py.
"""


def one_line(text):
    """The text with all whitespace runs (newlines included) as single spaces."""
    return " ".join(str(text).split())


def detect(text):
    """(ISO code, probability rounded to 2 places) of the text's most likely language; (None, 0.0) for no text."""
    line = one_line(text)
    if not line:
        return None, 0.0
    import fast_langdetect

    best = fast_langdetect.detect(line, model="lite", k=1)[0]
    return best["lang"], round(float(best["score"]), 2)
