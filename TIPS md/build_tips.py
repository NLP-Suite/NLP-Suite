#!/usr/bin/env python
"""The TIPS's Markdown sources (TIPS md/*.md) and, for printing, their pdfs.

Since 1.6.61 the TIPS menus open the TIPS as pages of the documentation site, online or from the copy in the zip
(docs-site/sync.py writes both from these files), and no pdf is kept in git or shipped. A pdf of a TIPS, to print or
send, is built on demand into TIPS/ (ignored by git):

    python "TIPS md/build_tips.py" "TIPS_NLP_Topic modeling"   # these TIPS (file names without .md)
    python "TIPS md/build_tips.py" --all                         # every TIPS

Building needs pandoc (https://pandoc.org) and Typst (https://typst.app), e.g. `brew install pandoc typst` on a Mac
or `winget install JohnMacFarlane.Pandoc Typst.Typst` on Windows. Pictures go in TIPS md/media/<file name>/ and are
linked from the .md file as ![](media/<file name>/picture.png). last_changed() gives each page its "last updated"
date (docs-site/sync.py).
"""

import argparse
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PDF_DIR = os.path.join(os.path.dirname(HERE), "TIPS")


def sources():
    return sorted(f[:-3] for f in os.listdir(HERE) if f.endswith(".md"))


def media_dir(name):
    return os.path.join(HERE, "media", re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_"))


def headings(name):
    with open(os.path.join(HERE, name + ".md"), encoding="utf-8") as f:
        return sum(1 for line in f if line.startswith("#"))


def last_changed(path):
    """The date a file last changed, as an ISO date (2026-12-10): today when it has edits not yet committed (or is
    not in git), else the date of the last commit that changed it. It goes on the pdf and the documentation site
    page, so it says when the text was last edited, not when the pdf was last rebuilt."""
    import datetime

    def git(*args):
        result = subprocess.run(["git", *args], cwd=os.path.dirname(path), capture_output=True, text=True)
        return result.stdout.strip() if result.returncode == 0 else ""

    if git("status", "--porcelain", "--", path) or not git("ls-files", "--", path):
        return datetime.date.today().isoformat()
    return git("log", "-1", "--format=%cs", "--", path) or datetime.date.today().isoformat()


def as_words(iso_date):
    """2026-12-10 as December 10, 2026."""
    import datetime

    d = datetime.date.fromisoformat(iso_date)
    return f"{d:%B} {d.day}, {d.year}"


def build(name):
    toc = ["--toc"] if headings(name) >= 5 else []
    updated = as_words(last_changed(os.path.join(HERE, name + ".md")))
    cmd = ["pandoc", name + ".md", "--defaults", "pandoc.yaml", *toc, "-V", "updated=" + updated]
    cmd += ["-o", os.path.join(PDF_DIR, name + ".pdf")]
    subprocess.run(cmd, cwd=HERE, check=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true", help="build every TIPS")
    ap.add_argument("names", nargs="*", help="these TIPS (file names without .md)")
    a = ap.parse_args(argv)
    todo = sources() if a.all else a.names
    if not todo:
        ap.error("name the TIPS to build, or --all")
    missing = [tool for tool in ("pandoc", "typst") if shutil.which(tool) is None]
    if missing:
        sys.exit(f"Install {' and '.join(missing)} first (see the top of this file).")
    os.makedirs(PDF_DIR, exist_ok=True)
    for n in todo:
        print(f"building TIPS/{n}.pdf", flush=True)  # noqa: T201
        build(n)
    print(f"{len(todo)} pdf(s) built.")  # noqa: T201
    return 0


if __name__ == "__main__":
    sys.exit(main())
