"""The library versions a release is built with (requirements-lock.txt, passed to pip as constraints).

    python lock_versions.py check   fails when this Python has a library that the lock lacks or has at another version
    python lock_versions.py write   writes the lock from this Python's libraries; run it with a zip's own python-env

The lock holds the last release's versions; requirements*.txt still say what the NLP Suite needs. To move a library or
add one: build with the new requirement, no lock (delete the file on a branch) and run the release checks; then `write`
with the python-env of the zips that passed, both of them when Windows and the Mac differ."""

import importlib.metadata
import os
import re
import sys

LOCK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "requirements-lock.txt")
# not from PyPI: `spacy download` picks the model for the locked spaCy
NOT_LOCKED = {"en-core-web-sm"}
# used by the build, or by Windows, only: not in a Mac python-env, kept when the lock is written there
KEPT = (
    "altgraph",
    "macholib",
    "pefile",
    "pyinstaller",
    "pyinstaller-hooks-contrib",
    "pywin32",
    "pywin32-ctypes",
)
HEADER = """# The versions a release is built with: pip constraints for build-installers.yml (pip install -c), so that two builds
# are the same whatever came out in between. Written by .github/lock_versions.py, which says how to move a library.
# Source runs install requirements.txt without it.
"""


def canonical(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def read_lock(path=LOCK):
    with open(path, encoding="utf-8") as f:
        lines = [line.split("#")[0].strip() for line in f]
    return {canonical(name): version for name, version in (line.split("==") for line in lines if line)}


def installed():
    # a local label (2.15.0+cpu) is not part of the version pip was asked for
    found = {canonical(d.metadata["Name"]): d.version.split("+")[0] for d in importlib.metadata.distributions()}
    return {name: version for name, version in found.items() if name not in NOT_LOCKED}


def differences(found, lock):
    return [
        f"{name} {version}: " + (f"the lock has {lock[name]}" if name in lock else "not in the lock")
        for name, version in sorted(found.items())
        if lock.get(name) != version
    ]


def write(found, lock):
    versions = {**{name: lock[name] for name in KEPT if name in lock}, **found}
    return HEADER + "".join(f"{name}=={version}\n" for name, version in sorted(versions.items()))


if __name__ == "__main__":
    lock = read_lock() if os.path.exists(LOCK) else {}
    if sys.argv[1:] == ["write"]:
        with open(LOCK, "w", encoding="utf-8", newline="\n") as f:
            f.write(write(installed(), lock))
    elif sys.argv[1:] == ["check"]:
        wrong = differences(installed(), lock)
        if wrong:
            sys.exit("::error::Not the versions of requirements-lock.txt:\n" + "\n".join(wrong))
        sys.stdout.write(f"{len(installed())} libraries, all at the versions of requirements-lock.txt\n")
    else:
        sys.exit(__doc__)
