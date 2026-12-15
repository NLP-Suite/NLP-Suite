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
