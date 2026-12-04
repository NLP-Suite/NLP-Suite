"""The CoNLL table's Multi-Word Expression column: each named entity's full text on its first token (#701,
#1329, #1450), from the parser's token-level tags."""

import ner_spans_util as ns


def spans(forms, tags, blank=""):
    return ns.entity_spans(forms.split(), tags.split(), blank=blank)


def test_bioes_single_and_multi():
    assert spans("Anne Tyler wrote in Baltimore", "B-PERSON E-PERSON O O S-GPE") == [
        "Anne Tyler",
        "",
        "",
        "",
        "Baltimore",
    ]


def test_bioes_with_inside_tokens():
    assert spans("the Union Square Cafe opened", "O B-FAC I-FAC E-FAC O") == ["", "Union Square Cafe", "", "", ""]


def test_adjacent_entities_stay_apart():
    # Stanza wrote "" for Kuntaw's ... Micmac; and two singles side by side
    assert spans("Kuntaw's Micmac", "B-NORP E-NORP") == ["Kuntaw's Micmac", ""]
    assert spans("Abby Denny", "S-PERSON S-PERSON") == ["Abby", "Denny"]
    assert spans("New York Boston", "B-GPE E-GPE S-GPE") == ["New York", "", "Boston"]


def test_quotes_inside_a_title():
    forms = ['"', "The", "Cuckoo's", "Calling", '"']
    tags = ["B-WORK_OF_ART", "I-WORK_OF_ART", "I-WORK_OF_ART", "I-WORK_OF_ART", "E-WORK_OF_ART"]
    assert ns.entity_spans(forms, tags) == ['" The Cuckoo\'s Calling "', "", "", "", ""]


def test_iob_from_spacy():
    # spaCy: ent_iob_ and ent_type_, combined as B-GPE / I-GPE / O
    tags = ns.iob_tags(["B", "I", "O", "B", "B"], ["GPE", "GPE", "", "PERSON", "PERSON"])
    assert tags == ["B-GPE", "I-GPE", "O", "B-PERSON", "B-PERSON"]
    assert ns.entity_spans("New York and Abby Denny".split(), tags, blank="O") == [
        "New York",
        "O",
        "O",
        "Abby",
        "Denny",
    ]


def test_plain_types_from_corenlp():
    # CoreNLP: one type per token, no B/I; consecutive tokens of one type are one entity
    tags = ns.tags_from_types(["PERSON", "PERSON", "O", "CITY", "CITY", "O", "DATE"])
    assert ns.entity_spans("Harry Potter in New Orleans on Tuesday".split(), tags) == [
        "Harry Potter",
        "",
        "",
        "New Orleans",
        "",
        "",
        "Tuesday",
    ]


def test_broken_sequences_do_not_crash():
    # an E or I with no open entity starts one; a type change closes the open one
    assert spans("a b c d", "I-ORG E-ORG I-GPE E-PERSON") == ["a b", "", "c", "d"]
    assert spans("a b", "B-ORG B-ORG") == ["a", "b"]
    assert spans("a", "B-ORG") == ["a"]
    assert ns.entity_spans([], []) == []


def test_missing_tags_are_outside():
    assert ns.entity_spans(["a", "b"], [None, float("nan")]) == ["", ""]


def test_stanza_multi_word_token_rows_are_skipped():
    # Stanza writes "Kuntaw's" (the token, tagged) and then its words "Kuntaw", "'s" (untagged)
    forms = ["find", "Kuntaw's", "Kuntaw", "'s", "Micmac", "teachings"]
    tags = ["O", "B-NORP", None, None, "E-NORP", "O"]
    assert ns.entity_spans(forms, tags, skip_untagged=True) == ["", "Kuntaw's Micmac", "", "", "", ""]
    forms = ['"', "The", "Cuckoo's", "Cuckoo", "'s", "Calling", '"', "and"]
    tags = ["B-WORK_OF_ART", "I-WORK_OF_ART", "I-WORK_OF_ART", "", "", "I-WORK_OF_ART", "E-WORK_OF_ART", "O"]
    assert ns.entity_spans(forms, tags, skip_untagged=True)[0] == '" The Cuckoo\'s Calling "'
