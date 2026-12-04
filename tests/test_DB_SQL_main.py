"""DB SQL GUI: the "SQL duplicates" template is valid SQL (#1829).

The template's inner SELECT had no FROM, so SQLite rejected it once the placeholders were filled in. display_SQL() is
pulled out of the GUI module and executed with the widgets mocked; the text it writes is filled in and run on SQLite.
"""

import ast
import builtins
import os
import sqlite3
from unittest.mock import MagicMock

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


class _Namespace(dict):
    def __missing__(self, name):
        if hasattr(builtins, name):
            return getattr(builtins, name)
        self[name] = MagicMock()
        return self[name]


def _var(value):
    var = MagicMock()
    var.get.return_value = value
    return var


def _template(name):
    source = open(os.path.join(SRC, "DB_SQL_main.py"), encoding="utf-8").read()
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "display_SQL")
    entry = MagicMock()
    entry.cget.return_value = "normal"
    namespace = _Namespace(SQL_query_entry=entry, auto_SQL_var=_var(name), distinct_var=_var(False))
    exec(compile(ast.Module(body=[node], type_ignores=[]), "DB_SQL_main.py", "exec"), namespace)
    namespace["display_SQL"]()
    return entry.insert.call_args[0][1]


def test_sql_duplicates_template_runs_on_sqlite():
    sql = _template("SQL duplicates")
    sql = sql.replace("[1].[field1], [1].[field2], [1].[field3], ...", "[1].[Field1], [1].[Field2]")
    sql = sql.replace("[1].[Field1], [1].[Field2], [1].[Field3], ... DESC", "[1].[Field1], [1].[Field2] DESC")
    sql = sql.replace("[table]", "t")
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE t (Field1, Field2)")
    con.executemany("INSERT INTO t VALUES (?, ?)", [("a", 1), ("a", 2), ("b", 3)])
    rows = con.execute(sql).fetchall()
    assert sorted(rows) == [("a", 1), ("a", 2)]
