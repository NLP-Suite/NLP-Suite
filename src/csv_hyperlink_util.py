"""Clickable documents in a finished csv table.

The by-document frequency table is computed from a copy of the input with the hyperlinks removed (pandas groups and
charts plain paths), so its Document column was plain text and the documents could not be opened from it (#1566).
Once its charts and statistics are done, the Document column is dressed again as =hyperlink("path"), as in the other
tables the NLP Suite writes. Paths whose hyperlink would pass Excel's 255-character limit stay plain
(IO_csv_util.dressFilenameForCSVHyperlink does the same).

csv only, no pandas. Tested in tests/test_csv_hyperlink_util.py.
"""

import csv

MAX_LENGTH = 255


def dress(value):
    value = "" if value is None else str(value)
    if not value or value.lower().startswith("=hyperlink("):
        return value
    dressed = '=hyperlink("' + value + '")'
    return dressed if len(dressed) <= MAX_LENGTH else value


def undress(value):
    """'=hyperlink("path")' -> 'path'; anything else unchanged."""
    value = "" if value is None else str(value)
    if value.lower().startswith('=hyperlink("') and value.endswith('")'):
        return value[len('=hyperlink("') : -2]
    return value


def hyperlink_documents(csv_path, column="Document"):
    """Rewrite csv_path with its Document column as hyperlinks. Returns True when the file had that column."""
    with open(csv_path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    if not rows or column not in rows[0]:
        return False
    i = rows[0].index(column)
    for row in rows[1:]:
        if i < len(row):
            row[i] = dress(row[i])
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    return True


def document_ids(csv_path):
    """{document path: its Document ID} from a table that has both columns (the table the charts came from), or {}."""
    try:
        with open(csv_path, encoding="utf-8", errors="ignore", newline="") as f:
            reader = csv.reader(f)
            header = next(reader, [])
            if "Document ID" not in header or "Document" not in header:
                return {}
            i, d = header.index("Document ID"), header.index("Document")
            ids = {}
            for row in reader:
                if len(row) > max(i, d):
                    ids.setdefault(undress(row[d]), row[i])
            return ids
    except OSError:
        return {}


def link_documents(csv_path, ids):
    """A table by document as the NLP Suite's other tables are (#1566): the Document ID just before the Document,
    read from ids (document_ids) when the table lacks it, and the Document as a hyperlink. True when it had a
    Document column."""
    with open(csv_path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    if not rows or "Document" not in rows[0]:
        return False
    d = rows[0].index("Document")
    if "Document ID" not in rows[0] and ids:
        rows[0].insert(d, "Document ID")
        for row in rows[1:]:
            if d < len(row):
                row.insert(d, ids.get(undress(row[d]), ""))
        d += 1
    for row in rows[1:]:
        if d < len(row):
            row[d] = dress(row[d])
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    return True
