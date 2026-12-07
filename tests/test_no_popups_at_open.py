"""No tool window opens with a popup about its INPUT (docs/future-work.md 6.2 #9).

Why RUN is disabled is said when the disabled RUN is clicked (GUI_util._explain_disabled_run). This reads every
*_main.py and lists the dialogs in code that runs when the window opens (outside any function); only the files
below may have one, each for a reason a click on RUN cannot give.
"""

import ast
import os

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
DIALOGS = {"showwarning", "showinfo", "showerror", "askyesno", "askokcancel", "askyesnocancel"}

ALLOWED = {
    # the language config file is missing: a broken install, not a choice the user made
    "NGrams_CoOccurrences_main.py",
    "SVO_main.py",
    "file_checker_converter_cleaner_main.py",
    "file_search_byWord_main.py",
    "file_splitter_main.py",
    "parsers_annotators_main.py",
    "semantic_analysis_main.py",
    "sentiment_analysis_main.py",
    "style_analysis_main.py",
    "syntactic_analysis_ALL_main.py",
    "wordclouds_main.py",
    # the setup windows and the menu keep their warnings
    "NLP_menu_main.py",
    "NLP_setup_IO_main.py",
    "NLP_setup_external_software_main.py",
    "NLP_setup_package_language_main.py",
    # says that the I/O choice was just switched to the tool's own config
    "DB_PCACE_data_analysis_main.py",
    # only after the INPUT changes (the flag starts False)
    "word2vec_main.py",
}


def _dialogs_at_open(path):
    with open(path, encoding="utf-8", newline="") as f:
        tree = ast.parse(f.read())
    found = []
    stack = list(tree.body)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            continue
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in DIALOGS:
            found.append(node.lineno)
        stack.extend(ast.iter_child_nodes(node))
    return found


def test_no_new_popups_when_a_tool_opens():
    offenders = {}
    for name in sorted(os.listdir(SRC)):
        if name.endswith("_main.py") and name not in ALLOWED:
            lines = _dialogs_at_open(os.path.join(SRC, name))
            if lines:
                offenders[name] = lines
    assert not offenders, (
        "a dialog runs when these windows open; say it on a click on the disabled RUN instead "
        "(set GUI_util.last_input_problem) or add the file to ALLOWED with the reason: " + str(offenders)
    )


def test_the_allowed_list_has_no_stale_entries():
    stale = [n for n in sorted(ALLOWED) if not _dialogs_at_open(os.path.join(SRC, n))]
    assert not stale, "these no longer open with a dialog; take them off ALLOWED: " + str(stale)
