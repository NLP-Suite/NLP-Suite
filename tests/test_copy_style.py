"""The rules of docs/copy-style.md that a program can check, over the windows' titles, their "Open another tool"
menus and lib/help_text.json (1.6.58, Cora 10 Dec: "standardize capitalization/style")."""

import ast
import glob
import json
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
MAINS = sorted(glob.glob(os.path.join(SRC, "*_main.py")))
PREFIX = "Graphical User Interface (GUI) for "


def _tree(path):
    text = open(path, encoding="utf-8-sig").read().replace("\r\n", "\n").replace("\r", "\n")
    return ast.parse(text)


def _tool_names():
    tree = _tree(os.path.join(SRC, "GUI_IO_util.py"))
    for n in tree.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TOOL_NAMES":
            return ast.literal_eval(n.value)
    raise AssertionError("TOOL_NAMES not found in GUI_IO_util.py")


def _help_paragraphs():
    with open(os.path.join(ROOT, "lib", "help_text.json"), encoding="utf-8") as f:
        texts = json.load(f)
    for window, rows in texts.items():
        for key, entry in rows.items():
            for paragraph in entry if isinstance(entry, list) else [entry]:
                yield f"{window}/{key}", paragraph


def _titles():
    for path in MAINS:
        for n in ast.walk(_tree(path)):
            if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "GUI_label" for t in n.targets):
                if isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
                    yield os.path.basename(path), n.value.value


def test_every_open_another_tool_menu_is_built_from_the_one_table_of_names():
    # a window's own {name: script} spelled tools its own way ("Wordnet searches", "N-grams_Co-Occurrences ...")
    hand_written = []
    for path in MAINS:
        for n in _tree(path).body:
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "OTHER_TOOLS":
                if isinstance(n.value, ast.Dict):
                    hand_written.append(os.path.basename(path))
    assert not hand_written, "OTHER_TOOLS written by hand, not with GUI_IO_util.other_tools: " + ", ".join(hand_written)


def test_tool_names_are_in_sentence_case():
    # names keep their owners' spelling (CoNLL, WordNet, Google Earth Pro); other words are in lower case
    owners = {
        "CoNLL",
        "PC-ACE",
        "SQL",
        "Google",
        "Earth",
        "Pro",
        "GIS",
        "NER",
        "SRL",
        "SVO",
        "WordNet",
        "VerbNet",
        "FrameNet",
        "HTML",
        "Word2Vec",
        "BERT",
        "N-grams",
    }
    for script, name in _tool_names().items():
        assert name[0].isupper(), (script, name)
        for word in re.findall(r"[A-Za-z][\w-]*", name)[1:]:
            assert word in owners or not word[0].isupper(), (script, name, word)


def test_window_titles_name_the_tool():
    for script, label in _titles():
        title = label[len(PREFIX) :] if label.startswith(PREFIX) else label
        if script == "NLP_menu_main.py":  # the menu shows "Pick a tool"
            continue
        assert not re.match(r"(the|a|an) ", title), (script, title)
        assert " via " not in title and "labelling" not in title.lower(), (script, title)


@pytest.mark.parametrize("where, paragraph", list(_help_paragraphs()))
def test_help_text_follows_the_copy_style(where, paragraph):
    assert "(Open GUI)" not in paragraph, where
    assert not re.search(r"[Ll]abelling", paragraph), where
    assert not re.search(r"\be\.g\. ", paragraph), (where, "e.g. takes a comma")
    assert not re.search(r"\S  +\S", paragraph), (where, "double space")
    assert not re.search(r"\bRUN\b", paragraph), (where, "the button is Run")
    # no shouting: three capitalized words in a row that are not acronyms or tags
    acronyms = r"(?:[A-Z]{2,5}|[A-Z]+_[A-Z_]+)"
    for run in re.finditer(r"\b[A-Z]{3,}(?: [A-Z]{3,}){2,}\b", paragraph):
        words = run.group(0).split()
        assert all(re.fullmatch(acronyms, w) for w in words) and len(words) < 4, (where, run.group(0))


def _visible_strings(path):
    """The string literals of a module, without its docstrings and the TIPS titles (named after their pdf files)."""
    import io
    import tokenize

    text = open(path, encoding="utf-8-sig").read().replace("\r\n", "\n").replace("\r", "\n")
    docs = set()
    for n in ast.walk(ast.parse(text)):
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
            docs.update(range(n.lineno, n.end_lineno + 1))
    lines = text.split("\n")
    kinds = {tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", tokenize.STRING)}
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        row = tok.start[0]
        if tok.type in kinds and row not in docs and "TIPS" not in lines[row - 1] and ".pdf" not in lines[row - 1]:
            yield row, tok.string


def test_file_types_are_written_in_lower_case():
    found = []
    for path in sorted(glob.glob(os.path.join(SRC, "*.py"))):
        for row, s in _visible_strings(path):
            if re.search(r"(?<![.\w])(CSV|TXT|KML)\b|\bhtml (file|report|page)", s):
                found.append(f"{os.path.basename(path)}:{row}")
    for where, paragraph in _help_paragraphs():
        if re.search(r"(?<![.\w])(CSV|TXT|KML)\b|\bhtml (file|report|page)", paragraph):
            found.append(where)
    assert not found, "write csv, txt, kml and HTML: " + ", ".join(found)


# where INPUT and OUTPUT stay in capitals (1.6.60): the format the I/O display string is written and read in, the
# check of a directory dialog's title, a TIPS pdf's file name, and sentences written all in capitals
_IO_CAPS_KEPT = re.compile(
    r"(INPUT|OUTPUT) (FILE|DIR)\b|^[\"']INPUT[\"']$|INPUT-OUTPUT options\.pdf|[A-Z]{3,} [A-Z]{3,} [A-Z]{3,}|INPUT MUST BE"
    r"|Not in INPUT dictionary"  # a value in the WordNet output tables, which the sweep compares across versions
)


def test_input_and_output_are_in_sentence_case():
    # 1.6.60 (Cora, 10 Dec): "Select input files directory", "Setup input/output configuration"
    found = []
    for path in sorted(glob.glob(os.path.join(SRC, "*.py"))):
        for row, s in _visible_strings(path):
            if re.search(r"\b(INPUT|OUTPUT)\b", s) and not _IO_CAPS_KEPT.search(s):
                found.append(f"{os.path.basename(path)}:{row}")
    for where, paragraph in _help_paragraphs():
        if re.search(r"\b(INPUT|OUTPUT)\b", paragraph):
            found.append(where)
    with open(os.path.join(ROOT, "lib", "reminders.csv"), encoding="utf-8") as f:  # replaced by every release
        for row, line in enumerate(f, 1):
            if re.search(r"\b(INPUT|OUTPUT)\b", line) and not _IO_CAPS_KEPT.search(line):
                found.append(f"lib/reminders.csv:{row}")
    assert not found, "write input and output in sentence case: " + ", ".join(found)


# the windows whose dialogs were rewritten (1.6.60: the course tools; 1.6.61: the setup windows, the menu, the CoNLL
# table analyzer, word clouds and shape of stories' input checks); the other windows are still to do (future-work,
# Dialog prose)
PROSE_DONE = [
    "NER_main.py",
    "sentiment_analysis_main.py",
    "topic_modeling_main.py",
    "word2vec_main.py",
    "coreference_main.py",
    "corpus_profiler_main.py",
    "NGrams_CoOccurrences_main.py",
    "SVO_main.py",
    "parsers_annotators_main.py",
    "shape_of_stories_main.py",
    "NLP_menu_main.py",
    "NLP_setup_IO_main.py",
    "NLP_setup_package_language_main.py",
    "CoNLL_table_analyzer_main.py",
    "wordclouds_main.py",
    "shape_of_stories_vectorizer_util.py",
]
DIALOGS = {"showwarning", "showinfo", "showerror", "askyesno", "askokcancel", "askyesnocancel", "askretrycancel"}


def _dialog_texts(path):
    import ast

    with open(path, encoding="utf-8-sig") as f:
        tree = ast.parse(f.read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in DIALOGS:
            keywords = {k.arg: k.value for k in node.keywords}
            title = keywords.get("title", node.args[0] if node.args else None)
            strings = [n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
            yield node.lineno, title.value if isinstance(title, ast.Constant) else None, " ".join(strings)


@pytest.mark.parametrize("name", PROSE_DONE)
def test_rewritten_dialogs_say_what_is_wrong_without_please(name):
    """docs/copy-style.md: a dialog's title says what is wrong ("Nothing selected", not "Warning"), and no "Please,"."""
    bad = []
    for line, title, text in _dialog_texts(os.path.join(SRC, name)):
        if title in ("Warning", "Error", "Python"):
            bad.append((line, "title " + title))
        if "Please," in text:
            bad.append((line, "Please,"))
    assert not bad, bad


def test_the_io_rows_path_labels_are_in_capitals():
    """The small labels of the I/O row's paths are field labels and stay in capitals (Cora, 16 Dec; sentence case in
    1.6.60 only); the buttons and copy around them are in sentence case."""
    with open(os.path.join(SRC, "GUI_util.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    lines = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_io_path_lines")
    labels = [
        t.elts[0].value
        for t in ast.walk(lines)
        if isinstance(t, ast.Tuple)
        and t.elts
        and isinstance(t.elts[0], ast.Constant)
        and isinstance(t.elts[0].value, str)
    ]
    assert sorted(labels) == ["INPUT DIR", "INPUT FILE", "OUTPUT DIR"]
