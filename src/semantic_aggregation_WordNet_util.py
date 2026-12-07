# Written by Roberto Franzosi
# Modified by Cynthia Dong (Fall 2019-Spring 2020)
# Wordnet_bySentenceID written by Yi Wang (April 2020)

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "WordNet", ["os", "csv", "tkinter", "nltk", "pandas"]
    )
    == False
):
    sys.exit(0)

from collections import defaultdict
import csv
import os
import re
import tkinter.messagebox as mb

import pandas as pd

import charts_util
import csv_words_util
import data_manipulation_util
import IO_user_interface_util
import reminders_util

IO_libraries_util.import_nltk_resource(GUI_util.window, "corpora/wordnet", "wordnet")
from nltk.corpus import wordnet as wn

import missing_sentence_ids_util
import wordnet_language_util
import wordnet_version_util

filesToOpen = []
_lang = wordnet_language_util.ENGLISH  # the OMW language words are read and listed in (wordnet_language_util)


def _use_configured_wordnet():
    """Point wn at the WordNet chosen in the Parser & language setup: WordNet 3.0 (default) or Open English
    WordNet (NLTK's english_wordnet, downloaded the first time). Same reader, so the code below is unchanged.
    A corpus in another language reads its words through the Open Multilingual WordNet (#722, #948), which is
    linked to WordNet 3.0, so it always uses 3.0."""
    global wn, _lang
    _lang, language = wordnet_language_util.wordnet_language()
    corpus = wordnet_version_util.nltk_corpus()
    if _lang != wordnet_language_util.ENGLISH:
        IO_libraries_util.import_nltk_resource(GUI_util.window, "corpora/omw-2.0", "omw-2.0")
        if corpus == "english_wordnet":
            print("Open Multilingual WordNet (" + language + ") is linked to WordNet 3.0: using WordNet 3.0.")  # noqa: T201
        corpus = "wordnet"
    elif language.lower() != "english":
        print("No wordnet for " + language + " in the Open Multilingual WordNet: using English WordNet.")  # noqa: T201
    if corpus == "english_wordnet":
        IO_libraries_util.import_nltk_resource(GUI_util.window, "corpora/english_wordnet", "english_wordnet")
        from nltk.corpus import english_wordnet as chosen
    else:
        from nltk.corpus import wordnet as chosen
    wn = chosen
    print("WordNet used:", "Open English WordNet" if corpus == "english_wordnet" else "WordNet 3.0", "language:", _lang)  # noqa: T201 (in the run log)


NOUN_TOP_SYNSETS = {
    "act",
    "animal",
    "artifact",
    "attribute",
    "body",
    "cognition",
    "communication",
    "event",
    "feeling",
    "food",
    "group",
    "location",
    "motive",
    "object",
    "person",
    "phenomenon",
    "plant",
    "possession",
    "process",
    "quantity",
    "relation",
    "shape",
    "state",
    "substance",
    "time",
}

VERB_TOP_SYNSETS = {
    "body",
    "change",
    "cognition",
    "communication",
    "competition",
    "consumption",
    "contact",
    "creation",
    "emotion",
    "motion",
    "perception",
    "possession",
    "social",
    "stative",
    "weather",
}


def _synsets(term, pos):
    """A category or keyword's synsets: in the corpus language, else in English (WordNet's category names, such
    as person or motion, are English)."""
    found = wn.synsets(term, pos=pos, lang=_lang) if _lang != wordnet_language_util.ENGLISH else []
    return found or wn.synsets(term, pos=pos)


def _get_wn_pos(noun_verb):
    return wn.VERB if noun_verb == "VERB" else wn.NOUN


def _by_name(synsets):
    """Synsets in name order. NLTK 3.9+ returns a synset's relations (hyponyms(), hypernyms()) in set order,
    which changes with Python's per-process string hashing; NLTK 3.8 sorted them by name. Without this, the
    Zoom IN/DOWN list came out in a different order on every run, and a word with two hypernyms could reach
    a different anchor in Zoom OUT/UP ("caravan": group or act)."""
    return sorted(synsets, key=lambda s: s.name())


def _get_all_hyponyms(synset):
    """(term, synset, count) for every lemma of synset and of all its hyponyms, top down; count is the lemma's own
    frequency in WordNet's sense-tagged corpus (#1840: each row used to carry the whole synset's total)."""
    result = []
    queue = [synset]
    seen = set()
    while queue:
        s = queue.pop(0)
        if s in seen:
            continue
        seen.add(s)
        # the synset's lemmas, in the corpus language when it is not English (Open Multilingual WordNet), each with
        # its own count (#1840); WordNet counts only English lemmas, so another language's count is 0
        lemmas = s.lemmas() if _lang == wordnet_language_util.ENGLISH else s.lemmas(lang=_lang)
        for lemma in lemmas:
            result.append((lemma.name().replace("_", " "), s, lemma.count()))
        queue.extend(_by_name(s.hyponyms()))
    return result


def _climb_to_top(synset, top_synsets):
    visited = set()
    queue = [([synset.name()], synset)]
    while queue:
        path, current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)
        lexname = current.lexname().split(".")[-1] if "." in current.lexname() else current.lexname()
        if lexname in top_synsets:
            return lexname, path
        for parent in _by_name(current.hypernyms()):
            queue.append((path + [parent.name()], parent))
    return "unknown", [synset.name()]


def _resolve_anchor_synsets(anchor_terms, pos):
    """Resolve user anchor terms to a set of WordNet synsets to aggregate UP toward. Each term may be
    a word/phrase ('person', 'ethnic group') or an explicit synset name ('person.n.01'). Words use
    the first (most frequent) sense. Returns (anchors_set, unresolved_list)."""
    anchors = set()
    unresolved = []
    for term in anchor_terms:
        term = str(term).strip()
        if not term:
            continue
        key = term.replace(" ", "_")
        if re.match(r"^[\w\-]+\.[a-z]\.\d+$", key):  # explicit synset name, e.g. person.n.01
            try:
                anchors.add(wn.synset(key))
                continue
            except Exception:
                unresolved.append(term)
                continue
        syns = _synsets(key, pos)
        if syns:
            anchors.add(syns[0])  # first (most frequent) sense
        else:
            unresolved.append(term)
    return anchors, unresolved


def _climb_to_target(synset, target_synsets, top_synsets):
    """Climb hypernyms until an ancestor IS one of the user's anchor synsets; return (anchor_label,
    path) for the NEAREST (most specific) matching anchor. If no anchor is an ancestor, fall back to
    the top-level supersense so the word still gets a category, prefixed '(other) '."""
    visited = set()
    queue = [([synset.name()], synset)]
    while queue:
        path, current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)
        if current in target_synsets:
            return current.lemmas()[0].name().replace("_", " "), path
        for parent in _by_name(current.hypernyms()):
            queue.append((path + [parent.name()], parent))
    category, path = _climb_to_top(synset, top_synsets)
    return "(other) " + category, path


def disaggregate_GoingDOWN(WordNetDir, outputDir, wordNet_keyword_list, noun_verb):
    _use_configured_wordnet()
    filesToOpen = []
    pos = _get_wn_pos(noun_verb)

    if len(wordNet_keyword_list) > 1:
        fileName = wordNet_keyword_list[0] + "-plus-list"
    else:
        fileName = wordNet_keyword_list[0] + "-list"

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        4000,
        "Analysis start",
        "Started running WordNet (Zoom IN/DOWN) at",
        True,
        "Running WordNet with the " + noun_verb + " option with following keywords:\n\n" + str(wordNet_keyword_list),
    )

    simple_file = os.path.join(outputDir, "NLP_WordNet_DOWN_" + fileName + ".csv")
    verbose_file = os.path.join(outputDir, "NLP_WordNet_DOWN_" + fileName + "-verbose.csv")

    all_terms = []
    not_found = []

    for keyword in wordNet_keyword_list:
        synsets = _synsets(keyword, pos)
        if not synsets:
            not_found.append(keyword)
            continue
        synset = synsets[0]
        hyponyms = _get_all_hyponyms(synset)
        for term, syn, freq in hyponyms:
            definition = syn.definition()
            examples = "; ".join(syn.examples()) if syn.examples() else ""
            all_terms.append(
                {
                    "Term": term,
                    "WordNet Category": keyword,
                    "Definition": definition,
                    "Frequency": freq,
                    "Examples": examples,
                }
            )

    if len(all_terms) == 0:
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            3000,
            "Warning",
            "WordNet did not find any of the synset(s) in your search list:\n"
            + str(wordNet_keyword_list)
            + "\nin the WordNet lexical database for "
            + noun_verb
            + ".\n\nPlease, check your synset list and try again.",
        )
        return filesToOpen

    if not_found:
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            3000,
            "Warning",
            "WordNet did not find some of the synset(s) in your search list:\n"
            + str(not_found)
            + "\nin the WordNet lexical database for "
            + noun_verb
            + ".",
        )

    with open(simple_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["Term", "WordNet Category"])
        writer.writeheader()
        for row in all_terms:
            writer.writerow({"Term": row["Term"], "WordNet Category": row["WordNet Category"]})

    with open(verbose_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["Term", "WordNet Category", "Definition", "Frequency", "Examples"])
        writer.writeheader()
        writer.writerows(all_terms)

    filesToOpen.append(simple_file)
    filesToOpen.append(verbose_file)

    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis end", "Finished running WordNet (Zoom IN/DOWN) at", True, "", True, startTime
    )
    return filesToOpen


def aggregate_GoingUP(
    WordNetDir,
    inputFile,
    outputDir,
    config_filename,
    noun_verb,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    language_var="",
    target_terms=None,
):
    _use_configured_wordnet()
    filesToOpen = []

    head, scriptName = os.path.split(os.path.basename(__file__))
    # a language the Open Multilingual WordNet covers is read in that language (wordnet_language_util)
    if language_var == "" or (
        language_var != "English" and wordnet_language_util.omw_code(language_var.split(",")[0]) is None
    ):
        reminders_util.checkReminder(
            scriptName,
            reminders_util.title_options_English_language_WordNet,
            reminders_util.message_English_language_WordNet,
            True,
        )
        return filesToOpen
    if noun_verb == "VERB":
        reminders_util.checkReminder(
            scriptName,
            reminders_util.title_options_WordNet_verb_aggregation,
            reminders_util.message_WordNet_verb_aggregation,
            True,
        )

    pos = _get_wn_pos(noun_verb)
    top_synsets = VERB_TOP_SYNSETS if noun_verb == "VERB" else NOUN_TOP_SYNSETS

    # Optional lower-level aggregation: if the user supplied anchor synsets (the 'YOUR synset(s)' /
    # 'Top-level synset' field), aggregate UP to the NEAREST of those (e.g. person vs artifact for
    # 'violence against people vs things') instead of the fixed top-level supersenses.
    anchors = set()
    if target_terms:
        anchors, unresolved = _resolve_anchor_synsets(target_terms, pos)
        if unresolved:
            mb.showwarning(
                title="WordNet anchor synset(s) not found",
                message="These anchor synset(s) were not found in WordNet for "
                + noun_verb
                + " and will be ignored:\n\n"
                + ", ".join(unresolved),
            )
        if anchors:
            IO_user_interface_util.timed_alert(
                GUI_util.window,
                4000,
                "WordNet aggregation level",
                "Aggregating UP to your "
                + str(len(anchors))
                + " anchor synset(s):\n\n"
                + ", ".join(sorted(a.name() for a in anchors))
                + "\n\ninstead of the top-level supersenses. Words not under any anchor are labelled "
                "'(other) ...'.",
                False,
                "",
                True,
            )

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        4000,
        "Analysis start",
        "Started running WordNet (Zoom OUT/UP) with the " + noun_verb + " option at",
        True,
        "",
        True,
        "",
        True,
    )

    data = csv_words_util.read_csv(inputFile, encoding="utf-8", on_bad_lines="skip")
    words = data.iloc[:, 0].dropna().unique().tolist()

    fileName = os.path.basename(inputFile).split(".")[0]
    outputFilenameCSV1 = os.path.join(outputDir, "NLP_WordNet_UP_" + noun_verb + "_" + fileName + ".csv")
    outputFilenameCSV2 = os.path.join(outputDir, "NLP_WordNet_UP_" + noun_verb + "_" + fileName + "_frequency.csv")

    rows = []
    not_found_count = 0
    category_counts = defaultdict(int)

    for word in words:
        word_clean = str(word).strip().lower()
        synsets = wn.synsets(word_clean, pos=pos, lang=_lang)
        if not synsets:
            not_found_count += 1
            rows.append({"Word": word_clean, "WordNet Category": "Not found", "Intermediate synset 1": ""})
            continue
        synset = synsets[0]
        if anchors:
            category, path = _climb_to_target(synset, anchors, top_synsets)
        else:
            category, path = _climb_to_top(synset, top_synsets)
        category_counts[category] += 1
        intermediate_dict = {"Word": word_clean, "WordNet Category": category}
        for idx, step in enumerate(path):
            intermediate_dict["Intermediate synset " + str(idx + 1)] = step
        rows.append(intermediate_dict)

    if len(rows) == 0 or all(r["WordNet Category"] == "Not found" for r in rows):
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            3000,
            "Invalid Input",
            "WordNet "
            + noun_verb
            + " aggregation.\n\nWordNet cannot find any word in the input csv file \n"
            + inputFile
            + "\nfor "
            + noun_verb
            + ".",
        )
        return filesToOpen

    if not_found_count > 0:
        found_count = sum(1 for r in rows if r["WordNet Category"] != "Not found")
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            3000,
            "Aggregation results",
            "WordNet "
            + noun_verb
            + " aggregation.\n\n"
            + str(found_count)
            + " of "
            + str(len(rows))
            + " word(s) were classified into WordNet categories; "
            + str(not_found_count)
            + " were not found.",
        )

    all_keys = set()
    for r in rows:
        all_keys.update(r.keys())
    intermediate_cols = sorted(
        [k for k in all_keys if k.startswith("Intermediate synset")], key=lambda x: int(x.split()[-1])
    )
    fieldnames = ["Word", "WordNet Category"] + intermediate_cols

    with open(outputFilenameCSV1, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    with open(outputFilenameCSV2, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["WordNet Category", "Frequency"])
        writer.writeheader()
        for cat, count in sorted(category_counts.items(), key=lambda x: -x[1]):
            writer.writerow({"WordNet Category": cat, "Frequency": count})

    filesToOpen.append(outputFilenameCSV1)
    filesToOpen.append(outputFilenameCSV2)

    outputFiles = charts_util.plot(
        outputFilenameCSV1,
        outputDir,
        columns=["WordNet Category"],
        title="Frequency of WordNet Aggregate Categories for " + noun_verb,
        x_label="WordNet " + noun_verb + " category",
        group_by=None,
    )
    if outputFiles is not None:
        if isinstance(outputFiles, str):
            filesToOpen.append(outputFiles)
        else:
            filesToOpen.extend(outputFiles)

    if noun_verb == "VERB":
        operation_results_text_list = []
        operation_results_text_list.append(str(outputFilenameCSV1) + ",Word,<>,be,and")
        operation_results_text_list.append(str(outputFilenameCSV1) + ",Word,<>,have,and")
        outputFilenameCSV3_new = data_manipulation_util.export_csv_to_csv_txt(
            outputDir, operation_results_text_list, ".csv", [0, 1]
        )

        outputFiles = charts_util.plot(
            outputFilenameCSV3_new,
            outputDir,
            columns=["WordNet Category"],
            title="Frequency of WordNet Aggregate Categories for " + noun_verb + " (No Auxiliaries)",
            x_label="WordNet " + noun_verb + " category",
            group_by=None,
        )
        if outputFiles is not None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        if outputFilenameCSV3_new != "":
            os.remove(outputFilenameCSV3_new)

    IO_user_interface_util.timed_alert(
        GUI_util.window,
        2000,
        "Analysis end",
        "Finished running WordNet (Zoom OUT/UP) at",
        True,
        "",
        True,
        startTime,
        True,
    )

    return filesToOpen


# written by Yi Wang April 2020
# ConnlTable is the inputFilename
# TODO TONY do we need this now? Don't we have more general ways of dealing with this?
def Wordnet_bySentenceID(
    ConnlTable, wordnetDict, outputFilename, outputDir, noun_verb, openOutputFiles, chartPackage, dataTransformation
):
    filesToOpen = []
    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        2000,
        "Analysis start",
        "Started running category charts by sentence index at",
        True,
        "",
        True,
        "",
        False,
    )

    import CoNLL_util

    if noun_verb == "NOUN":
        pos_match = CoNLL_util.is_noun_POS
    elif noun_verb == "VERB":
        pos_match = CoNLL_util.is_verb_POS
    else:  # both noun and verb (Penn or Universal POS tags)
        pos_match = lambda p: CoNLL_util.is_noun_POS(p) or CoNLL_util.is_verb_POS(p)
    # read in the CoreNLP CoNLL table
    connl = csv_words_util.read_csv(ConnlTable, encoding="utf-8", on_bad_lines="skip")
    # read in the dictionary file to be used to filter CoNLL values
    # The file is expected to have 2 columns with headers: Word, WordNet Category
    try:
        wn_dict = csv_words_util.read_csv(wordnetDict, encoding="utf-8", on_bad_lines="skip")
    except Exception:
        mb.showwarning(
            "Warning",
            "The file \n\n"
            + wordnetDict
            + "\n\ndoes not have the expected 2 columns: Word, WordNet Category. You may have selected the wrong input file.\n\nPlease, select the right input file and try again.",
        )
        return
    # set up the double list conll from the conll data
    try:
        connl = connl[["Form", "Lemma", "POS", "Sentence ID", "Document ID", "Document"]]
    except Exception:
        mb.showwarning(
            "Warning",
            "The file \n\n"
            + ConnlTable
            + "\n\ndoes not appear to be a CoNLL table with expected column names: Form,Lemma,POS, SentenceID, DocumentID, Document.\n\nPlease, select the right input file and try again.",
        )
        return
    # each document's number of sentences, before keeping only nouns or verbs (#765)
    sentence_counts = missing_sentence_ids_util.counts_from_conll(
        connl[["Sentence ID", "Document ID"]].values.tolist(), ["Sentence ID", "Document ID"]
    )
    # filter the list by noun or verb
    connl = connl[connl["POS"].apply(pos_match)]
    # detect the word column (Term/Word/Lemma) and the category column for ANY resource
    #   (WordNet 'WordNet category', VerbNet 'VerbNet category/class', FrameNet 'FrameNet category/frame')
    _cols = list(wn_dict.columns)
    word_col = next(
        (c for c in _cols if str(c).strip().lower() in ("term", "word", "lemma")), (_cols[0] if _cols else None)
    )
    category_label = next(
        (c for c in _cols if c != word_col and any(k in str(c).lower() for k in ("category", "class", "frame"))),
        (_cols[1] if len(_cols) > 1 else None),
    )
    if word_col is None or category_label is None:
        mb.showwarning(
            "Warning",
            "The file \n\n" + wordnetDict + "\n\ndoes not look like an aggregated dictionary: it "
            "needs a Word/Term column and a category column (WordNet/VerbNet/FrameNet) generated by "
            "the Zoom OUT/UP algorithm.\n\nPlease, select the right input file and try again.",
        )
        return
    wn_dict = wn_dict.drop_duplicates().rename(columns={word_col: "Lemma", category_label: "Category"})
    connl = connl.merge(wn_dict, how="left", on="Lemma")
    # the CoNLL table value is not found in the dictionary Word value
    connl.fillna("Not in INPUT dictionary for " + noun_verb, inplace=True)
    # add the WordNet category to the conll list
    connl = connl[["Form", "Lemma", "POS", "Category", "Sentence ID", "Document ID", "Document"]]
    # put headers on conll list
    connl.columns = ["Form", "Lemma", "POS", "Category", "Sentence ID", "Document ID", "Document"]

    # a row for every sentence, 0 where it has no noun (or verb) of the dictionary (missing_sentence_ids_util)
    df = connl.reset_index(drop=True)
    df.columns = ["Form", "Lemma", "POS", category_label, "Sentence ID", "Document ID", "Document"]
    outputFilename = charts_util.add_missing_IDs(df, outputFilename, sentence_counts)
    if outputFilename:
        filesToOpen.append(outputFilename)  # the by-sentence category data table

    if chartPackage != "No charts":
        # Chart directly, bypassing the broken statistics_csv_util.compute_csv_column_frequencies (it builds
        # 'Frequency_<col>' columns but pivots on a plain 'Frequency' it never creates - see tech-debt notes).
        # Count each category per sentence, pivot to one column per category, and line-chart across sentence index.
        try:
            # counted from the filled table, so a sentence without a category has a row of zeros (#765)
            ids = ["Document ID", "Document", "Sentence ID"]
            filled = csv_words_util.read_csv(outputFilename, encoding="utf-8", on_bad_lines="skip")
            categorized = filled[filled[category_label].fillna("").astype(str) != ""]
            freq = categorized.groupby(ids + [category_label]).size().reset_index(name="Frequency")
            pivot = freq.pivot_table(index=ids, columns=category_label, values="Frequency", fill_value=0).reset_index()
            pivot.columns.name = None
            pivot = filled[ids].drop_duplicates().merge(pivot, how="left", on=ids)
            counts = [c for c in pivot.columns if c not in ids]
            pivot[counts] = pivot[counts].fillna(0).astype(int)
            pivot = pivot.sort_values(["Document ID", "Sentence ID"], kind="mergesort")
            freqFilename = os.path.join(
                outputDir, os.path.splitext(os.path.basename(outputFilename))[0] + "_by_sentence_frequency.csv"
            )
            pivot.to_csv(freqFilename, index=False, encoding="utf-8")
            filesToOpen.append(freqFilename)
            cat_cols = [
                c
                for c in pivot.columns
                if c not in ("Document ID", "Document", "Sentence ID") and not str(c).lower().startswith("not ")
            ]
            if cat_cols:
                ch = charts_util.visualize_chart(
                    chartPackage,
                    dataTransformation,
                    freqFilename,
                    outputDir,
                    ["Sentence ID"],
                    cat_cols,
                    chart_title=str(category_label) + " frequency by sentence index",
                    outputFileNameType="by_sentence_index",
                    column_xAxis_label="Sentence index",
                    count_var=0,
                    hover_label=[],
                    groupByList=[],
                    plotList=[],
                    chart_title_label="",
                )
                if ch:
                    filesToOpen.extend([ch] if isinstance(ch, str) else ch)
        except Exception as e:
            mb.showwarning(
                "By-sentence chart",
                "The by-sentence category TABLE was produced, but the chart could not be rendered:\n\n"
                + str(e)
                + "\n\nThe table is here:\n"
                + str(outputFilename),
            )
    IO_user_interface_util.timed_alert(
        GUI_util.window,
        2000,
        "Analysis end",
        "Finished running WordNet charts by sentence index at",
        True,
        "",
        True,
        startTime,
    )

    return filesToOpen


# The output file returned by the JAVA script WordNet_Search_UP.jar contains
#   several intermediate synsets under the same column header Intermediate Synsets
#   causing problems to pandas
#   The list of Intermediate Synsets mustt be separated and ut under separate headings
