"""The release-checks gallery comparison (.github/release-checks/gallery_diff.py), on fake decoded images."""

import importlib.util
import os

_PATH = os.path.join(os.path.dirname(__file__), "..", ".github", "release-checks", "gallery_diff.py")
_spec = importlib.util.spec_from_file_location("gallery_diff", _PATH)
gallery_diff = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gallery_diff)

# What each fake PNG decodes to: file contents -> ((w, h), RGBA bytes)
_IMAGES = {
    b"a": ((2, 1), bytes([0, 0, 0, 255, 9, 9, 9, 255])),
    b"a-reencoded": ((2, 1), bytes([0, 0, 0, 255, 9, 9, 9, 255])),
    b"b": ((2, 1), bytes([0, 0, 0, 255, 200, 9, 9, 255])),
    b"big": ((3, 1), bytes(12)),
    b"a-shaded": ((2, 1), bytes([4, 0, 2, 255, 9, 9, 9, 255])),  # first pixel off by 4: within tolerance
}


def _load(path):
    with open(path, "rb") as f:
        data = f.read()
    if data == b"broken":
        raise OSError("truncated")
    return _IMAGES[data]


def _write(d, name, data):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name + ".png"), "wb") as f:
        f.write(data)


def test_compare_dirs_classifies_each_gui(tmp_path):
    base, cand = str(tmp_path / "base"), str(tmp_path / "cand")
    for name, b, c in [
        ("same_bytes", b"a", b"a"),
        ("same_pixels", b"a", b"a-reencoded"),
        ("shaded", b"a", b"a-shaded"),
        ("pixels", b"a", b"b"),
        ("size", b"a", b"big"),
        ("broken", b"a", b"broken"),
    ]:
        _write(base, name, b)
        _write(cand, name, c)
    _write(base, "gone", b"a")
    _write(cand, "new", b"a")

    rows = {name: (status, detail) for name, status, detail in gallery_diff.compare_dirs(base, cand, load=_load)}

    assert rows["same_bytes"] == ("same", "")
    assert rows["same_pixels"] == ("same", "")
    assert rows["shaded"] == ("same", "within tolerance")
    assert rows["pixels"] == ("pixels", "1 px changed (50.0%)")
    assert rows["size"] == ("size", "2x1 -> 3x1")
    assert rows["broken"][0] == "unreadable"
    assert rows["gone"][0] == "only-base"
    assert rows["new"][0] == "new"


def test_order_puts_likely_accidents_first(tmp_path):
    base, cand = str(tmp_path / "base"), str(tmp_path / "cand")
    _IMAGES[b"c"] = ((4, 1), bytes(16))
    _IMAGES[b"c1"] = ((4, 1), bytes([99]) + bytes(15))  # 1 of 4 pixels
    _IMAGES[b"c3"] = ((4, 1), bytes([99, 0, 0, 0] * 3) + bytes(4))  # 3 of 4 pixels
    for name, b, c in [
        ("a_size", b"a", b"big"),
        ("b_much", b"c", b"c3"),
        ("c_little", b"c", b"c1"),
        ("d_same", b"a", b"a"),
    ]:
        _write(base, name, b)
        _write(cand, name, c)
    _write(base, "z_gone", b"a")
    _write(cand, "popup_new", b"a")
    order = [r[0] for r in gallery_diff.compare_dirs(base, cand, load=_load)]
    assert order == ["z_gone", "c_little", "b_much", "a_size", "popup_new", "d_same"]


def test_report_lists_only_differences():
    text, md = gallery_diff.report([("a", "same", ""), ("b", "size", "2x1 -> 3x1")])
    assert text.splitlines()[0] == "b: size 2x1 -> 3x1"
    assert text.splitlines()[1].startswith("gallery: 2 GUIs, 1 identical (0 only within")
    assert "| b | size | 2x1 -> 3x1 |" in md
    assert "1 of 2 GUIs differ" in md


def test_missing_folder_is_empty(tmp_path):
    assert gallery_diff.compare_dirs(str(tmp_path / "x"), str(tmp_path / "y"), load=_load) == []


def test_pictures_the_baseline_lacks_are_new_not_differences():
    """1.6.62's gallery adds Popups, which a 1.6.61 baseline has no pictures of: counted apart, not as changes."""
    rows = [("a", "same", ""), ("popup_slider", "pixels", "9 px changed (1.0%)"), ("popup_progress", "new", "x")]
    text, md = gallery_diff.report(rows)
    assert text.splitlines()[-1] == (
        "gallery: 2 GUIs, 1 identical (0 only within the colour tolerance of 16), 1 differ; 1 new, not in the baseline"
    )
    assert "1 of 2 GUIs differ" in md
    assert "1 new, not in the baseline: popup_progress" in md
    assert "| popup_progress |" not in md
