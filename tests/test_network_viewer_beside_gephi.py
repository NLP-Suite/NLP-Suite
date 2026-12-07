"""#566: every tool that writes a Gephi file also writes the interactive network page (vis.js), so no Gephi is needed.

SVO and the CoNLL table search wrote only the .gexf. They now also call charts_util.network_graph_visjs with
gexf=False (the Gephi file is already written by Gephi_util.create_gexf, with the tool's dynamic Sentence ID). The
GUI modules and charts_util import the heavy libraries the tests stub, so the calls are checked in the source.
"""

import ast
import os

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


def _tree(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return ast.parse(f.read())


def _calls(tree, attr):
    return [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == attr]


def test_the_viewer_can_skip_its_own_gexf():
    fn = next(
        n for n in ast.walk(_tree("charts_util.py")) if isinstance(n, ast.FunctionDef) and n.name == "network_graph_visjs"
    )
    names = [a.arg for a in fn.args.args]
    defaults = dict(zip(names[-len(fn.args.defaults) :], fn.args.defaults, strict=True))
    assert "gexf" in defaults and defaults["gexf"].value is True  # data visualization keeps both files


def test_every_gephi_writer_also_writes_the_viewer():
    for module in ("SVO_main.py", "CoNLL_table_search_util.py"):
        tree = _tree(module)
        gephi, viewer = _calls(tree, "create_gexf"), _calls(tree, "network_graph_visjs")
        assert gephi and len(viewer) == len(gephi), module
        for call in viewer:
            gexf = next(k for k in call.keywords if k.arg == "gexf")
            assert gexf.value.value is False, module
