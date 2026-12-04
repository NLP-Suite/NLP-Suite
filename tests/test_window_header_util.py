"""The window header: the release label says what its numbers are, the title is the tool's name (6.2 #4, #6)."""

import window_header_util as r


def test_parse_release_version():
    assert r.parse_release_version("1.6.22") == (1, 6, 22)
    assert r.parse_release_version("v1.7\n") == (1, 7, 0)
    assert r.parse_release_version("Not Found") == (0, 0, 0)


def test_two_lines_about_the_logo_s_width():
    """On one line, "Version 1.6.49 (checking…)" was twice as wide as the logo above it (Cora, 4 Dec)."""
    for GitHub in (None, "0.0.0", "1.6.54", "1.6.49"):
        assert max(len(line) for line in r.label("1.6.49", GitHub).split("\n")) <= 16  # one line: up to 33


def test_while_checking():
    assert r.label("1.6.54\n") == "Version 1.6.54\nchecking…"


def test_offline():
    assert r.label("1.6.54", "0.0.0") == "Version 1.6.54\noffline"


def test_newer_on_GitHub():
    assert r.label("1.6.49", "1.6.54") == "Version 1.6.49\n1.6.54 available"


def test_up_to_date_or_ahead():
    assert r.label("1.6.54", "1.6.54") == "Version 1.6.54\nup to date"
    # a development checkout ahead of the last release
    assert r.label("1.6.55", "1.6.54") == "Version 1.6.55\nup to date"


def test_unparseable_shows_only_the_version():
    assert r.label("1.6.54", "Not Found") == "Version 1.6.54"


def test_red_only_when_an_update_is_waiting():
    assert r.colour("1.6.49", "1.6.54") == "red"
    assert r.colour("1.6.54", "1.6.54") != "red"
    assert r.colour("1.6.54") != "red"
    assert r.colour("1.6.54", "0.0.0") != "red"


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


def test_open_buttons_only_for_what_the_tool_uses():
    """Cora (4 Dec) prefers labelled buttons to the "Open" menu. Four labelled buttons do not fit the I/O row
    (87-158 px over in the widest GUIs), so a tool shows only the ones it uses: its input file and/or input folder,
    its output folder, and always the config file."""
    assert [k for k, _ in r.open_buttons([0, 1, 0, 1])] == ["input_dir", "output_dir", "config"]
    assert [k for k, _ in r.open_buttons([2, 0, 0, 1])] == ["input_file", "output_dir", "config"]
    assert [k for k, _ in r.open_buttons([1, 1, 0, 1])] == ["input_file", "input_dir", "output_dir", "config"]
    assert [k for k, _ in r.open_buttons([0, 0, 0, 0])] == ["config"]
    assert all(len(text) <= 13 for _, text in r.open_buttons([1, 1, 0, 1]))
    # the old fixed layout has room only beside the I/O text, on its line: one word each
    assert [t for _, t in r.open_buttons([0, 1, 0, 1], short=True)] == ["Input", "Output", "Config"]
    assert [t for _, t in r.open_buttons([1, 1, 0, 1], short=True)] == ["File", "Input", "Output", "Config"]
