"""The Wordclouds GUI lists the installed fonts without importing wordclouds_util (matplotlib, wordcloud, pandas).

No font folder (Linux, an unusual Windows install) gives just "Default" instead of an error at open.
"""

import importlib.util
import os

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
_spec = importlib.util.spec_from_file_location(
    "wordclouds_fonts_util_real", os.path.join(_SRC, "wordclouds_fonts_util.py")
)
fonts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fonts)


def test_fonts_listed_default_first(tmp_path, monkeypatch):
    for name in ("Arial.ttf", "Menlo.OTF", "readme.txt", "Courier.otf"):
        (tmp_path / name).write_text("", encoding="utf-8")
    monkeypatch.setattr(fonts, "get_font_installed", lambda: str(tmp_path))
    listed = fonts.get_font_list()
    assert listed[0] == "Default"
    assert sorted(listed[1:]) == ["Arial", "Courier", "Menlo"]


def test_no_font_folder_gives_default_only(tmp_path, monkeypatch):
    monkeypatch.setattr(fonts, "get_font_installed", lambda: str(tmp_path / "missing"))
    assert fonts.get_font_list() == ["Default"]
