"""Exclamation and question marks as a share of all punctuation marks, by document (#1573).

The pathos analysis (statistics_txt_util.process_words, "Punctuation as figures of pathos") counts ! and ? by
document. Counts cannot be compared across corpora or documents that punctuate differently, so a second table gives
each document's ! and ? as percentages of all its punctuation marks, plus a corpus total.

A token counts as a punctuation mark when every character in it is punctuation (Unicode category P*), so "!?" or
"..." count once, as the parser tokenized them. No third-party imports. Tested in tests/test_punctuation_share_util.py.
"""

import unicodedata

HEADER = [
    "Document ID",
    "Document",
    "Exclamation marks",
    "Question marks",
    "All punctuation marks",
    "Exclamation marks (% of punctuation)",
    "Question marks (% of punctuation)",
]


def is_punctuation(token):
    token = str(token)
    return bool(token) and all(unicodedata.category(c).startswith("P") for c in token)


def count(tokens):
    """(exclamation, question, all punctuation) in a list of tokens. A token with both (?!) counts as both."""
    marks = [t for t in tokens if is_punctuation(t)]
    return sum("!" in t for t in marks), sum("?" in t for t in marks), len(marks)


def _pct(part, whole):
    return round(100.0 * part / whole, 2) if whole else 0.0


def share_rows(counts):
    """counts: [(document ID, document, exclamation, question, all punctuation)] in reading order.
    The rows of the table, ending with a corpus row (Document ID blank, Document "All documents")."""
    rows = [[i, d, e, q, n, _pct(e, n), _pct(q, n)] for i, d, e, q, n in counts]
    e, q, n = (sum(c[k] for c in counts) for k in (2, 3, 4))
    rows.append(["", "All documents", e, q, n, _pct(e, n), _pct(q, n)])
    return rows
