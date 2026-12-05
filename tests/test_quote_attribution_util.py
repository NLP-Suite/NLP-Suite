"""#736: quotations in a CoNLL table and who says them."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import quote_attribution_util as qa  # noqa: E402

HEADER = [
    "ID",
    "Form",
    "Lemma",
    "POS",
    "NER",
    "Multi-Word Expression",
    "Head",
    "DepRel",
    "Sentence ID",
    "Document ID",
    "Document",
]


def _sentence(sid, words):
    """words: (form, lemma, ner, mwe, head, deprel); IDs from 1."""
    return [
        [str(i), f, l, "", n, m, str(h), d, str(sid), "1", "a.txt"] for i, (f, l, n, m, h, d) in enumerate(words, 1)
    ]


def _story():
    rows = []
    # s1: "No," Hawkshaw said. "I know him."
    rows += _sentence(
        1,
        [
            ('"', '"', "O", "", 3, "punct"),
            ("No", "no", "O", "", 3, "ccomp"),
            (",", ",", "O", "", 3, "punct"),
            ('"', '"', "O", "", 3, "punct"),
            ("Hawkshaw", "Hawkshaw", "S-PERSON", "Hawkshaw", 6, "nsubj"),
            ("said", "say", "O", "", 0, "root"),
            (".", ".", "O", "", 6, "punct"),
        ],
    )
    rows[2][6] = "6"  # "," attaches to said
    rows += _sentence(
        2,
        [
            ('"', '"', "O", "", 3, "punct"),
            ("I", "I", "O", "", 3, "nsubj"),
            ("know", "know", "O", "", 0, "root"),
            ("him", "he", "O", "", 3, "obj"),
            (".", ".", "O", "", 3, "punct"),
            ('"', '"', "O", "", 3, "punct"),
        ],
    )
    # s3: The youth stood .   s4: "You do?" he asked.
    rows += _sentence(
        3,
        [
            ("The", "the", "O", "", 2, "det"),
            ("youth", "youth", "O", "", 3, "nsubj"),
            ("stood", "stand", "O", "", 0, "root"),
            (".", ".", "O", "", 3, "punct"),
        ],
    )
    rows += _sentence(
        4,
        [
            ('"', '"', "O", "", 3, "punct"),
            ("You", "you", "O", "", 3, "nsubj"),
            ("do", "do", "O", "", 0, "root"),
            ("?", "?", "O", "", 3, "punct"),
            ('"', '"', "O", "", 3, "punct"),
            ("he", "he", "O", "", 7, "nsubj"),
            ("asked", "ask", "O", "", 3, "parataxis"),
            (".", ".", "O", "", 7, "punct"),
        ],
    )
    # s5: The barber laughed .   s6: "Nobody laughed."  (narration between: not a continuation)
    rows += _sentence(
        5,
        [
            ("The", "the", "O", "", 2, "det"),
            ("barber", "barber", "O", "", 3, "nsubj"),
            ("laughed", "laugh", "O", "", 0, "root"),
            (".", ".", "O", "", 3, "punct"),
        ],
    )
    rows += _sentence(
        6,
        [
            ('"', '"', "O", "", 3, "punct"),
            ("Nobody", "nobody", "O", "", 3, "nsubj"),
            ("laughed", "laugh", "O", "", 0, "root"),
            (".", ".", "O", "", 3, "punct"),
            ('"', '"', "O", "", 3, "punct"),
        ],
    )
    return rows


def _attributed():
    docs = qa.documents(HEADER, _story())
    _, toks = docs[1]
    return qa.attribute(toks, qa.quotations(toks), {})


def test_quotations_found():
    assert [q[0] for q in _attributed()] == ["No ,", "I know him .", "You do ?", "Nobody laughed ."]


def test_speech_verb_continuation_pronoun_none():
    got = [(q[1], q[2]) for q in _attributed()]
    assert got == [
        ("Hawkshaw", "speech verb"),
        ("Hawkshaw", "continuation"),  # the attribution sits between the two quotations
        ("The youth", "pronoun"),  # he: the last subject of the narration
        ("", "none"),  # a sentence of narration between: no continuation; laugh is not a speech verb
    ]


def test_a_quote_at_a_sentence_start_reopens():
    # straight quotes left open at the end of a paragraph do not pair out of step
    rows = _sentence(
        1, [('"', '"', "O", "", 2, "punct"), ("Wait", "wait", "O", "", 0, "root"), ("!", "!", "O", "", 2, "punct")]
    )
    rows += _sentence(
        2, [('"', '"', "O", "", 2, "punct"), ("Go", "go", "O", "", 0, "root"), ('"', '"', "O", "", 2, "punct")]
    )
    _, toks = qa.documents(HEADER, rows)[1]
    assert [" ".join(t.form for t in toks[a : b + 1]) for a, b in qa.quotations(toks)] == ["Wait !", "Go"]


def test_run(tmp_path):
    import csv

    path = tmp_path / "c.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([HEADER] + _story())
    quotes, speakers = qa.run(str(path), str(tmp_path))
    assert list(csv.reader(open(speakers, encoding="utf-8")))[1] == ["Hawkshaw", "2", "4"]


def test_a_speaker_keeps_the_title_before_the_name():
    # "...," said Mrs. Bennet. ... "...," said Mr. Bennet. : two speakers, not one "Bennet"
    toks = []
    for sid, words in enumerate(
        [
            [
                ("“", "O", 0, "punct"),
                ("Hi", "O", 0, "intj"),
                ("”", "O", 0, "punct"),
                ("said", "O", 0, "root"),
                ("Mrs.", "O", 5, "compound"),
                ("Bennet", "S-PERSON", 4, "nsubj"),
            ],
            [
                ("“", "O", 0, "punct"),
                ("No", "O", 0, "intj"),
                ("”", "O", 0, "punct"),
                ("said", "O", 0, "root"),
                ("Mr.", "O", 5, "compound"),
                ("Bennet", "S-PERSON", 4, "nsubj"),
            ],
        ],
        start=1,
    ):
        for i, (form, ner, head, rel) in enumerate(words, start=1):
            toks.append(qa.Token(form, "say" if form == "said" else form.lower(), "", ner, i, head, rel, sid))
    qa._spread_names(toks)
    out = qa.attribute(toks, qa.quotations(toks), {}, qa.character_names_util.family_names(t.name for t in toks))
    assert [o[1] for o in out] == ["Mrs. Bennet", "Mr. Bennet"]
