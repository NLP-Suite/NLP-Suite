"""GLiNER NER (zero-shot) in place of the never-implemented IBM zshot option (future-work 12.1).

GLiNER is prompted with plain-language entity types; the NLP Suite asks for the OntoNotes tags its other NER
packages use and writes the tag back, so charts and later tools read GLiNER's csv like BERT's.
"""

import importlib.util
import os

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
_spec = importlib.util.spec_from_file_location("GLiNER_util_real", os.path.join(_SRC, "GLiNER_util.py"))
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)

ONTONOTES = [
    "CARDINAL",
    "ORDINAL",
    "PERCENT",
    "MONEY",
    "QUANTITY",
    "PERSON",
    "NORP",
    "ORG",
    "GPE",
    "LOC",
    "FAC",
    "DATE",
    "TIME",
    "PRODUCT",
    "EVENT",
    "WORK_OF_ART",
    "LAW",
    "LANGUAGE",
]


def test_every_ontonotes_tag_has_a_prompt():
    assert set(g.PROMPTS) == set(ONTONOTES)
    assert len(set(g.PROMPTS.values())) == len(ONTONOTES)  # one tag per prompt, so it maps back


def test_selected_tags_become_prompts():
    assert g.prompts_for("PERSON, GPE") == [g.PROMPTS["PERSON"], g.PROMPTS["GPE"]]


def test_nothing_or_all_selected_asks_for_every_tag():
    assert sorted(g.prompts_for("")) == sorted(g.PROMPTS.values())
    assert sorted(g.prompts_for("--- All social actors, " + ", ".join(ONTONOTES))) == sorted(g.PROMPTS.values())


def test_predictions_become_rows_with_the_ontonotes_tag():
    preds = [
        {"start": 0, "end": 5, "text": "Rosa ", "label": g.PROMPTS["PERSON"], "score": 0.9},
        {"start": 15, "end": 25, "text": "Montgomery", "label": g.PROMPTS["GPE"], "score": 0.8},
    ]
    rows = g.rows(preds, "Rosa Parks in Montgomery.", 3, 1, "doc")
    assert rows == [
        ["Rosa", "PERSON", 3, "Rosa Parks in Montgomery.", 1, "doc"],
        ["Montgomery", "GPE", 3, "Rosa Parks in Montgomery.", 1, "doc"],
    ]


def test_a_label_the_model_invented_is_dropped():
    assert g.rows([{"text": "x", "label": "spaceship", "score": 0.9}], "s", 1, 1, "d") == []


def test_a_name_tag_needs_a_capitalised_word():
    # GLiNER asked for "person name" still returns "he" and "his father" now and then: not named entities
    preds = [
        {"text": "he", "label": g.PROMPTS["PERSON"]},
        {"text": "his father", "label": g.PROMPTS["PERSON"]},
        {"text": "Nick Ellis", "label": g.PROMPTS["PERSON"]},
        {"text": "last week", "label": g.PROMPTS["DATE"]},  # dates and numbers can be lowercase
        {"text": "three", "label": g.PROMPTS["CARDINAL"]},
    ]
    assert [r[0] for r in g.rows(preds, "s", 1, 1, "d")] == ["Nick Ellis", "last week", "three"]


def test_a_pronoun_is_not_a_name_even_capitalised():
    preds = [{"text": w, "label": g.PROMPTS["PERSON"]} for w in ("She", "His", "They", "Junior")]
    assert [r[0] for r in g.rows(preds, "s", 1, 1, "d")] == ["Junior"]
