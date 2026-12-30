"""requirements-lock.txt, the versions a release is built with (1.6.64): it agrees with requirements*.txt, and every
install of the build uses it."""

import os
import re
import sys

from packaging.requirements import Requirement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, ".github"))

import lock_versions  # noqa: E402


def _requirements():
    for name in ("requirements.txt", "requirements-mac.txt", "requirements-windows.txt"):
        with open(os.path.join(ROOT, name), encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if line:
                    yield Requirement(line)


def test_every_requirement_is_locked_at_a_version_it_allows():
    lock = lock_versions.read_lock()
    wrong = [
        f"{r} (lock: {lock.get(lock_versions.canonical(r.name))})"
        for r in _requirements()
        if not r.specifier.contains(lock.get(lock_versions.canonical(r.name), "0"), prereleases=True)
        or lock_versions.canonical(r.name) not in lock
    ]
    assert wrong == [], "see .github/lock_versions.py for how to move or add a library"


def test_every_library_the_build_installs_is_held_by_the_lock():
    with open(os.path.join(ROOT, ".github", "workflows", "build-installers.yml"), encoding="utf-8") as f:
        installs = [line.strip() for line in f if re.search(r"^\s*(run: )?\S*( -m)? ?pip install ", line)]
    assert len(installs) >= 8
    loose = [line for line in installs if "-c requirements-lock.txt" not in line and '"setuptools<70"' not in line]
    assert loose == []


def test_a_library_outside_the_lock_or_at_another_version_is_named():
    found = {"torch": "2.16.0", "pandas": "3.1.2", "newlib": "1.0"}
    assert lock_versions.differences(found, {"torch": "2.15.0", "pandas": "3.1.2", "scipy": "1"}) == [
        "newlib 1.0: not in the lock",
        "torch 2.16.0: the lock has 2.15.0",
    ]


def test_writing_the_lock_on_a_mac_keeps_what_only_windows_and_the_build_use():
    text = lock_versions.write({"torch": "2.15.0"}, {"torch": "2.14.0", "pywin32": "312", "gone": "1"})
    assert [line for line in text.splitlines() if not line.startswith("#")] == ["pywin32==312", "torch==2.15.0"]
