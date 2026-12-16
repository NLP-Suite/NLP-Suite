"""No tool window opens with a popup about its INPUT (future-work, UI overhaul #9).

Why RUN is disabled is said in the red line under RUN (GUI_util.show_run_status). This reads every *_main.py
and lists the dialogs in code that runs when the window opens (outside any function); only the files below may
have one, each for a reason the RUN line cannot give.
"""

import ast
import os

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
DIALOGS = {"showwarning", "showinfo", "showerror", "askyesno", "askokcancel", "askyesnocancel"}

ALLOWED = {
    # the setup windows and the menu have no RUN line of this kind (external software: none since #580, its row
    #   lists what is missing)
    "NLP_menu_main.py",
    "NLP_setup_IO_main.py",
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
        "a dialog runs when these windows open; say it in the RUN line instead "
        "(set GUI_util.last_input_problem) or add the file to ALLOWED with the reason: " + str(offenders)
    )


def test_the_allowed_list_has_no_stale_entries():
    stale = [n for n in sorted(ALLOWED) if not _dialogs_at_open(os.path.join(SRC, n))]
    assert not stale, "these no longer open with a dialog; take them off ALLOWED: " + str(stale)


def test_ticking_the_conll_analyses_shows_no_reminder():
    """#580: ticking 'All analyses' in the CoNLL table analyzer showed a reminder about CoreNLP's neural-network
    parser whatever parser made the table (the course's are Stanza and spaCy tables)."""
    with open(os.path.join(SRC, "CoNLL_table_analyzer_main.py"), encoding="utf-8", newline="") as f:
        tree = ast.parse(f.read())
    ticked = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "basic_ticked")
    calls = {n.func.attr for n in ast.walk(ticked) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    assert "checkReminder" not in calls
