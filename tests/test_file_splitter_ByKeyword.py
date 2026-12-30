"""File splitter by keyword: where the split files go, and a CoNLL table split by its columns' names. Stanza is replaced
by a split at spaces."""

import csv
import os
import sys
import types

import pytest

import CoNLL_util
import file_splitter_ByLength_util as names


@pytest.fixture
def conll(monkeypatch):
    fake = types.ModuleType("Stanza_functions_util")
    for name in ("sentence_split_stanza_text", "lemmatize_stanza_word"):
        setattr(fake, name, lambda text: text)
    fake.stanzaPipeLine = lambda text: text
    fake.tokenize_stanza_text = lambda text: text.split()
    monkeypatch.setitem(sys.modules, "Stanza_functions_util", fake)
    monkeypatch.delitem(sys.modules, "file_splitter_ByKeyword_conll_util", raising=False)
    import file_splitter_ByKeyword_conll_util

    # conftest stubs IO_csv_util: the two functions used here, on the real file
    util = types.SimpleNamespace(
        get_csvfile_headers=lambda path: next(csv.reader(open(path, encoding="utf-8", newline=""))),
        undressFilenameForCSVHyperlink=lambda name: name.replace('=hyperlink("', "").replace('")', ""),
    )
    monkeypatch.setattr(CoNLL_util, "IO_csv_util", util)
    monkeypatch.setattr(file_splitter_ByKeyword_conll_util, "IO_csv_util", util)
    yield file_splitter_ByKeyword_conll_util
    sys.modules.pop("file_splitter_ByKeyword_conll_util", None)


def test_a_single_file_is_split_beside_itself_not_at_the_root_of_the_disk():
    folder, title = names.keyword_names("", os.path.join("corpus", "story.txt"), "king")
    assert (folder, title) == (os.path.join("corpus", "split_files_king_story"), "story")


def test_with_an_input_folder_the_split_files_stay_where_they_were():
    folder, _ = names.keyword_names("corpus", os.path.join("corpus", "sub", "story.txt"), "king")
    assert folder == os.path.join("corpus", "split_files_king_story")


def test_characters_a_file_name_cannot_hold_leave_the_keyword():
    assert names.name_safe('a/b?c:"d"') == "abcd"


def test_a_long_name_leaves_room_for_the_longest_file_written():
    folder, title = names.keyword_names("C" * 60, "x" * 150 + ".txt", "king", windows=True)
    for written in (os.path.join("subfile_1", title + "_1.txt"), title + "_king.csv", title + "_99999.txt"):
        assert len(os.path.join(os.path.abspath(folder), written)) <= 259


HEADER = "ID,Form,Lemma,POS,NER,Head,DepRel,Deps,Clause Tag,Record ID,Sentence ID,Document ID,Document".split(",")


def _table(tmp_path, documents):
    """documents: {name: [sentence, ...]}, a sentence being words, each 'form' or 'form/lemma'."""
    path = tmp_path / "table.csv"
    record = 0
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for d, (name, sentences) in enumerate(documents.items(), 1):
            for s, sentence in enumerate(sentences, 1):
                for i, word in enumerate(sentence.split(), 1):
                    record += 1
                    form, _, lemma = word.partition("/")
                    dep = "punct" if form == "." else "dep"
                    link = f'=hyperlink("/corpus/{name}.txt")'
                    w.writerow([i, form, lemma or form, "NN", "", 0, dep, "", "", record, s, d, link])
    return str(path)


STORIES = {
    "one": ["The king slept .", "It rained .", "Kings/king left .", "End ."],
    "two": ["No ruler here .", "Café king ."],
}


def _run(conll, tmp_path, keyword="king", first=0, lemmatize=1):
    out = tmp_path / "out"
    out.mkdir()
    conll.run(_table(tmp_path, STORIES), str(out), keyword, first, lemmatize)
    texts = {p.name: p.read_text(encoding="utf-8").strip() for p in out.glob("*.txt")}
    with open(next(out.glob("*.csv")), encoding="utf-8", newline="") as f:
        return texts, list(csv.DictReader(f))


def test_a_conll_table_is_split_at_every_sentence_with_the_keyword(conll, tmp_path):
    texts, rows = _run(conll, tmp_path)
    assert texts == {
        "one_1.txt": "",
        "one_2.txt": "The king slept. It rained.",
        "one_3.txt": "Kings left. End.",
        "two_1.txt": "No ruler here.",
        "two_2.txt": "Café king.",
    }
    assert [(r["Document ID"], r["SENTENCE"], r["FREQUENCY of OCCURRENCE"]) for r in rows] == [
        ("1", "The king slept.", "1"),
        ("1", "Kings left.", "2"),
        ("2", "Café king.", "1"),
    ]
    assert [r["RELATIVE_POSITION"] for r in rows] == ["0.25", "0.75", "1.0"]


def test_first_occurrence_only_makes_two_parts(conll, tmp_path):
    texts, rows = _run(conll, tmp_path, first=1)
    assert texts["one_2.txt"] == "The king slept. It rained. Kings left. End."
    assert "one_3.txt" not in texts and len(rows) == 3


def test_without_lemmatize_only_the_form_counts(conll, tmp_path):
    _, rows = _run(conll, tmp_path, lemmatize=0)
    assert [r["SENTENCE"] for r in rows] == ["The king slept.", "Café king."]


def test_a_keyword_of_two_words(conll, tmp_path):
    _, rows = _run(conll, tmp_path, keyword="king slept")
    assert [r["SENTENCE"] for r in rows] == ["The king slept."]
