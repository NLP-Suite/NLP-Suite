"""Tests for src/file_search_byWord_util.py, one file per module (folded from 2 files, 23 Nov 2026).

From test_file_search_byWord_util.py:

Unit test for where the word search writes its sentence extracts.

From test_search_sentences_documents_calls.py:

Every call to file_search_byWord_util.search_sentences_documents passes the arguments it requires (#1761).

"Sample corpus by keywords in documents" (sample_corpus_main.run) called it without minus_K_var, plus_K_var and
extract_sentences, which the function requires: TypeError, so no subcorpus could be made from words in the documents.
The test binds each call in src/ (positional and keyword arguments, read with ast) to the function's signature.
"""

import os

import pytest

try:
    from file_search_byWord_util import sentence_extract_filenames
except (ImportError, SystemExit):  # pragma: no cover - defensive
    pytest.skip("file_search_byWord_util dependencies not available", allow_module_level=True)


def test_extracts_land_inside_the_output_directory():
    out = os.path.join("NLP_output", "search_word_sent_corpus")
    with_words, without_words = sentence_extract_filenames(out)
    assert with_words == os.path.join(out, "NLP_extract_with_searchwords.txt")
    assert without_words == os.path.join(out, "NLP_extract_wo_searchwords.txt")
    assert os.path.dirname(with_words) == os.path.dirname(without_words) == out


# ---- formerly tests/test_search_sentences_documents_calls.py ------------------------------------------------

import ast  # noqa: E402
import glob  # noqa: E402
import inspect  # noqa: E402

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


def _signature():
    source = open(os.path.join(SRC, "file_search_byWord_util.py"), encoding="utf-8-sig").read()
    node = next(
        n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "search_sentences_documents"
    )
    node.body = [ast.Pass()]
    namespace = {}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])), "f", "exec"), namespace)
    return inspect.signature(namespace["search_sentences_documents"])


def _calls():
    for path in sorted(glob.glob(os.path.join(SRC, "*.py"))):
        tree = ast.parse(open(path, encoding="utf-8-sig").read())
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == "search_sentences_documents":
                yield pytest.param(n, id=f"{os.path.basename(path)}:{n.lineno}")


@pytest.mark.parametrize("call", list(_calls()))
def test_call_binds_to_the_signature(call):
    _signature().bind(*range(len(call.args)), **{k.arg: None for k in call.keywords})


def test_sample_corpus_calls_it():
    assert any("sample_corpus_main" in p.id for p in _calls())


# Distinct search words NOT found anywhere (#1516): counting the documents a word was missing from (== number of
# files) only works for document searches; a sentence search records one miss per SENTENCE


def test_found_keywords_document_search():
    from file_search_byWord_util import found_keywords

    records = [["lynch", "2", "1", "a.txt"], ["mob", "0", "1", "a.txt"]]
    assert found_keywords(records, [], within_sentence=False) == {"lynch"}


def test_found_keywords_sentence_search_with_and_without_K_words():
    from file_search_byWord_util import found_keywords

    sentence_records = [["mob", "40", "3", "0.1", "1", "3", "A mob gathered.", "1", "a.txt"]]
    # #1403: the -K/+K words come last, so the search word is first in every sentence record
    minusK_records = [["crowd", "40", "5", "0.2", "1", "5", "The crowd gathered.", "1", "a.txt", "the", "gathered"]]
    assert found_keywords(sentence_records, [], within_sentence=True) == {"mob"}
    assert found_keywords([], minusK_records, within_sentence=True) == {"crowd"}


def test_distinct_not_found_keeps_the_search_order():
    from file_search_byWord_util import keywords_not_found

    assert keywords_not_found(["mob", "lynch", "crowd", "mob"], {"lynch"}) == ["mob", "crowd"]


def test_search_word_totals_for_the_document_search_chart():
    # the document search's chart counted the values of the numeric frequency column and stopped with TypeError
    from file_search_byWord_util import search_word_totals

    rows = [["book", "0", "1", "a"], ["novel", "4", "1", "a"], ["book", "2", "2", "b"], ["novel", "1", "2", "b"]]
    assert search_word_totals(rows) == [
        ["Search Word in Document", "Frequency of occurrence", "Documents with the search word"],
        ["book", 2, 1],
        ["novel", 5, 2],
    ]


def test_sentence_search_header_keeps_the_K0_columns_whatever_the_K_values():
    # #1403: -K/+K words were inserted before the search word, so every column moved
    from file_search_byWord_util import sentence_search_header

    plain = sentence_search_header(0, 0)
    assert plain[0] == "Search Word in Sentence" and plain[-1] == "Document"
    assert sentence_search_header(2, 0) == [*plain, "Minus K words (2)", "Plus K words (0)"]
    assert sentence_search_header(0, 3)[: len(plain)] == plain


# #1564: the by-document chart summed every search word together, so it did not say which word it measured
def test_search_word_by_document_one_row_per_document_and_word():
    from file_search_byWord_util import search_word_by_document

    header = ["Search Word in Sentence", "Frequency of occurrence", "Document ID", "Document"]
    rows = [
        ["kitchen", "1", "2", '=hyperlink("/c/b.txt")'],
        ["women", "1", "1", '=hyperlink("/c/a.txt")'],
        ["kitchen", "1", "2", '=hyperlink("/c/b.txt")'],
        ["kitchen", "3", "1", '=hyperlink("/c/a.txt")'],
    ]
    assert search_word_by_document(header, rows) == [
        ["Document ID", "Document", "Search word", "Frequency"],
        [1, "/c/a.txt", "kitchen", 3],
        [1, "/c/a.txt", "women", 1],
        [2, "/c/b.txt", "kitchen", 2],
    ]
