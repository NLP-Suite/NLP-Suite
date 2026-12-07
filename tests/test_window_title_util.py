"""Window titles: the tool's name without the GUI prefix, no em dashes, the corpus in parentheses."""

import window_title_util as r


def test_window_title_drops_the_GUI_prefix():
    assert r.window_title("Graphical User Interface (GUI) for Wordclouds") == "Wordclouds"
    assert r.window_title("Graphical User Interface (GUI) for the Corpus checker (PC-ACE data)") == (
        "Corpus checker (PC-ACE data)"
    )
    assert r.window_title("Graphical User Interface (GUI) for a suite of tools") == "Suite of tools"
    # GUI_label = ("..." "...") concatenations can carry doubled spaces or a newline
    assert r.window_title("Graphical User Interface (GUI) for  NER\n(Named Entity Recognition)") == (
        "NER (Named Entity Recognition)"
    )


def test_window_title_keeps_other_labels():
    assert r.window_title("License agreement for suite of NLP tools") == "License agreement for suite of NLP tools"
    assert r.window_title("") == ""


def test_window_title_has_no_em_dash():
    assert r.window_title(
        "Graphical User Interface (GUI) for Non-geocodable (Symbolic) Space — from Text to Narrative-Space Map"
    ) == ("Non-geocodable (Symbolic) Space: from Text to Narrative-Space Map")


def test_with_corpus():
    assert r.with_corpus("Wordclouds", "newspaperArticles") == "Wordclouds (newspaperArticles)"
    assert r.with_corpus("Wordclouds", "") == "Wordclouds"
