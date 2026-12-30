"""lib/release_version.txt is the version at the top of the CHANGELOG. An empty file passed every release check of the
first 1.6.64 candidate (30 Dec 2026)."""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_the_version_file_says_the_changelogs_top_version():
    with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
        top = re.search(r"^## v(\d+\.\d+\.\d+)$", f.read(), re.M)
    with open(os.path.join(ROOT, "lib", "release_version.txt"), encoding="utf-8") as f:
        version = f.read()
    assert top and version.strip() == top.group(1)
