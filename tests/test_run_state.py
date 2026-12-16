"""Run is never red while the window's own condition holds it (GUI_util.run_requirement).

Semantic aggregation turned Run on with run_button.configure(state="normal") after GUI_bottom, which bypassed
GUI_util._set_run_state: Run showed red beside "Tick an option" for half a second at opening, until the next status
check greyed it (1.6.59 and 1.6.60). GUI_util imports Tk, so the functions are pulled out of its source.
"""

import ast
import os

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


class _Button:
    def __init__(self):
        self.state = "disabled"

    def configure(self, state):
        self.state = state


def _run_state_functions(reason):
    with open(os.path.join(SRC, "GUI_util.py"), encoding="utf-8") as f:
        source = f.read()
    tree = ast.parse(source)
    namespace = {
        "run_button": _Button(),
        "tool_run_reason": lambda: reason[0],
        "_run_held": False,
        "_run_state_unheld": "normal",
    }
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in ("_set_run_state", "enable_run"):
            exec(ast.get_source_segment(source, node) or "", namespace)
    return namespace


def test_enable_run_stays_grey_while_the_window_holds_run():
    reason = ["Tick an option"]
    ns = _run_state_functions(reason)
    ns["enable_run"]()
    assert ns["run_button"].state == "disabled" and ns["_run_held"]


def test_enable_run_turns_run_on_when_nothing_holds_it():
    """Zoom in/down needs no input: with its options set, Run is on at once."""
    ns = _run_state_functions([""])
    ns["enable_run"]()
    assert ns["run_button"].state == "normal"


def _module_level_run_on(path):
    """Lines outside any function that set Run normal directly."""
    with open(path, encoding="utf-8-sig") as f:
        tree = ast.parse(f.read())
    found, stack = [], list(tree.body)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            continue
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "configure"
            and "run_button" in ast.unparse(node.func.value)
            and any(k.arg == "state" and ast.unparse(k.value) == "'normal'" for k in node.keywords)
        ):
            found.append(node.lineno)
        stack.extend(ast.iter_child_nodes(node))  # type: ignore[arg-type]
    return found


def test_windows_with_a_run_requirement_turn_run_on_through_enable_run():
    offenders = {}
    for name in sorted(os.listdir(SRC)):
        if not name.endswith("_main.py"):
            continue
        path = os.path.join(SRC, name)
        with open(path, encoding="utf-8-sig") as f:
            if "GUI_util.run_requirement" not in f.read():
                continue
        lines = _module_level_run_on(path)
        if lines:
            offenders[name] = lines
    assert not offenders, offenders
