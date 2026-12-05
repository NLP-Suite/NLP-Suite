"""The "ANEW" lexicon is Warriner, Kuperman & Brysbaert's (2013) norms, and says so.

lib/sentimentLib/EnglishShortenedANEW.csv matches the 13,915 lemmas of Warriner et al. 2013 (the paper's
supplement, BRM-emot-submit.csv; checked 4 Dec 2026), not Bradley & Lang's ANEW (about 1,000 words), which the
GUI, the util and the TIPS cited. One row read "append" where the norms have "extend" (5.86, 3.62, 6), the trace
of a find-and-replace of .extend( by .append( that reached the data."""

import csv
import os

ROOT = os.path.join(os.path.dirname(__file__), "..")
LEXICON = os.path.join(ROOT, "lib", "sentimentLib", "EnglishShortenedANEW.csv")


def _rows():
    with open(LEXICON, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_lexicon_is_the_warriner_norms():
    rows = _rows()
    words = {r["Word"]: (r["valence"], r["arousal"], r["dominance"]) for r in rows}
    assert len(rows) == 13915
    # three rows of the published norms (V.Mean.Sum, A.Mean.Sum, D.Mean.Sum)
    assert words["aardvark"] == ("6.26", "2.41", "4.27")
    assert words["abandon"] == ("2.84", "3.73", "3.32")
    assert words["extend"] == ("5.86", "3.62", "6")
    assert "append" not in words


def test_ANEW_is_cited_as_Warriner():
    for path in (
        "src/sentiment_analysis_main.py",
        "src/sentiment_analysis_ANEW_util.py",
        "TIPS md/TIPS_NLP_Sentiment analysis.md",
    ):
        text = open(os.path.join(ROOT, path), encoding="utf-8").read()
        assert "Warriner" in text, path
