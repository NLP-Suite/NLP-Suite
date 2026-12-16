import codecs  # must be installed
import csv
import os
from tkinter import messagebox

import numpy as np
import pandas as pd  # Angel

import csv_words_util
import IO_csv_util  # Angel

"""
Name of variables should follow python notation: 
i.e. class names: CamelNotation, variable names: like_this

if possible have a look at google python coding guidelines: http://google.github.io/styleguide/pyguide.html
"""


def sentiment_vector(scores, window_size, vector_size):
    """A document's shape: vector_size averages of a window of window_size sentiment scores, one at the start of each
    of vector_size equal buckets of its sentences.

    The window starts on the first window_size scores and, from row window_size - 1 on, slides one row each row;
    each row whose index is a multiple of the bucket length (len(scores) // vector_size) takes the window's mean,
    until vector_size means are taken. Until 1.6.59 this ran over DataFrame.iterrows() with an iloc lookup per
    row, which costs far more than the arithmetic on a corpus of long documents; the result is the same
    (tests/test_shape_of_stories_vectorizer_util.py checks it against that loop)."""
    n = len(scores)
    rows_per_bucket = n // vector_size
    window = list(scores[:window_size])
    vector = []
    buckets_left = vector_size
    for i in range(n):
        if i >= window_size - 1 and i + 1 < n:
            window.append(scores[i + 1])
            del window[0]
        if i % rows_per_bucket == 0 and buckets_left > 0:
            buckets_left -= 1
            vector.append(sum(window) / len(window))  # only vector_size times
    return vector


class Vectorizer:
    def __init__(self, input_folder, window_size=5):
        self.data_folder = input_folder
        self.window_size = window_size
        self.narrative_file_paths = self.parse_input_data()
        self.sentiment_vector_size = 10
        self.doNotRepeat1 = False
        self.doNotRepeat2 = False
        self.doNotRepeat = False
        self.result = False
        self.min_doc_len, self.max_doc_len, self.avg_doc_len, self.doc_len = self.compute_min_max_doc_len()

        if self.window_size >= self.min_doc_len:
            self.window_size = self.min_doc_len - 1
        if self.sentiment_vector_size > self.min_doc_len:
            self.sentiment_vector_size = self.min_doc_len
        self.ideal_sent_v_size = int(self.avg_doc_len / self.window_size)
        if self.ideal_sent_v_size > self.sentiment_vector_size:
            self.ideal_sent_v_size = self.sentiment_vector_size

    def compute_min_max_doc_len(self):
        doclengths = []
        filesToDelete = []
        addedFiles = []

        for narrativeNum, narrativeFile in enumerate(self.narrative_file_paths):
            with codecs.open(narrativeFile, mode="r", encoding="utf-8", errors="ignore") as csv_file:
                reader = csv.DictReader(csv_file)
                readerList = list(reader)
                df = csv_words_util.read_csv(narrativeFile, encoding="utf-8", on_bad_lines="skip")  # ANGEL
                if len(readerList) == 0 or "Sentiment score" not in df.columns:
                    messagebox.showwarning(
                        title="No sentiment score",
                        message="The file "
                        + narrativeFile
                        + " has no sentiment score.\n\n"
                        + "It is left out of the analyses.",
                    )
                    filesToDelete.append(narrativeFile)
                    continue
                # ============== Angel ================= added additional checks for merged file
                elif "Document" in df.columns or "Document Name" in df.columns:  # a merged file
                    print(len(self.narrative_file_paths))
                    if "Document Name" in df.columns:  # sometimes "Document" sometimes "Document Name"
                        df["Document"] = df["Document Name"]
                    doc_ls = [y for y, x in df.groupby(df["Document"])]
                    splitted = [x for _, x in df.groupby(df["Document"])]
                    for index, sub_df in enumerate(splitted):
                        if len(sub_df) == 1:
                            if self.doNotRepeat1 == False:
                                messagebox.showwarning(
                                    title="Too few sentiment scores",
                                    message="The document "
                                    + doc_ls[index]
                                    + " only contains one sentiment score.\n\n"
                                    + "It is left out of the analyses.",
                                )
                                doNotRepeat1 = messagebox.askyesno(
                                    "Show again?",
                                    "Show this message for the other documents with one score? No leaves them out without asking.",
                                )
                                self.doNotRepeat1 = not (doNotRepeat1)
                            splitted.pop(index)
                            continue  # won't add to doclengths list
                        elif len(sub_df) < 10:
                            if self.doNotRepeat2 == False:
                                # TODO should export csv file with culprit files
                                self.result = messagebox.askyesno(
                                    "Too few sentiment scores",
                                    "Document "
                                    + doc_ls[index]
                                    + " has fewer than 10 sentiment scores.\n\n"
                                    + "It is short next to the others in the corpus and may skew the shapes of stories.\n\n"
                                    + "Leave it out of the analyses? Yes leaves it out; No keeps it.",
                                )
                                doNotRepeat2 = messagebox.askyesno(
                                    "Ask again?",
                                    "Ask again for the other short documents? No gives them the answer you just gave.",
                                )
                                self.doNotRepeat2 = not (doNotRepeat2)
                            if self.result:
                                splitted.pop(index)
                                continue
                        doclengths.append(len(sub_df))
                    re_merged = pd.concat(splitted, ignore_index=True)
                    addedFiles.append(
                        (str(IO_csv_util.undressFilenameForCSVHyperlink(narrativeFile))[:-4] + ".csv", re_merged)
                    )  # save to regenerate later
                    filesToDelete.append(narrativeFile)  # delete original merged file
                # ==============end of Angel ===============
                else:  # not a merged file
                    if len(readerList) == 1:
                        # IO_user_interface_util.timed_alert(GUI_util.window, 2000, 'Sentiment Analysis Score Error',
                        #                                    message="The file " + narrativeFile + " only contains one sentiment score.\n\n"
                        #                                            + "The file will be dropped from the analyses.")
                        if not self.doNotRepeat:
                            # TODO should export csv file with culprit files
                            messagebox.showwarning(
                                title="Too few sentiment scores",
                                message="The file "
                                + narrativeFile
                                + " only contains one sentiment score.\n\n"
                                + "It is left out of the analyses.",
                            )
                            self.doNotRepeat = messagebox.askyesno(
                                "Stop asking?",
                                "Stop showing this for the other files with one score? Yes leaves them out without asking.",
                            )
                        filesToDelete.append(narrativeFile)
                        continue
                    elif len(readerList) < 10:
                        if not self.doNotRepeat:
                            # TODO should export csv file with culprit files
                            self.result = messagebox.askyesno(
                                "Too few sentiment scores",
                                "The file "
                                + narrativeFile
                                + " has fewer than 10 sentiment scores.\n\n"
                                + "It is short next to the others in the corpus and may skew the shapes of stories.\n\n"
                                + "Leave it out of the analyses? Yes leaves it out; No keeps it.",
                            )
                            self.doNotRepeat = messagebox.askyesno(
                                "Stop asking?",
                                "Stop asking about the other short files? Yes gives them the answer you just gave.",
                            )
                        if self.result:
                            filesToDelete.append(narrativeFile)
                            continue
                    # elif len(readerList) > 75:
                    #     result = messagebox.askyesno("Sentiment Analysis Score Error", "The file " + narrativeFile +
                    #                                  " contains more than 75 sentiment scores.\n" +
                    #                                  "This text is too long compared to others. " +
                    #                                  "It might influence the analysis of shape of stories.\n" +
                    #                                  "Would you like to drop this file from the analyses?")
                    #     if result:
                    #         self.narrative_file_paths.remove(narrativeFile)
                    #         continue
                    doclengths.append(len(readerList))

        # Remove the files that did not match specified criteria
        for f in filesToDelete:
            self.narrative_file_paths.remove(f)
        for a in addedFiles:  # A
            a[1].to_csv(a[0], encoding="utf-8", index=False)  # A
            self.narrative_file_paths.append(a[0])  # A
        return min(doclengths), max(doclengths), np.mean(np.array(doclengths)), len(doclengths)

    def parse_input_data(self):

        if os.path.isfile(self.data_folder):
            narrative_fps = [self.data_folder]
        else:
            narrative_fps = [
                os.path.join(self.data_folder, f)
                for f in os.listdir(self.data_folder)
                if os.path.isfile(os.path.join(self.data_folder, f)) and not f.startswith(r".")
            ]
        return narrative_fps

    def vectorize(self):
        files_lengths = []
        narratives = []
        sentimentVectors = []
        file_list = []

        # =========================== Angel ====================================================
        scoresFile_list = {}
        # Create a list of input dataframes to standardize inputDir and inputFile
        with codecs.open(self.narrative_file_paths[0], mode="r", encoding="utf-8", errors="ignore") as nF1:
            merged_df = csv_words_util.read_csv(nF1, encoding="utf-8", on_bad_lines="skip")
        # Add sentimentscores Filenames as a column
        merged_df["scoresFilename"] = [self.narrative_file_paths[0]] * merged_df.shape[0]
        if (
            "Document" not in merged_df.columns and "Document Name" in merged_df.columns
        ):  # sometimes "Document" sometimes "Document Name"
            merged_df["Document"] = merged_df["Document Name"]
        if "Document" in merged_df:  # a merged file
            df_list = [x for _, x in merged_df.groupby(merged_df["Document ID"])]
        else:
            df_list = [merged_df]
            for narrativeNum, narrativeFile in enumerate(self.narrative_file_paths, start=1):
                if narrativeNum > 1:
                    with codecs.open(narrativeFile, mode="r", encoding="utf-8", errors="ignore") as narrativeFile1:
                        dfff = csv_words_util.read_csv(narrativeFile1, encoding="utf-8", on_bad_lines="skip")
                        dfff["scoresFilename"] = [narrativeFile] * dfff.shape[0]
                        if "Document" not in dfff.columns:  # sometimes "Document" sometimes "Document Name"
                            dfff["Document"] = dfff["Document Name"]
                        df_list.append(dfff)

        for df in df_list:
            if len(df) < self.sentiment_vector_size:
                continue
            df.reset_index(inplace=True)
            # ================================= End of Angel ===============================================
            files_lengths.append(len(df))
            scores = [float(score) for score in df["Sentiment score"].tolist()]
            sentimentVector = sentiment_vector(scores, self.window_size, self.sentiment_vector_size)
            sentimentVectors.append(sentimentVector)  # hold representative of each file
            file_list.append(df.iloc[0]["Document"])  # append document name
            scoresFile_list.update({str(df.iloc[0]["Document"]): str(df.iloc[0]["scoresFilename"])})  # ANGEL
        sentimentVectors = np.array(sentimentVectors)
        # print('Minumum number of sentences in a document: %d' % min(files_lengths))
        # print('shortest doc: %d' % np.argmin(np.array(files_lengths)))
        print(sentimentVectors)
        return sentimentVectors, file_list, scoresFile_list

    @staticmethod
    def compute_suggested_n_clusters(sentiment_vectors, expl_var_thr=0.9):
        n_features = len(sentiment_vectors[0])
        from sklearn.decomposition import PCA  # at RUN, not at import: the tests load this module without it

        pca = PCA(n_components=n_features)
        if len(sentiment_vectors) < n_features:
            messagebox.showwarning(
                title="Corpus too small",
                message="The selected corpus is too small for the data reduction algorithms, which need many files.\n\nSelect another corpus directory and try again.",
            )
            return None
        pca.fit(sentiment_vectors)
        expl_vars = -np.sort(-pca.explained_variance_ratio_)
        cumulative = 0
        for i in range(len(expl_vars)):
            cumulative += expl_vars[i]
            if cumulative >= expl_var_thr:
                return i
        print(n_features)
        return n_features


def test():
    sentiment_scores_folder = "C:\\Users\\angel\\NLP\\New_SAscores_folder"

    vectz = Vectorizer(sentiment_scores_folder)
    sentiment_vectors = vectz.vectorize()
    rec_n_clusters = vectz.compute_suggested_n_clusters(
        sentiment_vectors,
    )
    print("The recommended number of clusters is: %d" % rec_n_clusters)
    print("ok")


if __name__ == "__main__":
    # sentiment_scores_folder = sys.argv[1]
    test()
