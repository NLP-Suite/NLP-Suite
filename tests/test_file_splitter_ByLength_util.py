"""The file splitters by length: split_byLength (File splitter, a number of words) and splitDocument_byLength (long
texts for CoreNLP and DBpedia, a number of characters). Stanza is replaced by a few lines: a sentence ends at a period,
words are what spaces separate."""

import json
import os
import re
import subprocess
import sys
import types
from unittest.mock import MagicMock

import pytest

import file_splitter_ByLength_util as splitter

SRC = os.path.dirname(os.path.abspath(splitter.__file__))


@pytest.fixture(autouse=True)
def _simple_stanza(monkeypatch):
    fake = types.ModuleType("Stanza_functions_util")
    fake.stanzaPipeLine = lambda text: text
    fake.sentence_split_stanza_text = lambda text: [s.strip() for s in re.findall(r"[^.]+\.", text)]
    fake.tokenize_stanza_text = lambda text: text.split()
    monkeypatch.setitem(sys.modules, "Stanza_functions_util", fake)


def _sentences(n, words):
    return " ".join(" ".join(f"w{i}x{j}" for j in range(words)) + "." for i in range(n))


def _split_words(tmp_path, text, limit):
    doc = tmp_path / "doc.txt"
    doc.write_text(text, encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()
    splitter.split_byLength(None, str(tmp_path), str(doc), str(out), limit, inSentence=True)
    names = sorted(os.listdir(out), key=lambda n: int(re.findall(r"_(\d+)\.txt$", n)[0]))
    return [(out / n).read_text(encoding="utf-8") for n in names]


# ---- a number of words


def test_a_limit_above_the_number_of_sentences_still_splits(tmp_path):
    # the limit, in words, was compared with the number of sentences: 1,000 words asked, 10,000 given
    text = _sentences(500, 20)
    parts = _split_words(tmp_path, text, 1000)
    assert [len(p.split()) for p in parts] == [1000] * 10
    assert " ".join(parts).split() == text.split()


def test_a_text_within_the_limit_is_one_file_as_it_was(tmp_path):
    text = "One two three.\n\nFour five."
    assert _split_words(tmp_path, text, 5) == [text]


def test_a_sentence_longer_than_the_limit_makes_no_empty_file(tmp_path):
    parts = _split_words(tmp_path, _sentences(3, 20), 10)
    assert [len(p.split()) for p in parts] == [20, 20, 20]


# ---- a number of characters


def _cut(text, limit):
    """The parts, computed in another process: before the fix a text could keep the loop going for ever."""
    code = (
        "import sys, os, tempfile, json; from unittest.mock import MagicMock\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "for m in ('GUI_util', 'IO_libraries_util', 'IO_user_interface_util', 'reminders_util'):\n"
        "    sys.modules[m] = MagicMock()\n"
        "import file_splitter_ByLength_util as s\n"
        "d = tempfile.TemporaryDirectory(); p = os.path.join(d.name, 'doc.txt')\n"
        "open(p, 'w', encoding='utf-8', newline='').write(json.loads(sys.stdin.read()))\n"
        "parts = s.splitDocument_byLength(None, 'NER', p, '', int(sys.argv[2]))\n"
        "print(json.dumps([open(x, encoding='utf-8', newline='').read() for x in parts]))\n"
    )
    done = subprocess.run(
        [sys.executable, "-c", code, SRC, str(limit)],
        input=json.dumps(text),
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert done.returncode == 0, done.stderr[-600:]
    return json.loads(done.stdout)


@pytest.mark.parametrize(
    "text",
    [
        "word " * 1000,  # no sentence end at all: IndexError
        "Hello there. " + "word " * 1000,  # none after the first cut: never ended
        "x" * 5000,  # nor a space
        "她走了。他留下来！" * 500,  # sentence ends of other scripts
    ],
)
def test_a_text_without_sentence_ends_is_cut_all_the_same(text):
    parts = _cut(text, 1000)
    assert "".join(parts) == text
    assert all(0 < len(p) <= 1000 for p in parts)


def test_words_and_chinese_sentences_are_not_cut_in_two():
    assert all(p.endswith(" ") for p in _cut("word " * 1000, 1000))
    assert all(p[-1] in "。！" for p in _cut("她走了。他留下来！" * 500, 1000))


def test_an_ordinary_text_is_cut_where_it_was():
    # the last . ! ? at or before the limit less 2, counted from the previous cut
    text = "Is it so? It is! " * 100
    parts = _cut(text, 200)
    expected, start, i = [], 0, 198
    while i < len(text):
        while text[i] not in ".!?":
            i -= 1
        expected.append(text[start : i + 1])
        start, i = i + 1, i + 198
    assert parts == expected + [text[start:]]


# ---- Windows' path limits


def test_names_are_kept_when_they_fit():
    parent = os.path.join(os.sep, "corpus")
    folder = os.path.join(parent, "split_files_2000_A title")
    assert splitter.split_names(parent, "split_files_2000_", "A title", windows=True) == (folder, "A title")
    long_title = "t" * 200
    assert splitter.split_names(parent, "p_", long_title, windows=False)[1] == long_title


def test_a_long_title_is_shortened_to_fit_windows_and_stays_distinct():
    parent = os.path.join(os.sep, "c" * 60)
    seen = set()
    for ending in ("first", "second"):
        folder, title = splitter.split_names(parent, "split_files_2000_", "A long title " * 9 + ending, windows=True)
        assert len(os.path.abspath(folder)) <= 247
        assert len(os.path.abspath(os.path.join(folder, title + "_99999.txt"))) <= 259
        assert title.startswith("A long title")
        seen.add(folder)
    assert len(seen) == 2


def test_a_folder_too_deep_for_any_name_is_an_error_that_says_so():
    with pytest.raises(splitter.PathTooLongError, match="shorter path"):
        splitter.split_names(os.path.join(os.sep, "c" * 240), "split_files_2000_", "title", windows=True)


def test_the_character_splitter_uses_the_short_names(tmp_path, monkeypatch):
    monkeypatch.setattr(splitter, "split_names", lambda parent, prefix, title: (os.path.join(parent, "short"), "t"))
    monkeypatch.setattr(splitter, "reminders_util", MagicMock())
    doc = tmp_path / "doc.txt"
    doc.write_text("One. " * 100, encoding="utf-8")
    parts = splitter.splitDocument_byLength(None, "NER", str(doc), "", 100)
    assert parts[0] == os.path.join(str(tmp_path), "short", "t_1.txt")
    assert all(os.path.isfile(p) for p in parts)
