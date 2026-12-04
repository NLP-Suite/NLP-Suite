"""GUIs listed in GUI_IO_util.NO_CHART_GUIS show no chart menus, so none of them may use a chart setting.

GUI_bottom leaves out the chart package, chart type and data transformation menus in these GUIs
(docs/future-work.md 6.2 #5). A GUI that reads one of those settings and passes the value on must not be listed:
the user could no longer change it. Reading it into a variable that is never used is allowed (several GUIs did).
"""

import ast
import os

import GUI_IO_util

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
SETTINGS = ("charts_package_options_widget", "charts_type_options_widget", "data_transformation_options_widget")


def _used_settings(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    read_into, used = {}, []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(s in ast.unparse(node.value) for s in SETTINGS):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    read_into[target.id] = ast.unparse(node.value)
        elif isinstance(node, ast.Call) and any(
            s in ast.unparse(arg) for s in SETTINGS for arg in node.args + [k.value for k in node.keywords]
        ):
            used.append(ast.unparse(node))
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in read_into:
            used.append(node.id + " = " + read_into[node.id])
    return used


def test_every_listed_gui_exists():
    for name in GUI_IO_util.NO_CHART_GUIS:
        assert os.path.isfile(os.path.join(SRC, name)), name


def test_no_listed_gui_uses_a_chart_setting():
    for name in sorted(GUI_IO_util.NO_CHART_GUIS):
        assert _used_settings(os.path.join(SRC, name)) == [], name


def test_the_check_sees_a_gui_that_charts():
    # NER passes the chart package on to its util: it must not be listed, and the check must see why
    assert _used_settings(os.path.join(SRC, "NER_main.py"))
