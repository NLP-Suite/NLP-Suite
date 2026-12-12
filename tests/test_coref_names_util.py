"""Which words replace a pronoun in a coreferenced text: the cluster's name, not its first description."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import coref_names_util as cnu  # noqa: E402


def test_the_name_used_most_often_names_the_cluster():
    # Stanza put "her husband" first in Mr. Bennet's chain, so 87 pronouns of a chapter became "her husband"
    assert cnu.canonical_mention(["her husband", "him", "Mr. Bennet", "he", "Mr. Bennet"]) == "Mr. Bennet"
    # a name inside a longer mention counts; a surname alone counts toward the full name
    assert cnu.canonical_mention(["his friend Mr. Darcy", "Darcy", "he", "Mr. Darcy"]) == "Mr. Darcy"
    assert cnu.canonical_mention(["the only handsome girl", "she", "the eldest Miss Bennet"]) == "Miss Bennet"


def test_without_a_name_the_first_description():
    assert cnu.canonical_mention(["the barber", "he", "him"]) == "the barber"
    assert cnu.canonical_mention(["he", "him"]) is None


def test_a_capitalised_first_word_is_not_a_name():
    assert cnu.canonical_mention(["The youth", "he"]) == "The youth"
    assert cnu.canonical_mention(["Her report", "it"]) == "Her report"


def test_possessive_pronouns_keep_the_possessive():
    assert cnu.replacement("his", "Mr. Bingley") == "Mr. Bingley's"
    assert cnu.replacement("My", "Mrs. Bennet") == "Mrs. Bennet's"
    assert cnu.replacement("he", "Mr. Bingley") == "Mr. Bingley"
    assert cnu.replacement("her", "Jane") == "Jane"  # object or possessive: left as the name
    assert cnu.replacement("their", "her five daughters") == "her five daughters'"


def test_replacements_keep_the_rest_of_the_text():
    text = "Mr. Bennet read.\n\nHe sat in his library."
    he, his = text.index("He"), text.index("his")
    out = cnu.apply_replacements(text, [(his, his + 3, "Mr. Bennet's"), (he, he + 2, "Mr. Bennet")])
    assert out == "Mr. Bennet read.\n\nMr. Bennet sat in Mr. Bennet's library."


def test_her_is_possessive_before_a_noun_only():
    after = {
        " mother said": "Lizzy's",
        " dear friend": "Lizzy's",
        " family": "Lizzy's",
        " home.": "Lizzy's",
        " to the ball": "Lizzy",
        " the letter": "Lizzy",
        ".": "Lizzy",
        ", and left": "Lizzy",
        " when he came": "Lizzy",
        " dearly": "Lizzy",
        "": "Lizzy",
    }
    assert {text: cnu.replacement("her", "Lizzy", text) for text in after} == after
    assert cnu.replacement("him", "Darcy", " mother") == "Darcy"
    assert cnu.replacement("Her", "Miss Lucas", " brothers") == "Miss Lucas'"
