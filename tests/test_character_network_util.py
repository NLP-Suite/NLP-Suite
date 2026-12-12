"""#1496: character co-occurrence networks from a CoNLL table's PERSON entities (Hutchinson et al. 2012)."""

import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import character_network_util as cn  # noqa: E402

HEADER = ["ID", "Form", "NER", "Multi-Word Expression", "Sentence ID", "Document ID", "Document"]


def _table():
    # doc 1: s1 "Harry Potter met Ron ." s2 "Mr. Potter left ." s3 "Hermione , Ron and Harry ran ."
    s = [
        (
            1,
            [
                ("Harry", "B-PERSON", "Harry Potter"),
                ("Potter", "E-PERSON", ""),
                ("met", "O", ""),
                ("Ron", "S-PERSON", "Ron"),
                (".", "O", ""),
            ],
        ),
        (2, [("Mr.", "B-PERSON", "Mr. Potter"), ("Potter", "E-PERSON", ""), ("left", "O", ""), (".", "O", "")]),
        (
            3,
            [
                ("Hermione", "S-PERSON", "Hermione"),
                (",", "O", ""),
                ("Ron", "S-PERSON", "Ron"),
                ("and", "O", ""),
                ("Harry", "S-PERSON", "Harry"),
                ("ran", "O", ""),
                (".", "O", ""),
            ],
        ),
    ]
    rows = []
    for sid, toks in s:
        for i, (form, ner, mwe) in enumerate(toks, start=1):
            rows.append([str(i), form, ner, mwe, str(sid), "1", "a.txt"])
    rows.append(["1", "Ron", "S-PERSON", "Ron", "1", "2", "b.txt"])
    rows.append(["2", "Ginny", "S-PERSON", "Ginny", "1", "2", "b.txt"])
    return rows


def _named():
    return cn.characters(cn.mentions(HEADER, _table()))


def test_mentions_fold_into_characters():
    named, variants = _named()
    assert [m[4] for m in named] == [
        "Harry Potter",
        "Ron",
        "Harry Potter",
        "Hermione",
        "Ron",
        "Harry Potter",
        "Ron",
        "Ginny",
    ]
    assert variants["Harry Potter"] == {"Harry Potter": 1, "Mr. Potter": 1, "Harry": 1}


def test_same_sentence_pairs():
    pairs = cn.pair_rows(cn.cooccurrences(_named()[0], cn.SENTENCE))
    assert pairs == [
        ["Harry Potter", "Ron", 2, 1],
        ["Ginny", "Ron", 1, 1],
        ["Harry Potter", "Hermione", 1, 1],
        ["Hermione", "Ron", 1, 1],
    ]


def test_sentence_and_word_windows():
    named = _named()[0]
    within_two = {(a, b): n for a, b, n, _ in cn.pair_rows(cn.cooccurrences(named, cn.SENTENCES, 2))}
    assert within_two[("Harry Potter", "Ron")] == 3 * 2  # all within 2 sentences: 3 Harry mentions x 2 Ron mentions
    within_two_words = {(a, b) for a, b, _, _ in cn.pair_rows(cn.cooccurrences(named, cn.WORDS, 2))}
    assert ("Hermione", "Ron") in within_two_words and ("Harry Potter", "Hermione") not in within_two_words


def test_documents_never_mix():
    pairs = {(a, b) for a, b, _, _ in cn.pair_rows(cn.cooccurrences(_named()[0], cn.SENTENCES, 99))}
    assert ("Ginny", "Harry Potter") not in pairs


def test_without_the_multi_word_column(tmp_path):
    header = ["Form", "NER", "Sentence ID", "Document ID"]
    rows = [
        ["Harry", "PERSON", "1", "1"],
        ["Potter", "PERSON", "1", "1"],
        ["and", "O", "1", "1"],
        ["Ron", "PERSON", "1", "1"],
    ]
    named, _ = cn.characters(cn.mentions(header, rows))
    assert [m[4] for m in named] == ["Harry Potter", "Ron"]


def test_run_writes_three_tables(tmp_path):
    path = tmp_path / "conll.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([HEADER] + _table())
    pairs, chars, edges = cn.run(str(path), str(tmp_path))
    assert next(csv.reader(open(pairs, encoding="utf-8"))) == cn.PAIRS_HEADER
    assert list(csv.reader(open(chars, encoding="utf-8")))[1][:3] == ["Harry Potter", "3", "1"]
    assert list(csv.reader(open(edges, encoding="utf-8")))[1] == ["Harry Potter", "", "Ron", "1", "1", "a.txt"]


def _stanza_rows(sentences):
    """Stanza tags a name without its title: "Mrs." is O and "Bennet" S-PERSON."""
    rows = []
    for sid, toks in enumerate(sentences, start=1):
        for i, (form, ner) in enumerate(toks, start=1):
            rows.append([str(i), form, ner, "", str(sid), "1", "a.txt"])
    # the Multi-Word Expression column: the whole name on its first word
    for i, name in enumerate(cn.ner_spans_util.entity_spans([r[1] for r in rows], [r[2] for r in rows])):
        rows[i][3] = name
    return rows


def test_a_family_name_keeps_its_people_apart():
    # Pride and Prejudice: Mrs. Bennet, Mr. Bennet and Elizabeth Bennet are three characters, and Mr. Bingley is
    # not Miss Bingley; the title before the name is kept, and a surname used with two titles is a family's
    rows = _stanza_rows(
        [
            [("Mrs.", "O"), ("Bennet", "S-PERSON"), ("spoke", "O"), (".", "O")],
            [("Elizabeth", "B-PERSON"), ("Bennet", "E-PERSON"), ("sat", "O"), (".", "O")],
            [("Mr.", "O"), ("Bennet", "S-PERSON"), ("read", "O"), (".", "O")],
            [("Mr.", "O"), ("Bingley", "S-PERSON"), ("and", "O"), ("Miss", "O"), ("Bingley", "S-PERSON")],
            [("Elizabeth", "S-PERSON"), ("and", "O"), ("Sir", "O"), ("William", "S-PERSON"), ("left", "O")],
        ]
    )
    named, variants = cn.characters(cn.mentions(HEADER, rows))
    assert [m[4] for m in named] == [
        "Mrs. Bennet",
        "Elizabeth Bennet",
        "Mr. Bennet",
        "Mr. Bingley",
        "Miss Bingley",
        "Elizabeth Bennet",
        "Sir William",
    ]


def test_one_title_still_folds_into_the_full_name():
    # only "Mr. Potter" is used: he is Harry Potter, as before
    rows = _stanza_rows(
        [[("Harry", "B-PERSON"), ("Potter", "E-PERSON"), ("ran", "O")], [("Mr.", "O"), ("Potter", "S-PERSON")]]
    )
    named, _ = cn.characters(cn.mentions(HEADER, rows))
    assert [m[4] for m in named] == ["Harry Potter", "Harry Potter"]


def test_a_contraction_is_not_part_of_the_name():
    # coreference turns "I'm" into "Lydia’m", and the longest variant named the character: Lydia was "Lydia’m"
    rows = [
        [str(i), form, "S-PERSON", form, "1", "1", "a.txt"] for i, form in enumerate(["Lydia", "Lydia’m", "Lydia"], 1)
    ]
    rows += [
        [str(i), form, "S-PERSON", form, "2", "1", "a.txt"]
        for i, form in enumerate(["Jane've", "Jane’ll", "Kitty'd"], 1)
    ]
    named, _ = cn.characters(cn.mentions(HEADER, rows))
    assert [m[4] for m in named] == ["Lydia", "Lydia", "Lydia", "Jane", "Jane", "Kitty"]


def test_stanza_combined_rows_do_not_widen_the_word_window():
    # "Harry 's owl saw that Ron": Ron is the fifth word after Harry; Stanza's extra row "Harry's" is not a word
    words = ["Harry", "'s", "owl", "saw", "that", "Ron"]
    rows = [[str(i), w, "S-PERSON" if w == "Ron" else "" if i < 3 else "O", "Ron" if w == "Ron" else "", "1", "1", "a.txt"]
            for i, w in enumerate(words, 1)]  # fmt: skip
    rows.insert(0, ["(1, 2)", "Harry's", "S-PERSON", "Harry's", "1", "1", "a.txt"])
    found = cn.mentions(HEADER, rows)
    assert [(m[3], m[4]) for m in found] == [(0, "Harry's"), (5, "Ron")]
    rows.insert(5, ["(4, 5)", "saw that", "O", "", "1", "1", "a.txt"])
    named, _ = cn.characters(cn.mentions(HEADER, rows))
    assert len(cn.cooccurrences(named, cn.WORDS, 5)) == 1
