"""Import the heavy libraries once, in the background, the first time a new install or update opens (5.1).

On a fresh unzip the first import of each library takes several times its usual time (Mac, 27 Nov: BERTopic 40 s
against 9.7, spaCy 21-26 s against 1.2-1.4, scikit-learn 19 s against 0.9): the operating system checks each
library file the first time it is read. A student met that wait on their first tool run. When the menu of a new
version opens, it now starts one background process, at low priority, that imports those libraries and exits;
by the time a tool runs, the files have been checked.

The process writes a marker (config/NLP_first_open_<version>.txt) when it finishes, so it runs once per version,
and again only if it was interrupted. It is started only from the downloaded app (the frozen menu with its
python-env), not from a source checkout, and not in unattended runs (NLP_SILENT). It changes no output.

Tested in tests/test_first_open_warmup_util.py.
"""

import os
import subprocess
import sys

MODULES = (
    "numpy",
    "pandas",
    "matplotlib.pyplot",
    "plotly.express",
    "sklearn",
    "nltk",
    "stanza",
    "spacy",
    "torch",
    "transformers",
    "sentence_transformers",
    "bertopic",
    "gensim",
)

# run by the background process: lower its priority, import each module (a missing or broken one is skipped),
# then write the marker
_SCRIPT = """
import importlib, os, sys
try:
    os.nice(10)
except (AttributeError, OSError):
    pass
for name in sys.argv[2:]:
    try:
        importlib.import_module(name)
    except Exception:
        pass
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write("imported once after install or update\\n")
"""


def marker_path(config_dir, version):
    safe = "".join(c if c.isalnum() or c in ".-_" else "_" for c in str(version).strip()) or "unknown"
    return os.path.join(config_dir, "NLP_first_open_" + safe + ".txt")


def needed(config_dir, version, frozen, environ=None):
    environ = os.environ if environ is None else environ
    if not frozen or not config_dir or not os.path.isdir(config_dir):
        return False
    if environ.get("NLP_SILENT", "").strip().lower() not in ("", "0", "false", "no", "off"):
        return False
    return not os.path.exists(marker_path(config_dir, version))


def command(python, config_dir, version):
    return [python, "-c", _SCRIPT, marker_path(config_dir, version), *MODULES]


def start(python, config_dir, version, frozen):
    """Start the background import if this version has not done it yet. Returns the process, or None."""
    if not python or not needed(config_dir, version, frozen):
        return None
    kwargs = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if sys.platform == "win32":
        kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
    else:
        kwargs["start_new_session"] = True
    try:
        return subprocess.Popen(command(python, config_dir, version), **kwargs)
    except OSError as e:
        print("Could not start the background import of the libraries: " + str(e))  # noqa: T201 (optional speed-up)
        return None
