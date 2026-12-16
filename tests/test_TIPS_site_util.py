"""A TIPS menu entry opens its page on the documentation site when the site answers, else the pdf."""

import json

import TIPS_site_util


def _lib(tmp_path, pages):
    (tmp_path / "tips_pages.json").write_text(json.dumps(pages), encoding="utf-8")
    TIPS_site_util._pages = None  # the map is read once a session
    return str(tmp_path)


def test_a_pdf_with_a_page_opens_the_page_when_the_site_answers(tmp_path):
    lib = _lib(tmp_path, {"TIPS_NLP_Stopwords.pdf": "tools/words-and-style/stopwords"})
    url = TIPS_site_util.where_to_open("TIPS_NLP_Stopwords.pdf", lib, answers=lambda u: True)
    assert url == "https://nlp-suite.github.io/NLP-Suite/tools/words-and-style/stopwords/"


def test_offline_or_unpublished_opens_the_pdf(tmp_path):
    lib = _lib(tmp_path, {"TIPS_NLP_Stopwords.pdf": "tools/words-and-style/stopwords"})
    assert TIPS_site_util.where_to_open("TIPS_NLP_Stopwords.pdf", lib, answers=lambda u: False) is None


def test_a_pdf_with_no_page_opens_the_pdf_without_asking_the_site(tmp_path):
    lib = _lib(tmp_path, {})
    asked = []
    assert TIPS_site_util.where_to_open("TIPS_NLP_Other.pdf", lib, answers=asked.append) is None
    assert asked == []


def test_no_map_opens_the_pdf(tmp_path):
    TIPS_site_util._pages = None
    assert TIPS_site_util.where_to_open("TIPS_NLP_Stopwords.pdf", str(tmp_path), answers=lambda u: True) is None
    TIPS_site_util._pages = None


def test_the_shipped_map_names_tips_pdfs():
    """The shipped map: every entry is a TIPS pdf with a site address."""
    import os

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    TIPS_site_util._pages = None
    pages = TIPS_site_util._page_map(os.path.join(root, "lib"))
    TIPS_site_util._pages = None
    assert len(pages) > 100
    assert all(name.startswith("TIPS_NLP_") and name.endswith(".pdf") and page for name, page in pages.items())


# offline (1.6.61): the TIPS's page in the offline copy of the site in TIPS/, else a pdf of that name there


def test_offline_the_page_of_the_offline_copy_opens(tmp_path):
    (tmp_path / "TIPS_NLP_Stopwords.html").write_text("x", encoding="utf-8")
    (tmp_path / "TIPS_NLP_Stopwords.pdf").write_bytes(b"%PDF")
    assert TIPS_site_util.offline_file("TIPS_NLP_Stopwords.pdf", str(tmp_path)) == str(
        tmp_path / "TIPS_NLP_Stopwords.html"
    )


def test_offline_a_pdf_opens_when_there_is_no_offline_copy(tmp_path):
    (tmp_path / "TIPS_NLP_Stopwords.pdf").write_bytes(b"%PDF")
    assert TIPS_site_util.offline_file("TIPS_NLP_Stopwords.pdf", str(tmp_path)) == str(
        tmp_path / "TIPS_NLP_Stopwords.pdf"
    )


def test_offline_with_neither_there_is_nothing_to_open(tmp_path):
    assert TIPS_site_util.offline_file("TIPS_NLP_Stopwords.pdf", str(tmp_path / "TIPS")) is None


# open_TIPS itself (TIPS_util, stubbed for the other tests by conftest): the order, and a message, not silence


def _tips_util(monkeypatch, tmp_path, answers, files=()):
    import importlib.util
    import os
    import sys

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    spec = importlib.util.spec_from_file_location("TIPS_util_real", os.path.join(root, "src", "TIPS_util.py"))
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    tips = tmp_path / "TIPS"
    tips.mkdir()
    for name in files:
        (tips / name).write_text("x", encoding="utf-8")
    lib = _lib(tmp_path, {"TIPS_NLP_Stopwords.pdf": "tools/words-and-style/stopwords"})
    monkeypatch.setattr(module.GUI_IO_util, "libPath", lib, raising=False)
    monkeypatch.setattr(module.GUI_IO_util, "TIPSPath", str(tips), raising=False)
    monkeypatch.setattr(module.TIPS_site_util, "page_answers", lambda url, timeout=3: answers)
    opened, called, asked = [], [], []
    monkeypatch.setattr(module.webbrowser, "open", opened.append)
    monkeypatch.setattr(module, "call", lambda args: called.append(args[-1]))
    monkeypatch.setattr(module.os, "startfile", called.append, raising=False)
    monkeypatch.setattr(module.sys, "platform", "darwin" if sys.platform != "win32" else "win32")
    monkeypatch.setattr(module.mb, "askyesno", lambda **k: asked.append(k) or False)
    monkeypatch.setattr(module.mb, "showwarning", lambda **k: asked.append(k))
    return module, opened, called, asked, tips


def test_open_tips_online_opens_the_site(monkeypatch, tmp_path):
    m, opened, called, _, _ = _tips_util(monkeypatch, tmp_path, True, ["TIPS_NLP_Stopwords.html"])
    monkeypatch.setattr(m.TIPS_site_util, "where_to_open", lambda n, lib: "https://site/stopwords/")
    assert m.open_TIPS("TIPS_NLP_Stopwords.pdf")
    assert opened == ["https://site/stopwords/"] and called == []


def test_open_tips_offline_opens_the_offline_copy(monkeypatch, tmp_path):
    m, opened, called, _, tips = _tips_util(monkeypatch, tmp_path, False, ["TIPS_NLP_Stopwords.html"])
    monkeypatch.setattr(m.TIPS_site_util, "where_to_open", lambda n, lib: None)
    assert m.open_TIPS("TIPS_NLP_Stopwords.pdf")
    assert opened == [] and called == [str(tips / "TIPS_NLP_Stopwords.html")]


def test_open_tips_with_nothing_to_open_says_so_and_offers_the_page(monkeypatch, tmp_path):
    m, opened, called, asked, _ = _tips_util(monkeypatch, tmp_path, False)
    monkeypatch.setattr(m.TIPS_site_util, "where_to_open", lambda n, lib: None)
    assert not m.open_TIPS("TIPS_NLP_Stopwords.pdf")
    assert opened == [] and called == []
    assert len(asked) == 1 and "Stopwords" in asked[0]["message"] and "words-and-style/stopwords" in asked[0]["message"]
