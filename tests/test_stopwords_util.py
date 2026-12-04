"""#881, #272: stopwords by corpus language, and the user's own stopword file."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import stopwords_util as sw  # noqa: E402

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib", "wordLists", "stopwords.txt")


def _config(tmp_path, language):
    (tmp_path / sw.LANGUAGE_CONFIG_FILE).write_text(
        "Parser & annotators,Parsers,Basic functions (tokenizer/lemmatizer),Corpus language,Language encoding\n"
        f'Stanza,Dependency parser,Stanza,"{language}",utf-8\n',
        encoding="utf-8",
    )
    sw._cache.clear()
    return str(tmp_path)


def test_english_keeps_the_lib_list(tmp_path):
    with open(LIB, encoding="utf-8") as f:
        lib = set(f.read().splitlines())
    assert sw.stopword_set(config_dir=_config(tmp_path, "English")) == lib


def test_no_config_is_english(tmp_path):
    sw._cache.clear()
    assert sw.corpus_language(str(tmp_path)) == "English"
    assert "the" in sw.stopword_set(config_dir=str(tmp_path))


def test_first_of_several_languages(tmp_path):
    assert sw.corpus_language(_config(tmp_path, "Italian, English")) == "Italian"


def test_another_language_gets_spacys_list(tmp_path):
    pytest.importorskip("spacy.lang.it.stop_words")
    if "spacy" in sys.modules and not hasattr(sys.modules["spacy"], "__file__"):
        pytest.skip("spaCy is stubbed in this run")
    words = sw.stopword_set(config_dir=_config(tmp_path, "Italian"))
    assert {"della", "il", "che"} <= words and "the" not in words


def test_own_file_wins_and_is_read_by_line_or_space(tmp_path):
    own = tmp_path / "mine.txt"
    own.write_text("# my list\nFoo bar\nbaz\n", encoding="utf-8")
    d = _config(tmp_path, "English")
    sw.save_choice(d, str(own))
    assert sw.read_choice(d) == str(own)
    assert sw.stopword_set(config_dir=d) == {"foo", "bar", "baz"}
    assert sw.label_for(str(own)) == "My own file: mine.txt"
    sw.save_choice(d, "")
    assert sw.read_choice(d) == "" and sw.label_for("") == sw.DEFAULT_LABEL
    assert "the" in sw.stopword_set(config_dir=d)


def test_a_missing_own_file_falls_back(tmp_path):
    d = _config(tmp_path, "English")
    sw.save_choice(d, str(tmp_path / "gone.txt"))
    assert "the" in sw.stopword_set(config_dir=d)


def test_language_codes():
    assert sw.language_code("Italian") == "it" and sw.language_code("english") == "en"
    assert sw.language_code("Klingon") is None
