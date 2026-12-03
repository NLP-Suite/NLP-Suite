"""Gender dictionary annotator: only first names the configured parser's NER tags PERSON are coloured (#1683).

The name lists contain everyday words ('In', 'My', 'Will', 'May'), so matched against every word of a text they
colour prepositions and modals as male or female. The annotator looks up only the tokens NER tags PERSON, at the
place where they occur, so 'Will' is coloured in "Will came home" and not in "it will rain".
"""

import csv
import sys
from unittest.mock import MagicMock, patch

import pytest

with patch.dict(sys.modules, {"Stanford_CoreNLP_util": MagicMock()}):
    try:
        from html_annotator_gender_dictionary_util import (
            colour_names,
            first_names,
            load_name_genders,
            token_offsets,
        )
    except (ImportError, SystemExit):  # pragma: no cover - defensive
        pytest.skip("html_annotator_gender_dictionary_util dependencies not available", allow_module_level=True)


COLORS = {"Female": "red", "Male": "blue"}


def _write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return str(path)


def test_token_offsets_find_each_token_in_order():
    text = "Will said it will rain."
    tokens = [("Will", "PERSON"), ("said", "O"), ("it", "O"), ("will", "O"), ("rain", "O"), (".", "O")]
    offs = token_offsets(text, tokens)
    assert [(s, e) for s, e, _, _ in offs] == [(0, 4), (5, 9), (10, 12), (13, 17), (18, 22), (22, 23)]
    assert offs[0][3] == "PERSON" and offs[3][3] == "O"


def test_token_offsets_skip_rewritten_tokens_without_losing_place():
    # CoreNLP writes '(' as '-LRB-'; that token is skipped and the ones after it are still found
    text = "Ann (a nurse) came."
    tokens = [("Ann", "PERSON"), ("-LRB-", "O"), ("a", "O"), ("nurse", "O"), ("-RRB-", "O"), ("came", "O")]
    offs = token_offsets(text, tokens)
    assert [w for _, _, w, _ in offs] == ["Ann", "a", "nurse", "came"]
    assert offs[1][0] == text.index("a nurse")


def test_only_the_PERSON_occurrence_is_coloured():
    text = "Will came home. It will rain in May."
    tokens = [
        (w, "PERSON" if i == 0 else "O")
        for i, w in enumerate(["Will", "came", "home", ".", "It", "will", "rain", "in", "May", "."])
    ]
    genders = {"will": "Male", "in": "Female", "may": "Female"}
    names = first_names(token_offsets(text, tokens), genders)
    assert [(w, g) for _, _, w, g in names] == [("Will", "Male")]
    html = colour_names(text, names, COLORS)
    assert html == '<span style="color: blue; font-weight: bold">Will</span> came home. It will rain in May.'


def test_first_name_of_each_PERSON_run():
    text = "Mr. Steve Jones met Iain Frame and she smiled."
    words = ["Mr.", "Steve", "Jones", "met", "Iain", "Frame", "and", "she", "smiled", "."]
    tags = ["PERSON", "PERSON", "PERSON", "O", "PERSON", "PERSON", "O", "PERSON", "O", "O"]
    genders = {"steve": "Male", "jones": "Male", "iain": "Male", "frame": "Female", "she": "Female"}
    names = first_names(token_offsets(text, list(zip(words, tags, strict=True))), genders)
    assert [w for _, _, w, _ in names] == ["Steve", "Iain"]


def test_load_name_genders_takes_the_larger_frequency(tmp_path):
    ss = _write(
        tmp_path / "SS.csv",
        ["Name", "Gender", "Frequency", "Year of birth"],
        [
            ["Ann", "F", "900", "1950"],
            ["Ann", "M", "84", "1950"],
            ["Ann", "M", "20", "1951"],
            ["The", "M", "5", "1991"],
            ["Kim", "F", "10", "1990"],
            ["Kim", "M", "10", "1990"],
        ],
    )
    assert load_name_genders(ss, "Name") == {"ann": "Female", "the": "Male", "kim": "Both"}


def test_load_name_genders_without_frequency_counts_rows(tmp_path):
    cmu = _write(
        tmp_path / "CMU.csv",
        ["Names", "Gender"],
        [["Will", "Male"], ["Sally", "Female"], ["Jody", "Male"], ["Jody", "Female"]],
    )
    assert load_name_genders(cmu, "Names") == {"will": "Male", "sally": "Female", "jody": "Both"}


def test_names_under_both_genders_are_not_coloured():
    text = "Jody left."
    names = first_names(token_offsets(text, [("Jody", "PERSON"), ("left", "O"), (".", "O")]), {"jody": "Both"})
    assert colour_names(text, names, COLORS) == text
