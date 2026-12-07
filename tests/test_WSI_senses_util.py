"""#1575: WSI's sense assignments as a csv table, not working files."""

import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import WSI_senses_util as ws  # noqa: E402

SENTENCES = {
    "a.txt": [(0, "she read the book", "a.txt"), (1, "they book a room", "a.txt")],
    "b.txt": [(0, "the book was long", "b.txt")],
}
PATHS = ["/corpus/a.txt", "/corpus/b.txt"]


def test_one_row_per_occurrence_sorted_with_ids_and_hyperlinks():
    lines = ["0<sep>b.txt\tbook\t0\n", "1<sep>a.txt\tbook\t1\n", "0<sep>a.txt\tbook\t0\n"]
    rows = ws.sense_rows(lines, SENTENCES, PATHS)
    assert rows == [
        ["book", "0", 1, "she read the book", 1, '=hyperlink("/corpus/a.txt")'],
        ["book", "0", 1, "the book was long", 2, '=hyperlink("/corpus/b.txt")'],
        ["book", "1", 2, "they book a room", 1, '=hyperlink("/corpus/a.txt")'],
    ]


def test_malformed_and_unknown_lines_are_skipped():
    lines = ["garbage\n", "9<sep>a.txt\tbook\t0\n", "0<sep>c.txt\tbook\t0\n", "x<sep>a.txt\tbook\t0\n"]
    assert ws.sense_rows(lines, SENTENCES, PATHS) == []


def test_written_with_its_header(tmp_path):
    path = ws.write(str(tmp_path / ws.FILE_NAME), ws.sense_rows(["0<sep>a.txt\tbook\t0\n"], SENTENCES, PATHS))
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[0] == ws.HEADER and rows[1][:4] == ["book", "0", "1", "she read the book"]
