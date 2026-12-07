"""SVO_util.filter_term_set: the WordNet filter lists (social actors, verbs, objects) as sets of lower-case terms.

Under pandas 3 a blank Term in a filter list stayed a float NaN after astype(str), and sorting the set failed:
SVO with a WordNet filter stopped with "TypeError: '<' not supported between instances of 'float' and 'str'".
"""

import SVO_util


def test_terms_are_lower_case_and_stripped():
    assert SVO_util.filter_term_set(["Mao_Zedong", " Police ", "mob"]) == {"mao_zedong", "police", "mob"}


def test_missing_and_blank_terms_are_left_out():
    assert SVO_util.filter_term_set([float("nan"), None, "", "  ", "crowd"]) == {"crowd"}


def test_null_and_none_are_terms_like_any_other():
    assert SVO_util.filter_term_set(["null", "None"]) == {"null", "none"}
