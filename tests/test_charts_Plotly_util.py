"""charts_Plotly_util: one chart per category on one html page (docs/future-work.md §12.5)."""

import importlib.util
import os
import sys
from unittest import mock

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


def test_pie_per_category_counts_each_category(tmp_path):
    """The pies were built by eval of a code string; the counts were evaluated only for the first category,
    so every pie on the page showed the first category's counts."""
    try:
        pd, saved = _real_pandas.swap_in()
    except ImportError:
        pytest.skip("pandas/numpy not installed")
    try:
        with mock.patch.dict(sys.modules):
            # real plotly checks values against PIL, xarray, ... when they are in sys.modules: hide every stub
            # but the GUI ones
            for m in [k for k, v in sys.modules.items() if isinstance(v, mock.MagicMock)]:
                if m not in ("GUI_util", "IO_libraries_util"):
                    del sys.modules[m]
            try:
                import plotly.express  # noqa: F401
            except ImportError:
                pytest.skip("plotly not installed")
            spec = importlib.util.spec_from_file_location(
                "_charts_plotly_real", os.path.join(_SRC, "charts_Plotly_util.py")
            )
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            csv = tmp_path / "in.csv"
            pd.DataFrame({"Group": ["a", "a", "a", "b"], "Label": ["x", "x", "y", "z"]}).to_csv(csv, index=False)
            pies = []
            real_pie = mod.px.pie
            with mock.patch.object(
                mod.px,
                "pie",
                side_effect=lambda df, **kw: pies.append(dict(zip(kw["names"], kw["values"]))) or real_pie(df, **kw),
            ):
                mod.create_Plotly_chart(
                    str(csv),
                    str(tmp_path),
                    "t",
                    ["pie"],
                    [[0, 1]],
                    remove_hyperlinks=False,
                    csv_field_Y_axis_list=["Label"],
                    X_axis_var="Group",
                )
            assert pies == [{"x": 2, "y": 1}, {"z": 1}]
            assert (tmp_path / "Piechart of the Group.html").exists()
    finally:
        _real_pandas.swap_out(saved)
