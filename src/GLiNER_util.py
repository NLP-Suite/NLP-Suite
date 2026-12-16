"""NER with GLiNER (https://github.com/urchade/GLiNER), a zero-shot model, in place of the IBM zshot option the
NER GUI listed but never implemented (future-work, Outdated NLP tools).

GLiNER is prompted with plain-language entity types rather than trained on a fixed tag set. The NLP Suite asks
it for the OntoNotes tags its other NER packages (BERT, spaCy, Stanza) use, each as a prompt, and writes the
tag back, so GLiNER's csv has the columns and tags of BERT's and the same charts and tools read it.
English model; the first run downloads it (about 0.75 GB).
"""

import os

import GUI_util
import IO_csv_util
import IO_files_util
import IO_internet_util
import IO_user_interface_util
import running_time_util
import text_batches_util

MODEL_ID = "urchade/gliner_medium-v2.1"  # English, Apache-2.0
THRESHOLD = 0.5  # GLiNER's own default: entities scored below it are left out

# OntoNotes tag -> the labels GLiNER is given for it; every label is distinct, so a prediction maps back to its tag.
# Short labels: GLiNER was trained mostly on short type names, and long descriptions lost the places. On LitBank's
# novels (8 Dec) "name of a country, city or state" beside "location name" gave 0 F1 for GPE and FAC, as GLiNER called
# nearly every place a location; with these, 25 novels: GPE 62.7, FAC 31.7, all names 47.6 -> 55.1.
PROMPTS = {
    "CARDINAL": ("cardinal number",),
    "ORDINAL": ("ordinal number",),
    "PERCENT": ("percentage",),
    "MONEY": ("money",),
    "QUANTITY": ("quantity or measurement",),
    "PERSON": ("person name",),
    "NORP": ("name of a nationality, religious or political group",),
    "ORG": ("organization name",),
    "GPE": ("country", "city", "town", "county"),
    "LOC": ("region",),
    "FAC": ("building", "street"),
    "DATE": ("date",),
    "TIME": ("time",),
    "PRODUCT": ("product name",),
    "EVENT": ("named event",),
    "WORK_OF_ART": ("title of a work of art",),
    "LAW": ("name of a law",),
    "LANGUAGE": ("language name",),
}
_TAGS = {label: tag for tag, labels in PROMPTS.items() for label in labels}
# tags of proper names: in English these always have a capitalised word, which drops what GLiNER asked for a
# "person name" still returns now and then ("he", "his father"); dates and numbers can be lowercase ("last week")
# ...nor a pronoun, capitalised at the start of a sentence ("She")
PRONOUNS = {
    "i",
    "me",
    "my",
    "mine",
    "you",
    "your",
    "yours",
    "he",
    "him",
    "his",
    "she",
    "her",
    "hers",
    "it",
    "its",
    "we",
    "us",
    "our",
    "ours",
    "they",
    "them",
    "their",
    "theirs",
}
NAME_TAGS = {"PERSON", "NORP", "ORG", "GPE", "LOC", "FAC", "PRODUCT", "EVENT", "WORK_OF_ART", "LAW", "LANGUAGE"}


def own_types(text):
    """The user's own entity types, typed in plain words and separated by commas or semicolons ("ship name,
    disease"): stripped, empty ones and repeats (in any case) left out, in the order typed."""
    seen, out = set(), []
    for t in str(text).replace(";", ",").split(","):
        t = " ".join(t.split())
        if t and t.lower() not in seen:
            seen.add(t.lower())
            out.append(t)
    return out


def tag_for_own_type(own_type):
    """The tag an own type is written as, in the style of the OntoNotes tags: "ship name" -> SHIP_NAME."""
    return "_".join(own_type.split()).upper()


def labels_for(NERs, own=""):
    """GLiNER's labels (prompt -> tag written in the csv): the selected OntoNotes tags and the user's own types.

    Own types are asked for beside the tags in the NER list; with the list empty, alone. With neither, every
    OntoNotes tag, as before own types existed."""
    types = own_types(own)
    listed = [t for t in str(NERs).replace(",", " ").split() if t in PROMPTS]
    labels = {label: t for t in (listed if listed or types else list(PROMPTS)) for label in PROMPTS[t]}
    for t in types:
        labels.setdefault(t, tag_for_own_type(t))
    return labels


def rows(predictions, sentence, sentenceID, documentID, document, *, labels=None):
    """csv rows (Word, NER, Sentence ID, Sentence, Document ID, Document) for GLiNER's predictions on one sentence.

    labels maps each prompt to its tag (labels_for; the OntoNotes prompts if None). A prediction whose label is
    not one of them is dropped, and so is a proper-name tag with no capitalised word or that is only a pronoun;
    an own type is kept as GLiNER found it."""
    labels = labels if labels is not None else _TAGS
    out = []
    for p in predictions:
        tag = labels.get(p.get("label"))
        if tag is None:
            continue
        if tag in NAME_TAGS and (
            not any(w[:1].isupper() for w in p["text"].split()) or p["text"].strip().lower() in PRONOUNS
        ):
            continue
        out.append([p["text"].strip(), tag, sentenceID, sentence, documentID, document])
    return out


# the encoder GLiNER's configuration names: its tokenizer and configuration (2 MB) are fetched with the model
BACKBONE_ID = "microsoft/deberta-v3-base"


def load_GLiNER():
    """The GLiNER model, only the safetensors weights: the repo also has the same weights as pytorch_model.bin,
    which from_pretrained(MODEL_ID) downloads too (1.5 GB in all instead of 0.75). Offline, snapshot_download
    returns the cached folder whatever it holds, so a download stopped halfway raises FileNotFoundError here."""
    from gliner import GLiNER
    from huggingface_hub import snapshot_download

    path = snapshot_download(MODEL_ID, allow_patterns=["*.json", "*.safetensors"])
    files = os.listdir(path)
    if "gliner_config.json" not in files or not any(f.endswith(".safetensors") for f in files):
        raise FileNotFoundError("The GLiNER model in " + path + " is incomplete")
    return GLiNER.from_pretrained(path)


def NER_tags_GLiNER(  # noqa: PLR0917 (the signature of BERT_util.NER_tags_BERT, which NER_main calls alike)
    window, inputFilename, inputDir, outputDir, configFileName, chartPackage, dataTransformation, NERs="", own=""
):
    inputDocs = IO_files_util.getFileList(
        inputFilename, inputDir, fileType=".txt", silent=False, configFileName=configFileName
    )
    if not inputDocs:
        return []
    from Stanza_functions_util import sentence_split_stanza_text, stanzaPipeLine

    model = IO_internet_util.load_model(
        "GLiNER_util.py (Function GLiNER NER)",
        load_GLiNER,
        'the GLiNER model "' + MODEL_ID + '"',
        repo_ids=[MODEL_ID, BACKBONE_ID],
        window=GUI_util.window,
    )
    if model is None:
        return []
    labels = labels_for(NERs, own)  # the selected tags and the user's own types (1.6.57)
    prompts = list(labels)

    startTime = IO_user_interface_util.timed_alert(
        window,
        2000,
        "Analysis start",
        "Started running GLiNER for NER annotators at",
        True,
        running_time_util.start_line("GLiNER", inputFilename, inputDir),
        True,
    )
    outputDir = IO_files_util.make_output_subdirectory(
        inputFilename, inputDir, outputDir, label="NER_GLiNER", silent=True
    )

    result = [["Word", "NER", "Sentence ID", "Sentence", "Document ID", "Document"]]
    for documentID, doc in enumerate(inputDocs, start=1):
        print("Processing file " + str(documentID) + "/" + str(len(inputDocs)) + " " + os.path.basename(doc))  # noqa: T201 (progress, as BERT NER)
        with open(doc, encoding="utf-8", errors="ignore") as f:
            fullText = f.read().replace("\n", " ")
        document = IO_csv_util.dressFilenameForCSVHyperlink(doc)
        sentences = sentence_split_stanza_text(stanzaPipeLine(fullText))
        predictions = text_batches_util.predict_by_length(
            lambda batch: model.inference(batch, prompts, threshold=THRESHOLD, batch_size=len(batch)), sentences
        )
        for sentenceID, (s, found) in enumerate(zip(sentences, predictions, strict=True), start=1):
            result.extend(rows(found, s, sentenceID, documentID, document, labels=labels))

    filesToOpen = []
    outputFilename = IO_files_util.generate_output_file_name(inputFilename, inputDir, outputDir, ".csv", "NER_GLiNER")
    if IO_csv_util.list_to_csv(window, result, outputFilename):
        return []
    filesToOpen.append(outputFilename)

    import parsers_annotators_visualization_util

    outputFiles = parsers_annotators_visualization_util.parsers_annotators_visualization(
        configFileName,
        inputFilename,
        inputDir,
        outputDir,
        outputFilename,
        ["NER"],
        {"NERs": list(dict.fromkeys(labels.values()))},
        chartPackage,
        dataTransformation,
    )
    if outputFiles:
        if isinstance(outputFiles, str):
            filesToOpen.append(outputFiles)
        else:
            filesToOpen.extend(outputFiles)

    IO_user_interface_util.timed_alert(
        window, 2000, "Analysis end", "Finished running GLiNER NER annotator at", True, "", True, startTime, True
    )
    return filesToOpen
