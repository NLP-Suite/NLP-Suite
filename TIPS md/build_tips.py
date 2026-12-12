#!/usr/bin/env python
"""Build the TIPS pdfs (TIPS/*.pdf, what each GUI's TIPS menu opens) from their Markdown sources (TIPS md/*.md).

Edit the .md file, never the pdf, then run from the NLP Suite folder:

    python "TIPS md/build_tips.py"            # rebuild the pdfs whose source changed
    python "TIPS md/build_tips.py" --all      # rebuild every pdf
    python "TIPS md/build_tips.py" --check    # list the pdfs that are out of date (exit 1 if any); no tools needed

Building needs pandoc (https://pandoc.org) and Typst (https://typst.app), e.g. `brew install pandoc typst` on a Mac
or `winget install JohnMacFarlane.Pandoc Typst.Typst` on Windows. Pictures go in TIPS md/media/<file name>/ and are
linked from the .md file as ![](media/<file name>/picture.png).

built.json records, for each pdf, a hash of the Markdown file and its pictures, so --check (and the test
tests/test_tips_md.py, run in CI) can tell that a pdf was not rebuilt after its source changed.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PDF_DIR = os.path.join(os.path.dirname(HERE), "TIPS")
BUILT = os.path.join(HERE, "built.json")


def sources():
    return sorted(f[:-3] for f in os.listdir(HERE) if f.endswith(".md"))


def media_dir(name):
    return os.path.join(HERE, "media", re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_"))


def source_hash(name):
    """sha256 of the .md file, of every picture in its media folder (names and bytes) and of the build settings."""
    h = hashlib.sha256()
    for setting in ("pandoc.yaml", "html.lua", "tips.typst"):
        with open(os.path.join(HERE, setting), "rb") as f:
            h.update(f.read())
    with open(os.path.join(HERE, name + ".md"), "rb") as f:
        h.update(f.read())
    folder = media_dir(name)
    if os.path.isdir(folder):
        for picture in sorted(os.listdir(folder)):
            h.update(picture.encode("utf-8"))
            with open(os.path.join(folder, picture), "rb") as f:
                h.update(f.read())
    return h.hexdigest()


def read_built():
    try:
        with open(BUILT, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def stale(built=None):
    """Names whose pdf is missing or was built from another version of the source."""
    built = read_built() if built is None else built
    return [
        n for n in sources() if built.get(n) != source_hash(n) or not os.path.isfile(os.path.join(PDF_DIR, n + ".pdf"))
    ]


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
    ap.add_argument("--all", action="store_true", help="rebuild every pdf")
    ap.add_argument("--check", action="store_true", help="only list the out-of-date pdfs")
    ap.add_argument("names", nargs="*", help="only these TIPS (file names without .md)")
    a = ap.parse_args(argv)
    todo = a.names or (sources() if a.all else stale())
    if a.check:
        for n in todo:
            print(f'out of date: TIPS/{n}.pdf (run: python "TIPS md/build_tips.py")')  # noqa: T201
        return 1 if todo else 0
    missing = [tool for tool in ("pandoc", "typst") if shutil.which(tool) is None]
    if missing:
        sys.exit(f"Install {' and '.join(missing)} first (see the top of this file).")
    built = read_built()
    for n in todo:
        print(f"building TIPS/{n}.pdf", flush=True)  # noqa: T201
        build(n)
        built[n] = source_hash(n)
    with open(BUILT, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(built.items())), f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"{len(todo)} pdf(s) built.")  # noqa: T201
    return 0


if __name__ == "__main__":
    sys.exit(main())
