"""Documents and sentences given to a model several at a time come back one by one, in their own order."""

import ast
import os

import text_batches_util as tb

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


class _Pipeline:
    def __init__(self):
        self.calls = []

    def bulk_process(self, texts):
        self.calls.append(list(texts))
        return [t.upper() for t in texts]


def test_documents_keep_their_order_in_batches_of_both_limits():
    nlp = _Pipeline()
    texts = ["a", "b", "one two three four five six", "", "c", "d"]
    assert list(tb.parse_documents(nlp, texts, max_docs=3, max_words=5)) == [t.upper() for t in texts]
    # the long document fills a batch by itself; the others go together up to 3 documents
    assert nlp.calls == [["a", "b"], ["one two three four five six"], ["", "c", "d"]]


def test_a_batch_is_read_only_when_it_is_needed():
    read = []

    def texts():
        for t in "abcd":
            read.append(t)
            yield t

    docs = tb.parse_documents(_Pipeline(), texts(), max_docs=2, max_words=100)
    assert next(docs) == "A" and "d" not in read


def test_no_documents():
    assert list(tb.parse_documents(_Pipeline(), [])) == []


def test_sentences_of_like_length_go_together_and_come_back_in_order():
    batches = []

    def predict(sentences):
        batches.append(sentences)
        return [len(s) for s in sentences]

    sentences = ["dddd", "a", "ccc", "bb", "eeeee"]
    assert tb.predict_by_length(predict, sentences, size=2) == [4, 1, 3, 2, 5]
    assert batches == [["a", "bb"], ["ccc", "dddd"], ["eeeee"]]


def test_stanza_coreference_builds_only_the_steps_it_needs():
    # tagging, lemmas and the dependency parse took a third of its time, and nothing read them
    with open(os.path.join(_SRC, "Stanza_util.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    coref = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "Stanza_coref")
    processors = [
        k.value.value for n in ast.walk(coref) if isinstance(n, ast.Call) for k in n.keywords if k.arg == "processors"
    ]
    assert processors == ["tokenize,mwt,coref"]


def test_each_batch_is_announced_for_the_progress_window(capsys):
    docs = list(tb.parse_documents(_Pipeline(), ["a", "b", "c"], max_docs=2, max_words=100, total=3))
    assert len(docs) == 3
    assert capsys.readouterr().out.splitlines() == ["Processing documents 1-2/3", "Processing documents 3-3/3"]
