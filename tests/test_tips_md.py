"""The TIPS are written in Markdown (TIPS md/*.md) and opened as pages of the documentation site, online or from the
copy in the zip (docs-site/sync.py writes both). Since 1.6.61 nothing is built from them into git: a pull request that
changes only a .md file needs no other file. Every picture a source links to exists, and every TIPS the suite names
is one the TIPS menus can open."""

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


def test_no_built_file_is_kept_beside_the_sources():
    """The pdfs and built.json, which a pull request had to rebuild (with pandoc and Typst) whenever it changed a TIPS,
    are gone: a student editing a TIPS in GitHub's browser editor could not rebuild them."""
    assert not os.path.exists(os.path.join(MD_DIR, "built.json"))
    import subprocess

    listed = subprocess.run(["git", "ls-files", "TIPS"], cwd=ROOT, capture_output=True, text=True, check=False)
    tracked = listed.stdout.split()
    assert [f for f in tracked if f.endswith(".pdf")] == []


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
    no name behind that opens nothing. A TIPS is still named after its old pdf (TIPS_NLP_Stopwords.pdf); the menus
    open it through lib/tips_pages.json, which docs-site/sync.py writes from the sources."""
    import json

    with open(os.path.join(ROOT, "lib", "tips_pages.json"), encoding="utf-8") as f:
        openable = set(json.load(f))
    files = _src_files() + [os.path.join(ROOT, "lib", f) for f in ("help_text.json", "reminders.csv")]
    files += [os.path.join(MD_DIR, name + ".md") for name in build_tips.sources()]
    missing = []
    for path in files:
        with open(path, encoding="utf-8", errors="replace") as f:
            for name in re.findall(r"TIPS_NLP_[^\"\n>]*?\.pdf", f.read()):
                if name not in openable:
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
