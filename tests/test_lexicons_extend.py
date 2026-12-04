"""Word lists in lib/ where every word containing "extend" had become "append", checked 4 Dec 2026 against each
list's published source, row by row (same values): VADER (cjhutto/vaderSentiment), the hedonometer (labMT 1.0,
Dodds et al. 2011, PLOS ONE Data Set S1), Brysbaert et al.'s concreteness ratings (2014, BRM supplement), which
also had "infinity" as "Inf", and Warriner et al.'s norms (test_anew_lexicon.py). The damage predates the repo's
first commit: a find-and-replace of .extend( by .append( reached the data. One sample review read
"appended/blended/fouled-up family"."""

import csv
import io
import json
import os

LIB = os.path.join(os.path.dirname(__file__), "..", "lib")


def _text(*parts):
    raw = open(os.path.join(LIB, *parts), encoding="utf-8", newline="").read()
    return raw.replace("\r\n", "\n").replace("\r", "\n")


def test_vader():
    words = {
        line.split("\t")[0]: line.split("\t")[1]
        for line in _text("sentimentLib", "vader_lexicon.txt").split("\n")
        if "\t" in line
    }
    assert words["extend"] == "0.7" and "extends" in words
    assert "append" not in words and "appends" not in words


def test_hedonometer():
    words = {o["word"]: o["happs"] for o in json.loads(_text("sentimentLib", "hedonometer.json"))["objects"]}
    assert (words["extend"], words["extended"], words["extending"], words["extends"]) == (6.0, 5.8, 6.1, 5.56)
    assert not {"append", "appended", "appending", "appends"} & set(words)  # labMT has none of them


def test_concreteness():
    rows = list(csv.reader(io.StringIO(_text("concretenessLib", "Concreteness_ratings_Brysbaert_et_al_BRM.csv"))))
    words = {r[0]: r[2] for r in rows[1:] if r}
    assert words["extend"] == "2.93" and words["append"] == "2.04"
    assert words["infinity"] and "Inf" not in words
    for w in ("extended", "overextend", "hyperextend", "extendible"):
        assert w in words and w.replace("extend", "append") not in words


def test_sample_review():
    name = "A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt"
    assert "extended/blended/fouled-up family" in _text("sampleData", "newspaperArticles", name)
