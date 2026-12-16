"""Unit tests for the CoNLL table search's filters on the searched token (CoNLL_table_search_util)."""

import sys
from unittest.mock import MagicMock, patch

import pytest

# imported at the top of CoNLL_table_search_util for the charts and network graphs, not used by the search itself
with patch.dict(sys.modules, {"Gephi_util": MagicMock()}):
    import CoNLL_table_search_util as search_util


def row(tid, form, pos, head, deprel):
    # ID, Form, Lemma, POS, NER, Head, DepRel, Deps, Clause Tag, Record ID, Sentence ID, Document ID, Document
    return [tid, form, form.lower(), pos, "O", head, deprel, f"{head}:{deprel}", "", tid, "1", "1", "doc.txt"]


# "They say we say ." -- 'say' is the ROOT once and a clausal complement (ccomp) once
SENTENCE = [
    row("1", "They", "PRP", "2", "nsubj"),
    row("2", "say", "VBP", "0", "ROOT"),
    row("3", "we", "PRP", "4", "nsubj"),
    row("4", "say", "VBP", "2", "ccomp"),
    row("5", ".", ".", "2", "punct"),
]


def searched_ids(deprel):
    found = search_util.search_in_sentence("say", SENTENCE, "LEMMA", "*", deprel)
    return sorted({keyword[0] for _, _, keyword in found})


def test_no_deprel_filter_returns_both():
    assert searched_ids("*") == ["2", "4"]


def test_deprel_filter_keeps_only_matching_searched_tokens():
    # the GUI's DEPREL filter for the searched token was passed in but never applied
    assert searched_ids("ROOT") == ["2"]
    assert searched_ids("ccomp") == ["4"]


def test_deprel_filter_with_no_match_returns_nothing():
    assert search_util.search_in_sentence("say", SENTENCE, "LEMMA", "*", "obj") == []


def test_co_occurring_tokens_of_the_kept_token_only():
    found = search_util.search_in_sentence("say", SENTENCE, "LEMMA", "*", "ccomp")
    # 'we' (its subject) and 'say' #2 (its governor) relate to the ccomp 'say'; 'They' belongs to the ROOT one
    assert sorted(str(related) for related, _, _ in found) == ["2", "3"]


# #1561: the DEPREL menus listed the old Stanford labels (auxpass, nsubjpass, dobj); CoreNLP, Stanza and spaCy write
# Universal Dependencies (aux:pass, nsubj:pass, obj), so a search for passive auxiliaries found nothing


def test_ud_deprel_translates_the_old_stanford_labels():
    ud_deprel = search_util.ud_deprel
    assert ud_deprel("auxpass") == "aux:pass"
    assert ud_deprel("nsubjpass") == "nsubj:pass"
    assert ud_deprel("csubjpass") == "csubj:pass"
    assert ud_deprel("dobj") == "obj"
    assert ud_deprel("aux:pass") == "aux:pass"
    assert ud_deprel("*") == "*"


# #1561, the issue's own search: Search token "*", FORM, searched token POSTAG "VB* - Any verb", DEPREL "aux:pass -
# passive auxiliary", co-occurring "*", on small tables laid out as each parser writes them, read as the CoNLL table
# analyzer reads them (normalize_to_canonical, then CoNLL_record_division)

import CoNLL_util  # noqa: E402

# "Let's say I was born in June. The cake was eaten."
_WORDS = [
    # sentence, ID, form, lemma, UPOS, Penn, head, UD deprel, spaCy deprel
    (1, 1, "Let", "let", "VERB", "VB", 0, "root", "ROOT"),
    (1, 2, "'s", "we", "PRON", "PRP", 1, "obj", "nsubj"),
    (1, 3, "say", "say", "VERB", "VB", 1, "xcomp", "ccomp"),
    (1, 4, "I", "I", "PRON", "PRP", 6, "nsubj:pass", "nsubjpass"),
    (1, 5, "was", "be", "AUX", "VBD", 6, "aux:pass", "auxpass"),
    (1, 6, "born", "bear", "VERB", "VBN", 3, "ccomp", "ccomp"),
    (1, 7, "in", "in", "ADP", "IN", 8, "case", "prep"),
    (1, 8, "June", "June", "PROPN", "NNP", 6, "obl", "pobj"),
    (1, 9, ".", ".", "PUNCT", ".", 1, "punct", "punct"),
    (2, 1, "The", "the", "DET", "DT", 2, "det", "det"),
    (2, 2, "cake", "cake", "NOUN", "NN", 4, "nsubj:pass", "nsubjpass"),
    (2, 3, "was", "be", "AUX", "VBD", 4, "aux:pass", "auxpass"),
    (2, 4, "eaten", "eat", "VERB", "VBN", 0, "root", "ROOT"),
    (2, 5, ".", ".", "PUNCT", ".", 4, "punct", "punct"),
]
_FEATS = {"was": "Mood=Ind|Number=Sing|Person=3|Tense=Past|VerbForm=Fin", "born": "Tense=Past|VerbForm=Part|Voice=Pass"}
_FEATS["eaten"] = _FEATS["born"]


def _corenlp_table():
    header = list(CoNLL_util.CANONICAL_COLUMNS)
    rows = []
    for n, (s, i, form, lemma, _, penn, head, ud, _) in enumerate(_WORDS, 1):
        rows.append([str(i), form, lemma, penn, "O", str(head), ud, f"{head}:{ud}", "", str(n), str(s), "1", "doc.txt"])
    return header, rows


def _stanza_table():
    # Stanza writes a contraction as a row of its own before its words: ID "(1, 2)", no POS, head or DepRel
    header = ["ID", "Form", "Lemma", "POS", "NER", "feats", "Multi-Word Expression", "Head", "DepRel", "Clause Tag",
              "Record ID", "Sentence ID", "Document ID", "Document"]  # fmt: skip
    rows, n = [], 0
    for s, i, form, lemma, upos, _, head, ud, _ in _WORDS:
        if (s, i) == (1, 1):
            n += 1
            rows.append(["(1, 2)", "Let's", "", "", "O", "", "", "", "", "", str(n), "1", "1", "doc.txt"])
        n += 1
        rows.append([str(i), form, lemma, upos, "O", _FEATS.get(form, ""), "", f"{head}.0", ud, "", str(n), str(s), "1",
                     "doc.txt"])  # fmt: skip
    return header, rows


def _spacy_table():
    header = ["ID", "Form", "Lemma", "POS", "NER", "Multi-Word Expression", "Head", "DepRel", "Sentence ID", "Sentence",
              "Document ID", "Document"]  # fmt: skip
    rows = []
    for s, i, form, lemma, upos, _, head, _, sp in _WORDS:
        rows.append([str(i), form, lemma, upos, "O", "", str(head), sp, str(s), "", "1", "doc.txt"])
    return header, rows


def _issue_search(header, rows):
    header, data = CoNLL_util.normalize_to_canonical(header, rows)
    assert data is not None
    found = []
    for sentence in CoNLL_util.CoNLL_record_division(data) or []:
        if sentence:
            found += search_util.query_sentence("*", sentence, "FORM", "VB*", search_util.ud_deprel("aux:pass"))
    return found


@pytest.mark.parametrize("table", [_corenlp_table, _stanza_table, _spacy_table], ids=["CoreNLP", "Stanza", "spaCy"])
def test_issue_1561_passive_auxiliaries_and_their_verbs(table):
    found = _issue_search(*table())
    # one row per passive auxiliary, each with the verb it belongs to; no ROOT, obl or other searched token
    pairs = sorted((r[0], r[3], r[4], r[5]) for r in found)
    assert [(form, search_util.ud_deprel(deprel), co_form, str(co_id)) for form, deprel, co_form, co_id in pairs] == [
        ("was", "aux:pass", "born", "6"),
        ("was", "aux:pass", "eaten", "4"),
    ]
