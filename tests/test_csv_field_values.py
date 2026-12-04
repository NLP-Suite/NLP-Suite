"""IO_csv_util.get_csv_field_values: a column's values for the dictionary annotator's menus (#517).

It sorted all values again after each row (32,000 sorts for the social-actor dictionary, three minutes before the
annotator could start) and returned them unsorted."""

import importlib.util
import os
import time

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


def _real_io_csv_util():
    spec = importlib.util.spec_from_file_location("io_csv_util_real", os.path.join(SRC, "IO_csv_util.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _csv(tmp_path, rows):
    path = tmp_path / "d.csv"
    path.write_text("Term,Category\n" + "".join(f"{t},{c}\n" for t, c in rows), encoding="utf-8")
    return str(path)


def test_unique_values_sorted(tmp_path):
    io = _real_io_csv_util()
    path = _csv(tmp_path, [("police", "b"), ("army", "a"), ("police", "b"), ("Crowd", "a")])
    assert io.get_csv_field_values(path, "Term") == ["Crowd", "army", "police"]
    assert io.get_csv_field_values(path, "Category") == ["a", "b"]


def test_all_values_as_text_last_row_first(tmp_path):
    io = _real_io_csv_util()
    path = _csv(tmp_path, [("police", "b"), ("", "a"), ("army", "a")])
    assert io.get_csv_field_values(path, "Term", uniqueValues=False, returnList=False) == "army, police, "


def test_no_column_or_file(tmp_path):
    io = _real_io_csv_util()
    assert io.get_csv_field_values("", "Term") == [""]
    assert io.get_csv_field_values(_csv(tmp_path, [("a", "b")]), "") == [""]


def test_large_column_is_fast(tmp_path):
    io = _real_io_csv_util()
    path = _csv(tmp_path, [(f"term{i}", f"c{i % 30}") for i in range(30000)])
    start = time.time()
    values = io.get_csv_field_values(path, "Term")
    assert len(values) == 30000 and time.time() - start < 2
