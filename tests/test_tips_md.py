"""The TIPS pdfs are built from Markdown (TIPS md/*.md, by TIPS md/build_tips.py): every pdf has its source, was
rebuilt after the source last changed, and every picture a source links to exists."""

import importlib.util
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_DIR = os.path.join(ROOT, "TIPS md")

_spec = importlib.util.spec_from_file_location("build_tips", os.path.join(MD_DIR, "build_tips.py"))
build_tips = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_tips)


def test_every_tips_pdf_has_a_markdown_source():
    pdfs = {f[:-4] for f in os.listdir(os.path.join(ROOT, "TIPS")) if f.endswith(".pdf")}
    assert sorted(pdfs - set(build_tips.sources())) == []


def test_every_tips_pdf_was_rebuilt_after_its_source_changed():
    assert build_tips.stale() == [], 'run: python "TIPS md/build_tips.py"'


def test_every_linked_picture_exists():
    missing = []
    for name in build_tips.sources():
        with open(os.path.join(MD_DIR, name + ".md"), encoding="utf-8") as f:
            for link in re.findall(r"!\[[^\]]*\]\(([^)\s]+)", f.read()):
                if not link.startswith("http") and not os.path.isfile(os.path.join(MD_DIR, link)):
                    missing.append((name, link))
    assert missing == []
