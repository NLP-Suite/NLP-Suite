import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "word2vec_main.py", ["os", "tkinter", "gensim", "stanza", "plotly"]
    )
    == False
):
    sys.exit(0)


import itertools
import math
import time
import tkinter.messagebox as mb

import numpy as np
from numpy.linalg import norm
import pandas as pd

import csv_words_util
import IO_files_util


def _cosine_sim_vectors(vec_a, vec_b):
    """Cosine similarity between two numeric vectors."""
    a = np.array(vec_a, dtype=float)
    b = np.array(vec_b, dtype=float)
    denom = norm(a) * norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def _compute_similarity(word_a, word_b, word_vectors, result_df, BERT):
    """Compute cosine similarity between two words.

    For Gensim: uses word_vectors.similarity() (embedding-based).
    For BERT: looks up embedding vectors from result_df and computes cosine similarity directly.
    """
    if not BERT:
        return word_vectors.similarity(str(word_a), str(word_b))
    else:
        rows_a = result_df.loc[result_df["Word"] == word_a, "Vector"]
        rows_b = result_df.loc[result_df["Word"] == word_b, "Vector"]
        if rows_a.empty or rows_b.empty:
            raise KeyError(f"Word not found: {word_a} or {word_b}")
        vec_a = rows_a.iloc[0]
        vec_b = rows_b.iloc[0]
        return _cosine_sim_vectors(vec_a, vec_b)


def run_requirements_message(BERT_var, Gensim_var, WSI_var, compute_distances_var):
    """The warning to show on RUN when the selected options cannot run, or '' when they can.
    'Compute word distances' alone does nothing: the distances are computed from the word embeddings of BERT or
    Gensim, so one of them must be ticked (Roberto, 21 Oct 2026)."""
    if BERT_var or Gensim_var or WSI_var:
        return ""
    if compute_distances_var:
        return (
            "'Compute word distances' computes the distances between the word embeddings of BERT or Gensim, but "
            "neither is selected.\n\nPlease select BERT and/or Gensim (Word2Vec) and try again."
        )
    return (
        "No option has been selected.\n\nPlease select the Word2Vec package you wish to use (BERT and/or Gensim) "
        "and try again."
    )


def vocabulary_column(result_df):
    """The result_df column holding the form the model was trained on: 'Lemma' when lemmatized.

    With Lemmatize on, the Gensim vocabulary is lemmas while 'Word' holds surface forms, so looking up
    'Word' values ("models", "said") raised KeyError on every inflected form, and those pairs were
    silently skipped.
    """
    return "Lemma" if "Lemma" in result_df.columns else "Word"


def split_keywords(keywords_var, vocabulary):
    """(keywords in the model vocabulary, keywords not in it), from the comma-separated widget value."""
    keywords = []
    for k in keywords_var.split(","):
        k = k.strip()
        if k and k not in keywords:
            keywords.append(k)
    return [k for k in keywords if k in vocabulary], [k for k in keywords if k not in vocabulary]


def _four_charts(rows, value_col, larger_is_closer, inputFilename, inputDir, outputDir, label, filesToOpen):
    """The four views of word2vec_charts_util (histogram, closest pairs, clustered heatmap, nearest neighbours) in place of
    the old one-bar-per-pair charts (Roberto, 21 Oct 2026: "unreadable and pretty useless")."""
    import word2vec_charts_util

    triples = [(r["Word_1"], r["Word_2"], r[value_col]) for r in rows]
    name = lambda part, ext: IO_files_util.generate_output_file_name(
        inputFilename, inputDir, outputDir, ext, label + "_" + part
    )
    filesToOpen.extend(word2vec_charts_util.charts(triples, value_col, larger_is_closer, name))


def search_distance_table(df, keywords):
    """Pairs of a word-distance table (Word_1, Word_2, ..., one measure column) that contain any of the keywords,
    closest first: highest cosine similarity, or smallest Euclidean distance (#1535, #1536)."""
    if not {"Word_1", "Word_2"} <= set(df.columns):
        raise ValueError("not a word-distance file: it has no Word_1 and Word_2 columns")
    measure = [c for c in df.columns if c not in ("Word_1", "Word_2", "Word_1_2")][-1]
    keywords = set(keywords)
    found = df[df["Word_1"].isin(keywords) | df["Word_2"].isin(keywords)]
    return found.sort_values(measure, ascending="Euclidean" in measure, kind="stable")


def search_distance_file(distance_file, keywords_var, outputDir):
    """Search a previously computed distance csv (Word2Vec's "Select distance file") for the keywords; no Word2Vec
    run. Returns the output csv files."""
    keywords = [k.strip() for k in str(keywords_var).split(",") if k.strip()]
    if not keywords:
        mb.showwarning(
            title="No keywords",
            message="To search the selected distance file, enter the comma-separated keywords to look for.",
        )
        return []
    try:
        found = search_distance_table(
            csv_words_util.read_csv(distance_file, encoding="utf-8", on_bad_lines="skip"), keywords
        )
    except ValueError as e:
        mb.showwarning(
            title="Not a distance file",
            message="The selected file\n\n"
            + distance_file
            + "\n\nis not a Word2Vec word-distance file ("
            + str(e)
            + ").\n\nSelect a ..._Cos_Similarity.csv or ..._Euclidean_dist.csv file written by Word2Vec.",
        )
        return []
    if found.empty:
        mb.showwarning(
            title="No pairs found", message="No pair in the distance file contains " + ", ".join(keywords) + "."
        )
        return []
    outputFilename = IO_files_util.generate_output_file_name(
        distance_file, "", outputDir, ".csv", "Word2Vec_distance_search"
    )
    found.to_csv(outputFilename, encoding="utf-8", index=False)
    return [outputFilename]


def compute_word2vec_distances(
    inputFilename,
    inputDir,
    outputDir,
    chartPackage,
    dataTransformation,
    word_vectors,
    result_df,
    keywords_var,
    compute_distances_var,
    top_words_var,
    BERT=False,
):

    filesToOpen = []

    n_dim_Euclidean = compute_distances_var
    compute_cosine_similarity = True

    # compute only distances if inputFile is csv (re-run on previously saved vectors)
    if inputFilename.endswith("csv"):
        w2v_df = csv_words_util.read_csv(inputFilename, encoding="utf-8", on_bad_lines="skip")
        if "Vector" in w2v_df.columns:
            w2v_df["Vector"] = w2v_df["Vector"].astype(object)

            if keywords_var:
                keywords_list = [x.strip() for x in keywords_var.split(",")]
                rows = []
                for a, b in itertools.combinations(keywords_list, 2):
                    try:
                        if a in w2v_df["Word"].values and b in w2v_df["Word"].values:
                            A = w2v_df.loc[w2v_df["Word"] == a, "Vector"].values[0]
                            B = w2v_df.loc[w2v_df["Word"] == b, "Vector"].values[0]
                            A = list(map(float, " ".join(A.strip("][").split()).split()))
                            B = list(map(float, " ".join(B.strip("][").split()).split()))
                            sim_score = _cosine_sim_vectors(A, B)
                            rows.append({"Word_1": a, "Word_2": b, "Cosine similarity": sim_score})
                    except (KeyError, ValueError):
                        continue

                keyword_df = pd.DataFrame(rows)
                keyword_sim_outputFilename = IO_files_util.generate_output_file_name(
                    inputFilename, inputDir, outputDir, ".csv", f"Word2Vec_{len(keywords_list)}_Keywords_Cos_Similarity"
                )
                keyword_df.to_csv(keyword_sim_outputFilename, encoding="utf-8", index=False)
                filesToOpen.append(keyword_sim_outputFilename)
            else:
                mb.showerror(
                    title="Warning",
                    message='You have selected a vector csv file in input. This I/O option allows you to compute cosine similarity distances between selected keywords. But the "Keywords" widget is empty.\n\nPlease, enter comma-separated words in the "Keywords" widget at the bottom of this GUI and try again.',
                )
            return filesToOpen
        else:
            mb.showerror(
                title="csv file error",
                message="The selected csv file does NOT contain Vector column.\n\nPlease, select a different csv file and try again.",
            )

    # find top most-frequent words, in the form the model was trained on (lemmas when lemmatized)
    key_col = vocabulary_column(result_df)
    tmp_result = result_df[key_col].value_counts().index.tolist()[:top_words_var]
    tmp_result_df = result_df.loc[result_df[key_col].isin(tmp_result)]
    tmp_result_df = tmp_result_df.drop_duplicates(subset=[key_col], keep="first").reset_index(drop=True)

    # n-dimensional Euclidean distances
    if n_dim_Euclidean:
        print(
            f"\nStarted computing word distances between top {top_words_var} words at {time.asctime(time.localtime(time.time()))}"
        )

        dist_rows = []
        print(
            f"\nStarted computing n-dimensional Euclidean distance between top {top_words_var} words at {time.asctime(time.localtime(time.time()))}"
        )
        for i in range(len(tmp_result_df)):
            for j in range(i + 1, len(tmp_result_df)):
                w1 = tmp_result_df.iloc[i][key_col]
                w2 = tmp_result_df.iloc[j][key_col]
                v1 = tmp_result_df.iloc[i]["Vector"]
                v2 = tmp_result_df.iloc[j]["Vector"]
                dist_rows.append(
                    {
                        "Word_1": w1,
                        "Word_2": w2,
                        "Word_1_2": w1 + "_" + w2,
                        "n-dimensional Euclidean distance": euclidean_dist(v1, v2),
                    }
                )

        dist_df = pd.DataFrame(dist_rows)
        dist_outputFilename = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputDir, ".csv", "Word2Vec_top_" + str(top_words_var) + "_Euclidean_dist"
        )
        dist_df.to_csv(dist_outputFilename, encoding="utf-8", index=False)
        filesToOpen.append(dist_outputFilename)

        _four_charts(
            dist_rows,
            "n-dimensional Euclidean distance",
            False,
            inputFilename,
            inputDir,
            outputDir,
            "Word2Vec_top_" + str(top_words_var) + "_Euclidean_dist",
            filesToOpen,
        )

    # cosine similarity for top words
    if compute_cosine_similarity:
        cos_rows = []
        print(
            f"\nStarted computing cosine similarity between top {top_words_var} words at {time.asctime(time.localtime(time.time()))}"
        )

        for i in range(len(tmp_result_df)):
            for j in range(i + 1, len(tmp_result_df)):
                w1 = tmp_result_df.iloc[i][key_col]
                w2 = tmp_result_df.iloc[j][key_col]
                try:
                    sim_score = _compute_similarity(w1, w2, word_vectors, result_df, BERT)
                    cos_rows.append(
                        {"Word_1": w1, "Word_2": w2, "Word_1_2": w1 + "_" + w2, "Cosine similarity": sim_score}
                    )
                except KeyError:
                    continue

        cos_sim_df = pd.DataFrame(cos_rows)
        cos_sim_outputFilename = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputDir, ".csv", "Word2Vec_top_" + str(top_words_var) + "_Cos_Similarity"
        )
        cos_sim_df.to_csv(cos_sim_outputFilename, encoding="utf-8", index=False)
        filesToOpen.append(cos_sim_outputFilename)

        _four_charts(
            cos_rows,
            "Cosine similarity",
            True,
            inputFilename,
            inputDir,
            outputDir,
            "Word2Vec_top_" + str(top_words_var) + "_Cos_Similarity",
            filesToOpen,
        )

        # cosine similarity for selected keywords
        if keywords_var:
            vocabulary = set(result_df[key_col]) if BERT else word_vectors.key_to_index
            keywords_list, missing = split_keywords(keywords_var, vocabulary)
            if missing:
                mb.showwarning(
                    title="Keywords not in the vocabulary",
                    message="These keywords are not in the word embeddings vocabulary, so no similarity is computed for them:\n\n  "
                    + ", ".join(missing)
                    + '\n\nA word is left out when it is a stopword, occurs fewer times than "min_count", or (with Lemmatize on) is not in its dictionary form: enter "say", not "said".',
                )
            print(
                f"\nStarted computing cosine similarity between words for {len(keywords_list)} selected keywords at {time.asctime(time.localtime(time.time()))}"
            )
            kw_rows = []
            for a, b in itertools.combinations(keywords_list, 2):
                try:
                    sim_score = _compute_similarity(a, b, word_vectors, result_df, BERT)
                    kw_rows.append({"Word_1": a, "Word_2": b, "Word_1_2": a + "_" + b, "Cosine similarity": sim_score})
                except KeyError:
                    continue

            keyword_df = pd.DataFrame(kw_rows)
            keyword_sim_outputFilename = IO_files_util.generate_output_file_name(
                inputFilename, inputDir, outputDir, ".csv", f"Word2Vec_{len(keywords_list)}_Keywords_Cos_Similarity"
            )
            keyword_df.to_csv(keyword_sim_outputFilename, encoding="utf-8", index=False)
            filesToOpen.append(keyword_sim_outputFilename)

            _four_charts(
                kw_rows,
                "Cosine similarity",
                True,
                inputFilename,
                inputDir,
                outputDir,
                f"Word2Vec_{len(keywords_list)}_Keywords_Cos_Similarity",
                filesToOpen,
            )

    return filesToOpen


def euclidean_dist(x, y):
    return math.sqrt(sum((p1 - p2) ** 2 for p1, p2 in zip(x, y)))
