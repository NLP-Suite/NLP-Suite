"""#517: the dictionary annotator tags with a regex built only from the terms that can occur in each file.

The result must be the same as with the full regex of every term (the old, slow way)."""

import os
import random
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import dictionary_regex_util as dr  # noqa: E402

TERMS = [
    "police",
    "police officer",
    "officer",
    "protester",
    "U.S. army",
    "army",
    "fall (upon)",
    "(the) mob",
    "New York police",
    "crowd",
    "Négociant",
    "black",
    "span",
    "co-op",
    "o'brien",
    "Police Officers",
]
TAGS = ("<b>", "</b>")


def _full(terms, text):
    rx = dr.combined_regex(dr.group_entries(terms, reserved={"span", "black"}))
    return rx.sub(lambda m: TAGS[0] + m.group(0) + TAGS[1], text) if rx else text


def test_term_regex_unchanged_semantics():
    rx = re.compile(dr.term_regex("fall (upon)"), re.IGNORECASE)
    assert rx.search("they FALL  upon him").group(0) == "FALL  upon"
    assert rx.search("leaves fall.").group(0) == "fall"
    assert rx.search("fallen") is None


def test_first_word_keys():
    assert dr.first_word_key("U.S. army") == "u" and dr.first_word_key("Police Officers") == "police"
    assert dr.first_word_key("(the) mob") is None  # starts with an optional word: always tried


def test_same_tags_as_the_full_regex():
    entries = dr.group_entries(TERMS, reserved={"span", "black"})
    text = (
        "The New York police officer met the U.S. army; a police  officer and the mob fell. Mob rule. "
        "Négociant co-op O'Brien fall upon the crowd, black span <span style='color: black'>x</span> "
        "officers police-officer protesters."
    )
    assert dr.tag(entries, text, TAGS) == _full(TERMS, text)


def test_random_texts_match_the_full_regex():
    entries = dr.group_entries(TERMS, reserved={"span", "black"})
    words = "the a police officer army U.S. mob fall upon crowd york new Négociant co-op o'brien , . ; \n".split(" ")
    rnd = random.Random(7)
    for _ in range(300):
        text = " ".join(rnd.choice(words) for _ in range(rnd.randint(0, 40)))
        assert dr.tag(entries, text, TAGS) == _full(TERMS, text)


def test_no_term_in_the_text_leaves_it_alone():
    entries = dr.group_entries(TERMS, reserved=set())
    assert dr.tag(entries, "nothing to see here", TAGS) == "nothing to see here"
    assert dr.tag(dr.group_entries([], reserved=set()), "police", TAGS) == "police"
