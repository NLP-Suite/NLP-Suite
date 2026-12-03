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
        "csv",
        "spellchecker",
        "textblob",
        "autocorrect",
        "stanfordcorenlp",
        "pandas",
        "collections",
        "fuzzywuzzy",
    ],
):
    sys.exit(0)

import collections
import csv
import math
import os
import re
import subprocess
from tkinter import filedialog
import tkinter.messagebox as mb

from autocorrect import Speller
from fuzzywuzzy import process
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


def generate_simple_csv(Dataframe):
    pass


# check within subdirectory
def check_for_typo_sub_dir(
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
    outputFileName_complete = IO_files_util.generate_output_file_name(
        "", inputDir, outputDir, ".csv", "WordSimil", str(similarity_value), "Edit_dist_algo", "NERs", "Full-table"
    )
    outputFileName_simple = IO_files_util.generate_output_file_name(
        "", inputDir, outputDir, ".csv", "WordSimil", str(similarity_value), "Edit_dist_algo", "NERs", "Concise-table"
    )
    filesToOpen = []
    if inputDir == "":
        return
    subdir = [f.path for f in os.scandir(inputDir) if f.is_dir()]
    if subdir == []:
        mb.showwarning(
            title="Check Subdir option",
            message="There are no sub directories under the selected input directory\n\n"
            + inputDir
            + "\n\nPlease, uncheck your subdir option if you want to process this directory and try again.",
        )
    df_list = []
    for dir in subdir:
        dfs = check_for_typo(
            inputDir,
            outputDir,
            inputCsvDictionaryFile,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            NERs,
            similarity_value,
            by_all_tokens_var,
        )
        df_list.append(dfs)
    if len(df_list) > 0:
        df_complete_list = [df[0] for df in df_list]
        df_simple_list = [df[1] for df in df_list]
        df_complete = pd.concat(df_complete_list, ignore_index=True)
        df_simple = pd.concat(df_simple_list, ignore_index=True)
        df_simple.to_csv(outputFileName_simple, encoding="utf-8", index=False)
        df_complete.to_csv(outputFileName_complete, encoding="utf-8", index=False)

        filesToOpen.append(outputFileName_simple)
        filesToOpen.append(outputFileName_complete)

        outputFiles = charts_util.plot(
            outputFileName_simple,
            outputDir,
            columns=["Typo?"],
            title="Frequency of Potential Typos",
            x_label="Typo",
            file_label="Leven_spell",
            group_by=None,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        if openOutputFiles == True:
            IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir)
            filesToOpen = []  # empty the list to avoid opening files twice

    return filesToOpen


# the check for typo function
# check whether a single word is considered as typo within a list of words
# design choice for this algorithm:
#   if the word is shorter than user-supplied word length (default 4 characters):
#       1 or more character mistake will be considered as typo should use 1 only for longer words
#   else (the word is longer than or equal to user-supplied word length (default 4 characters):
#       2 or more character mistake will be considered as typo; DEFAULT

# checklist contains words with more than 1 time of appearance
# similarity_value is the gaging_difference attribute

# -------------------Angel-----------------End of fuzzywuzzy


def check_word_similarity(input_word, checklist, similarity_value):  # similarity_value will be on a scale 1-100
    # TODO see also pyslpellchecker https://pypi.org/project/pyspellchecker/ which is based on
    #   Peter Norvig’s blog post on setting up a simple spell checking algorithm based on Levenshtein's edit distance
    # Similarity is a true Levenshtein edit distance computed in string_similarity_util. It used to be
    # fuzzywuzzy's fuzz.ratio, which silently degraded to difflib's Ratcliff/Obershelp matcher whenever the
    # optional python-Levenshtein C library was absent -- so the score depended on the installation, and the
    # comparison was case-sensitive ('COBB' vs 'Cobb' scored 25, and the same name was read as two).
    match = string_similarity_util.best_match(input_word, checklist, similarity_value)
    if match is None:
        return False, "", ""
    matched_word, matched_frequency, score, edit_distance = match
    return True, matched_word, matched_frequency


# -------------------Angel-----------------End of fuzzywuzzy


# the main checking function, takes input:
#   CoreNLPDirectory, inputDir, output_file_path
# now checking for NER list ['CITY', 'LOCATION', 'PERSON']
# output csv header list: ['NNPs', 'sentenceID', 'DocumentID', 'fileName', 'NamedEntity', 'potential_Typo']


# using Levenshtein distance to check for typos
def check_for_typo(
    inputDir,
    outputDir,
    inputCsvDictionaryFile,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    NERs,
    similarity_value,
    by_all_tokens_var,
):

    def find_similar_words(word, true_spellings, threshold=95):
        exact_match = [w for w in true_spellings if w == word]
        if exact_match:
            return [(exact_match[0], 100)]
        similar = process.extractBests(word, true_spellings, score_cutoff=threshold)
        return similar

    def preprocess_word_list(word_list, true_spellings):
        processed_words = {}
        for word in word_list:
            if len(word) > 3 and word.isalpha():
                lower_word = word.lower()
                if lower_word in true_spellings:
                    processed_words[word] = "Correct spell"
                elif word[0].isupper():
                    processed_words[word] = "Potential new spell"
                else:
                    processed_words[word] = "Unknown"
        return processed_words

    def check_spell(word, sentence, processed_words, speller, true_spellings):
        similar_words = find_similar_words(word, true_spellings)
        if similar_words and similar_words[0][1] == 100:
            return word, "Correct spell", similar_words

        if word in processed_words:
            status = processed_words[word]
            if status == "Unknown":
                corrected = stable_correction(speller, word)
                if corrected != word:
                    return corrected, "Potential typo", similar_words
                else:
                    return word, "Not a spell", []
            elif status == "Potential new spell":
                return word, status, similar_words
            else:
                return word, status, []
        else:
            return word, "Not a spell", []

    def find_unused_spells(true_spellings, words_in_book):
        return true_spellings - set(words_in_book)

    def find_potential_new_spells(documents, true_spellings):
        potential_spells = set()
        for document in documents:
            for sentence in document[0]:
                words = sentence.split()
                for word in words:
                    if word.isalpha() and len(word) > 3 and word not in true_spellings:
                        if identify_potential_spell(sentence, word, true_spellings):
                            potential_spells.add(word)
        return potential_spells

    def analyze_processed_words(processed_words, true_spellings):
        correct_spells = set()
        potential_new_spells = set()
        potential_typos = set()

        for word, status in processed_words.items():
            if status == "Correct spell":
                correct_spells.add(word)
            elif status == "Potential new spell":
                potential_new_spells.add(word)
            elif status == "Unknown":
                potential_typos.add(word)

        unused_spells = true_spellings - set(word for word in correct_spells)

        return correct_spells, potential_new_spells, potential_typos, unused_spells

    def identify_potential_spell(sentence, word, true_spellings):
        lower_sentence = sentence.lower()
        lower_word = word.lower()

        spell_patterns = [
            r"\b" + re.escape(lower_word) + r"!",
            r'"' + re.escape(lower_word) + r'"',
            r"cast.*" + re.escape(lower_word),
            r"spell.*" + re.escape(lower_word),
            r"incantation.*" + re.escape(lower_word),
            r"wand.*" + re.escape(lower_word),
            r"shouted.*" + re.escape(lower_word),
            r"yelled.*" + re.escape(lower_word),
        ]

        if any(re.search(pattern, lower_sentence) for pattern in spell_patterns):
            return True

        if lower_word in true_spellings:
            return True

        return False

    def write_additional_analysis(
        correct_spells,
        potential_new_spells,
        potential_typos,
        unused_spells,
        outputDir,
        true_spellings,
        word_occurrences,
    ):
        output_file = os.path.join(outputDir, "spell_analysis.csv")
        with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
            csvwriter = csv.writer(csvfile)
            csvwriter.writerow(
                [
                    "Category",
                    "Spell in Dict",
                    "Spell in Book",
                    "Book ID",
                    "Book File",
                    "Sentence Number",
                    "Sentence Content",
                    "Status",
                ]
            )

            def get_closest_true_spelling(word):
                similar_words = process.extractOne(word, true_spellings)
                if similar_words:
                    return similar_words[0]
                return word

            for word in identified_words:
                if word in true_spellings:
                    category = "Correct Spell"
                    status = "Exact match in dictionary"
                else:
                    category = "Potential New Spell"
                    status = "Similar spell found"
                true_spell = get_closest_true_spelling(word) if category != "Correct Spell" else word
                occurrences = word_occurrences.get(word, [])
                for filename, sentence_number, book_id, sentence_content in occurrences:
                    csvwriter.writerow(
                        [category, true_spell, word, book_id, filename, sentence_number, sentence_content, status]
                    )

            for spell in sorted(unused_spells):
                csvwriter.writerow(["Unused Spell", spell, "", "", "", "", "", "Not found in text"])

        return output_file

    filesToOpen = []
    all_header_rows_dict = []
    ner_dict = {}
    all_words_in_documents = set()
    word_occurrences = {}  # Key: word, Value: list of (filename, sentence_number)
    # The tool runs on whichever NLP package was selected in the NLP Suite setup, so the Stanford CoreNLP
    # directory is demanded ONLY when CoreNLP is that package; Stanza/spaCy users are not sent off to
    # install Java and CoreNLP for a tool that no longer needs them.
    CoreNLPDir = ""
    if config_aware_parser_util.requires_CoreNLP():
        # check that the CoreNLPdir has been setup
        CoreNLPDir, existing_software_config, errorFound = IO_libraries_util.external_software_install(
            "file_spell_checker_util", "Stanford CoreNLP", "", silent=False, errorFound=False
        )

        if CoreNLPDir == None or CoreNLPDir == "":
            return
    if by_all_tokens_var or inputCsvDictionaryFile != "":
        pass
    elif NERs[0] == "*":
        NERs = ["CITY", "LOCATION", "PERSON", "COUNTRY", "STATE_OR_PROVINCE", "ORGANIZATION"]
    else:
        pass
    documents = []
    folderID = 0
    fileID = 0
    # subfolder=[]#angel
    # nFiles = nFolders = 0#angel

    # read dictionary file
    if inputCsvDictionaryFile != "":
        df = pd.read_csv(inputCsvDictionaryFile, encoding="utf-8", on_bad_lines="skip")
        # only the first columns matters; any other column is ignored
        true_spellings = df.iloc[:, 0]
        # convert to a set of unique, distinct value
        true_spellings = set(true_spellings)

        # Check if there is repetition in the dictionary file

        if len(true_spellings) != len(df):
            print("There are repeated words in the dictionary file.")
            return
        else:
            print("All words in the dictionary file are distinct.")
        # print("Dictionary file read successfully. And it contains ", len(true_spellings), " words.")
        # print(true_spellings)
    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window, 3000, "Word similarity start", "Started running Word similarity at", True, "", True, "", True
    )

    # Warn BEFORE any parsing: CITY/COUNTRY/STATE_OR_PROVINCE exist only in CoreNLP's model, so under
    # Stanza/spaCy they match nothing and the run would end with an empty output the user would read as
    # 'no misspellings found'.
    if not by_all_tokens_var and inputCsvDictionaryFile == "":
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
                return
            mb.showwarning(
                title="NER tags not available",
                message="The NER tag(s) " + ", ".join(unsupported) + " are only computed by Stanford "
                "CoreNLP.\n\n" + package + ", the NLP package selected in the NLP Suite setup, uses a model "
                "in which cities, states and countries are all a single LOCATION entity.\n\nThe run will "
                "continue using the remaining tag(s): " + ", ".join(usable) + ".",
            )
            NERs = usable

    # The CoreNLP SERVER is a Java process, so it is started only when CoreNLP is the configured package.
    # Stanza and spaCy run in-process and need nothing started or torn down.
    p = None
    if config_aware_parser_util.requires_CoreNLP():
        # TODO which annotators is it using? We do not need all annotators! Sentence splitter and tokenizer (and NER)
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
        # wait until the server answers on its default port, not a fixed 5 s (docs/future-work.md §6.5)
        if not IO_internet_util.wait_for_server(9000, process=p):
            print("Stanford CoreNLP: the server did not answer on port 9000; trying anyway.")  # noqa: T201

    print(
        "Starting to run "
        + config_aware_parser_util.configured_package_language()[0]
        + " to prepare data for each folder and file."
    )

    # Built ONCE, outside the per-file loop. It used to be rebuilt for every file, which was merely
    # wasteful for CoreNLP (an HTTP client) but would reload the whole Stanza/spaCy model per document.
    NLP = config_aware_parser_util.get_parser(CoreNLPDir)

    files = IO_files_util.getFileList("", inputDir, fileType="txt", silent=False, configFileName="")
    nDocs = len(files)
    if nDocs == 0:
        return
    fileID = 0
    for filename in files:
        # for folder, subs, files in os.walk(inputDir):
        #     nFolders = len(subs) + 1
        #     folderID += 1
        #     print("\nProcessing folder " + str(folderID) + "/" + str(nFolders) + ": " + os.path.basename(
        #         os.path.normpath(folder)))
        #     fileID = 0
        book_id = 0
        # for filename in files:
        book_id += 1
        fileID += 1
        if not filename.endswith(".txt"):
            continue
        # print("  Processing file " + str(fileID) + "/" + str(len(files)) + ": " + filename)
        print("Processing file " + str(fileID) + "/" + str(len(files)) + ": " + filename)
        # dir_path = os.path.join(folder, filename)
        dir_path = os.path.join(inputDir, filename)
        with open(dir_path, encoding="utf-8", errors="ignore") as src:
            text = src.read().replace("\n", " ")
            text = text.replace("%", "percent")

        sentences = sentence_split_stanza_text(stanzaPipeLine(text))
        documents.append([sentences, filename, dir_path])

        for sentence_number, sentence in enumerate(sentences):
            words = re.findall(r"\b\w+\b", sentence)
            for word in words:
                if word.isalpha() and len(word) > 3:
                    lower_word = word
                    all_words_in_documents.add(lower_word)
                    if lower_word not in word_occurrences:
                        word_occurrences[lower_word] = []
                    word_occurrences[lower_word].append((filename, sentence_number + 1, book_id, sentence))
    identified_words = set()
    print("~~~all_words_in_documents: ", all_words_in_documents)
    print(true_spellings)
    for word in all_words_in_documents:
        if word in true_spellings:
            identified_words.add(word)
        else:
            similar_words = find_similar_words(word, true_spellings)
            if similar_words:
                identified_words.add(word)
    print("~~~identified_words: ", identified_words)
    # IO_util.timed_alert(GUI_util.window, 5000, 'Word similarity', 'Finished preparing data...\n\nProcessed '+str(folderID)+' subfolders and '+str(fileID)+' files.\n\nNow running Stanford CoreNLP to get NER values on every file processed... PLEASE, be patient. This may take a while...')
    if by_all_tokens_var:
        # TODO header_rows ends up including filename as well; must only include the words in the documents
        # processed_word_list = []
        # header_rowID=0
        # processed_wordID=0
        # for document_number, document in enumerate(documents):
        #     for sentence_number, sentence in enumerate(document[0]):
        #         for word in NLP.word_tokenize(sentence):
        #             if (len(word) > 3) and (word not in processed_word_list) and (word.isalpha()):
        #                 processed_wordID = processed_wordID + 1
        #                 speller = SpellChecker()
        #                 respelled_word = stable_correction(speller, word)
        #                 # print("      Processing DISTINCT word " + str(processed_wordID) + "/" + str(
        #                 #     len(distinct_word_list)) + ": " + word)
        #                 if respelled_word != word:
        #                     header_rows = [[word, respelled_word, sentence_number + 1, document_number + 1, sentence, document[1],
        #                                     IO_csv_util.dressFilenameForCSVHyperlink(document[2]), '']]
        #                     # value_tuple = check_word_similarity(word, checker_against, similarity_value)  # Angel
        #                     # value_tuple = check_word_similarity(word, header_rows, similarity_value)  # Angel
        #                     # if value_tuple[0]:  # a close match been found
        #                     #     header_row.append(value_tuple[1])  # returned similar word from check_edit_list
        #                     #     header_row.append(
        #                     #         value_tuple[2])  # returned similar word frequency from check_edit_list
        #                     #     header_row.append('Typo?')
        #                     #     header_row_list_final.append(header_row)
        #                     distinct_word_list.append(word)

        header_rows = [
            [
                token,
                sentence_number + 1,
                document_number + 1,
                sentence,
                document[1],
                IO_csv_util.dressFilenameForCSVHyperlink(document[2]),
                "",
            ]
            for document_number, document in enumerate(documents)
            for sentence_number, sentence in enumerate(document[0])
            for token in NLP.word_tokenize(sentence)
        ]  # document[1]: filename, document[0]:sentences
        temp = [elmt[0] for elmt in header_rows]  # list of all tokens
        all_header_rows_dict = [(item, count) for item, count in collections.Counter(temp).items() if count > 1]
        header_row_list_to_check = header_rows

    else:
        print("Running NER on each file...")
        print("documents: ", documents)

        NER = [
            [
                ners[0],
                sentence_number + 1,
                document_number + 1,
                sentence,
                document[1],
                IO_csv_util.dressFilenameForCSVHyperlink(document[2]),
                ners[1],
            ]
            for document_number, document in enumerate(documents)
            for sentence_number, sentence in enumerate(document[0])
            for ners in NLP.ner(sentence)
            if ners[1] in NERs
        ]
        ner_dict = {}
        for each_ner in NERs:
            temp = [
                elmt[0] for elmt in NER if elmt[-1] == each_ner
            ]  # list of all tokens that belong to specified NER categories
            ner_dict[each_ner] = [(item, count) for item, count in collections.Counter(temp).items() if count > 1]
        # Testing why NRE is empty
        # print("NER: ", NER)
        # print("Sample document:", documents[0] if documents else "Documents is empty")
        # test_sentence = documents[0][0][0] if documents and documents[0] and documents[0][0] else "This is a test sentence with John Doe and New York."
        # print("NER test:", NLP.ner(test_sentence))
        # NER = []
        # for document_number, document in enumerate(documents):
        #     for sentence_number, sentence in enumerate(document[0]):
        #         ners = NLP.ner(sentence)
        #         print(f"Sentence {sentence_number}: {sentence}")
        #         print(f"NERs found: {ners}")
        #         for ner in ners:
        #             if ner[1] in NERs:
        #                 NER.append([ner[0], sentence_number + 1, document_number + 1, sentence, document[1],
        #                             IO_csv_util.dressFilenameForCSVHyperlink(document[2]), ner[1]])
        #
        # print("Final NER:", NER)
        # End of test
        header_row_list_to_check = NER
        # word_list = [elmt[0] for elmt in header_row_list_to_check]
        word_list = []
        for document in documents:
            for sentence in document[0]:
                ners = NLP.ner(sentence)

                for token, entity_type in ners:
                    word_list.append(token)

        word_list = list(set(word_list))
        processed_words = preprocess_word_list(word_list, true_spellings)
        print("Now word_list: ", word_list)
        unused_spells = find_unused_spells(true_spellings, set(word_list))
        potential_new_spells = find_potential_new_spells(documents, true_spellings)

    # word_list contains all the first element - token - of each row, i.e., a list of all words
    word_list = [elmt[0] for elmt in header_row_list_to_check]
    distinct_word_list = set(word_list)
    word_freq_dict = dict(collections.Counter(word_list))
    # convert word_list to set to obtain a list of DISTINCT words
    # for each element in list_to_check, it is in this format:
    # word, NamedEntity, sentenceID, documentID, fileName

    print(
        "Finished running Stanford CoreNLP to prepare data for folder "
        + str(folderID)
        + " and "
        + str(fileID)
        + " files."
    )
    print(
        "   Processed "
        + str(len(header_row_list_to_check))
        + " words and "
        + str(len(distinct_word_list))
        + " DISTINCT words. Now computing spelling and word differences for DISTINCT words..."
    )
    # IO_util.timed_alert(GUI_util.window, 5000, 'Word similarity', 'Finished running Stanford CoreNLP...\n\nProcessed '+str(len(list_to_check))+' words.\n\nNow computing word differences... PLEASE, be patient. This may take a while...')
    # These headers reflect the items returned from the processing above
    # THEIR ORDER CANNOT BE CHANGED, UNLESS ABOVE ORDER OF PROCESSING IS ALSO CHANGED
    # These headers are then used selectively for the output (see headers2)
    headers1 = [
        "Words",
        "Word frequency in document",
        "Sentence ID",
        "Document ID",
        "Sentence",
        "Document",
        "Document path",
        "Named Entity (NER)",
        "Similar word in directory",
        "Similar-word frequency in directory",
        "Typo?",
        "Corrected Word",
        "Spell Status",
        "Similar Words in Dictionary",
    ]
    # Angel: header_row_list_to_check are list of all rows with token and meta-data information
    header_row_list_final = []  # Angel: header_row_list_final are list of all rows that appear in final output
    processed_word_list = []  # keeps track of words processed before
    if by_all_tokens_var:
        # headers 2 rearranges the headers but must have the same values
        headers2 = [
            "Words",
            "Word frequency in document",
            "Similar word in directory",
            "Similar-word frequency in directory",
            "Typo?",
            "Number of documents processed",
            "Sentence ID",
            "Sentence",
            "Document ID",
            "Document",
            "Document path",
            "Processed directory",
            "Corrected Word",
            "Spell Status",
            "Similar Words in Dictionary",
        ]
        headers2.extend(["Corrected Word", "Spell Status"])
        header_rowID = 0
        processed_wordID = 0
        # Built ONCE, before the loop. It used to be built at the point of the respelled_word call BELOW the
        # check_spell() call that already needs it, which made 'speller' a local read before assignment:
        # the first word longer than 3 characters raised UnboundLocalError and the run died.
        speller = SpellChecker()
        word_index = headers1.index("Words")
        sentence_index = headers1.index("Sentence")
        document_index = headers1.index("Document")
        for header_row in header_row_list_to_check:
            header_rowID += 1
            word = header_row[word_index]
            sentence = header_row[sentence_index]
            document = header_row[document_index]
            header_row.insert(1, word_freq_dict.get(word))
            checker_against = all_header_rows_dict
            if (len(word) > 3) and (word not in processed_word_list) and (word.isalpha()):
                processed_wordID = processed_wordID + 1
                corrected_word, spell_status, similar_words = check_spell(
                    word, sentence, processed_words, speller, true_spellings
                )
                header_row.append(corrected_word)
                header_row.append(spell_status)
                speller = SpellChecker()
                respelled_word = stable_correction(speller, word)
                # print("      Processing DISTINCT word " + str(processed_wordID) + "/" + str(len(distinct_word_list)) + " Row " + str(header_rowID) + "/" + str(len(header_row_list_to_check)) + ":" + word)
                print(
                    "      Processing DISTINCT word "
                    + str(processed_wordID)
                    + "/"
                    + str(len(distinct_word_list))
                    + ": "
                    + word
                )
                # else:
                #    respelled_word = word
                if similar_words:
                    header_row.append(", ".join([f"{w}({s})" for w, s in similar_words]))
                else:
                    header_row.append("")
                if respelled_word != word:
                    # should check edit distance only if the word is misspelled
                    # value_tuple = check_edit_dist(word, checker_against, similarity_value)
                    value_tuple = check_word_similarity(word, checker_against, similarity_value)  # Angel
                    # else:
                    #    value_tuple=[False, '', '']
                    if value_tuple[0]:  # a close match been found
                        header_row.append(value_tuple[1])  # returned similar word from check_edit_list
                        header_row.append(value_tuple[2])  # returned similar word frequency from check_edit_list
                        header_row.append("Typo?")
                        header_row_list_final.append(header_row)
                # else:
                # header_row.append('')
                # header_row.append('')
                # header_row.append('')
                if spell_status in ["Potential typo", "Potential new spell"]:
                    value_tuple = check_word_similarity(word, checker_against, similarity_value)
                    if value_tuple[0]:  # a close match been found
                        header_row.append(value_tuple[1:])  # returned similar word from check_edit_list
                        # header_row.append(value_tuple[2])  # returned similar word frequency from check_edit_list
                        header_row.append("Typo?")
                        header_row_list_final.append(header_row)
            # print("      Processing word " + str(header_rowID) + "/" + str(len(header_row_list_to_check)) + ":" + word)
            if word not in processed_word_list:
                processed_word_list.append(word)

    # Processing by NER tag
    else:
        # headers 2 rearranges the headers but must have the same values
        # it includes the NER tag
        headers2 = [
            "Words",
            "Named Entity (NER)",
            "Word frequency in document",
            "Similar word in directory",
            "Similar-word frequency in directory",
            "Typo?",
            "Number of documents processed",
            "Sentence ID",
            "Sentence",
            "Document ID",
            "Document",
            "Document path",
            "Processed directory",
            "Corrected Word",
            "Spell Status",
            "Similar Words in Dictionary",
        ]
        for header_row in header_row_list_to_check:
            word = header_row[0]
            speller = SpellChecker()  # Angel
            respelled_word = stable_correction(speller, word)  # Angel
            if word not in processed_word_list and respelled_word != word:  # Angel
                header_row.insert(1, word_freq_dict.get(word))
                # [('word', Count:int)]
                for each_ner in NERs:
                    if header_row[-1] == each_ner:
                        checker_against = ner_dict.get(each_ner)
                        # value_tuple = check_edit_dist(word[0], checker_against, similarity_value)
                        value_tuple = check_word_similarity(word[0], checker_against, similarity_value)  # Angel
                        if value_tuple[0]:
                            header_row.append(value_tuple[1])  # returned similar word from check_edit_list
                            header_row.append(value_tuple[2])  # returned similar word frequency from check_edit_list
                            header_row.append("Typo?")
                            header_row_list_final.append(header_row)  # Angel
                    # else:#Angel
                    #    header_row.append('')#Angel
                    #    header_row.append('')#Angel
                    #    header_row.append('')#Angel
                processed_word_list.append(word)  # Angel
    correct_spells, potential_new_spells, potential_typos, unused_spells = analyze_processed_words(
        processed_words, true_spellings
    )
    analysis_file = write_additional_analysis(
        correct_spells,
        potential_new_spells,
        potential_typos,
        unused_spells,
        outputDir,
        true_spellings,
        word_occurrences,
    )
    filesToOpen.append(analysis_file)
    # df = pd.DataFrame(header_row_list_to_check, columns=headers1)
    df = pd.DataFrame(header_row_list_final, columns=headers1)
    df["Number of documents processed"] = None  # Add this line to initialize the column
    for index, row in df.iterrows():
        if row["Similar-word frequency in directory"] != None:
            tmp = df[df["Words"] == row["Similar word in directory"]]
            df.loc[index, "Number of documents processed"] = tmp.Document.nunique()  # count number of distinct elements
    df["Processed directory"] = IO_csv_util.dressFilenameForCSVHyperlink(inputDir)
    df = df[headers2]

    # complete includes all repeats
    df_complete = df[headers2]

    # simple excludes all repeats
    df_simple = df.drop_duplicates(subset=["Words", "Document ID"], keep="last")

    if by_all_tokens_var:
        outputFileName_complete = IO_files_util.generate_output_file_name(
            "",
            inputDir,
            outputDir,
            ".csv",
            "WordSimil",
            str(similarity_value),
            "Edit_dist_algo",
            "header_rows",
            "Full-table",
        )
        outputFileName_simple = IO_files_util.generate_output_file_name(
            "",
            inputDir,
            outputDir,
            ".csv",
            "WordSimil",
            str(similarity_value),
            "Edit_dist_algo",
            "header_rows",
            "Concise-table",
        )
    else:
        outputFileName_complete = IO_files_util.generate_output_file_name(
            "", inputDir, outputDir, ".csv", "WordSimil", str(similarity_value), "Edit_dist_algo", "NERs", "Full-table"
        )
        outputFileName_simple = IO_files_util.generate_output_file_name(
            "",
            inputDir,
            outputDir,
            ".csv",
            "WordSimil",
            str(similarity_value),
            "Edit_dist_algo",
            "NERs",
            "Concise-table",
        )
    if len(df_simple) > 0 and len(df_complete) > 0:
        df_simple.to_csv(outputFileName_simple, encoding="utf-8", index=False)
        df_complete.to_csv(outputFileName_complete, encoding="utf-8", index=False)
        filesToOpen.append(outputFileName_simple)
        filesToOpen.append(outputFileName_complete)

        filesToOpen.append(outputFileName_simple)
        filesToOpen.append(outputFileName_complete)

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

        outputFiles = charts_util.plot(
            outputFileName_simple,
            outputDir,
            columns=["Typo?"],
            title="Frequency of Potential Typos",
            x_label="Typo",
            file_label="Leven_spell",
            group_by=None,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir)
        filesToOpen = []  # empty the list to avoid opening files twice

    NLP.close()
    if p is not None:  # only CoreNLP starts a Java server; there is nothing to kill for Stanza/spaCy
        p.kill()

    return filesToOpen


def spelling_checker_cleaner(window, inputFilename, inputDir, outputDir, openOutputFiles, configFileName):
    mb.showwarning(
        title="Find & Replace csv file (with 'Original' and 'Corrected' headers)",
        message="Please, select the csv file that contains the information about words that need correcting.\n\nMostly likely this file was created by the spell checker algorithms and edited by you keeping only correct entries.\n\nThe Find & Replace will expect 2 column headers 'Original' and 'Corrected'.\n\nPlease, make sure that your csv file has those characteristics.",
    )
    # initialdir=initialFolder,
    csv_spelling_file = filedialog.askopenfilename(
        title="Select INPUT csv spelling file (with 'Original' and 'Corrected' headers)",
        filetypes=[("csv files", "*.csv")],
    )  # https://docs.python.org/3/library/dialog.html
    if csv_spelling_file == "":
        return
    df = pd.read_csv(csv_spelling_file, encoding="utf-8", on_bad_lines="skip")
    try:  # make sure the csv have two columns of "original" and "corrected"
        original = df["Original"]
        corrected = df["Corrected"]
    except Exception:
        mb.showwarning(
            title="CSV file error",
            message="The selected csv file does not have the expected format. The Find & Replace expects 2 column headers 'Original' and 'Corrected'.\n\nPlease, make sure that your csv file has those characteristics and try again.",
        )
        print(
            "The selected csv file does not have the expected format. The Find & Replace expects 2 column headers 'Original' and 'Corrected'.\n\nPlease, make sure that your csv file has those characteristics and try again."
        )
        return
    # preparting the input to the cleaning function: lists of words to replace
    input_original = []
    input_corrected = []
    for i in range(len(original)):
        # the correction can be empty string or NaN,
        #   then both original and corrected will be added to the input lists
        # if (isinstance(corrected[i], str) and corrected[i] != '') or (not math.isnan(corrected[i])):
        if isinstance(corrected[i], str) or (math.isnan(corrected[i])):
            input_original.append(original[i])
            if math.isnan(corrected[i]):
                corrected[i] = ""
            input_corrected.append(corrected[i])
    file_cleaner_util.find_replace_string(
        window, inputFilename, inputDir, outputDir, configFileName, openOutputFiles, input_original, input_corrected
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
            print("   LANGID", language, probability)  # ('en', 0.999999999999998)
            currentLine.append(
                ["LANGID", language, probability, fileID, IO_csv_util.dressFilenameForCSVHyperlink(filename)]
            )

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
