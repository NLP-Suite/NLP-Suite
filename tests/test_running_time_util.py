"""Running-time estimates in the analysis start message (#883, #547; 1.6.60)."""

import running_time_util as rt


def test_the_measured_corpus_gives_the_measured_time_to_three_times_it():
    # GLiNER took 6.3 minutes on the 117,000 words of the 300 articles
    assert rt.estimate_minutes("GLiNER", 117_000) == (6.3, 6.3 * 3)
    text = rt.estimate_text("GLiNER", 117_000)
    assert text == "For your 117,000 words this may take about 6 to 20 minutes (an estimate: it varies by computer)."


def test_time_grows_with_the_words():
    low, high = rt.estimate_minutes("Stanza parser", 234_000)
    assert round(low, 1) == 15.0 and round(high, 1) == 45.0


def test_nothing_for_a_short_run():
    assert rt.estimate_text("GLiNER", 5_000) == ""  # at most about 0.8 minutes
    assert rt.estimate_text("GLiNER", 0) == ""


def test_nothing_for_a_tool_that_was_not_timed():
    assert rt.estimate_text("GIS geocoding", 1_000_000) == ""
    assert rt.stanza_tool(["Lemma"]) is None
    assert rt.CoreNLP_tool(["parser (nn)"]) is None  # the timed CoreNLP parse was PCFG


def test_hours():
    text = rt.estimate_text("Stanford CoreNLP parser (pcfg)", 1_000_000)
    assert "about 2 to 6.5 hours" in text


def test_annotators_map_to_their_timings():
    assert rt.stanza_tool(["depparse"]) == "Stanza parser"
    assert rt.stanza_tool(["SVO"]) == "Stanza SVO"
    assert rt.stanza_tool("NER") == "Stanza NER"
    assert rt.CoreNLP_tool(["parser (pcfg)"]) == "Stanford CoreNLP parser (pcfg)"
    assert rt.CoreNLP_tool(["SVO"]) == "Stanford CoreNLP SVO"


def test_corpus_words_counts_the_txt_files_of_the_folder(tmp_path):
    (tmp_path / "a.txt").write_text("one two three\nfour", encoding="utf-8")
    (tmp_path / "b.txt").write_text("five  six", encoding="utf-8")
    (tmp_path / "c.csv").write_text("not, counted", encoding="utf-8")
    assert rt.corpus_words("", str(tmp_path)) == 6
    assert rt.corpus_words(str(tmp_path / "b.txt")) == 2
    assert rt.start_line("GLiNER", "", str(tmp_path)) == ""  # short


def test_every_estimate_is_one_tools_own_time():
    """1.6.61 timed one by one the four tools that shared "2.5 to 6 minutes" (timed together on 12 Dec)."""
    import running_time_util

    assert all(low == high for low, high in running_time_util.MINUTES.values())
