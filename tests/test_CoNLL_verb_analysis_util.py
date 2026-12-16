"""Unit tests for the CoNLL table analyzer's verb tense and verb voice lists (CoNLL_verb_analysis_util)."""

import CoNLL_verb_analysis_util as verb_util


def row(record_id, form, pos, deprel="dep"):
    """One canonical CoNLL row: ID, Form, Lemma, POS, NER, Head, DepRel, Deps, Clause Tag, Record ID,
    Sentence ID, Document ID, Document, Date."""
    return [str(record_id), form, form.lower(), pos, "O", "0", deprel, "", "", str(record_id), "1", "1", "doc.txt", ""]


def table(*tokens):
    return [row(i + 1, form, pos, *rest) for i, (form, pos, *rest) in enumerate(tokens)]


def stats(rows):
    return dict(verb_util.verb_tense_data_preparation(rows)[1][1:])


def tense_column(rows):
    return {r[1]: r[-1] for r in verb_util.verb_tense_data_preparation(rows)[0]}


def test_will_marks_the_next_verb_future():
    # 'will' is tagged MD, which the tense loop skipped, so Future was always 0
    rows = table(("They", "PRP"), ("will", "MD"), ("go", "VB"), (".", "."))
    assert stats(rows)["Future"] == 1
    assert stats(rows)["Infinitive"] == 0
    assert tense_column(rows) == {"go": "Future"}


def test_capitalized_and_contracted_will():
    assert stats(table(("Will", "MD"), ("they", "PRP"), ("go", "VB")))["Future"] == 1
    assert stats(table(("They", "PRP"), ("'ll", "MD"), ("go", "VB")))["Future"] == 1
    assert stats(table(("They", "PRP"), ("wo", "MD"), ("n't", "RB"), ("go", "VB")))["Future"] == 1


def test_other_modals_do_not_make_future():
    rows = table(("They", "PRP"), ("can", "MD"), ("go", "VB"))
    assert stats(rows)["Future"] == 0
    assert stats(rows)["Infinitive"] == 1


def test_pending_will_does_not_reach_a_later_verb():
    # 'I will.' then 'They ran to leave.': 'leave' is an infinitive, and 'ran' still gets its row
    rows = table(
        ("I", "PRP"), ("will", "MD"), (".", "."), ("They", "PRP"), ("ran", "VBD"), ("to", "TO"), ("leave", "VB")
    )
    assert stats(rows)["Future"] == 0
    assert tense_column(rows) == {"ran": "Past", "leave": "Infinitive"}


def test_third_person_present_has_its_own_count():
    # VBZ was added to the non-3rd-person counter, so the 3rd-person row was always 0
    rows = table(("She", "PRP"), ("runs", "VBZ"), ("and", "CC"), ("they", "PRP"), ("walk", "VBP"))
    assert stats(rows)["Present (3rd person singular)"] == 1
    assert stats(rows)["Present (non-3rd person singular)"] == 1


def test_modals_get_no_tense_row():
    rows = table(("They", "PRP"), ("should", "MD"), ("go", "VB"))
    assert [r[1] for r in verb_util.verb_tense_data_preparation(rows)[0]] == ["go"]


def test_voice_leaves_the_table_rows_alone():
    rows = parsed(
        [
            ("It", "PRP", 3, "nsubj:pass"),
            ("was", "VBD", 3, "aux:pass"),
            ("eaten", "VBN", 0, "root"),
            ("and", "CC", 7, "cc"),
            ("they", "PRP", 7, "nsubj"),
            ("have", "VBP", 7, "aux"),
            ("gone", "VBN", 3, "conj"),
        ]
    )
    passive, active_aux, _, voice_stats = verb_util.verb_voice_compute_frequencies(rows)
    assert [r[1] for r in passive] == ["was eaten"]
    assert [r[1] for r in active_aux] == ["have gone"]
    # the voice lists used to write 'was eaten' into the CoNLL row itself, which the tense list then showed
    assert [r[1] for r in rows] == ["It", "was", "eaten", "and", "they", "have", "gone"]
    assert tense_column(rows)["eaten"] == "Past Principle/Passive"


# Modal tables (#1830) ---------------------------------------------------------------------------------------


def modality(rows):
    out = verb_util.verb_modality_data_preparation(rows)
    return dict(out[3][1:]), dict(out[5][1:])


def test_modals_are_matched_whatever_their_case():
    types, values = modality(table(("Must", "MD"), ("we", "PRP"), ("go", "VB")))
    assert types["Obligation"] == 1 and values["High-value Modals"] == 1


def test_contracted_will_counts_as_will_would():
    for form in ("'ll", "’ll", "'d", "’d"):
        types, values = modality(table(("They", "PRP"), (form, "MD"), ("go", "VB")))
        assert types["Will/Would"] == 1, form
    types, values = modality(table(("They", "PRP"), ("'ll", "MD"), ("go", "VB")))
    assert values["Median-value Modals"] == 1


def test_ought_is_obligation_and_high_value():
    types, values = modality(table(("You", "PRP"), ("ought", "MD"), ("to", "TO"), ("go", "VB")))
    assert types["Obligation"] == 1 and values["High-value Modals"] == 1


def test_have_to_and_be_to_are_high_value():
    # semi-modals: not tagged MD, matched as have/be + to + verb
    _, values = modality(table(("You", "PRP"), ("have", "VBP"), ("to", "TO"), ("go", "VB")))
    assert values["High-value Modals"] == 1
    rows = table(("He", "PRP"), ("is", "VBZ"), ("to", "TO"), ("leave", "VB"))
    rows[1][2] = "be"  # the parser's lemma
    _, values = modality(rows)
    assert values["High-value Modals"] == 1


def test_have_to_needs_a_verb_after_to():
    # "went to the house": no modal; "have to the left" is not one either
    _, values = modality(table(("I", "PRP"), ("have", "VBP"), ("to", "IN"), ("Paris", "NNP")))
    assert values["High-value Modals"] == 0


def test_form_is_not_a_modal():
    types, _ = modality(table(("form", "MD")))
    assert types["Obligation"] == 0


# Verb voice by the head column (#1561) ------------------------------------------------------------------------


def parsed(*sentences):
    """Rows from (form, pos, head, deprel) tuples, one tuple list per sentence, IDs and Record IDs counted."""
    rows, record = [], 0
    for sentence_id, tokens in enumerate(sentences, start=1):
        for token_id, (form, pos, head, deprel) in enumerate(tokens, start=1):
            record += 1
            r = row(record, form, pos, deprel)
            r[0], r[5], r[10] = str(token_id), str(head), str(sentence_id)
            rows.append(r)
    return rows


def voice(rows):
    passive, active_aux, active, voice_stats = verb_util.verb_voice_compute_frequencies(
        verb_util.verb_voice_data_preparation(rows)
    )
    labels = {r[1]: r[-1] for r in passive + active_aux + active}
    return labels, dict(voice_stats[1:])


def test_one_passive_does_not_make_later_participles_passive():
    # "It was eaten." "He was born." -> one passive auxiliary per sentence; "They had gone." is active
    rows = parsed(
        [("It", "PRP", 3, "nsubj:pass"), ("was", "VBD", 3, "aux:pass"), ("eaten", "VBN", 0, "root")],
        [("Born", "VBN", 0, "root"), ("in", "IN", 3, "case"), ("Paris", "NNP", 1, "obl")],
        [("They", "PRP", 3, "nsubj"), ("had", "VBD", 3, "aux"), ("gone", "VBN", 0, "root")],
    )
    labels, counts = voice(rows)
    assert counts == {"Passive": 1, "Active": 2}
    assert labels == {"was eaten": "Passive", "Born": "Active", "had gone": "Active"}


def test_has_been_eaten_is_passive_and_has_eaten_is_active():
    rows = parsed(
        [
            ("It", "PRP", 4, "nsubj:pass"),
            ("has", "VBZ", 4, "aux"),
            ("been", "VBN", 4, "aux:pass"),
            ("eaten", "VBN", 0, "root"),
        ],
        [("He", "PRP", 3, "nsubj"), ("has", "VBZ", 3, "aux"), ("eaten", "VBN", 0, "root")],
    )
    passive, active_aux, _, voice_stats = verb_util.verb_voice_compute_frequencies(
        verb_util.verb_voice_data_preparation(rows)
    )
    assert [r[1] for r in passive] == ["been eaten"]
    assert [r[1] for r in active_aux] == ["has eaten"]
    assert dict(voice_stats[1:]) == {"Passive": 1, "Active": 1}


def test_the_older_auxpass_label_is_read():
    rows = parsed([("It", "PRP", 3, "nsubjpass"), ("was", "VBD", 3, "auxpass"), ("eaten", "VBN", 0, "root")])
    assert voice(rows)[0] == {"was eaten": "Passive"}


def test_the_auxiliary_of_another_verb_does_not_count():
    # "Having been warned, he left town, angered." 'angered' has no auxiliary of its own
    rows = parsed(
        [
            ("Having", "VBG", 3, "aux"),
            ("been", "VBN", 3, "aux:pass"),
            ("warned", "VBN", 5, "advcl"),
            ("he", "PRP", 5, "nsubj"),
            ("left", "VBD", 0, "root"),
            ("town", "NN", 5, "obj"),
            ("angered", "VBN", 5, "advcl"),
        ]
    )
    labels, counts = voice(rows)
    assert labels == {"been warned": "Passive", "left": "Active", "angered": "Active"}
    assert counts == {"Passive": 1, "Active": 2}


def test_a_participle_conjoined_to_a_passive_is_passive():
    # "He was caught and eaten." 'eaten' shares the auxiliary of 'caught'
    rows = parsed(
        [
            ("He", "PRP", 3, "nsubj:pass"),
            ("was", "VBD", 3, "aux:pass"),
            ("caught", "VBN", 0, "root"),
            ("and", "CC", 5, "cc"),
            ("eaten", "VBN", 3, "conj"),
        ]
    )
    labels, counts = voice(rows)
    assert labels == {"was caught": "Passive", "was eaten": "Passive"}
    assert counts == {"Passive": 2, "Active": 0}


def test_a_participle_with_no_auxiliary_is_active():
    # "the man called Ishmael": a bare participle has no auxiliary to mark it passive
    rows = parsed(
        [("the", "DT", 2, "det"), ("man", "NN", 0, "root"), ("called", "VBN", 2, "acl"), ("Ishmael", "NNP", 3, "xcomp")]
    )
    assert voice(rows)[0] == {"called": "Active"}


def test_same_ids_in_another_document_do_not_attach():
    first = parsed([("It", "PRP", 3, "nsubj:pass"), ("was", "VBD", 3, "aux:pass"), ("eaten", "VBN", 0, "root")])
    second = parsed([("It", "PRP", 3, "nsubj"), ("is", "VBZ", 3, "cop"), ("gone", "VBN", 0, "root")])
    for r in second:
        r[11] = "2"
        r[9] = str(int(r[9]) + 3)
    labels, counts = voice(first + second)
    assert counts == {"Passive": 1, "Active": 2}
    assert labels["gone"] == "Active"
