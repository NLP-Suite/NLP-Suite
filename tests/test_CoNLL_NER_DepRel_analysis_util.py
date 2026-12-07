"""CoNLL Table Analyzer: NER and DepRel analysis from an existing CoNLL table, any parser (#1479, #816)."""

import CoNLL_NER_DepRel_analysis_util as nd

STANZA = [
    "ID",
    "Form",
    "Lemma",
    "POS",
    "NER",
    "feats",
    "Multi-Word Expression",
    "Head",
    "DepRel",
    "Clause Tag",
    "Record ID",
    "Sentence ID",
    "Document ID",
    "Document",
]
CORENLP = [
    "ID",
    "Form",
    "Lemma",
    "POS",
    "NER",
    "Head",
    "DepRel",
    "Deps",
    "Clause Tag",
    "Record ID",
    "Sentence ID",
    "Document ID",
    "Document",
]


def stanza_row(form, ner, mwe, deprel, sid="1", doc="1"):
    return ["1", form, form, "PROPN", ner, "", mwe, "0", deprel, "", "1", sid, doc, "d.txt"]


def corenlp_row(form, ner, deprel, sid="1", doc="1"):
    return ["1", form, form, "NNP", ner, "0", deprel, "", "", "1", sid, doc, "d.txt"]


def test_entities_from_the_multi_word_expression_column():
    rows = [
        stanza_row("New", "B-GPE", "New York", "compound"),
        stanza_row("York", "E-GPE", "", "nsubj"),
        stanza_row("left", "O", "", "root"),
        stanza_row("Abby", "S-PERSON", "Abby", "obj"),
    ]
    assert nd.entity_rows(STANZA, rows) == [
        ["New York", "GPE", "1", "1", "d.txt"],
        ["Abby", "PERSON", "1", "1", "d.txt"],
    ]


def test_spacy_o_marker_is_not_an_entity():
    header = [
        "ID",
        "Form",
        "Lemma",
        "POS",
        "NER",
        "Multi-Word Expression",
        "Head",
        "DepRel",
        "Sentence ID",
        "Sentence",
        "Document ID",
        "Document",
    ]
    rows = [
        ["1", "Abby", "Abby", "PROPN", "PERSON", "Abby", "0", "root", "1", "s", "1", "d.txt"],
        ["2", "ran", "run", "VERB", "", "O", "1", "dep", "1", "s", "1", "d.txt"],
    ]
    assert nd.entity_rows(header, rows) == [["Abby", "PERSON", "1", "1", "d.txt"]]


def test_corenlp_table_without_the_column_joins_tokens_by_sentence():
    rows = [
        corenlp_row("Harry", "PERSON", "nsubj"),
        corenlp_row("Potter", "PERSON", "flat"),
        corenlp_row("Potter", "PERSON", "nsubj", sid="2"),
    ]
    assert nd.entity_rows(CORENLP, rows) == [
        ["Harry Potter", "PERSON", "1", "1", "d.txt"],
        ["Potter", "PERSON", "2", "1", "d.txt"],
    ]


def test_deprel_rows_have_a_description():
    rows = [corenlp_row("Harry", "PERSON", "nsubj"), corenlp_row("was", "O", "aux:pass")]
    out = nd.deprel_rows(CORENLP, rows)
    assert [r[:2] for r in out] == [["nsubj", "nominal subject"], ["aux:pass", "passive auxiliary"]]
    assert out[0][2:] == ["Harry", "1", "1", "d.txt"]


def test_unknown_deprel_and_missing_columns():
    assert nd.deprel_rows(CORENLP, [corenlp_row("x", "O", "weird")])[0][1] == ""
    assert nd.entity_rows(["Form"], [["x"]]) == []
