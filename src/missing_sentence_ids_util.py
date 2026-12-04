"""A row for every sentence of every document in a by-sentence table (#765).

A table of values by sentence (WordNet categories by sentence index, for instance) has rows only for the sentences
that have a value; a chart by sentence index needs the others too, at 0. fill() adds, for each document, a row for
each missing sentence from 1 to the document's number of sentences: the document's ID and name, the sentence ID,
0 in the frequency columns and blank elsewhere. The number of sentences comes from the CoNLL table the values were
taken from (its highest Sentence ID per document, counts_from_conll), so the sentence IDs are the parser's own;
without a count, the document's last sentence with a value.

Used by charts_util.add_missing_IDs. No third-party imports. Tested in tests/test_missing_sentence_ids_util.py.
"""

SENTENCE_ID = "Sentence ID"
DOCUMENT_ID = "Document ID"
DOCUMENT = "Document"


def frequency_positions(header):
    """Positions of the frequency-like columns (as IO_csv_util.header_check: Frequenc, Number of, score)."""
    return [
        i
        for i, name in enumerate(header)
        if any(key in str(name) for key in ("Frequenc", "Number of", "Score", "score"))
    ]


def _int(value):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def counts_from_conll(rows, header):
    """{Document ID: number of sentences} from a CoNLL table: each document's highest Sentence ID."""
    sentence, document = header.index(SENTENCE_ID), header.index(DOCUMENT_ID)
    counts = {}
    for row in rows:
        doc, sid = _int(row[document]), _int(row[sentence])
        if doc is not None and sid is not None:
            counts[doc] = max(sid, counts.get(doc, 0))
    return counts


def fill(rows, header, counts):
    """The rows plus a filler row for each missing sentence, sorted by Document ID and Sentence ID (rows of the
    same sentence keep their order). counts: {Document ID: number of sentences}; a document not in it is filled up
    to its last sentence with a value."""
    sentence, document = header.index(SENTENCE_ID), header.index(DOCUMENT_ID)
    name = header.index(DOCUMENT) if DOCUMENT in header else None
    zeros = frequency_positions(header)

    present, first_row = {}, {}
    for row in rows:
        doc, sid = _int(row[document]), _int(row[sentence])
        if doc is None or sid is None:
            continue
        present.setdefault(doc, set()).add(sid)
        first_row.setdefault(doc, row)

    filled = list(rows)
    for doc, sids in present.items():
        template = [""] * len(header)
        for p in zeros:
            template[p] = 0
        template[document] = first_row[doc][document]
        if name is not None:
            template[name] = first_row[doc][name]
        last = max(counts.get(doc, 0), *sids)
        for sid in range(1, last + 1):
            if sid not in sids:
                filler = list(template)
                filler[sentence] = sid
                filled.append(filler)

    def key(row):
        doc, sid = _int(row[document]), _int(row[sentence])
        return (doc is None, doc or 0, sid is None, sid or 0)

    return sorted(filled, key=key)
