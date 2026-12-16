"""The NER evaluation's gold selection and scoring (tests/ner_eval_litbank.py), on a made-up LitBank file."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ner_eval_litbank as ev  # noqa: E402


def test_gold_is_the_proper_names_of_five_types(tmp_path):
    ann = tmp_path / "x_brat.ann"
    ann.write_text(
        "T1\tPROP_PER 0 5\tEmma\nT2\tNOM_PER 10 17\tthe man\nT3\tPRON_PER 20 22\the\n"
        "T4\tPROP_GPE 30 36\tLondon\nT5\tPROP_VEH 40 45\tTitan\nT6\tPROP_ORG 50 55\tCourt\n"
    )
    assert ev.gold_mentions(str(ann)) == {(0, 5, "PER"), (30, 36, "GPE"), (50, 55, "ORG")}


def test_line_offsets_skip_empty_lines():
    assert ev.lines_with_offsets("Emma came .\n\nShe left .\n") == [(0, "Emma came ."), (13, "She left .")]


def test_exact_and_overlap_scores():
    gold = {("a", 0, 4, "PER"), ("a", 10, 16, "GPE"), ("b", 0, 4, "PER")}
    predicted = {("a", 0, 4, "PER"), ("a", 10, 14, "GPE"), ("b", 0, 4, "GPE")}
    result = ev.score(gold, predicted)
    assert result["exact"]["All"][:3] == (33.3, 33.3, 33.3)
    assert result["exact"]["PER"][:3] == (100.0, 50.0, 66.7)
    assert result["overlap"]["All"][:3] == (66.7, 66.7, 66.7)  # 10-14 overlaps 10-16; b's type is wrong
