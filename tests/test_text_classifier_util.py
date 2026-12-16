"""#946, #737: label some documents, cross-validate a TF-IDF + logistic regression classifier, label the rest."""

import csv
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import text_classifier_util as tc  # noqa: E402

SPORT = ["The team won the match in the last minute", "A late goal gave the club the title", "The striker scored twice in the final",
         "Fans cheered as the team lifted the cup", "The coach praised the defence after the win", "The match ended with a penalty goal"]  # fmt: skip
FOOD = ["Stir the onions and garlic in butter", "Bake the bread until the crust is golden", "Season the soup with salt and pepper",
        "Simmer the sauce and add fresh basil", "Whisk the eggs with sugar and flour", "Roast the vegetables with olive oil"]  # fmt: skip


def _csv(tmp_path, rows, header=("Document", "Label")):
    path = tmp_path / "labels.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([list(header)] + rows)
    return str(path)


def test_documents_from_files_and_hyperlinks(tmp_path):
    (tmp_path / "a.txt").write_text("goal", encoding="utf-8")
    (tmp_path / "b.txt").write_text("soup", encoding="utf-8")
    path = _csv(tmp_path, [['=HYPERLINK("' + str(tmp_path / "a.txt") + '")', "sport"], ["b.txt", ""]])
    assert tc.read_documents(path) == [
        ('=HYPERLINK("' + str(tmp_path / "a.txt") + '")', "goal", "sport"),
        ("b.txt", "soup", ""),
    ]


def test_label_checks():
    assert tc.check_labels(["a", "b", "a", "b"]) == {"a": 2, "b": 2}
    with pytest.raises(ValueError, match="two different labels"):
        tc.check_labels(["a", "a"])
    with pytest.raises(ValueError, match="at least two labeled documents: b"):
        tc.check_labels(["a", "a", "b"])
    assert tc.folds({"a": 10, "b": 3}) == 3 and tc.folds({"a": 10, "b": 10}) == 5


def test_report_and_confusion():
    true, pred = ["a", "a", "b", "b"], ["a", "b", "b", "b"]
    assert tc.report_rows(["a", "b"], true, pred) == [
        ["a", 1.0, 0.5, 0.667, 2],
        ["b", 0.667, 1.0, 0.8, 2],
        ["(accuracy)", "", "", 0.75, 4],
    ]
    assert tc.confusion_rows(["a", "b"], true, pred) == [["a", 1, 1], ["b", 0, 2]]


_MODEL_CHECK = """
import csv, sys
sys.path.insert(0, sys.argv[1])
import text_classifier_util as tc
docs = [(t, t, label) for t, label in csv.reader(open(sys.argv[2], encoding="utf-8"))]
result = tc.classify(docs)
assert [label for _, label, _ in result["predictions"]] == ["sport", "food"], result["predictions"]
assert sum(1 for t, p in zip(result["y"], result["cv"]) if t == p) >= 9, result["cv"]
assert "match" in [w for w, _ in result["top_words"]["sport"]], result["top_words"]
paths = tc.write(result, docs, sys.argv[3])
rows = list(csv.reader(open(paths[0], encoding="utf-8")))
assert rows[0] == tc.PREDICTIONS_HEADER and rows[-1][3] == "food" and rows[-1][5] == tc.PREDICTED, rows[-1]
"""


def test_classifier_learns_two_topics(tmp_path):
    # in its own process: conftest stubs numpy, and scikit-learn's compiled modules cannot be loaded twice
    import subprocess

    rows = [[s, "sport"] for s in SPORT] + [[s, "food"] for s in FOOD]
    rows += [["The goalkeeper saved a penalty in the match", ""], ["Chop the garlic and fry it in oil", ""]]
    data = tmp_path / "docs.csv"
    with open(data, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows)
    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
    done = subprocess.run(
        [sys.executable, "-c", _MODEL_CHECK, src, str(data), str(tmp_path)], capture_output=True, text=True
    )
    if "No module named" in done.stderr and "sklearn" in done.stderr:
        pytest.skip("scikit-learn is not installed")
    assert done.returncode == 0, done.stderr[-2000:]


def test_long_documents_are_embedded_in_windows():
    """Sentence-embedding models read a few hundred word pieces (all-MiniLM-L6-v2: 256) and drop the rest, so a
    document is embedded in windows of WINDOW_WORDS words and the windows' vectors averaged."""
    text = " ".join(f"w{i}" for i in range(2 * tc.WINDOW_WORDS + 5))
    windows = tc.word_windows(text)
    assert [len(w.split()) for w in windows] == [tc.WINDOW_WORDS, tc.WINDOW_WORDS, 5]
    assert " ".join(windows) == text
    assert tc.word_windows("") == [""]


_EMBEDDING_CHECK = """
import csv, sys
sys.path.insert(0, sys.argv[1])
import text_classifier_util as tc
SPORT, FOOD = {"match", "goal", "team", "scored", "cup", "win", "penalty", "club", "goalkeeper", "striker"}, \\
    {"garlic", "bread", "soup", "sauce", "eggs", "vegetables", "onions", "oil", "butter", "basil"}
seen = []
def encode(windows):  # stands in for the model: how many sport and food words each window has
    seen.append(len(windows))
    return [[sum(w.lower() in SPORT for w in t.split()), sum(w.lower() in FOOD for w in t.split()), 1.0] for t in windows]
docs = [(t, t, label) for t, label in csv.reader(open(sys.argv[2], encoding="utf-8"))]
result = tc.classify(docs, features=tc.EMBEDDINGS, encode=encode)
assert seen == [len(docs)], seen  # one call, every document
assert [label for _, label, _ in result["predictions"]] == ["sport", "food"], result["predictions"]
assert sum(1 for t, p in zip(result["y"], result["cv"]) if t == p) >= 10, result["cv"]
assert result["top_words"] == {}
paths = tc.write(result, docs, sys.argv[3])
assert [p.rsplit("_", 1)[-1] for p in paths] == ["predictions.csv", "report.csv", "matrix.csv"], paths
"""


def test_classifier_on_embeddings(tmp_path):
    import subprocess

    rows = [[s, "sport"] for s in SPORT] + [[s, "food"] for s in FOOD]
    rows += [["The goalkeeper saved a penalty in the match", ""], ["Chop the garlic and fry it in oil", ""]]
    data = tmp_path / "docs.csv"
    with open(data, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows)
    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
    done = subprocess.run(
        [sys.executable, "-c", _EMBEDDING_CHECK, src, str(data), str(tmp_path)], capture_output=True, text=True
    )
    if "No module named" in done.stderr and "sklearn" in done.stderr:
        pytest.skip("scikit-learn is not installed")
    assert done.returncode == 0, done.stderr[-2000:]


def _report(tmp_path, rows):
    path = tmp_path / "NLP_text_classifier_report.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([tc.REPORT_HEADER] + rows + [["(accuracy)", "", "", 0.9, 10]])
    return str(path)


def test_the_bar_chart_has_the_labels_not_the_accuracy(tmp_path):
    # #1834: the accuracy row has no precision or recall; a bar chart of it would show an F1 that is not one
    rows = tc.report_label_rows(_report(tmp_path, [["sport", 1.0, 0.8, 0.889, 5], ["food", 0.8, 1.0, 0.889, 5]]))
    assert rows == [tc.REPORT_HEADER, ["sport", "1.0", "0.8", "0.889", "5"], ["food", "0.8", "1.0", "0.889", "5"]]


def test_long_labels_are_shortened_for_the_chart_unless_two_would_read_the_same(tmp_path):
    long = "letters, diaries and memoirs of travellers in Italy"
    rows = tc.report_label_rows(_report(tmp_path, [[long, 1, 1, 1, 2], ["sport", 1, 1, 1, 2]]))
    assert rows[1][0] == long[:29] + "…" and len(rows[1][0]) == 30
    assert rows[2][0] == "sport"
    same_start = [[long + " (north)", 1, 1, 1, 2], [long + " (south)", 1, 1, 1, 2]]
    rows = tc.report_label_rows(_report(tmp_path, same_start))
    assert [r[0] for r in rows[1:]] == [long + " (north)", long + " (south)"]


def test_charts_draws_the_scores_and_the_confusion_matrix(tmp_path, monkeypatch):
    import charts_util  # conftest's stub

    seen = {}

    def run_all(*args, **kw):
        columns, inputFilename, outputDir, _label, package = args[:5]
        with open(inputFilename, encoding="utf-8") as f:
            seen["bar"] = (columns, list(csv.reader(f)), outputDir, package, kw["series_label_list"])
        return os.path.join(outputDir, "bar.xlsx")

    def matrix_heatmap(*args, static=False):
        inputFilename, outputDir, _title, x, y = args
        seen["heat"] = (os.path.basename(inputFilename), x, y, static)
        return os.path.join(outputDir, "heat.png" if static else "heat.html")

    monkeypatch.setattr(charts_util, "run_all", run_all, raising=False)
    monkeypatch.setattr(charts_util, "matrix_heatmap", matrix_heatmap, raising=False)
    report = _report(tmp_path, [["sport", 1.0, 0.8, 0.889, 5]])
    confusion = str(tmp_path / "NLP_text_classifier_confusion_matrix.csv")
    paths = [str(tmp_path / "NLP_text_classifier_predictions.csv"), report, confusion]
    out = tc.charts(paths, str(tmp_path), "Plotly (static)", "No transformation")
    assert out == [str(tmp_path / "bar.xlsx"), str(tmp_path / "heat.png")]
    columns, rows, outputDir, package, series = seen["bar"]
    assert columns == [[0, 1], [0, 2], [0, 3]] and series == ["Precision", "Recall", "F1"]
    assert rows[-1][0] == "sport" and outputDir == str(tmp_path) and package == "Plotly (static)"
    assert seen["heat"] == ("NLP_text_classifier_confusion_matrix.csv", "Predicted label", "True label", True)
    assert os.listdir(tmp_path) == ["NLP_text_classifier_report.csv"]  # the copy for the chart is not left behind
