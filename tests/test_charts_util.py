"""Tests for src/charts_util.py, one file per module (folded from 3 files, 23 Nov 2026).

From test_dataviz_boxplot_call.py:

Data visualization, Numeric tab: Boxplot calls charts_util.boxplot the way it is defined (#1758).

run_numeric passed complete_sid=, csv_field_Y_axis_list= and X_axis_var= to charts_util.boxplot, which takes none of
them, and the output folder where boxplot expects an output file name, so every boxplot stopped with TypeError. The
Boxplot row's own options ("Data" points, "Split data by category", its csv field and color field) were never passed.

run_numeric is pulled out of the GUI module and run with charts_util.boxplot replaced by a mock that keeps the real
function's signature; boxplot itself is run with plotly.express mocked to check how the "Data" menu values reach Plotly.

From test_dataviz_sankey_filename.py:

Data visualization, Relational tab: the Sankey chart gets a real output file name (#1756).

run_relational passed outputFilename="" to charts_util.Sankey, whose fig.write_html("") wrote to "." and stopped with
IsADirectoryError, so no Sankey chart could be made from this GUI. run_relational is pulled out of the GUI module and
run with charts_util.Sankey replaced by a mock that keeps the real function's signature.

From test_network_timeline_batched.py:

The vis.js network pages' timeline must update the graph ONCE per step.

Roberto, 4 Oct 2026, on a network of ~1,900 nodes and edges: "The time bar does not move". Every step called
nodes.update / edges.update once per item, and each call makes vis-network redraw and re-run its physics, so the page
froze after a step or two. The templates are checked as text: charts_util imports the heavy libraries the tests
stub, so the page cannot be generated here.
"""

import ast
import os
from unittest.mock import MagicMock, create_autospec

import pytest

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


def _with_mocked_modules(fn, namespace):
    """The GUIs import their util modules inside the function that uses them, so a
    mock handed in through the namespace must also be what `import X` finds in sys.modules while fn runs."""
    import functools
    import sys
    from unittest.mock import NonCallableMock, patch

    mocked = {k: v for k, v in namespace.items() if isinstance(v, NonCallableMock)}

    @functools.wraps(fn)
    def call(*args, **kwargs):
        with patch.dict(sys.modules, mocked):
            return fn(*args, **kwargs)

    return call


def _function(filename, name, namespace):
    source = open(os.path.join(SRC, filename), encoding="utf-8-sig").read()
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(ast.get_source_segment(source, node), namespace)
    return _with_mocked_modules(namespace[name], namespace)


def _run_numeric(points="all", split=0, category="", color=""):
    real_boxplot = _function("charts_util.py", "boxplot", {})
    charts_util = MagicMock()
    charts_util.boxplot = create_autospec(real_boxplot, return_value=None)
    io_files = MagicMock()
    io_files.generate_output_file_name.side_effect = lambda inputFilename, inputDir, outputDir, ext, *labels, **kw: (
        os.path.join(outputDir, "NLP_" + "_".join(labels) + ext)
    )
    mb = MagicMock()
    namespace = {"os": os, "mb": mb, "charts_util": charts_util, "IO_files_util": io_files, "GUI_util": MagicMock()}
    run_numeric = _function("data_visualization_main.py", "run_numeric", namespace)
    # inputFilename, outputDir, openOutputFiles, visualizations_menu_var, csv_field_visualization_var, X_axis_var,
    # csv_file_field_Y_axis_list, points_var, split_data_byCategory_var, csv_field_boxplot_var,
    # csv_field_boxplot_color_var, X_axis_bubble_var, color_1_style_var, histogram_nbins_var,
    # histogram_category_var, histogram_marginal_var, violin_points_var, violin_category_var
    run_numeric(
        "/corpus/NLP_VADER.csv", "/out", False, "Boxplot", "Sentiment score", "", [],
        points, split, category, color, "", "", "", "", "", "all", "",
    )  # fmt: skip
    return charts_util.boxplot, mb


def test_boxplot_is_called_with_its_own_arguments():
    boxplot, _ = _run_numeric()
    assert boxplot.call_count == 1
    bound = boxplot.call_args
    assert bound.args[0] == "/corpus/NLP_VADER.csv"
    assert bound.args[1].endswith(".html") and os.path.dirname(bound.args[1]) == "/out"
    assert bound.args[2] == "Sentiment score"


def test_boxplot_split_by_category_passes_the_category_and_color_fields():
    boxplot, _ = _run_numeric(points="outliers", split=1, category="Document", color="Sentiment label")
    kwargs = boxplot.call_args.kwargs
    assert kwargs["points"] == "outliers"
    assert kwargs["bycategory"] == 1
    assert kwargs["category"] == "Document"
    assert kwargs["color"] == "Sentiment label"


def test_boxplot_split_without_a_category_field_warns_instead_of_running():
    boxplot, mb = _run_numeric(split=1, category="")
    assert boxplot.call_count == 0
    assert mb.showwarning.call_count == 1


@pytest.mark.parametrize("menu_value, plotly_value", [("all", "all"), ("None", False), ("outliers", "outliers")])
def test_boxplot_data_menu_values_reach_plotly(tmp_path, menu_value, plotly_value):
    px = MagicMock()
    boxplot = _function("charts_util.py", "boxplot", {"px": px, "mb": MagicMock(), "pd": MagicMock()})
    out = str(tmp_path / "box.html")
    assert boxplot({"Sentiment score": [0.5, -0.2, 0.1]}, out, "Sentiment score", menu_value) == out
    assert px.box.call_args.kwargs["points"] == plotly_value


# ---- formerly tests/test_dataviz_sankey_filename.py ---------------------------------------------------------

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


def _function(filename, name, namespace):
    source = open(os.path.join(SRC, filename), encoding="utf-8-sig").read()
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(ast.get_source_segment(source, node), namespace)
    return _with_mocked_modules(namespace[name], namespace)


def _sankey_call(fields):
    real_sankey = _function("charts_util.py", "Sankey", {})
    charts_util = MagicMock()
    charts_util.Sankey = create_autospec(real_sankey, return_value=None)
    io_files = MagicMock()
    io_files.generate_output_file_name.side_effect = lambda inputFilename, inputDir, outputDir, ext, *labels, **kw: (
        os.path.join(outputDir, "NLP_" + "_".join(labels) + ext)
    )
    namespace = {"os": os, "mb": MagicMock(), "charts_util": charts_util, "IO_files_util": io_files}
    run_relational = _function("data_visualization_main.py", "run_relational", namespace)
    run_relational("/corpus/NLP_SVO.csv", "/out", False, "Sankey", "", fields, "", 5, 10, 20)
    assert charts_util.Sankey.call_count == 1
    return charts_util.Sankey.call_args


def test_three_way_sankey_writes_an_html_file_in_the_output_folder():
    call = _sankey_call(["Subject (S)", "Verb (V)", "Object (O)"])
    outputFilename = call.args[1]
    assert outputFilename.endswith(".html")
    assert os.path.dirname(outputFilename) == "/out"
    assert "Sankey" in os.path.basename(outputFilename)


def test_two_way_sankey_writes_an_html_file_in_the_output_folder():
    call = _sankey_call(["Subject (S)", "Object (O)"])
    assert call.args[1].endswith(".html") and os.path.dirname(call.args[1]) == "/out"


# ---- formerly tests/test_network_timeline_batched.py --------------------------------------------------------

import re  # noqa: E402

SRC_network_timeline_batched = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "charts_util.py"
)


def _src():
    with open(SRC_network_timeline_batched, encoding="utf-8-sig") as f:
        return f.read()


def test_no_per_item_update_in_the_network_templates():
    s = _src()
    assert not re.search(r"nodes\.update\(\{\{ id: n\.id", s)
    assert not re.search(r"edges\.update\(\{\{ id: e\.id", s)


def test_every_batch_is_flushed_once():
    s = _src()
    declared = s.count("var nu = [], eu = [];")
    assert declared >= 3
    assert s.count("nodes.update(nu); edges.update(eu);") == declared


def test_each_template_defines_the_edge_colours_it_uses():
    s = _src()
    # the second template used origEdgeColors in its timeline without defining it
    for m in re.finditer(r"function applyTimeFilter\(idx\)", s):
        before = s[: m.start()]
        start = before.rfind("new vis.Network(")
        assert start >= 0
        assert "var origEdgeColors = {{}};" in before[start:], "template at offset %d" % m.start()


# ---- #1779: TimeMapper on pandas 2, Comparative bar charts, PC-ACE time chart ----
# pandas 2 names value_counts().reset_index()'s columns [var, "count"], not ["index", var], so the old
# .rename(columns={"index": var, var: "Frequency"}) left no "Frequency" column: TimeMapper (Data visualization's
# dynamic time chart, and the PC-ACE time chart, which called a charts_util.timechart that no longer existed)
# stopped with KeyError. "Comparative bar charts" called a charts_util.comparative_bar_charts that never existed.

import _real_pandas  # noqa: E402


@pytest.fixture
def real_pd():
    try:
        pd, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
    yield pd
    _real_pandas.swap_out(saved)


def _csv_words_util():
    """The real shared csv reader (charts_util reads its tables with csv_words_util.read_csv)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("csv_words_util_real", os.path.join(SRC, "csv_words_util.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _chart_namespace(pd):
    import re

    ns = {"pd": pd, "re": re, "os": os, "mb": MagicMock(), "px": MagicMock(), "go": MagicMock()}
    ns["csv_words_util"] = _csv_words_util()
    ns["IO_csv_util"] = MagicMock()
    ns["IO_csv_util"].get_csvfile_headers.side_effect = lambda path: list(pd.read_csv(path, nrows=0).columns)
    _function("charts_util.py", "frequency_table", ns)
    return ns


def test_frequency_table_has_var_and_frequency_columns(real_pd):
    ft = _function("charts_util.py", "frequency_table", {"pd": real_pd})
    table = ft(["a", "b", "a"], "Word")
    assert list(table.columns) == ["Word", "Frequency"]
    assert dict(zip(table["Word"], table["Frequency"], strict=True)) == {"a": 2, "b": 1}


def test_time_mapper_counts_each_year(real_pd, tmp_path):
    csv = tmp_path / "dates.csv"
    real_pd.DataFrame(
        {"Date": ["03-04-1890", "05-06-1890", "07-08-1891"], "Event": ["Lynching", "Riot", "Lynching"]}
    ).to_csv(csv, index=False)
    ns = _chart_namespace(real_pd)
    time_mapper = _function("charts_util.py", "TimeMapper", ns)
    out = str(tmp_path / "t.html")
    assert time_mapper(str(csv), out, "Event", "mm-dd-yyyy", cumulative=False, yearly=True) == out
    frame = ns["px"].bar.call_args.args[0]
    counts = {(r.date, r.Event): r.Frequency for r in frame.itertuples()}
    assert counts == {("1890", "Lynching"): 1, ("1890", "Riot"): 1, ("1891", "Lynching"): 1, ("1891", "Riot"): 0}


def test_comparative_bar_charts_one_bar_series_per_file(real_pd, tmp_path):
    for name, labels in (("vader.csv", ["pos", "neg", "pos"]), ("bert.csv", ["neg", "neg"])):
        real_pd.DataFrame({"Sentiment label": labels}).to_csv(tmp_path / name, index=False)
    ns = _chart_namespace(real_pd)
    comparative = _function("charts_util.py", "comparative_bar_charts", ns)
    out = comparative([str(tmp_path / "vader.csv"), str(tmp_path / "bert.csv")], str(tmp_path), "Sentiment label")
    assert out == str(tmp_path / "NLP_comparative_bar_chart_Sentiment_label.html")
    bars = {c.kwargs["name"]: dict(zip(c.kwargs["x"], c.kwargs["y"], strict=True)) for c in ns["go"].Bar.call_args_list}
    assert bars == {"vader": {"pos": 2, "neg": 1}, "bert": {"neg": 2}}
    ns["go"].Figure.return_value.write_html.assert_called_once_with(out)


def test_comparative_bar_charts_warns_on_a_missing_column(real_pd, tmp_path):
    real_pd.DataFrame({"Other": [1]}).to_csv(tmp_path / "a.csv", index=False)
    real_pd.DataFrame({"Sentiment label": ["pos"]}).to_csv(tmp_path / "b.csv", index=False)
    ns = _chart_namespace(real_pd)
    comparative = _function("charts_util.py", "comparative_bar_charts", ns)
    assert comparative([str(tmp_path / "a.csv"), str(tmp_path / "b.csv")], str(tmp_path), "Sentiment label") is None
    assert "a.csv" in ns["mb"].showwarning.call_args.kwargs["message"]


# ---- Categorical tab: Treemap, Sunburst and Colormap find the search values ----
# The 1.6.47 sweep: all three stopped with "No search values found" on a VADER csv searched for Document ID
# "1,2,3,4,5" and Sentiment label "positive,negative,neutral". The values were split on ", " only, so "a,b"
# was one value; further_group mapped a numeric column (Document ID) with string keys, so every row became NaN;
# and the colormap's WHERE compared the column's numbers with the entered strings.


def test_search_values_split_on_commas_with_or_without_spaces():
    split = _function("charts_util.py", "split_search_values", {})
    assert split("positive,negative, neutral ,,") == ["positive", "negative", "neutral"]
    assert split("") == []


def test_further_group_maps_a_numeric_column(real_pd):
    ns = {"re": __import__("re")}
    further_group = _function("charts_util.py", "further_group", ns)
    df = real_pd.DataFrame({"Document ID": [1, 2, 12, 3]})
    further_group(df, "Document ID", ["1", "3"])
    # a partial match, as for filenames: "1" also groups document 12
    assert df["Real_Document ID"].fillna("-").tolist() == ["1", "-", "1", "3"]


def test_where_values_match_numeric_columns(real_pd):
    where_data = _function("charts_util.py", "where_data", {"pd": real_pd})
    df = real_pd.DataFrame({"Document ID": [1, 2, 3], "x": ["a", "b", "c"]})
    assert where_data(df, where_column={"Document ID": ["1", "3"]})["x"].tolist() == ["a", "c"]
    aggregate = _function("charts_util.py", "process_and_aggregate_data", {"pd": real_pd})
    df = real_pd.DataFrame({"Document ID": [1, 1, 2], "Sentiment label": ["pos", "neg", "pos"]})
    pivot = aggregate(
        df, where_column={"Document ID": ["1"]}, groupby_column="Document ID", select_column="Sentiment label"
    )
    assert pivot.to_dict() == {1: {"neg": 1, "pos": 1}}


def test_a_field_without_search_values_filters_nothing(real_pd):
    where_data = _function("charts_util.py", "where_data", {"pd": real_pd})
    df = real_pd.DataFrame({"Document ID": [1, 2]})
    assert len(where_data(df, where_column={"Document ID": []})) == 2


@pytest.mark.parametrize(
    "value, expected",
    [("135, 207, 236", (135, 207, 236)), ("135 207 236", (135, 207, 236)), ((0, 0, 255), (0, 0, 255))],
)
def test_parse_rgb_reads_typed_and_picked_colours(value, expected):
    """The colormap colours were eval()'d: a colour picked from the palette ("135 207 236") fell back to the default."""
    assert _function("charts_util.py", "parse_rgb", {"re": re})(value) == expected


@pytest.mark.parametrize("value", ["", "red", "1, 2", "300, 0, 0", "__import__('os')"])
def test_parse_rgb_rejects_what_is_not_a_colour(value):
    with pytest.raises(ValueError):
        _function("charts_util.py", "parse_rgb", {"re": re})(value)


# ---- An empty table reaches the chart code (empty word-class lists, a tool that found nothing) --------


def _visualize_chart_namespace(pd):
    io_csv = MagicMock()
    io_csv.get_csvfile_headers_pandas.side_effect = lambda path: (
        list(pd.read_csv(path, nrows=0).columns) if os.path.getsize(path) else []
    )
    return {
        "pd": pd,
        "csv_words_util": _csv_words_util(),
        "os": os,
        "IO_csv_util": io_csv,
        "IO_user_interface_util": MagicMock(),
        "progress_window_util": MagicMock(current=lambda: None),
        "time": __import__("time"),
        "GUI_util": MagicMock(),
        "run_all": MagicMock(return_value=["chart.xlsx"]),
    }


@pytest.mark.parametrize("content", ["", "Document ID,Document,Verb\n"])
def test_visualize_chart_on_an_empty_table_charts_nothing(real_pd, tmp_path, content):
    """A file with no rows (or nothing at all) returns no charts and never reaches run_all."""
    csv = tmp_path / "NLP_empty.csv"
    csv.write_text(content, encoding="utf-8")
    ns = _visualize_chart_namespace(real_pd)
    visualize_chart = _function("charts_util.py", "visualize_chart", ns)
    out = visualize_chart(
        "Excel", "", str(csv), str(tmp_path), [], ["Verb"], "Verbs", True, [], "verbs", "", ["Document"], [], "Verbs"
    )
    assert out == []
    ns["run_all"].assert_not_called()
    assert ns["IO_user_interface_util"].timed_alert.called == (content == "")


# ---- charts that could not be made are reported, not only printed --------------------------------------------


def test_every_chart_warning_is_also_reported():
    """In _auto_chart_cross_complex each "WARNING: <chart>" printed to the console is followed by failed.append, so
    the wrapper's window lists it; and the wrapper reports what was collected."""
    src = open(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "charts_util.py"),
        encoding="utf-8",
    ).read()
    tree = ast.parse(src)
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    inner = funcs["_auto_chart_cross_complex"]
    warned = appended = 0
    for node in ast.walk(inner):
        if isinstance(node, ast.ExceptHandler):
            texts = [ast.unparse(s) for s in node.body]
            if any("WARNING:" in t and t.startswith("print(") for t in texts):
                warned += 1
                appended += any(t.startswith("failed.append(") for t in texts)
    assert warned >= 5
    assert appended == warned
    assert "report_not_produced" in ast.unparse(funcs["auto_chart_cross_complex"])


# --- Excel/Plotly charts: run_numeric called visualize_chart with run_all's keywords (TypeError on RUN) ---------


def test_x_y_column_pairs_pairs_the_X_axis_with_each_Y_axis():
    pairs = _function("charts_util.py", "x_y_column_pairs", {})
    headers = ["Document ID", "Document", "Sentence ID", "Sentiment score", "Compound"]
    assert pairs(headers, "Sentence ID", ["Sentiment score", "Compound"]) == [[2, 3], [2, 4]]


def test_x_y_column_pairs_skips_a_field_the_file_does_not_have():
    pairs = _function("charts_util.py", "x_y_column_pairs", {})
    assert pairs(["Date", "Score"], "Date", ["Score", "Gone"]) == [[0, 1]]
    assert pairs(["Date", "Score"], "Gone", ["Score"]) == []


def _run_excel_chart(X_axis="Sentence ID", Y_axes=("Sentiment score",)):
    real_run_all = _function("charts_util.py", "run_all", {})
    real_pairs = _function("charts_util.py", "x_y_column_pairs", {})
    charts_util = MagicMock()
    charts_util.run_all = create_autospec(real_run_all, return_value=["/out/chart.xlsx"])
    charts_util.x_y_column_pairs = real_pairs
    io_csv = MagicMock()
    io_csv.get_csvfile_headers_pandas.return_value = ["Document ID", "Sentence ID", "Sentiment score", "Compound"]
    gui_util = MagicMock()
    gui_util.charts_package_options_widget.get.return_value = "Excel"
    gui_util.data_transformation_options_widget.get.return_value = "No transformation"
    mb = MagicMock()
    namespace = {
        "os": os,
        "mb": mb,
        "charts_util": charts_util,
        "IO_files_util": MagicMock(),
        "IO_csv_util": io_csv,
        "GUI_util": gui_util,
    }
    run_numeric = _function("data_visualization_main.py", "run_numeric", namespace)
    run_numeric(
        "/corpus/NLP_VADER.csv", "/out", False, "Excel/Plotly charts", Y_axes[0] if Y_axes else "", X_axis,
        list(Y_axes), "", 0, "", "", "", "", "", "", "", "all", "",
    )  # fmt: skip
    return charts_util.run_all, mb


def test_excel_plotly_chart_runs_run_all_with_the_columns_chosen():
    run_all, mb = _run_excel_chart(Y_axes=("Sentiment score", "Compound"))
    assert mb.showwarning.call_count == 0
    assert run_all.call_count == 1
    call = run_all.call_args
    assert call.args[0] == [[1, 2], [1, 3]]  # Sentence ID against each Y-axis
    assert call.args[1] == "/corpus/NLP_VADER.csv"
    assert call.kwargs["chartPackage"] == "Excel"
    assert call.kwargs["count_var"] == 0  # the values themselves, not their frequencies
    assert call.kwargs["csv_field_Y_axis_list"] == ["Sentiment score", "Compound"]
    assert call.kwargs["X_axis_var"] == "Sentence ID"


def test_excel_plotly_chart_without_an_X_axis_warns_instead_of_running():
    run_all, mb = _run_excel_chart(X_axis="")
    assert run_all.call_count == 0
    assert mb.showwarning.call_count == 1


def test_the_tables_by_document_of_this_run_are_found(tmp_path):
    """#1566: the long by-document table, its chart's table and its statistics by document get the Document ID and
    the links; tables of an earlier run and other tables are left alone."""
    import time as _time

    tables_by_document = _function("charts_util.py", "tables_by_document", {"os": os})
    old = tmp_path / "NLP_byDoc_freq_old.csv"
    old.write_text("x")
    os.utime(old, (1, 1))
    since = _time.time() - 1
    for name in ("NLP_byDoc_freq_x.csv", "NLP_byDoc_freq_x_chart.csv", "NLP_byDoc_freq_x_POS_group_stats.csv", "a.csv"):
        (tmp_path / name).write_text("x")
    found = [os.path.basename(p) for p in tables_by_document(str(tmp_path), since)]
    assert found == ["NLP_byDoc_freq_x.csv", "NLP_byDoc_freq_x_POS_group_stats.csv", "NLP_byDoc_freq_x_chart.csv"]
