"""Tests for string_similarity_util (pure stdlib -- no GUI or NLP imports involved)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import string_similarity_util as sim  # noqa: E402


class TestLevenshteinDistance:
    def test_identical(self):
        assert sim.levenshtein_distance("Cobb", "Cobb") == 0

    def test_empty(self):
        assert sim.levenshtein_distance("", "Cobb") == 4
        assert sim.levenshtein_distance("Cobb", "") == 4
        assert sim.levenshtein_distance("", "") == 0

    def test_single_edits(self):
        assert sim.levenshtein_distance("Lee", "Loe") == 1  # substitution
        assert sim.levenshtein_distance("Fleming", "Flemming") == 1  # insertion
        assert sim.levenshtein_distance("Flemming", "Fleming") == 1  # deletion

    def test_known_textbook_value(self):
        assert sim.levenshtein_distance("kitten", "sitting") == 3

    def test_symmetric(self):
        assert sim.levenshtein_distance("Coolidge", "Cooledge") == sim.levenshtein_distance("Cooledge", "Coolidge")


class TestLevenshteinRatio:
    def test_identical_is_100(self):
        assert sim.levenshtein_ratio("Fleming", "Fleming") == 100.0
        assert sim.levenshtein_ratio("", "") == 100.0

    def test_no_overlap_is_0(self):
        assert sim.levenshtein_ratio("abc", "xyz") == 0.0

    def test_substitution_weighted_two(self):
        # 'Lee'/'Loe': lengths sum to 6, one substitution costs 2 -> (6-2)/6
        assert sim.levenshtein_ratio("Lee", "Loe") == 66.7

    def test_bounded(self):
        for a, b in [("Cobb", "Cobbs"), ("a", "zzzzz"), ("Macon", "Bacon")]:
            assert 0.0 <= sim.levenshtein_ratio(a, b) <= 100.0

    def test_case_sensitive_by_design(self):
        # the raw ratio is case-sensitive; similarity() is the case-folding entry point
        assert sim.levenshtein_ratio("COBB", "Cobb") < 100.0


class TestSimilarity:
    def test_case_variants_score_100(self):
        # the regression that motivated this module: fuzz.ratio scored 'COBB'/'Cobb' 25
        assert sim.similarity("COBB", "Cobb") == 100.0
        assert sim.similarity("Fleming", "fleming") == 100.0

    def test_word_order_variants_score_100(self):
        assert sim.similarity("Jim Cobb", "Cobb, Jim") == 100.0

    def test_real_spelling_variants_score_high(self):
        assert sim.similarity("Fleming", "Flemming") > 90
        assert sim.similarity("Coolidge", "Cooledge") > 85

    def test_distinct_short_names_stay_below_identity(self):
        assert sim.similarity("Macon", "Bacon") < 100

    def test_token_sort_never_lowers_the_score(self):
        for a, b in [("Atlanta Constitution", "Atlanta Constitutional"), ("Jim Cobb", "Jim Cobbs")]:
            assert sim.similarity(a, b) >= sim.levenshtein_ratio(a.lower(), b.lower())


class TestBestMatch:
    CANDIDATES = [("Flemming", 3), ("Fleming", 12), ("Flemmings", 2)]

    def test_returns_closest_not_first(self):
        # the old first-over-threshold scan returned 'Flemming' purely because it was listed first
        matched, freq, score, distance = sim.best_match("Flemin", self.CANDIDATES, 80)
        assert matched == "Fleming"
        assert freq == 12

    def test_returns_none_below_threshold(self):
        assert sim.best_match("Zebra", self.CANDIDATES, 80) is None

    def test_skips_the_word_itself(self):
        matched, _, _, _ = sim.best_match("Fleming", self.CANDIDATES, 80)
        assert matched != "Fleming"

    def test_keeps_case_only_variants(self):
        # 'COBB' vs 'Cobb' is an inconsistency worth reporting, not a self-match to skip
        result = sim.best_match("COBB", [("Cobb", 7)], 80)
        assert result is not None
        assert result[0] == "Cobb"
        assert result[2] == 100.0

    def test_reports_edit_distance(self):
        _, _, _, distance = sim.best_match("Flemin", [("Fleming", 12)], 80)
        assert distance == 1

    def test_accepts_plain_strings(self):
        matched, freq, _, _ = sim.best_match("Flemin", ["Fleming"], 80)
        assert matched == "Fleming"
        assert freq == ""

    def test_empty_candidates(self):
        assert sim.best_match("Fleming", [], 80) is None


# The spell checker's edit-distance option (file_spell_checker_util.check_for_typo; #1521, #1519)


def test_typos_are_rarer_variants_of_frequent_words_in_the_group():
    from string_similarity_util import possible_typos

    counts = {"Fleming": 9, "Flemming": 1, "Flemin": 1, "Grant": 4, "Cobb": 3, "COBB": 1, "Smith": 1}
    found = possible_typos(counts, 80)
    assert found["Flemming"][:2] == ("Fleming", 9)
    assert found["Flemin"][0] == "Fleming"
    assert found["COBB"][0] == "Cobb"  # the same name written two ways
    assert "Fleming" not in found and "Grant" not in found  # the frequent form is not its own typo
    assert "Smith" not in found  # nothing like it


def test_typos_skip_listed_words_and_respect_the_threshold():
    from string_similarity_util import possible_typos

    counts = {"house": 5, "houses": 1, "hoose": 1}
    assert set(possible_typos(counts, 80, skip={"houses"})) == {"hoose"}
    assert possible_typos(counts, 99) == {}


def test_typos_against_a_dictionary():
    from string_similarity_util import possible_typos

    counts = {"Hogwartz": 2, "Hogwarts": 5, "hogwarts": 1, "castle": 3}
    found = possible_typos(counts, 80, reference={"Hogwarts": "", "Expelliarmus": ""})
    assert set(found) == {"Hogwartz"}  # dictionary words, in any case, are correct; 'castle' is like nothing
    assert found["Hogwartz"][:2] == ("Hogwarts", "")


def test_merge_entities_joins_consecutive_tokens_with_the_same_tag():
    from string_similarity_util import merge_entities

    pairs = [
        ("Rebecca", "PERSON"),
        ("Pepper", "PERSON"),
        ("Sinkler", "PERSON"),
        ("of", "O"),
        ("Baltimore", "LOCATION"),
        ("and", "O"),
        ("Anne", "PERSON"),
    ]
    assert merge_entities(pairs) == [
        ("Rebecca Pepper Sinkler", "PERSON"),
        ("Baltimore", "LOCATION"),
        ("Anne", "PERSON"),
    ]


def test_typo_words_keep_contractions_and_drop_possessives_and_soft_hyphens():
    from string_similarity_util import typo_words

    text = "Rowling’s novel weren't Fin­der's, nor Junior's 1999 draft-copy."
    assert typo_words(text) == ["Rowling", "novel", "weren't", "Finder", "nor", "Junior", "draft", "copy"]
    assert typo_words("Rebecca Pepper Sinkler's") == ["Rebecca", "Pepper", "Sinkler"]


def test_strip_possessive():
    from string_similarity_util import strip_possessive

    assert strip_possessive("Anne Tyler's") == "Anne Tyler"
    assert strip_possessive("Rowling’s") == "Rowling"
    assert strip_possessive("Ross") == "Ross"


# Colloquial gerunds (#1523) -----------------------------------------------------------------------------------


def test_colloquial_gerunds_keep_their_apostrophe():
    words = sim.typo_words("I was tellin' him, nothin’ doin'. 'Tis rock 'n' roll; the 'garden' was fine.")
    assert "tellin'" in words and "nothin’" in words and "doin'" in words
    assert "garden" in words and "garden'" not in words


def test_colloquial_gerunds_are_not_typos():
    assert sim.possible_typos({"tellin'": 1, "telling": 5}, 80) == {}
    assert sim.possible_typos({"tellin'": 1}, 80, reference={"telling": ""}) == {}
    # a real typo is still found
    assert "tellng" in sim.possible_typos({"tellng": 1, "telling": 5}, 80)
