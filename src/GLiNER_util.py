"""NER with GLiNER (https://github.com/urchade/GLiNER), a zero-shot model, in place of the IBM zshot option the
NER GUI listed but never implemented (future-work 12.1).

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

MODEL_ID = "urchade/gliner_medium-v2.1"  # English, Apache-2.0
THRESHOLD = 0.5  # GLiNER's own default: entities scored below it are left out

# OntoNotes tag -> the prompt GLiNER is given; each prompt is distinct, so a prediction maps back to its tag
PROMPTS = {
    "CARDINAL": "cardinal number",
    "ORDINAL": "ordinal number",
    "PERCENT": "percentage",
    "MONEY": "money",
    "QUANTITY": "quantity or measurement",
    "PERSON": "person name",
    "NORP": "name of a nationality, religious or political group",
    "ORG": "organization name",
    "GPE": "name of a country, city or state",
    "LOC": "location name",
    "FAC": "name of a building, airport, highway or bridge",
    "DATE": "date",
    "TIME": "time",
    "PRODUCT": "product name",
    "EVENT": "named event",
    "WORK_OF_ART": "title of a work of art",
    "LAW": "name of a law",
    "LANGUAGE": "language name",
}
_TAGS = {prompt: tag for tag, prompt in PROMPTS.items()}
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


def selected_tags(NERs):
    """The OntoNotes tags in the GUI's selection (a comma- or space-separated string); all of them if none."""
    tags = [t for t in str(NERs).replace(",", " ").split() if t in PROMPTS]
    return tags or list(PROMPTS)


def prompts_for(NERs):
    """GLiNER's prompts for the selected tags, in the order selected."""
    return [PROMPTS[t] for t in selected_tags(NERs)]


def rows(predictions, sentence, sentenceID, documentID, document):
    """csv rows (Word, NER, Sentence ID, Sentence, Document ID, Document) for GLiNER's predictions on one sentence.

    A prediction whose label is not one of the prompts is dropped, and so is a proper-name tag with no
    capitalised word or that is only a pronoun."""
    out = []
    for p in predictions:
        tag = _TAGS.get(p.get("label"))
        if tag is None:
            continue
        if tag in NAME_TAGS and (
            not any(w[:1].isupper() for w in p["text"].split()) or p["text"].strip().lower() in PRONOUNS
        ):
            continue
        out.append([p["text"].strip(), tag, sentenceID, sentence, documentID, document])
    return out


def NER_tags_GLiNER(  # noqa: PLR0917 (the signature of BERT_util.NER_tags_BERT, which NER_main calls alike)
    window, inputFilename, inputDir, outputDir, configFileName, chartPackage, dataTransformation, NERs=""
):
    inputDocs = IO_files_util.getFileList(
        inputFilename, inputDir, fileType=".txt", silent=False, configFileName=configFileName
    )
    if not inputDocs:
        return []
    if not IO_internet_util.check_internet_availability_warning("GLiNER_util.py (Function GLiNER NER)"):
        return []

    cache_dir = os.path.join(
        os.path.expanduser("~"), ".cache", "huggingface", "hub", "models--" + MODEL_ID.replace("/", "--")
    )
    if not os.path.isdir(cache_dir):
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            6000,
            "GLiNER model download",
            'Downloading the GLiNER model "' + MODEL_ID + '" for the first time (about 0.75 GB).\n\n'
            "This is a one-time download. Please be patient, it may take several minutes.",
            False,
        )
    from gliner import GLiNER
    from huggingface_hub import snapshot_download

    from Stanza_functions_util import sentence_split_stanza_text, stanzaPipeLine

    # only the safetensors weights: the repo also has the same weights as pytorch_model.bin, which
    # from_pretrained(MODEL_ID) downloads too (1.5 GB in all instead of 0.75)
    model = GLiNER.from_pretrained(snapshot_download(MODEL_ID, allow_patterns=["*.json", "*.safetensors"]))
    prompts = prompts_for(NERs)

    startTime = IO_user_interface_util.timed_alert(
        window, 2000, "Analysis start", "Started running GLiNER for NER annotators at", True, "", True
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
        for sentenceID, s in enumerate(sentence_split_stanza_text(stanzaPipeLine(fullText)), start=1):
            predictions = model.predict_entities(s, prompts, threshold=THRESHOLD)
            result.extend(rows(predictions, s, sentenceID, documentID, document))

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
        {"NERs": selected_tags(NERs)},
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
