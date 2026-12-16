# Neural coreference resolution engine for the Coreference GUI (coreference_main.py).
#   - fastcoref (F-coref, a BERT/SpanBERT-based neural model) -> the 'BERT' option
#   - Maverick (MES, DeBERTa-v3-large, LitBank weights: fiction) -> the 'Maverick' option (1.6.57)
# (coreferee, the former 'spaCy' option, was removed: it pins spacy<3.6 and broke the installer build.)
#
# It mirrors the contract of Stanza_util.Stanza_coref: returns (corefed_files, errorFound)
# and, for each input txt file, write
#   1. a coreferenced txt file (pronouns replaced by their referent), and
#   2. a coref_table csv of antecedent (pronoun) -> referent pairs.
# Unlike CoreNLP/Stanza (pronominal only), these models also cluster NOMINAL mentions; to keep the
# downstream coref_table/Sankey format we only REPLACE pronoun mentions, using the first non-pronoun
# mention of a chain as the referent (same rule as the Stanza path).
#
# written for the NLP Suite

import os
import tkinter.messagebox as mb

import pandas as pd

import coref_names_util
import GUI_util
import IO_files_util
import IO_internet_util
import IO_user_interface_util
import running_time_util

# same pronoun inventory used by the Stanza coref path (Stanza_util._PRONOUNS)
_PRONOUNS = {
    # nominative
    "i",
    "you",
    "he",
    "she",
    "it",
    "we",
    "they",
    # possessive
    "my",
    "mine",
    "our",
    "ours",
    "his",
    "her",
    "hers",
    "their",
    "theirs",
    "its",
    "yours",
    # objective
    "me",
    "him",
    "them",
    # reflexive
    "myself",
    "yourself",
    "himself",
    "herself",
    "oneself",
    "itself",
    "ourselves",
    "yourselves",
    "themselves",
}

_COREF_TABLE_COLUMNS = ["Pronoun (antecedent)", "Referent", "Sentence ID", "Sentence", "Document ID", "Document"]


def _is_pronoun(text):
    return text is not None and text.strip().lower() in _PRONOUNS


def _sentence_spans(text):
    """Return a list of (start_char, end_char) sentence spans for `text`, using nltk Punkt.
    Falls back to a single span covering the whole text if nltk/punkt is unavailable."""
    try:
        import nltk

        try:
            tok = nltk.data.load("tokenizers/punkt/english.pickle")
        except LookupError:
            for res in ("punkt", "punkt_tab"):
                try:
                    nltk.download(res, quiet=True)
                except Exception:
                    pass
            tok = nltk.data.load("tokenizers/punkt/english.pickle")
        return list(tok.span_tokenize(text))
    except Exception:
        return [(0, len(text))]


def _locate_sentence(char_pos, sent_spans, text):
    """Map a character offset to a 1-based sentence index and the sentence text."""
    for idx, (s, e) in enumerate(sent_spans, 1):
        if s <= char_pos < e:
            return idx, text[s:e].strip()
    # position past the last boundary: attribute to the last sentence
    if sent_spans:
        s, e = sent_spans[-1]
        return len(sent_spans), text[s:e].strip()
    return 1, text.strip()


def _make_output_dir(inputFilename, inputDir, outputDir, engine):
    if inputFilename != "":
        inputBaseName = os.path.basename(inputFilename)[0:-4]
    else:
        inputBaseName = os.path.basename(inputDir)
    outputCorefDir = os.path.join(outputDir, "coref_" + engine + "_" + inputBaseName)
    return IO_files_util.make_output_subdirectory("", "", outputCorefDir, "", silent=False)


def _apply_char_replacements(text, replacements):
    """Rebuild `text` applying a list of (start_char, end_char, replacement_string), non-overlapping."""
    return coref_names_util.apply_replacements(text, replacements)


def _write_outputs(engine, coref_rows, per_file_corefed, outputCorefedDir):
    """Write coreferenced txt files (already computed as (path_tail, corefed_text)) and the coref_table csv.
    Returns the list of output files."""
    corefed_files = []
    for tail, corefed_text in per_file_corefed:
        corefed_filename = os.path.join(outputCorefedDir, tail)
        with open(corefed_filename, "w", encoding="utf-8") as f:
            f.write(corefed_text)
        corefed_files.append(corefed_filename)
    if len(coref_rows) > 0:
        coref_table_filename = os.path.join(outputCorefedDir, "coref_table_" + engine + ".csv")
        pd.DataFrame(coref_rows, columns=_COREF_TABLE_COLUMNS).to_csv(
            coref_table_filename, index=False, encoding="utf-8"
        )
        corefed_files.append(coref_table_filename)
    return corefed_files


def chunk_spans(sent_spans, text, max_words):
    """Group consecutive sentences into (start_char, end_char) chunks of at most max_words words each (a longer
    sentence is a chunk of its own). Maverick reads a chunk at once and its sentence mask grows with the square of
    the length, so a novel is resolved chunk by chunk: a chain does not cross from one chunk into the next."""
    chunks = []
    start = end = None
    words = 0
    for s, e in sent_spans:
        n = len(text[s:e].split())
        if start is not None and words + n > max_words:
            chunks.append((start, end))
            start = None
        if start is None:
            start, words = s, 0
        end = e
        words += n
    if start is not None:
        chunks.append((start, end))
    return chunks


def _resolve(  # noqa: PLR0917 (the GUI's run() arguments, as fastcoref_coref)
    engine,
    display_name,
    load_model,
    clusters_of,
    config_filename,
    inputFilename,
    inputDir,
    outputDir,
    language_var,
    manual_Coref,
    chunk_words=None,
):
    """Coreference resolution with a neural model: load_model() returns the model, clusters_of(model, text) its
    clusters as lists of (start, end) character spans, end exclusive. With chunk_words, each document is resolved in
    chunks of whole sentences of at most that many words (chunk_spans). Returns (corefed_files, errorFound) to match
    coreference_main.run()."""
    if language_var != "English":
        mb.showwarning(
            title="Language",
            message="The " + display_name + " coreference model is English only.\n\n"
            "The selected language is " + str(language_var) + ".",
        )
        return [], True

    inputDocs = IO_files_util.getFileList(
        inputFilename, inputDir, fileType=".txt", silent=False, configFileName=config_filename
    )
    if len(inputDocs) == 0:
        return [], True

    outputCorefedDir = _make_output_dir(inputFilename, inputDir, outputDir, engine)
    if outputCorefedDir == "":
        return [], True

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        2000,
        "Analysis start",
        "Started running " + display_name + " coreference resolution at",
        True,
        running_time_util.start_line(display_name + " coreference", inputFilename, inputDir),
        True,
        "",
        False,
    )

    try:
        model = load_model()  # the first call downloads the model
        if model is None:  # not downloaded: the reason has been shown
            return [], True
    except Exception as e:
        mb.showerror(
            title=display_name + " model error",
            message="Failed to load the "
            + display_name
            + " model.\n\n"
            + str(e)
            + "\n\nThe first run downloads the model and needs an internet connection.",
        )
        return [], True

    coref_rows = []
    per_file_corefed = []
    errorFound = False
    nDocs = len(inputDocs)

    for docID, doc_path in enumerate(inputDocs, 1):
        tail = os.path.basename(doc_path)
        print("Processing file " + str(docID) + "/" + str(nDocs) + " " + tail)
        text = open(doc_path, encoding="utf-8", errors="ignore").read()
        if text.strip() == "":
            print("  Skipping empty file: " + tail)
            continue

        sent_spans = _sentence_spans(text)
        chunks = chunk_spans(sent_spans, text, chunk_words) if chunk_words else [(0, len(text))]
        try:
            clusters = []
            for start, end in chunks:
                clusters.extend(
                    [(s + start, e + start) for s, e in cluster] for cluster in clusters_of(model, text[start:end])
                )
        except Exception as e:
            print("  Error processing " + tail + ": " + str(e))
            errorFound = True
            per_file_corefed.append((tail, text))  # keep the original so no document is silently dropped
            continue

        replacements = []  # (start, end, replacement)

        for cluster in clusters:
            # the cluster's name: the one used most often in it, else its first description (coref_names_util)
            canonical = coref_names_util.canonical_mention([text[s:e] for s, e in cluster])
            if canonical is None:
                continue
            for s, e in cluster:
                mention_text = text[s:e]
                if _is_pronoun(mention_text):
                    sent_idx, sent_text = _locate_sentence(s, sent_spans, text)
                    coref_rows.append([mention_text.strip(), canonical, sent_idx, sent_text, docID, doc_path])
                    replacements.append((s, e, coref_names_util.replacement(mention_text, canonical, text[e : e + 40])))

        corefed_text = _apply_char_replacements(text, replacements)
        per_file_corefed.append((tail, corefed_text))

    corefed_files = _write_outputs(engine, coref_rows, per_file_corefed, outputCorefedDir)

    IO_user_interface_util.timed_alert(
        GUI_util.window,
        2000,
        "Analysis end",
        "Finished running " + display_name + " coreference resolution at",
        True,
        "",
        True,
        startTime,
        False,
    )

    _maybe_manual(manual_Coref, inputDir, inputFilename, corefed_files)
    return corefed_files, errorFound


# ======================================================================================
#  BERT option  ->  fastcoref (F-coref)
# ======================================================================================
def _load_fastcoref():
    # fastcoref's F-coref model, vendored (fastcoref_vendored: the package is unmaintained since 2023)
    from fastcoref_vendored import MODEL_ID, FCoref

    # the first run downloads the model (about 360 MB) behind a window; None when it could not be loaded
    return IO_internet_util.load_model(
        "coreference (BERT)",
        FCoref,
        'the fastcoref model "' + MODEL_ID + '"',
        repo_ids=[MODEL_ID],
        window=GUI_util.window,
    )


def _fastcoref_clusters(model, text):
    preds = model.predict(texts=[text])
    return preds[0].get_clusters(as_strings=False)  # list of clusters of (start,end) char spans


def fastcoref_coref(
    config_filename,
    inputFilename,
    inputDir,
    outputDir,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    language_var,
    manual_Coref,
):
    """Coreference resolution with fastcoref (a BERT/SpanBERT-based neural model)."""
    return _resolve(
        "BERT",
        "BERT (fastcoref)",
        _load_fastcoref,
        _fastcoref_clusters,
        config_filename,
        inputFilename,
        inputDir,
        outputDir,
        language_var,
        manual_Coref,
    )


# ======================================================================================
#  Maverick option  ->  Maverick's MES model with its LitBank (fiction) weights (1.6.57)
# ======================================================================================
# Maverick reads each chunk at once: about 2,000 words, the length of the LitBank texts it was measured on (8 Dec)
MAVERICK_CHUNK_WORDS = 2000


def _load_maverick():
    import maverick_vendored

    # the first run downloads the model (about 2 GB) and its encoder's tokenizer behind a window; None when it
    # could not be loaded
    return IO_internet_util.load_model(
        "coreference (Maverick)",
        maverick_vendored.Maverick,
        'the Maverick model "' + maverick_vendored.MODEL_ID + '"',
        repo_ids=[maverick_vendored.MODEL_ID, "microsoft/deberta-v3-large"],
        window=GUI_util.window,
    )


def _maverick_clusters(model, text):
    # Maverick's character spans end on the last character; the NLP Suite's end after it
    return [[(s, e + 1) for s, e in cluster] for cluster in model.predict(text)["clusters_char_offsets"]]


def maverick_coref(  # noqa: PLR0917 (coreference_main.run() calls each engine the same way)
    config_filename,
    inputFilename,
    inputDir,
    outputDir,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    language_var,
    manual_Coref,
):
    """Coreference resolution with Maverick (maverick_vendored), trained on LitBank's novels."""
    return _resolve(
        "Maverick",
        "Maverick",
        _load_maverick,
        _maverick_clusters,
        config_filename,
        inputFilename,
        inputDir,
        outputDir,
        language_var,
        manual_Coref,
        chunk_words=MAVERICK_CHUNK_WORDS,
    )


def _maybe_manual(manual_Coref, inputDir, inputFilename, corefed_files):
    """Reuse the CoreNLP split-screen manual editor (single-file input only), as the Stanza path does."""
    if not manual_Coref:
        return
    if len(inputDir) == 0 and len(inputFilename) > 0:
        import Stanford_CoreNLP_coreference_util

        for file in corefed_files:
            if file.endswith(".txt"):
                Stanford_CoreNLP_coreference_util.manualCoref(inputFilename, file, file)
    else:
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            2000,
            "Feature Not Available",
            "Manual coreference is only available when processing a single file, not an input directory.",
        )
