"""The synthetic PC-ACE database (tests/fixtures/pcace_mock.py) holds together: every ID a table points to exists."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures"))
import pcace_mock  # noqa: E402


def _ids(tables, name, column="ID"):
    header, rows = tables[name]
    return {r[header.index(column)] for r in rows}


def test_every_reference_resolves():
    t = pcace_mock.tables()
    values = _ids(t, "data_SimplexText.xlsx") | _ids(t, "data_SimplexNumber.xlsx") | _ids(t, "data_SimplexDate.xlsx")
    assert _ids(t, "data_Simplex.xlsx", "refValue") <= values
    assert _ids(t, "data_Simplex.xlsx", "SimplexType") <= _ids(t, "setup_Simplex.xlsx")
    assert _ids(t, "data_Complex.xlsx", "ComplexType") <= _ids(t, "setup_Complex.xlsx")
    complexes = _ids(t, "data_Complex.xlsx")
    for col in ("HigherComplex", "LowerComplex"):
        assert _ids(t, "data_xref_Complex-Complex.xlsx", col) <= complexes
    assert _ids(t, "data_xref_Simplex-Complex.xlsx", "Simplex") <= _ids(t, "data_Simplex.xlsx")
    assert _ids(t, "data_xref_Simplex-Complex.xlsx", "xrefID") <= _ids(t, "setup_xref_Simplex-Complex.xlsx")
    assert _ids(t, "data_xref_Complex-Document.xlsx", "Document") <= _ids(t, "data_Document.xlsx")

