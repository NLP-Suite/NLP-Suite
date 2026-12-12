"""The TIPS pdfs are built from Markdown (TIPS md/*.md, by TIPS md/build_tips.py): every pdf has its source, was
rebuilt after the source last changed, and every picture a source links to exists."""

import ast
import glob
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


def _src_files():
    return sorted(glob.glob(os.path.join(ROOT, "src", "*.py")))


def test_every_tips_the_suite_names_exists():
    """In the windows' menus, the help text, the reminders and the TIPS themselves: a merged or dropped TIPS leaves
    no name behind that opens nothing."""
    files = _src_files() + [os.path.join(ROOT, "lib", f) for f in ("help_text.json", "reminders.csv")]
    files += [os.path.join(MD_DIR, name + ".md") for name in build_tips.sources()]
    missing = []
    for path in files:
        with open(path, encoding="utf-8", errors="replace") as f:
            for name in re.findall(r"TIPS_NLP_[^\"\n>]*?\.pdf", f.read()):
                if not os.path.isfile(os.path.join(ROOT, "TIPS", name)):
                    missing.append((os.path.relpath(path, ROOT), name))
    assert missing == []


def test_every_entry_of_a_windows_tips_menu_opens_a_tips():
    """An entry of TIPS_options with no TIPS_lookup key opens nothing."""
    missing = []
    for path in _src_files():
        with open(path, encoding="utf-8", errors="replace") as f:
            tree = ast.parse(f.read())
        found = {"TIPS_lookup": [], "TIPS_options": []}
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) in found:
                try:
                    value = ast.literal_eval(node.value)
                except ValueError:
                    continue
                found[node.targets[0].id] += [value] if isinstance(value, str) else list(value)
        missing += [
            (os.path.basename(path), o)
            for o in found["TIPS_options"]
            if o not in found["TIPS_lookup"] + ["No TIPS available"]
        ]
    assert missing == []


def test_updated_date_reads_in_words():
    assert build_tips.as_words("2026-12-10") == "December 10, 2026"
    assert build_tips.as_words("2027-01-04") == "January 4, 2027"


def test_a_file_not_in_git_counts_as_changed_today(tmp_path):
    import datetime

    f = tmp_path / "TIPS_NLP_New.md"
    f.write_text("new", encoding="utf-8")
    assert build_tips.last_changed(str(f)) == datetime.date.today().isoformat()


def test_a_committed_file_has_its_last_commit_date():
    path = os.path.join(ROOT, "CLAUDE.md")
    date = build_tips.last_changed(path)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", date)
