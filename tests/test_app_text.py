"""App text: messages, labels and links the user reads.

The source is read with ast, so nothing here imports a GUI.

- No em dashes in the text a user reads. A dash stays only as a separator in a window, chart or page
  title (ALLOWED_DASH below), never inside a sentence.
- The corpus profiler matches a dropdown choice to its analysis by exact label. A choice whose label
  matches no analysis selects nothing, and the run does nothing for that row: the spatial row's
  "Symbolic space — narrative / gendered space typology" did exactly that.
- Product names are spelled as their makers spell them (spaCy, DBpedia).
- The CoreNLP warning says what is true of the download: Java is in it, CoreNLP is not.
- MALLET is downloaded from its GitHub releases; mallet.cs.umass.edu stops at 2.0.8 (2017).
"""

import ast
import glob
import os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")

# separators in titles, and the one data list that names the character
ALLOWED_DASH = {
    "—",  # BERT_util: a character stripped from tokens
    "  —  ",  # window titles: GUI label  —  folder
    "  —  Loading ",
}
ALLOWED_TITLE_PREFIXES = (
    "Emotion Arc — ",
    " Arc — Character Comparison",
    "Dominant Emotion Timeline — ",
    "Emotional Mixture Across the Narrative — ",
    " Entities — When They Appear (",
    "NRC Emotion Wheel — ",
    "Plutchik Emotion Wheel — ",
    "Readability Scores — ",
    "Story Form: ",
    " — ",  # the f-string piece between two values in a title
)


def _read(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read()


def _user_strings(source):
    """Every str constant except docstrings and bare string statements (comments)."""
    tree = ast.parse(source)
    skip = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            skip.add(id(node.value))
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip:
            yield node.lineno, node.value


def _dash_allowed(text):
    if text in ALLOWED_DASH:
        return True
    if any(text.startswith(p) or p in text for p in ALLOWED_TITLE_PREFIXES) and len(text) < 60:
        return True
    # javascript comments inside embedded pages
    return "// " in text


def test_no_em_dash_in_user_text():
    found = []
    for path in sorted(glob.glob(os.path.join(SRC, "*.py"))):
        source = open(path, encoding="utf-8").read()
        if "—" not in source:
            continue
        for line, text in _user_strings(source):
            if "—" not in text:
                continue
            # embedded html/js pages: check their visible lines, not code comments
            if text.count("\n") > 20:
                lines = [s for s in text.split("\n") if "—" in s and not s.strip().startswith(("//", "/*", "*"))]
                found += [f"{os.path.basename(path)}:{line} {s.strip()[:80]}" for s in lines]
                continue
            if not _dash_allowed(text):
                found.append(f"{os.path.basename(path)}:{line} {text.strip()[:80]}")
    assert not found, "em dashes in user text:\n" + "\n".join(found)


def _registry_labels():
    tree = ast.parse(_read("corpus_profiler_util.py"))
    labels = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "REGISTRY" for t in node.targets):
            for value in node.value.values:
                kw = {k.arg: k.value.value for k in getattr(value, "keywords", []) if isinstance(k.value, ast.Constant)}
                labels.setdefault(kw.get("category"), set()).add(kw.get("label"))
    return labels


def test_profiler_dropdowns_match_registry_labels():
    labels = _registry_labels()
    assert labels.get("spatial"), "REGISTRY not found in corpus_profiler_util.py"
    tree = ast.parse(_read("corpus_profiler_main.py"))
    unmatched = []
    menus = 0
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "OptionMenu"):
            continue
        var = getattr(node.args[1], "id", "") if len(node.args) > 1 else ""
        if not var.endswith("_menu_var"):
            continue
        category = var[: -len("_menu_var")]
        if category not in labels:
            continue
        menus += 1
        for arg in node.args[2:]:
            if not isinstance(arg, ast.Constant):
                continue
            option = str(arg.value)
            if option == "*" or option.startswith("---"):
                continue
            if option.lstrip("- ").strip() not in labels[category]:
                unmatched.append(f"{category}: {option}")
    assert menus, "no profiler dropdowns found"
    assert not unmatched, "dropdown choices that select nothing:\n" + "\n".join(unmatched)


def test_product_names_spelled_right():
    for path in sorted(glob.glob(os.path.join(SRC, "*.py"))):
        for line, text in _user_strings(open(path, encoding="utf-8").read()):
            assert "spaCY" not in text, f"{os.path.basename(path)}:{line}"
            assert "DPpedia" not in text, f"{os.path.basename(path)}:{line}"


def test_corenlp_warning_says_java_is_bundled():
    text = "\n".join(t for _, t in _user_strings(_read("NLP_setup_package_language_main.py")))
    assert "does not bundle them" not in text
    assert "already includes Java" in text


def test_mallet_downloads_from_github():
    assert "mallet.cs.umass.edu/download.php" not in _read("IO_libraries_util.py").split("# ")[0]
    for name in ("IO_libraries_util.py", "reminders_util.py"):
        code = "\n".join(text for _, text in _user_strings(_read(name)))
        assert "mallet.cs.umass.edu" not in code, name
    assert 'MALLET_download = "https://github.com/mimno/Mallet/releases"' in _read("IO_libraries_util.py")


def test_file_manager_has_no_unavailable_options():
    source = _read("file_manager_main.py")
    assert "not available yet" not in source
    assert "Check input filename(s) for utf-8 encoding" not in source
    assert "Convert non-ASCII apostrophes & quotes in filename(s)" not in source
