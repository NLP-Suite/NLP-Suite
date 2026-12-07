"""Function words analysis, auxiliaries: passive auxiliaries are counted under the UD label the parsers write,
aux:pass, and the old Stanford label auxpass (#1823)."""

import CoNLL_function_words_analysis_util as fw


def row(record_id, form, deprel):
    return [str(record_id), form, form.lower(), "VB", "O", "0", deprel, "", "", str(record_id), "1", "1", "d.txt", ""]


def test_aux_pass_is_counted():
    data = [row(1, "was", "aux:pass"), row(2, "has", "aux"), row(3, "been", "auxpass")]
    _, stats, rows = fw.stats_auxiliaries_output(data, [])
    assert dict(stats[1:]) == {"Auxiliary (AUX)": 1, "Passive auxiliary (AUXPASS)": 2}
    assert [r[-1] for r in rows] == ["Passive auxiliary (AUXPASS)", "Auxiliary (AUX)", "Passive auxiliary (AUXPASS)"]
