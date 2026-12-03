"""pandas 2.3 deprecations the 1.6.51 sweep raised from src/ (warnings on), each an error or a changed result on
pandas 3: DataFrame.applymap (removed), numpy functions passed to groupby .agg (pandas 3 calls them as given:
np.std would become the population std, not the sample std written so far). A scan, so they don't come back.
"""

import ast
import pathlib

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
NUMPY_AGGREGATES = {"sum", "mean", "median", "std", "var", "min", "max", "prod"}


def _calls(name):
    for path in sorted(SRC.glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == name:
                yield path.name, node


def test_no_applymap():
    assert [f"{f}:{n.lineno}" for f, n in _calls("applymap")] == []


def test_no_numpy_functions_in_agg():
    found = []
    for f, call in _calls("agg"):
        for node in ast.walk(call):
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id == "np"
                and node.attr in NUMPY_AGGREGATES
            ):
                found.append(f"{f}:{node.lineno} np.{node.attr}")
    assert found == []
