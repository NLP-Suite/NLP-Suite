#!/usr/bin/env Python
"""
Created on Thu May 28 23:08:58 2020

@author: claude
"""

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "file_splitter_ByKeyword_conll", ["os", "tkinter", "stanza"]
    )
    == False
):
    sys.exit(0)

import csv
import itertools
import os

import CoNLL_util
from file_splitter_ByLength_util import name_safe
import IO_csv_util
from Stanza_functions_util import stanzaPipeLine, tokenize_stanza_text


def has_keyword(sentence, keyword, lemmatize):
    """Whether the keyword's words stand one after another in a sentence (CoNLL rows), as forms or, with lemmatize, as
    lemmas; case does not count."""

    def same(row, word):
        return word == row["Form"].lower() or (lemmatize and word == row["Lemma"].lower())

    return bool(keyword) and any(
        all(same(row, word) for row, word in zip(sentence[i:], keyword, strict=False))
        for i in range(len(sentence) - len(keyword) + 1)
    )


def sentence_text(sentence):
    return "".join(("" if row["DepRel"] == "punct" else " ") + row["Form"] for row in sentence).strip()


def run(inputCoNLL, outputPath, keyword, first_occurrence, lemmatize=True):
    """Split each document of a CoNLL table where a sentence has the keyword (at the first such sentence only, with
    first_occurrence): <document>_1.txt, _2.txt... in outputPath, and a csv of the sentences found. The columns are
    read by name (by number, they were off by one since Record ID was added)."""
    if not CoNLL_util.check_CoNLL(inputCoNLL):
        return
    kwtokens = [token.lower() for token in tokenize_stanza_text(stanzaPipeLine(keyword))]
    with open(inputCoNLL, encoding="utf-8-sig", errors="ignore", newline="") as f:
        table = list(csv.DictReader(f))

    found = []
    for (doc_id, document), rows in itertools.groupby(table, key=lambda row: (row["Document ID"], row["Document"])):
        document = IO_csv_util.undressFilenameForCSVHyperlink(document)
        name = os.path.basename(document).partition(".")[0]
        sentences = [list(group) for _, group in itertools.groupby(rows, key=lambda row: row["Sentence ID"])]
        parts = [[]]
        frequency = first_sentence = 0
        for number, sentence in enumerate(sentences, 1):
            text = sentence_text(sentence)
            if has_keyword(sentence, kwtokens, lemmatize):
                frequency += 1
                if frequency == 1:
                    first_sentence = number
                if frequency == 1 or not first_occurrence:
                    parts.append([])
                found.append([doc_id, document, keyword, text, first_sentence, number / len(sentences), frequency])
            parts[-1].append(text)
        for i, part in enumerate(parts, 1):
            with open(os.path.join(outputPath, f"{name}_{i}.txt"), "w", encoding="utf-8") as subfile:
                subfile.write(" ".join(part))

    with open(os.path.join(outputPath, name_safe(keyword) + ".csv"), "w", newline="", encoding="utf-8") as csvFile:
        writer = csv.writer(csvFile)
        writer.writerow(
            [
                "Document ID",
                "Document",
                "SEARCH_WORD",
                "SENTENCE",
                "Sentence ID of FIRST_OCCURRENCE",
                "RELATIVE_POSITION",
                "FREQUENCY of OCCURRENCE",
            ]
        )
        writer.writerows(found)
