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
