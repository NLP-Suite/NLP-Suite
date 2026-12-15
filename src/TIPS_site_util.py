"""Where a TIPS menu entry opens: its page on the documentation site when the site answers, else the pdf in TIPS/
(offline, a blocked network, or a page not published yet). The pdf -> page map is lib/tips_pages.json, written by
docs-site/sync.py from the same TIPS md/ sources the pdfs are built from, so the two say the same."""

import json
import os

SITE_URL = "https://nlp-suite.github.io/NLP-Suite/"
TIMEOUT = 3  # seconds: a menu click should not wait longer before it falls back to the pdf

_pages = None


def _page_map(lib_path):
    global _pages
    if _pages is None:
        try:
            with open(os.path.join(lib_path, "tips_pages.json"), encoding="utf-8") as f:
                _pages = json.load(f)
        except (OSError, ValueError):
            _pages = {}
    return _pages


def page_url(pdf_name, lib_path, site_url=SITE_URL):
    """The site's page for a TIPS pdf (TIPS_NLP_Stopwords.pdf), or None for a pdf with no page."""
    page = _page_map(lib_path).get(os.path.basename(pdf_name))
    return site_url + page + "/" if page else None


def page_answers(url, timeout=TIMEOUT):
    """True when the page is there (200). Offline, a timeout, a certificate problem or a 404 is False: the caller
    opens the pdf, so none of them needs a message."""
    import requests  # here, not at the top: importing it costs about 1.3 s

    try:
        return requests.head(url, timeout=timeout, allow_redirects=True).status_code == 200
    except requests.RequestException:
        return False


def where_to_open(pdf_name, lib_path, site_url=SITE_URL, answers=page_answers):
    """The page's URL when the site has it and answers, else None (open the pdf)."""
    url = page_url(pdf_name, lib_path, site_url)
    return url if url and answers(url) else None
