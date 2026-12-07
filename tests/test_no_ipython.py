"""IPython (and jedi, prompt-toolkit, ... 68 MB in the zip) was bundled only because topic modeling called
pyLDAvis.display, a notebook function, before pyLDAvis.show started a local server. The visualization is saved
with pyLDAvis.save_html and opened as a file instead, so nothing in src/ may call pyLDAvis.display or .show,
or import IPython, or the zip would need it again."""

import ast
import pathlib

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"


def test_src_needs_no_ipython():
    found = []
    for path in sorted(SRC.glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Attribute) and node.attr in ("display", "show", "enable_notebook"):
                if isinstance(node.value, ast.Name) and node.value.id == "pyLDAvis":
                    found.append(f"{path.name}:{node.lineno} pyLDAvis.{node.attr}")
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
                if any(n.split(".")[0] == "IPython" for n in names):
                    found.append(f"{path.name}:{node.lineno} imports IPython")
    assert found == []
