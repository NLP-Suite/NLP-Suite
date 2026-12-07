import sys

import GUI_util
import IO_libraries_util

# You mentioned that you tried pip installing spellchecker & pyspellchecker.
# It is important to note that the spellchecker package was last updated in 2013 and appears to be irrelevant to the issue you are trying to solve (https://pypi.org/project/spellchecker/).
# This is where it gets confusing, the pyspellchecker package comes with a spellchecker module (https://pypi.org/project/pyspellchecker/).
# So... pip uninstall spellchecker, as this package is outdated and irrelevant.
# pip install pyspellchecker.
# To verify that this package is installed in the install packages method (IO_libraries_util.py), you should verify that the "spellchecker" module is present using "__import__()". T
# Instead of passing "pyspellchecker" as a listed package to be verified, we need to pass "spellchecker".
# This is because "spellchecker" is the module installed by the pyspellchecker package (https://pypi.org/project/pyspellchecker/).

if not IO_libraries_util.install_all_Python_packages(
    GUI_util.window,
    "spell_checker_util",
    [
        "nltk",
        "tkinter",
        "os",
        "langdetect",
        "spacy",
        "spacy_langdetect",
        "langid",
        "fast_langdetect",
        "csv",
        "spellchecker",
        "textblob",
        "autocorrect",
        "stanfordcorenlp",
        "pandas",
        "collections",
    ],
):
    sys.exit(0)

import collections
import csv
import os
import subprocess
from tkinter import filedialog
import tkinter.messagebox as mb

from autocorrect import Speller
from langdetect import detect_langs
from langid.langid import LanguageIdentifier, model

# from Stanza_functions_util import stanzaPipeLine, sentence_split_stanza_text, tokenize_stanza_text, lemmatize_stanza_word
# import nltk
import pandas
import pandas as pd
from pandas import DataFrame
import spacy
from spacy.language import Language
from spacy_langdetect import LanguageDetector
from spellchecker import SpellChecker
import stanza
from textblob import Word

import charts_util
import config_aware_parser_util  # picks the parser (CoreNLP / Stanza / spaCy) selected in the NLP Suite setup
import constants_util
import file_cleaner_util
import IO_csv_util
import IO_files_util
from IO_files_util import make_directory
import IO_internet_util
import IO_user_interface_util
import language_fasttext_util
import reminders_util
from Stanza_functions_util import sentence_split_stanza_text, stanzaPipeLine
import string_similarity_util


def stable_correction(speller, word):
    """pyspellchecker's SpellChecker.correction(word), but the same answer on every run.

    correction() returns max() over a set of candidates, so of two equally likely ones the winner changed
    from run to run ('Barkskins': 'bearskins' or 'buckskins'). Candidates are taken in alphabetical order,
    so a tie goes to the first. Like correction(), a candidate differing only in accents is preferred."""
    candidates = speller.candidates(word)
    if not candidates:
        return None
    candidates = sorted(candidates)
    strip = getattr(speller, "_remove_diacritics", None)
    if strip is not None:
        same_letters = [c for c in candidates if strip(c) == strip(word)]
        if same_letters:
            candidates = same_letters
    return max(candidates, key=speller.__getitem__)


def lemmatizing(word):  # edited by Claude Hu 08/2020
    # https://stackoverflow.com/questions/15586721/wordnet-lemmatization-and-pos-tagging-in-python
    pos = ["n", "v", "a", "s", "r"]  # list of postags
    result = word
    for p in pos:
        # if lemmatization with any postag gives different result from the word itself
        # that lemmatization is returned as result
        # lemmatizer = WordNetLemmatizer()
        # lemma = lemmatizer.lemmatize(word, p)
        from Stanza_functions_util import lemmatize_stanza_word

        lemma = lemmatize_stanza_word(stanzaPipeLine(word))
        if lemma != word:
            result = lemma
            break
    return result


# https://www.nltk.org/book/ch02.html
def nltk_unusual_words(
    window,
    inputFilename,
    inputDir,
    outputDir,
    configFileName,
    openOutputFiles,
    chartPackage="Excel",
    dataTransformation="No transformation",
):

    import nltk

    nltk.download("words")

    from Stanza_functions_util import lemmatize_stanza_doc

    filesToOpen = []
    unusual = []
    container = []
    documentID = 0
    files = IO_files_util.getFileList(inputFilename, inputDir, ".txt", silent=False, configFileName=configFileName)
    nFile = len(files)
    if nFile == 0:
        return

    # create a subdirectory of the output directory
    outputDir = IO_files_util.make_output_subdirectory(
        inputFilename, inputDir, outputDir, label="NLTK_unus", silent=True
    )
    if outputDir == "":
        return

    outputFilename_list = IO_files_util.generate_output_file_name(
        inputFilename, inputDir, outputDir, ".csv", "NLTK_unus_list", ""
    )
    filesToOpen.append(outputFilename_list)

    outputFilename_byDoc = IO_files_util.generate_output_file_name(
        inputFilename, inputDir, outputDir, ".csv", "NLTK_unus_byDoc", ""
    )
    filesToOpen.append(outputFilename_byDoc)

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        3000,
        "NLTK unusual words-spelling checker start",
        "Started running NLTK unusual words-spelling checker at",
        True,
        "",
        True,
        "",
        False,
    )

    # already shown in NLP.py
    # IO_util.timed_alert(GUI_util.window,2000,'Analysis start','Started running NLTK unusual words at',True,'You can follow NLTK unusual words in command line.')

    # https://stackoverflow.com/questions/28339622/is-there-a-corpus-of-english-words-in-nltk
    import GUI_IO_util

    NLTK_corpus_lemmatized = GUI_IO_util.wordLists_libPath + os.sep + "NLTK_corpus_lemmatized.csv"

    if not os.path.exists(NLTK_corpus_lemmatized):
        # The lemmatized-corpus cache is missing. The OLD fallback lemmatized all ~236,000 NLTK words one
        # at a time through the Stanza neural pipeline -- it effectively never finished (no "Finished"
        # line ever printed; this hung the Corpus Profiler). Fall back instead to the FAST un-lemmatized
        # lowercase set: slightly less precise on inflected forms, but it returns in a fraction of a
        # second instead of hanging the whole run.
        print(
            "NLTK unusual words: lemmatized cache not found at "
            + NLTK_corpus_lemmatized
            + "; using the fast un-lemmatized NLTK word set instead."
        )
        NLTK_english_vocab_lemmatized = set(w.lower() for w in nltk.corpus.words.words())
    else:
        filesToOpen.append(NLTK_corpus_lemmatized)
        with open(NLTK_corpus_lemmatized, encoding="utf-8", errors="ignore") as f:
            NLTK_english_vocab = f.read()
        _vocab = NLTK_english_vocab.split("\n")
        if _vocab:
            _vocab.pop(0)  # drop the header row
        NLTK_english_vocab_lemmatized = set(_vocab)
    # you can add words to NLTK words, e.g.,
    #   words.update(['climatisation', 'equipped'])
    # https://stackoverflow.com/questions/72099620/how-to-solve-missing-words-in-nltk-corpus-words-words
    ALL_files_unusual = []
    text_list_lemmatized = []
    for file in files:
        documentID = documentID + 1
        head, tail = os.path.split(file)
        print("Processing file " + str(documentID) + "/" + str(nFile) + " " + tail)
        with open(file, encoding="utf-8", errors="ignore") as f:
            text = f.read()
        # text = text.lower()
        # text_list = text.split(" ")
        # the NLTK vocab is lowercase, lemmatized; must lemmatize your input
        # lemmatize the input corpus, to be comparable to the lemmatized NLTK corpus
        lemmatized_text = lemmatize_stanza_doc(stanzaPipeLine(text))
        # text_list_lemmatized = []
        for w in lemmatized_text:
            if w.isalpha():
                # text_list_lemmatized.append(w.lower())
                text_list_lemmatized.append(w)
        # convert list to set to produce distinct values
        text_vocab_lemmatized = set(text_list_lemmatized)

        # ------------------------------------------------------------------------------
        unusual = text_vocab_lemmatized - NLTK_english_vocab_lemmatized
        # ------------------------------------------------------------------------------

        # reconvert back to list
        text_vocab_lemmatized = list(text_vocab_lemmatized)
        # convert the set to a list
        unusual = list(unusual)
        # sort the list
        unusual.sort()
        ALL_files_unusual = ALL_files_unusual + unusual
        # ALL_files_unusual.append(' '.join(unusual))

        [container.append([word, documentID, IO_csv_util.dressFilenameForCSVHyperlink(file)]) for word in unusual]

    ALL_files_unusual.sort()
    ALL_files_unusual = set(ALL_files_unusual)
    ALL_files_unusual = list(ALL_files_unusual)
    ALL_files_unusual.sort()

    outputFilename_input_corpus = IO_files_util.generate_output_file_name(
        "", "", outputDir, ".csv", "Input_corpus_ALL_distinct_lemmatized_words", ""
    )
    filesToOpen.append(outputFilename_input_corpus)
    text_set = set(text_list_lemmatized)  # set are collections of unordered distinct items
    text_list = list(text_set)
    text_list.sort()
    text_list.insert(0, "Input lemmatized words (ALL distinct)")
    if IO_csv_util.list_to_csv(window, text_list, outputFilename_input_corpus):
        return

    if len(container) > 0:
        ALL_files_unusual.insert(0, "Misspelled-unusual lemmatized word")
        if IO_csv_util.list_to_csv(window, ALL_files_unusual, outputFilename_list):
            return
        container.insert(0, ["Misspelled-unusual lemmatized word", "Document ID", "Document"])
        if IO_csv_util.list_to_csv(window, container, outputFilename_byDoc):
            return
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            3000,
            "Spelling checker (via nltk)",
            str(len(text_vocab_lemmatized))
            + " distinct words in your corpus were compared to "
            + str(len(NLTK_english_vocab_lemmatized))
            + " words available in the NLTK corpus.\n"
            + str(len(ALL_files_unusual))
            + " words were not found in the NLTK corpus and are classified as unusual.\n   1. The word may be a misspelling, but also a proper name (e.g., a person, location).\n   2. Stanza could have also lemmatized a word incorrectly (e.g., dared not lemmatized as dare but as dared).\n   3. Finally, words may be capitalized differently in the NLTK corpus and your input corpus.\n\nPlease, check the list of unusual words carefully.",
            True,
        )
    else:
        IO_user_interface_util.timed_alert(
            GUI_util.window, 3000, "Spelling checker (via nltk)", "No misspelled-unusual words found in\n" + file, True
        )
        if nFile == 1:
            return

    # if not silent: IO_user_interface_util.single_file_output_save(inputDir,'NLTK Unusual Words')

    # NLTK unusual words
    chartPackage = "No charts"  # no point exporting charts
    if chartPackage != "No charts":
        if nFile > 10:
            result = mb.askyesno(
                "Excel charts",
                "You have "
                + str(nFile)
                + " files for which to compute Excel charts.\n\nTHIS WILL TAKE A LONG TIME.\n\nAre you sure you want to do that?",
            )
            if result == False:
                pass

        outputFiles = charts_util.plot(
            outputFilename_byDoc,
            outputDir,
            columns=["Misspelled-unusual lemmatized word"],
            title="Frequency of Misspelled-Unusual Words",
            x_label="Misspelled-Unusual lemmatized word",
            count=0,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir)
        filesToOpen = []  # do not open twice, here and calling function
    return filesToOpen


# check within subdirectory
def check_for_typo_sub_dir(  # noqa: PLR0917 (the GUI's arguments)
    inputDir,
    outputDir,
    inputCsvDictionaryFile,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    NERs,
    similarity_value,
    by_all_tokens_var,
    spelling_checker_var=False,
):
    """check_for_typo on the txt files of inputDir and all its subdirectories, compared together."""
    return check_for_typo(
        inputDir,
        outputDir,
        inputCsvDictionaryFile,
        openOutputFiles,
        chartPackage,
        dataTransformation,
        NERs,
        similarity_value,
        by_all_tokens_var,
        subdirs=True,
    )


def _typo_documents(inputDir, subdirs):
    """The txt files to check: those of inputDir, or of inputDir and all its subdirectories."""
    if not subdirs:
        return IO_files_util.getFileList("", inputDir, fileType=".txt", silent=False, configFileName="")
    return sorted(
        os.path.join(root, name) for root, _, names in os.walk(inputDir) for name in names if name.endswith(".txt")
    )


def _read_dictionary(csv_file):
    """The correct words of a dictionary csv file: its first column, header excluded."""
    with open(csv_file, encoding="utf-8-sig", errors="ignore", newline="") as f:
        rows = list(csv.reader(f))
    return {row[0].strip(): "" for row in rows[1:] if row and row[0].strip()}


# using Levenshtein distance to check for typos (#1521, #1519): every word, the named entities of the selected
#   NER tags, or every word against a dictionary of correct words; see string_similarity_util.possible_typos
def check_for_typo(  # noqa: PLR0917 (the GUI's arguments)
    inputDir,
    outputDir,
    inputCsvDictionaryFile,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    NERs,
    similarity_value,
    by_all_tokens_var,
    subdirs=False,
):
    if inputCsvDictionaryFile:
        mode, label = "dictionary", "dictionary"
    elif by_all_tokens_var:
        mode, label = "words", "header_rows"
    else:
        mode, label = "NER", "NERs"

    dictionary = None
    if mode == "dictionary":
        dictionary = _read_dictionary(inputCsvDictionaryFile)
        if not dictionary:
            mb.showwarning(
                title="Empty dictionary",
                message="The dictionary file\n\n"
                + inputCsvDictionaryFile
                + "\n\nhas no words in its first column (the first row is read as a header).",
            )
            return []

    CoreNLPDir = ""
    if mode == "NER":
        if not NERs or NERs[0] == "*":
            NERs = ["CITY", "LOCATION", "PERSON", "COUNTRY", "STATE_OR_PROVINCE", "ORGANIZATION"]
        # CITY/COUNTRY/STATE_OR_PROVINCE exist only in CoreNLP's model: say so BEFORE parsing, or the run would end
        # with an empty output the user would read as 'no misspellings found'
        unsupported = config_aware_parser_util.unsupported_NER_tags(NERs)
        if unsupported:
            package, _ = config_aware_parser_util.configured_package_language()
            usable = [n for n in NERs if n not in unsupported]
            if not usable:
                mb.showwarning(
                    title="NER tags not available",
                    message="The NER tag(s) " + ", ".join(unsupported) + " are only computed by Stanford "
                    "CoreNLP.\n\n" + package + ", the NLP package selected in the NLP Suite setup, uses a "
                    "model in which cities, states and countries are all a single LOCATION entity.\n\nNo "
                    "other NER tag was selected, so there would be nothing to check.\n\nPlease, select "
                    "LOCATION, ORGANIZATION or PERSON instead, or select Stanford CoreNLP in the NLP Suite "
                    "setup, and try again.",
                )
                return []
            if NERs != ["CITY", "LOCATION", "PERSON", "COUNTRY", "STATE_OR_PROVINCE", "ORGANIZATION"]:
                mb.showwarning(
                    title="NER tags not available",
                    message="The NER tag(s) " + ", ".join(unsupported) + " are only computed by Stanford "
                    "CoreNLP.\n\n" + package + ", the NLP package selected in the NLP Suite setup, uses a "
                    "model in which cities, states and countries are all a single LOCATION entity.\n\nThe run "
                    "will continue using the remaining tag(s): " + ", ".join(usable) + ".",
                )
            NERs = usable
        if config_aware_parser_util.requires_CoreNLP():
            CoreNLPDir, _, _ = IO_libraries_util.external_software_install(
                "file_spell_checker_util", "Stanford CoreNLP", "", silent=False, errorFound=False
            )
            if not CoreNLPDir:
                return []

    files = _typo_documents(inputDir, subdirs)
    if not files:
        return []
    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window, 3000, "Word similarity start", "Started running Word similarity at", True, "", True, "", True
    )

    # The CoreNLP SERVER is a Java process, started only for NER with CoreNLP the configured package
    p = None
    NLP = None
    if mode == "NER":
        if config_aware_parser_util.requires_CoreNLP():
            p = subprocess.Popen(
                [
                    IO_libraries_util.get_java_executable(),
                    "-mx" + str(5) + "g",
                    "-cp",
                    os.path.join(CoreNLPDir, "*"),
                    "edu.stanford.nlp.pipeline.StanfordCoreNLPServer",
                    "-timeout",
                    "999999",
                ]
            )
            if not IO_internet_util.wait_for_server(9000, process=p):
                print("Stanford CoreNLP: the server did not answer on port 9000; trying anyway.")  # noqa: T201
        NLP = config_aware_parser_util.get_parser(CoreNLPDir)

    # every occurrence: (word or entity, NER tag or '', sentence ID, sentence, document ID, document path)
    occurrences = []
    try:
        for documentID, path in enumerate(files, start=1):
            print("Processing file " + str(documentID) + "/" + str(len(files)) + " " + os.path.basename(path))  # noqa: T201
            with open(path, encoding="utf-8", errors="ignore") as f:
                text = f.read().replace("\n", " ").replace("%", "percent").replace("\u00ad", "")
            for sentenceID, sentence in enumerate(sentence_split_stanza_text(stanzaPipeLine(text)), start=1):
                if mode == "NER":
                    for entity, tag in string_similarity_util.merge_entities(NLP.ner(sentence)):
                        entity = string_similarity_util.strip_possessive(entity)  # 'Tyler's' is 'Tyler'
                        if tag in NERs and len(entity) > 1:
                            occurrences.append((entity, tag, sentenceID, sentence, documentID, path))
                else:
                    for word in string_similarity_util.typo_words(sentence):
                        if len(word) > 3:
                            occurrences.append((word, "", sentenceID, sentence, documentID, path))
    finally:
        if NLP is not None:
            NLP.close()
        if p is not None:
            p.kill()

    # the words compared with one another: each NER tag's entities apart; all words together
    groups = collections.defaultdict(collections.Counter)
    for word, tag, *_ in occurrences:
        groups[tag][word] += 1
    skip = set()
    if mode != "NER":  # words an English spelling dictionary knows are not typos (names are not in it)
        words = list(groups[""])
        known = SpellChecker().known([w.lower() for w in words])
        skip = {w for w in words if w.lower() in known}
    typos = {
        tag: string_similarity_util.possible_typos(counts, similarity_value, reference=dictionary, skip=skip)
        for tag, counts in groups.items()
    }

    similar_label = "Similar word in dictionary" if mode == "dictionary" else "Similar word in directory"
    rows = []
    for word, tag, sentenceID, sentence, documentID, path in occurrences:
        match = typos[tag].get(word)
        if match is None:
            continue
        similar, similar_frequency, score, distance = match
        row = {"Words": word}
        if mode == "NER":
            row["Named Entity (NER)"] = tag
        row.update(
            {
                "Word frequency in directory": groups[tag][word],
                similar_label: similar,
                "Similar-word frequency in directory": groups[tag].get(similar, 0),
                "Similarity": score,
                "Edit distance": distance,
                "Sentence ID": sentenceID,
                "Sentence": sentence,
                "Document ID": documentID,
                "Document": IO_csv_util.dressFilenameForCSVHyperlink(path),
                "Processed directory": IO_csv_util.dressFilenameForCSVHyperlink(os.path.dirname(path)),
            }
        )
        rows.append(row)
    if not rows:
        mb.showinfo(
            title="No possible typos",
            message="No "
            + ("named entity" if mode == "NER" else "word")
            + " in the "
            + str(len(files))
            + " documents is similar enough (similarity "
            + str(similarity_value)
            + " or more) to "
            + ("a word of the dictionary." if mode == "dictionary" else "a more frequent one to look like its typo."),
        )
        return []

    def output_name(table):
        return IO_files_util.generate_output_file_name(
            "", inputDir, outputDir, ".csv", "WordSimil", str(similarity_value), "Edit_dist_algo", label, table
        )

    df_complete = pd.DataFrame(rows)  # every occurrence
    df_simple = df_complete.drop_duplicates(subset=["Words", "Document ID"], keep="first")  # once per document
    outputFileName_complete, outputFileName_simple = output_name("Full-table"), output_name("Concise-table")
    df_simple.to_csv(outputFileName_simple, encoding="utf-8", index=False)
    df_complete.to_csv(outputFileName_complete, encoding="utf-8", index=False)
    filesToOpen = [outputFileName_simple, outputFileName_complete]

    outputFiles = charts_util.plot(
        outputFileName_complete,
        outputDir,
        columns=["Words"],
        title="Frequency of Possible Typos",
        x_label="Possible typo",
        file_label="Leven_spell",
        group_by=None,
        package=chartPackage,
    )
    if outputFiles:
        filesToOpen.extend([outputFiles] if isinstance(outputFiles, str) else outputFiles)
    IO_user_interface_util.timed_alert(
        GUI_util.window,
        3000,
        "Word similarity end",
        "Finished running Word similarity at",
        True,
        "",
        True,
        startTime,
        True,
    )
    return filesToOpen


def spelling_checker_cleaner(window, inputFilename, inputDir, outputDir, openOutputFiles, configFileName, csv_file=""):  # noqa: PLR0917
    """Find & Replace strings in the txt input with the (old, new) pairs of a csv file (#1524): the spell checker's
    'Original' and 'Corrected' columns, or any csv's first two columns. csv_file is the one selected in the GUI;
    without one, a dialog asks for it."""
    if not csv_file:
        csv_file = filedialog.askopenfilename(
            title="Select the Find & Replace csv file (old string, new string in the first two columns)",
            filetypes=[("csv files", "*.csv")],
        )
    if csv_file == "":
        return
    import csv

    with open(csv_file, encoding="utf-8-sig", errors="ignore", newline="") as f:
        pairs = file_cleaner_util.replacement_pairs(list(csv.reader(f)))
    if not pairs:
        mb.showwarning(
            title="CSV file error",
            message="The selected csv file\n\n"
            + csv_file
            + "\n\nhas no strings to replace. Find & Replace reads the old strings from the first column and the new "
            "strings from the second (or from the columns 'Original' and 'Corrected' of the spell checker's csv files); "
            "an empty new string deletes the old one.",
        )
        return
    file_cleaner_util.find_replace_string(
        window,
        inputFilename,
        inputDir,
        outputDir,
        configFileName,
        openOutputFiles,
        [old for old, _ in pairs],
        [new for _, new in pairs],
    )


def spellchecking_autocorrect(text: str, inputFilename) -> (str, DataFrame):
    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        3000,
        "Autocorrect spelling checker start",
        "Started running AUTOCORRECT spelling checker on " + inputFilename + " at ",
        True,
        "",
        True,
        "",
        True,
    )
    original_str_list = []
    new_str_list = []
    speller = Speller()
    # for word in nltk.word_tokenize(text):
    from Stanza_functions_util import tokenize_stanza_text

    for word in tokenize_stanza_text(stanzaPipeLine(text)):
        if word.isalnum():
            original_str_list.append(word)
            respelled_word = speller(word)
            if respelled_word != word:
                new_str_list.append(respelled_word)
            else:
                new_str_list.append("")
    return speller(text), DataFrame({"Original": original_str_list, "Corrected": new_str_list})


# the library has an indexer problem
# if checkIO_Filename_inputDir ("Spelling checker (via SpellChecker)",inputFilename, "NO input directory required", 'txt'):
#     print("going to spell")
#     outputFilename=IO_util.generate_output_file_name(inputFilename,outputDir,'.csv','Spell')
#     misspelledWordsList=statistics_corpus_util.spellingChecker(GUI_util.window,inputFilename,outputFilename)
#     if len(misspelledWordsList)>0:
#         openOutputFiles=True
#         filesToOpen.append(outputFilename)
#     else:
#         mb.showwarning(title='Spelling checker (via SpellChecker)', message='No misspelled/unusual words found in\n'+inputFilename)
# https://www.tutorialspoint.com/python_text_processing/python_spelling_check.htm
# def spellingChecker(window,inputFilename,outputFilename):
#     print("IN spellingChecker")
#     text = (open(inputFilename, "r", encoding="utf-8", errors="ignore").read())
#     spell = SpellChecker()
#     # SHOULD HAVE THIS FORMAT
#     # misspelled = spell.unknown(['let', 'us', 'wlak','on','the','groun'])
#     # string.punctuation doesn't include non-English punctuation at all
#     # https://stackoverflow.com/questions/265960/best-way-to-strip-punctuation-from-a-string
#     #text=text.translate(str.maketrans('', '', string.punctuation))
#     import re
#     #s = "string. With. Punctuation?"
#     text = re.sub(r'[^\w\s]','',text)
#     arr = text.split(" ")
#     print("len(arr)",len(arr))
#     # misspelled contains the list of misspelled words
#     misspelled = spell.unknown(arr)
#     print("len(misspelled)",len(misspelled))
#     #print ("misspelled",misspelled)
#     for word in misspelled:
#         print("word: ",word)
#         # Get the one `most likely` answer
#         print("correction: ",spell.correction(word))
#         # Get a list of `likely` options
#         print("candidates: ",spell.candidates(word))
#     return misspelled


def spellchecking_pyspellchecker(text: str, inputFilename) -> (str, DataFrame):
    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        3000,
        "Pyspellchecker spelling checker start",
        "Started running PYSPELLCHECKER spelling checker on " + inputFilename + " at",
        True,
        "",
        True,
        "",
        True,
    )

    from Stanza_functions_util import tokenize_stanza_text

    # :: pyspellchecker seems to remove punctuations.
    new_str_list = []
    original_str_list = []
    new_str_list_for_df = []
    import nltk.tokenize.treebank  # the module-level 'import nltk' is commented out; this call needs it

    treebank = nltk.tokenize.treebank.TreebankWordDetokenizer()
    speller = SpellChecker()
    # for word in nltk.word_tokenize(text):
    for word in tokenize_stanza_text(stanzaPipeLine(text)):
        if word.isalnum():
            original_str_list.append(word)
            respelled_word = stable_correction(speller, word)
            if respelled_word != word:
                new_str_list_for_df.append(respelled_word)
            else:
                new_str_list_for_df.append("")
        new_str_list.append(word)
    return treebank.detokenize(new_str_list), DataFrame(
        {"Original": original_str_list, "Corrected": new_str_list_for_df}
    )


def spellchecking_text_blob(text: str, inputFilename) -> (str, DataFrame):
    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        3000,
        "Textblob spelling checker start",
        "Started running TEXTBLOB spelling checker on " + inputFilename + " at",
        True,
        "",
        True,
        "",
        True,
    )
    new_str_list = []
    new_str_list_for_df = []
    original_str_list = []
    import nltk.tokenize.treebank  # the module-level 'import nltk' is commented out; this call needs it

    treebank = nltk.tokenize.treebank.TreebankWordDetokenizer()
    # for word in nltk.word_tokenize(text):
    from Stanza_functions_util import tokenize_stanza_text

    for word in tokenize_stanza_text(stanzaPipeLine(text)):
        if word.isalnum():
            original_str_list.append(word)
            respelled_word = Word(word).spellcheck()[0][0]
            if respelled_word != word:
                new_str_list_for_df.append(respelled_word)
            else:
                new_str_list_for_df.append("")
        new_str_list.append(word)
    return treebank.detokenize(new_str_list), DataFrame(
        {"Original": original_str_list, "Corrected": new_str_list_for_df}
    )


# not used
# def spellchecking_pytesseract(inputDir,outputDir):
#     misspelled = spell.unknown([word])
#     if misspelled == set():
#         return False,''
#     else:
#         for misspell in misspelled:
#             # Get the one `most likely` answer
#             return True, spell.correction(misspell)

# not used
# def spell_word_pytesseract(word, spell):
#     misspelled = spell.unknown([word])
#     if misspelled == set():
#         return False,''
#     else:
#         for misspell in misspelled:
#             # Get the one `most likely` answer
#             return True, spell.correction(misspell)
#
#     if spelling_checker_var:
#         if 'autocorrect' in checker_package:
#             spell = Speller(lang='en')
#         else:
#             spell = SpellChecker()
#         header_rows = [[token, sentence_number + 1, document_number + 1, sentence, document[1],IO_csv_util.dressFilenameForCSVHyperlink(document[2]) ,''] for document_number, document in
#                      enumerate(documents)
#                      for sentence_number, sentence in enumerate(document[0])
#                      for token in NLP.word_tokenize(sentence)]
#
#         list_to_check = header_rows
#         word_list = [elmt[0] for elmt in list_to_check]
#         word_freq_dict = dict(collections.Counter(word_list))
#         for word in list_to_check:
#             word.insert(1, word_freq_dict.get(word[0]))
#             if 'pyspellchecker' in checker_package:
#                 value_tuple = spell_word_pytesseract(word[0],spell)
#             else:
#                 return
#             if value_tuple[0]:
#                 word.append(value_tuple[1])  # returned similar word from check_edit_list
#                 word.append(word_freq_dict.get(value_tuple[1],0))  # returned similar word frequency from check_edit_list
#                 word.append('Typo?')
#             else:
#                 word.append('')
#                 word.append('')
#                 word.append('')
#             print(word)


def spellcheck(inputFilename, inputDir, checker_value_var, check_withinDir):
    folderID = 0
    fileID = 0

    autocorrect_df = pd.DataFrame({"Original": [], "Corrected": [], "Document ID": [], "Document": []})

    pyspellchecker_df = autocorrect_df.copy()
    textblob_df = autocorrect_df.copy()

    corrected_files_dir = os.path.join(inputDir, "spell_checked")
    make_directory(corrected_files_dir)

    if check_withinDir:
        files = IO_files_util.getFileList(inputFilename, inputDir, ".txt")
    else:
        files = IO_files_util.getFileList_SubDir(inputFilename, inputDir, ".txt")
    if len(files) == 0:
        return
    folderID += 1

    # if not check_withinDir:
    #     for folder, subs, files in os.walk(inputDir):
    #         print("\nProcessing folder " + str(folderID) + "/ " + os.path.basename(
    #              os.path.normpath(folder)))

    for filename in files:
        if check_withinDir:
            print("Processing file:", filename)
        # else:
        #     print("  Processing file:", filename)
        fileID = fileID + 1
        # inputFilenames_path = os.path.join(folder, filename)
        # with open(inputFilenames_path, 'r', encoding='utf-8', errors='ignore') as opened_file:
        with open(filename, encoding="utf-8", errors="ignore") as opened_file:
            print("  Processing file:", filename)
            originalText = opened_file.read()
            path_to_file = os.path.join(inputDir, filename)
            if checker_value_var == "*" or "autocorrect" in checker_value_var:
                text, csv = spellchecking_autocorrect(originalText, filename)
                csv["Document"] = [IO_csv_util.dressFilenameForCSVHyperlink(filename)] * csv.shape[0]
                csv["Document ID"] = [fileID] * csv.shape[0]
                autocorrect_df = pandas.concat([autocorrect_df, csv], ignore_index=True)
                autocorrect_df = autocorrect_df.drop_duplicates()
                print("AUTOCORRECT\n", text)

            if checker_value_var == "*" or "pyspellchecker" in checker_value_var:
                text, csv = spellchecking_pyspellchecker(originalText, filename)
                csv["Document"] = [IO_csv_util.dressFilenameForCSVHyperlink(filename)] * csv.shape[0]
                csv["Document ID"] = [fileID] * csv.shape[0]
                pyspellchecker_df = pandas.concat([pyspellchecker_df, csv], ignore_index=True)
                pyspellchecker_df = pyspellchecker_df.drop_duplicates()
                print("PYSPELLCHECKER\n", text)

            if checker_value_var == "*" or "textblob" in checker_value_var:
                text, csv = spellchecking_text_blob(originalText, filename)
                csv["Document"] = [IO_csv_util.dressFilenameForCSVHyperlink(filename)] * csv.shape[0]
                csv["Document ID"] = [fileID] * csv.shape[0]
                textblob_df = pandas.concat([textblob_df, csv], ignore_index=True)
                textblob_df = textblob_df.drop_duplicates()
                print("TEXTBLOB\n", text)

            head, tail = os.path.split(filename)
            # head is path, tail is filename

            corrected_files_path = os.path.join(corrected_files_dir, tail)
            with open(corrected_files_path, "w+", encoding="utf-8") as file_to_write:
                file_to_write.write(text)

    IO_user_interface_util.subdirectory_file_output_save(inputDir, corrected_files_path, "INPUT", "spell checker")

    mb.showwarning(
        title="Spell checking",
        message="Spell checker algorithms are not very accurate, perhaps pyspellchecker perfoming better than autocorrect and textblob performing the worse.\n\nThe spell checkers generate in output\n  1. corrected txt file(s) in a subdirectory 'spell_checked' of the input file and/or input directory;\n  2. csv files (one for each of the 3 available algorithms if run together) with the headers 'Original' and 'Corrected' that list all the words that would have been edited for misspellings in the output files.\n\nPLEASE, CAREFULLY INSPECT THE OUTPUT CSV FILE(S), DELETE ANY WRONGLY CORRECTED WORDS FROM EACH CELL UNDER THE 'Corrected' COLUMN, THEN, RUN THE 'Find & Replace string (Spelling checker cleaner)' SCRIPT TO EDIT THE ORIGINAL INPUT FILE(S).",
    )
    return autocorrect_df, pyspellchecker_df, textblob_df


def stanza_langid_pipeline():
    """Stanza's language identifier alone (no parser), downloading the multilingual model the first time."""
    try:
        return IO_internet_util.stanza_pipeline(lang="multilingual", processors="langid", verbose=False)
    except Exception as e:  # the multilingual model is not downloaded yet
        print("Downloading Stanza's language identification model (" + str(e) + ")")
        stanza.download(lang="multilingual", verbose=False)
        return IO_internet_util.stanza_pipeline(lang="multilingual", processors="langid", verbose=False)


# function implements three different approaches to language detection: langdetect, spacy, langid
# https://towardsdatascience.com/benchmarking-language-detection-for-nlp-8250ea8b67c
# TODO print all languages and their probabilities in a csv file, with Language, Probability, Document ID, Document (with hyperlink)


def language_detection(
    window, inputFilename, inputDir, outputDir, configFileName, openOutputFiles, chartPackage, dataTransformation
):

    folderID = 0
    fileID = 0
    filesToOpen = []

    outputFilenameCSV = IO_files_util.generate_output_file_name(
        inputFilename, inputDir, outputDir, ".csv", "lang_detect"
    )
    filesToOpen.append(outputFilenameCSV)

    files = IO_files_util.getFileList(inputFilename, inputDir, ".txt", silent=False, configFileName=configFileName)
    if len(files) == 0:
        return

    if IO_csv_util.openCSVOutputFile(outputFilenameCSV):
        return

    fieldnames = ["NLP Language Package", "Language", "Probability", "Document ID", "Document"]

    head, scriptName = os.path.split(os.path.basename(__file__))
    reminders_util.checkReminder(
        scriptName, reminders_util.title_options_language_detection, reminders_util.message_language_detection, True
    )

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        2000,
        "Analysis start",
        "Started running language detection algorithms at",
        True,
        "",
        True,
        "",
        True,
    )

    # Stanza's language identifier, loaded once, outside the for-loop. Only langid: MultilingualPipeline()
    # identified the language and then ran the full parser (tokenize, POS, lemma, constituency, dependency) on
    # every document, about a minute each, to use only doc.lang (#1724).
    nlp_stanza = stanza_langid_pipeline()

    lang_dict = dict(constants_util.languages)

    # One-time detector setup. These used to be rebuilt INSIDE the per-file loop below -- reloading the
    # spaCy model (spacy.load) and re-creating the langid identifier for every document made language
    # detection by far the slowest analysis (minutes on a corpus that other analyses cleared in seconds).
    # Load spaCy with the heavy components disabled: whole-document language detection (doc._.language)
    # only needs tokenization + the language_detector pipe, not tagger/parser/NER/lemmatizer.
    nlp_spacy = spacy.load("en_core_web_sm", disable=["tagger", "parser", "ner", "lemmatizer", "attribute_ruler"])
    # The parser is disabled (for speed), so add a cheap sentencizer BEFORE the language_detector --
    # some spacy-langdetect versions iterate doc.sents, which would otherwise raise "sentence
    # boundaries unset", break the loop, and leave the output CSV empty (then charting fails with
    # 'NoneType has no len()').
    if "sentencizer" not in nlp_spacy.pipe_names:
        nlp_spacy.add_pipe("sentencizer")
    try:
        Language.factory("language_detector", func=get_lang_detector)
    except Exception:
        pass  # factory already registered (global on the Language class) -- fine on repeat runs
    nlp_spacy.add_pipe("language_detector", last=True)
    lang_identifier = LanguageIdentifier.from_modelstring(model, norm_probs=True)

    with open(outputFilenameCSV, "w", encoding="utf-8", errors="ignore", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        docErrors_empty = 0
        docErrors_unknown = 0
        filenameSV = ""
        for filename in files:
            fileID = fileID + 1
            head, tail = os.path.split(filename)
            print("Processing file " + str(fileID) + "/" + str(len(files)) + " " + tail)
            with open(filename, encoding="utf-8", errors="ignore") as f_lang:
                text = f_lang.read()
            if len(text) == 0:
                print("  The file is empty. It will be discarded from processing.")
                docErrors_empty = docErrors_empty + 1
                continue
            # Detect on a SAMPLE of the document head, not the whole file. Language is uniform within a
            # document, so a generous head sample yields the same result; the 4 detectors (langdetect /
            # langid / spaCy / Stanza) otherwise each process the ENTIRE text of every file, which is what
            # made this slow on a large corpus (Harry Potter's book-length files). 20k chars (~3-4k words)
            # is far more than any detector needs.
            _LANG_SAMPLE_CHARS = 20000
            if len(text) > _LANG_SAMPLE_CHARS:
                text = text[:_LANG_SAMPLE_CHARS]
            # split text into paragraphs, paragraph = text.split('\n\n')
            # loop through paragraphs passing each para to detect_lang
            # value = detect_langs(paragraph)

            # text = opened_file.read()
            # head, tail = os.path.split(filename)
            # head is path, tail is filename
            try:
                value = detect_langs(text)
            except Exception:
                filenameSV = (
                    filename  # do not count the same document twice in this and the other algorithms that follow
                )
                docErrors_unknown = docErrors_unknown + 1
                print("  Unknown file read error.")
                continue

            # LANGDETECT ----------------------------------------------------------

            value = str(value[0]).split(":")
            # TODO MINO get the value from the list in constants_util
            language = value[0]
            language = lang_dict.get(language)
            probability = round(float(value[1]), 2)
            # https://pypi.org/project/langdetect/
            # langdetect supports 55 languages out of the box (ISO 639-1 codes)
            # af, ar, bg, bn, ca, cs, cy, da, de, el, en, es, et, fa, fi, fr, gu, he,
            # hi, hr, hu, id, it, ja, kn, ko, lt, lv, mk, ml, mr, ne, nl, no, pa, pl,
            # pt, ro, ru, sk, sl, so, sq, sv, sw, ta, te, th, tl, tr, uk, ur, vi, zh-cn, zh-tw
            # ISO codes https://en.wikipedia.org/wiki/List_of_ISO_639-1_codes
            print("   LANGDETECT", language, probability)
            # print('   LANGDETECT',value[0],value[1])  # [cs:0.7142840957132709, pl:0.14285810606233737, sk:0.14285779665739756]
            currentLine = [
                ["LANGDETECT", language, probability, fileID, IO_csv_util.dressFilenameForCSVHyperlink(filename)]
            ]

            # LANGID ----------------------------------------------------------

            language = value[0]
            language = lang_dict.get(language)
            probability = round(float(value[1]), 2)
            # LANGID ``langid.py`` comes pre-trained on 97 languages (ISO 639-1 codes given)
            # https://en.wikipedia.org/wiki/List_of_ISO_639-1_codes for ISO codes
            # https://pypi.org/project/langid/1.1.5/
            # af, am, an, ar, as, az, be, bg, bn, br,
            # bs, ca, cs, cy, da, de, dz, el, en, eo,
            # es, et, eu, fa, fi, fo, fr, ga, gl, gu,
            # he, hi, hr, ht, hu, hy, id, is, it, ja,
            # jv, ka, kk, km, kn, ko, ku, ky, la, lb,
            # lo, lt, lv, mg, mk, ml, mn, mr, ms, mt,
            # nb, ne, nl, nn, no, oc, or, pa, pl, ps,
            # pt, qu, ro, ru, rw, se, si, sk, sl, sq,
            # sr, sv, sw, ta, te, th, tl, tr, ug, uk,
            # ur, vi, vo, wa, xh, zh, zu
            # (the LANGID row is written below, after langid has run: it used to be appended here, a copy of
            # langdetect's language and probability)

            # spaCY ----------------------------------------------------------
            # (model + detector pipe built once above the loop -- not per file)
            try:
                doc = nlp_spacy(text)
            except Exception:
                if (
                    filename != filenameSV
                ):  # do not count the same document twice in this and the other algorithm that follows
                    docErrors_unknown = docErrors_unknown + 1
                    filenameSV = filename
                print("  spaCy Unknown file read error.")
                continue  # skip this file; do NOT abort the whole run (a break here truncated the CSV)
            value = doc._.language
            language = value["language"]
            language = lang_dict.get(language)
            probability = round(float(value["score"]), 2)
            # probability=round(value['score'],2)
            #
            print("   SPACY", language, probability)  # {'language': 'en', 'score': 0.9999978351575265}
            currentLine.append(
                ["spaCy", language, probability, fileID, IO_csv_util.dressFilenameForCSVHyperlink(filename)]
            )

            # (lang_identifier built once above the loop -- not per file)
            try:
                value = lang_identifier.classify(text)
            except Exception:
                if filename != filenameSV:
                    docErrors_unknown = docErrors_unknown + 1
                    filenameSV = filename
                print("  langid Unknown file read error.")
                continue  # skip this file; do NOT abort the whole run (a break here truncated the CSV)
            language = lang_dict.get(value[0], value[0])
            probability = round(float(value[1]), 2)
            print("   LANGID", language, probability)  # ('en', 0.999999999999998)
            currentLine.append(
                ["LANGID", language, probability, fileID, IO_csv_util.dressFilenameForCSVHyperlink(filename)]
            )

            # fastText (176 languages; language_fasttext_util) ----------------------------------------------
            try:
                code, probability = language_fasttext_util.detect(text)
            except Exception as e:
                print("  fastText language identification error:", e)  # noqa: T201 (beside the other detectors' lines)
            else:
                language = lang_dict.get(code, code)
                print("   FASTTEXT", language, probability)  # noqa: T201 (beside the other detectors' lines)
                currentLine.append(
                    ["fastText", language, probability, fileID, IO_csv_util.dressFilenameForCSVHyperlink(filename)]
                )

            # Stanza  ----------------------------------------------------------

            doc = nlp_stanza(text)
            language = doc.lang
            language = lang_dict.get(language)
            probability = float(1)
            print("   Stanza", language, probability)
            currentLine.append(
                ["Stanza", language, probability, fileID, IO_csv_util.dressFilenameForCSVHyperlink(filename)]
            )

            # currentLine.append([fileID, IO_csv_util.dressFilenameForCSVHyperlink(filename)])
            writer = csv.writer(csvfile)
            writer.writerows(currentLine)
            filenameSV = filename
    msg = ""
    if docErrors_empty == 0 and docErrors_unknown == 0:
        msg = str(fileID) + " documents successfully processed for language detection."
    else:
        if docErrors_empty > 0:
            msg = (
                str(fileID)
                + " documents processed for language detection.\n  "
                + str(docErrors_empty)
                + " document(s) found empty."
            )
        if docErrors_unknown > 0:
            if msg != "":
                msg = msg + "\n  " + str(docErrors_unknown) + " document(s) read with unknown errors."
            else:
                msg = (
                    str(fileID)
                    + " documents processed for language detection.\n  "
                    + str(docErrors_unknown)
                    + " document(s) read with unknown errors."
                )
        mb.showwarning(
            title="File read errors",
            message=msg
            + "\n\nFaulty files are listed in command line/terminal. Please, search for 'File read error' and inspect each file carefully.",
        )
    filesToOpen.append(outputFilenameCSV)
    IO_user_interface_util.timed_alert(
        GUI_util.window,
        1000,
        "Analysis end",
        "Finished running Language Detection at",
        True,
        "Languages detected are exported via the ISO 639 two-letter code. ISO 639 is a standardized nomenclature used to classify languages. Check the ISO list at https://en.wikipedia.org/wiki/List_of_ISO_639-1_codes.",
        True,
        startTime,
        True,
    )
    print(
        "Languages detected are exported via the ISO 639 two-letter code. ISO 639 is a standardized nomenclature used to classify languages. Check the ISO list at https://en.wikipedia.org/wiki/List_of_ISO_639-1_codes."
    )
    if chartPackage != "No charts":
        columns_to_be_plotted_yAxis = [[1, 1]]
        chart_title = "Frequency of Languages Detected by LANGDETECT, LANGID, spaCy, and Stanza"
        hover_label = []
        inputFilename = outputFilenameCSV
        # Charting is non-fatal: the CSV is already in filesToOpen, so a charting error (e.g. an empty
        # or single-value frequency table) must not lose the whole analysis -- log it and return the CSV.
        try:
            outputFiles = charts_util.run_all(
                columns_to_be_plotted_yAxis,
                inputFilename,
                outputDir,
                outputFileLabel="_bar_chart",
                chartPackage=chartPackage,
                dataTransformation=dataTransformation,
                chart_type_list=["bar"],
                chart_title=chart_title,
                column_xAxis_label_var="Language",
                hover_info_column_list=hover_label,
                count_var=1,
            )
            if chartPackage == "Excel" and outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)
        except Exception as _chart_e:
            print("Language detection: chart step skipped (" + str(_chart_e) + "); returning the CSV.")

    # if openOutputFiles:
    #     IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir)
    return filesToOpen


def get_lang_detector(nlp, name):
    return LanguageDetector()
