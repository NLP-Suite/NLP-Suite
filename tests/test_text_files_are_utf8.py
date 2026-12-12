"""Every text file the suite opens names its encoding.

open() without one uses the system's: UTF-8 on the Mac and Linux, cp1252 on Windows. There, File search by word wrote
its results in cp1252 and then failed reading them back as UTF-8 (any curly quote or dash did it), dropped the rows
cp1252 cannot write, and BERTopic read the corpus in cp1252."""

import ast
import glob
import os

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")

# Files that hold no user's text. The config files were written in the system's encoding by every release so far, so
# reading them as UTF-8 would break a Windows user's folder names with accents; the others are ASCII files in lib/ or
# the program's own version marks.
SYSTEM_ENCODING_IS_FINE = {
    "config_util.py",
    "IO_libraries_util.py",
    "DB_SQL_main.py",
    "DB_PCACE_data_analysis_util.py",
    "corpus_checker_PCACE_data_main.py",
    "GIS_Google_Maps_util.py",
    "NGrams_util.py",
    "Stanford_CoreNLP_SVO_enhanced_dependencies_util.py",
    "Stanza_util.py",
    "license_GUI.py",
    "sentiment_analysis_ANEW_util.py",
    "sentiment_analysis_SentiWordNet_util.py",
    "sentiment_analysis_hedonometer_util.py",
    "style_analysis_abstract_concreteness_analysis_util.py",
    "style_analysis_iconicity_analysis_util.py",
}


def _mode(call):
    mode = next((k.value for k in call.keywords if k.arg == "mode"), call.args[1] if len(call.args) > 1 else None)
    return mode.value if isinstance(mode, ast.Constant) else "r"


def test_every_text_file_with_users_text_names_its_encoding():
    missing = []
    for path in sorted(glob.glob(os.path.join(SRC, "*.py"))):
        if os.path.basename(path) in SYSTEM_ENCODING_IS_FINE:
            continue
        with open(path, encoding="utf-8", errors="replace") as f:
            tree = ast.parse(f.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open":
                named = len(node.args) > 3 or any(k.arg == "encoding" for k in node.keywords)
                if "b" not in str(_mode(node)) and not named:
                    missing.append(f"{os.path.basename(path)}:{node.lineno}")
    assert missing == []
