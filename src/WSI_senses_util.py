"""Word Sense Induction's results as one csv table (#1575).

WSI (WSI_util) assigns each occurrence of a keyword to one of the senses it induced. That assignment was written
only to working files (a tab-separated "senses" file with no extension, Python pickles of the sentences, NumPy
centroids), which a user cannot open. NLP_WSI_senses.csv lists every occurrence instead: keyword, sense, the
sentence (as WSI read it: lowercased, punctuation removed), its number in the document, and the document as a
hyperlink, so it can be sorted, filtered and charted like any other NLP Suite table.

No third-party imports. Tested in tests/test_WSI_senses_util.py.
"""

import csv
import os

import csv_hyperlink_util

HEADER = ["Keyword", "Sense", "Sentence ID", "Sentence", "Document ID", "Document"]
FILE_NAME = "NLP_WSI_senses.csv"


def parse_sense_line(line):
    """'12<sep>story.txt<TAB>book<TAB>1' -> (12, 'story.txt', 'book', '1'); None for a malformed line."""
    parts = line.rstrip("\n").split("\t")
    if len(parts) < 3 or "<sep>" not in parts[0]:
        return None
    idx, doc = parts[0].split("<sep>", 1)
    try:
        return int(idx), doc, parts[1], parts[-1]
    except ValueError:
        return None


def sense_rows(sense_lines, sentences_by_document, doc_paths):
    """The table's rows, sorted by keyword, sense, document and sentence.

    sentences_by_document: {document file name: [(index, sentence text, document file name), ...]}
    doc_paths: the input documents' full paths in reading order (Document ID = position + 1)."""
    ids = {}
    full = {}
    for n, path in enumerate(doc_paths, start=1):
        name = os.path.basename(path)
        ids.setdefault(name, n)
        full.setdefault(name, path)
    rows = []
    for line in sense_lines:
        parsed = parse_sense_line(line)
        if parsed is None:
            continue
        idx, doc, word, sense = parsed
        sentences = sentences_by_document.get(doc)
        if sentences is None or not 0 <= idx < len(sentences):
            continue
        rows.append(
            [word, sense, idx + 1, sentences[idx][1], ids.get(doc, ""), csv_hyperlink_util.dress(full.get(doc, doc))]
        )
    rows.sort(key=lambda r: (r[0], str(r[1]), r[4] if r[4] != "" else 0, r[2]))
    return rows


def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(HEADER)
        w.writerows(rows)
    return path
