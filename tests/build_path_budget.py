#!/usr/bin/env python
"""Fail the build when a path in the app folder is too long to unzip on Windows (#1653).

Windows refuses paths of 260 characters or more unless long paths are enabled, which most students' PCs are not.
A student unzips with Explorer into something like
    C:\\Users\\<a 20-character name>\\Downloads\\NLP-Suite-windows-x64\\     (62 characters)
so a path inside the zip, counted from NLP_Suite/, has about 197 characters left. LIMIT keeps a margin under
that. In 1.6.38 bundled node_modules went over; 1.6.49's longest path was 169 characters (165 without
pyLDAvis's stray lib/ folder, which the build removes). A new dependency that goes deeper fails here, not on
a student's PC. The self-updater writes with the \\\\?\\ prefix and has no limit.

USAGE
  python tests/build_path_budget.py dist/NLP_Suite      # paths counted from NLP_Suite/
"""

import os
import sys

LIMIT = 180


def too_long(names, limit=LIMIT):
    """The names longer than limit, longest first."""
    return sorted((n for n in names if len(n) > limit), key=len, reverse=True)


def app_paths(app_dir):
    root = os.path.dirname(os.path.abspath(app_dir))
    for folder, dirs, files in os.walk(app_dir):
        for name in dirs + files:
            yield os.path.relpath(os.path.join(folder, name), root).replace(os.sep, "/")


def out(line=""):
    sys.stdout.write(line + "\n")


def main(argv):
    if len(argv) != 1:
        out(__doc__)
        return 2
    names = list(app_paths(argv[0]))
    bad = too_long(names)
    out(f"{len(names)} paths, the longest {max(map(len, names), default=0)} characters (limit {LIMIT}).")
    for n in bad[:20]:
        out(f"  {len(n)}  {n}")
    if bad:
        out(f"{len(bad)} paths too long to unzip on Windows without long paths enabled (#1653).")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
