"""The release label beside the logo says what its numbers are (docs/future-work.md 6.2 #4)."""

import release_label_util as r


def test_parse_release_version():
    assert r.parse_release_version("1.6.22") == (1, 6, 22)
    assert r.parse_release_version("v1.7\n") == (1, 7, 0)
    assert r.parse_release_version("Not Found") == (0, 0, 0)


def test_while_checking():
    assert r.label("1.6.54\n") == "Version 1.6.54 (checking for updates…)"


def test_offline():
    assert r.label("1.6.54", "0.0.0") == "Version 1.6.54 (could not check for updates)"


def test_newer_on_GitHub():
    assert r.label("1.6.49", "1.6.54") == "Version 1.6.49 (1.6.54 available)"


def test_up_to_date_or_ahead():
    assert r.label("1.6.54", "1.6.54") == "Version 1.6.54 (up to date)"
    # a development checkout ahead of the last release
    assert r.label("1.6.55", "1.6.54") == "Version 1.6.55 (up to date)"


def test_unparseable_shows_only_the_version():
    assert r.label("1.6.54", "Not Found") == "Version 1.6.54"


def test_red_only_when_an_update_is_waiting():
    assert r.colour("1.6.49", "1.6.54") == "red"
    assert r.colour("1.6.54", "1.6.54") != "red"
    assert r.colour("1.6.54") != "red"
    assert r.colour("1.6.54", "0.0.0") != "red"
