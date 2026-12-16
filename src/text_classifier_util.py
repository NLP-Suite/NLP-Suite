"""A text classifier: label some documents, train on them, check how well it does, and label the rest (#946, #737).

Input: a csv with a Document column (the file names or hyperlinks the NLP Suite writes, or the text itself in a
Text column) and a label column (default "Label"). Rows with a label are the training documents; rows without
one are labeled by the classifier.

Model: logistic regression with balanced class weights (scikit-learn) on one of two kinds of features.
TFIDF (the default): word and two-word features (stopwords of the corpus language removed, stopwords_util); its
top words say what the classifier learned. EMBEDDINGS: each document's sentence embedding (the model of the
Parser & language setup's "Embedding model", else bge-small-en-v1.5), which knows that "goalkeeper" and "striker"
are about the same thing even when the labeled documents never use both, so it usually needs fewer labeled
documents; but it has no words to show. A long document is embedded in windows of WINDOW_WORDS words, averaged,
because the models read only the first few hundred word pieces. How well it does is measured by stratified k-fold cross
validation on the labeled documents (k = 5, fewer when a label has fewer than 5 documents): each labeled document
is predicted by a model that did not see it, and those predictions give each label's precision, recall and F1 and
the confusion matrix. The model trained on all labeled documents then labels the rest, with the probability of its
choice. With TF-IDF, for each label, the words that weigh most for it (the largest coefficients) say what the
classifier learned, which is what a student can check against their own reading.

Outputs: predictions (every document: its label, the cross-validated or predicted label, the probability, which
set it is in), the report (precision, recall, F1, documents per label, plus accuracy), the confusion matrix and
(TF-IDF only) the top words. Tested in tests/test_text_classifier_util.py (the model parts need scikit-learn).
"""

import csv
import os

import csv_hyperlink_util

LABELED, PREDICTED = "labeled (cross-validated)", "unlabeled (predicted)"
PREDICTIONS_HEADER = ["Document ID", "Document", "Label", "Predicted label", "Probability", "Set"]
REPORT_HEADER = ["Label", "Precision", "Recall", "F1", "Documents"]
TOP_WORDS = 15
TFIDF, EMBEDDINGS = "tfidf", "embeddings"
WINDOW_WORDS = 150  # all-MiniLM-L6-v2 reads 256 word pieces, bge-small 512; 150 words stay under both


def read_documents(csv_path, label_column="Label", document_column="Document", text_column="Text", base_dir=""):
    """[(document, text, label)] from the csv; label "" for the documents to classify. A Document is read from
    its file (hyperlinks undressed; a relative path from base_dir, or from the csv's folder); a Text
    column, when there is one, is used as is."""
    with open(csv_path, encoding="utf-8", errors="ignore", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("the csv file has no rows")
    if label_column not in rows[0]:
        raise ValueError(f'the csv file has no "{label_column}" column')
    if text_column not in rows[0] and document_column not in rows[0]:
        raise ValueError(f'the csv file needs a "{document_column}" or a "{text_column}" column')
    docs = []
    bases = [d for d in (base_dir, os.path.dirname(os.path.abspath(csv_path))) if d]
    for row in rows:
        label = (row.get(label_column) or "").strip()
        document = (row.get(document_column) or "").strip()
        if text_column in row and (row.get(text_column) or "").strip():
            text = row[text_column]
        else:
            path = csv_hyperlink_util.undress(document)
            if not os.path.isabs(path):
                here = [os.path.join(d, path) for d in bases if os.path.isfile(os.path.join(d, path))]
                path = here[0] if here else os.path.join(bases[0], path)
            try:
                with open(path, encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            except OSError as e:
                raise ValueError(f"cannot read the document {document}: {e.strerror}") from e
        docs.append((document, text, label))
    return docs


def check_labels(labels):
    """The labels' document counts; ValueError when there is nothing a classifier can learn from."""
    counts = {}
    for label in labels:
        counts[label] = counts.get(label, 0) + 1
    if len(counts) < 2:
        raise ValueError("label documents with at least two different labels")
    too_few = sorted(label for label, n in counts.items() if n < 2)
    if too_few:
        raise ValueError("each label needs at least two labeled documents: " + ", ".join(too_few))
    return counts


def folds(counts, wanted=5):
    """k for stratified cross validation: 5, or the size of the smallest label when smaller (at least 2)."""
    return max(2, min(wanted, *counts.values()))


def report_rows(labels, true, predicted):
    """Precision, recall, F1 and documents per label, then an accuracy row; values rounded to 3 places."""
    rows = []
    for label in labels:
        tp = sum(1 for t, p in zip(true, predicted, strict=True) if t == label and p == label)
        n_pred = sum(1 for p in predicted if p == label)
        n_true = sum(1 for t in true if t == label)
        precision = tp / n_pred if n_pred else 0.0
        recall = tp / n_true if n_true else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        rows.append([label, round(precision, 3), round(recall, 3), round(f1, 3), n_true])
    accuracy = sum(1 for t, p in zip(true, predicted, strict=True) if t == p) / len(true)
    rows.append(["(accuracy)", "", "", round(accuracy, 3), len(true)])
    return rows


def confusion_rows(labels, true, predicted):
    """A row per true label: how many of its documents were predicted as each label."""
    return [
        [t] + [sum(1 for a, b in zip(true, predicted, strict=True) if a == t and b == p) for p in labels]
        for t in labels
    ]


def write_template(input_dir, output_dir, base="NLP_text_classifier_labels"):
    """A csv listing the corpus's .txt files with an empty Label column, for the user to fill in."""
    names = sorted(f for f in os.listdir(input_dir) if f.lower().endswith(".txt"))
    path = os.path.join(output_dir, base + ".csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Document", "Label"])
        writer.writerows([os.path.join(input_dir, n), ""] for n in names)
    return path


def run(labels_csv, output_dir, input_dir="", stop_words=(), features=TFIDF):
    """read, classify, write: the output paths (four with TF-IDF, three with embeddings)."""
    docs = read_documents(labels_csv, base_dir=input_dir)
    return write(classify(docs, stop_words, features=features), docs, output_dir)


def word_windows(text, size=WINDOW_WORDS):
    """The text in pieces of size words (at least one piece)."""
    words = text.split()
    return [" ".join(words[i : i + size]) for i in range(0, len(words), size)] or [""]


def embed_documents(texts, encode=None):
    """One vector per text: the mean of its windows' normalized embeddings, all windows encoded in one call.
    encode(list of strings) -> vectors; None loads the setup's embedding model (embedding_model_util)."""
    import numpy as np

    if encode is None:
        from sentence_transformers import SentenceTransformer

        import embedding_model_util
        import IO_internet_util

        model_id = embedding_model_util.model_for("text classifier")
        # downloaded the first time behind a window
        model = IO_internet_util.load_model(
            "Text classifier",
            lambda: SentenceTransformer(model_id),
            'the embedding model "' + model_id + '"',
            repo_ids=[model_id],
        )
        if model is None:
            raise ValueError("the embedding model " + model_id + " is not available.")

        def encode(windows):
            return model.encode(windows, normalize_embeddings=True, show_progress_bar=len(windows) > 50)

    windows = [word_windows(t) for t in texts]
    vectors = np.asarray(encode([w for ws in windows for w in ws]), dtype=float)
    out, start = [], 0
    for ws in windows:
        out.append(vectors[start : start + len(ws)].mean(axis=0))
        start += len(ws)
    return np.vstack(out)


def _pipeline(stop_words):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline

    return make_pipeline(
        TfidfVectorizer(sublinear_tf=True, ngram_range=(1, 2), min_df=1, stop_words=sorted(stop_words) or None),
        LogisticRegression(max_iter=2000, class_weight="balanced"),
    )


def classify(docs, stop_words=(), random_state=0, features=TFIDF, encode=None):
    """Train, cross-validate and predict. Returns a dict: labels, cv (predicted label per labeled document),
    predictions [(index, label, probability)] for the unlabeled ones, top_words {label: [(word, weight)]} (empty
    with embeddings). encode: see embed_documents."""
    from sklearn.model_selection import StratifiedKFold, cross_val_predict

    labeled = [i for i, d in enumerate(docs) if d[2]]
    unlabeled = [i for i, d in enumerate(docs) if not d[2]]
    y = [docs[i][2] for i in labeled]
    counts = check_labels(y)  # before the embedding model is loaded
    labels = sorted(counts)
    if features == EMBEDDINGS:
        from sklearn.linear_model import LogisticRegression

        vectors = embed_documents([d[1] for d in docs], encode)
        X, X_rest = vectors[labeled], vectors[unlabeled]

        def make():
            return LogisticRegression(max_iter=2000, class_weight="balanced")
    else:
        X, X_rest = [docs[i][1] for i in labeled], [docs[i][1] for i in unlabeled]

        def make():
            return _pipeline(stop_words)

    cv = StratifiedKFold(n_splits=folds(counts), shuffle=True, random_state=random_state)
    cv_pred = list(cross_val_predict(make(), X, y, cv=cv))

    model = make().fit(X, y)
    predictions = []
    if unlabeled:
        proba = model.predict_proba(X_rest)
        classes = list(model.classes_)
        for i, p in zip(unlabeled, proba, strict=True):
            best = max(range(len(classes)), key=lambda k: p[k])
            predictions.append((i, classes[best], round(float(p[best]), 3)))

    top_words = {}
    if features == EMBEDDINGS:  # dimensions of a vector, not words: nothing to show
        return {
            "labels": labels,
            "labeled": labeled,
            "cv": cv_pred,
            "predictions": predictions,
            "top_words": {},
            "y": y,
        }
    vectorizer, regression = model.steps[0][1], model.steps[1][1]
    vocabulary = vectorizer.get_feature_names_out()
    classes = list(regression.classes_)
    for k, label in enumerate(classes):
        # two labels: one coefficient row, positive for the second class
        coef = regression.coef_[0] * (1 if k == 1 else -1) if len(classes) == 2 else regression.coef_[k]
        order = sorted(range(len(vocabulary)), key=lambda j: -coef[j])[:TOP_WORDS]
        top_words[label] = [(str(vocabulary[j]), round(float(coef[j]), 3)) for j in order]
    return {
        "labels": labels,
        "labeled": labeled,
        "cv": cv_pred,
        "predictions": predictions,
        "top_words": top_words,
        "y": y,
    }


def write(result, docs, output_dir, base="NLP_text_classifier"):
    """The tables (no top words with embeddings); returns their paths."""
    rows = []
    for i, pred in zip(result["labeled"], result["cv"], strict=True):
        rows.append([i + 1, docs[i][0], docs[i][2], pred, "", LABELED])
    for i, label, p in result["predictions"]:
        rows.append([i + 1, docs[i][0], "", label, p, PREDICTED])
    rows.sort(key=lambda r: r[0])
    labels = result["labels"]
    tables = {
        "_predictions.csv": (PREDICTIONS_HEADER, rows),
        "_report.csv": (REPORT_HEADER, report_rows(labels, result["y"], result["cv"])),
        "_confusion_matrix.csv": (
            ["True label \\ predicted"] + labels,
            confusion_rows(labels, result["y"], result["cv"]),
        ),
        "_top_words.csv": (
            ["Label", "Rank", "Word", "Weight"],
            [[label, r, w, c] for label in labels for r, (w, c) in enumerate(result["top_words"].get(label, []), 1)],
        ),
    }
    paths = []
    if not result["top_words"]:
        del tables["_top_words.csv"]
    for suffix, (header, table) in tables.items():
        path = os.path.join(output_dir, base + suffix)
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(table)
        paths.append(path)
    return paths


def report_label_rows(report_csv, max_label=30):
    """The report's rows for the labels (header first), without the accuracy row, which has no precision or recall;
    for a chart, labels longer than max_label characters are shortened with an ellipsis (unless two would then read
    the same), or a few long labels squeeze the bars into a strip."""
    with open(report_csv, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    body = [r for r in rows[1:] if r and r[0] != "(accuracy)"]
    short = [r[0] if len(r[0]) <= max_label else r[0][: max_label - 1] + "\u2026" for r in body]
    if len(set(short)) == len(short):
        body = [[s] + r[1:] for s, r in zip(short, body, strict=True)]
    return rows[:1] + body


def charts(paths, output_dir, chart_package, data_transformation):
    """Two charts from the tables run wrote (#1834): a bar chart of precision, recall and F1 for each label (in the
    chart package chosen) and the confusion matrix as a heat map (true label by predicted label; Plotly, the only
    package here with heat maps, a png when the static package is chosen). Returns the chart paths."""
    import tempfile

    import charts_util

    report = next(p for p in paths if p.endswith("_report.csv"))
    confusion = next(p for p in paths if p.endswith("_confusion_matrix.csv"))
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        # the bar chart reads every row of its csv: a copy of the report without the accuracy row, under the
        # report's name, so that the chart is named after it
        labels_only = os.path.join(tmp, os.path.basename(report))
        with open(labels_only, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(report_label_rows(report))
        bar = charts_util.run_all(
            [[0, 1], [0, 2], [0, 3]],
            labels_only,
            output_dir,
            "",
            chart_package,
            data_transformation,
            ["bar"],
            "Precision, recall and F1 by label",
            "Label",
            column_yAxis_label_var="Score (0 to 1)",
            series_label_list=["Precision", "Recall", "F1"],
        )
    if bar:
        out.extend(bar if isinstance(bar, list) else [bar])
    heat = charts_util.matrix_heatmap(
        confusion,
        output_dir,
        "Confusion matrix: which labels the classifier mixes up",
        "Predicted label",
        "True label",
        static="static" in str(chart_package).lower(),
    )
    if heat:
        out.append(heat)
    return out
