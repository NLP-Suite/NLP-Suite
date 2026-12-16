# Written by Roberto Franzosi
# Modified by Cynthia Dong (Fall 2019-Spring 2020)
# Wordnet_bySentenceID written by Yi Wang (April 2020)

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "semantic_aggregation_FrameNet_VerbNet_WordNet_main", ["os", "tkinter", "pandas"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
from tkinter import ttk
import tkinter.messagebox as mb

import pandas as pd

import config_util
import CoNLL_util
import GUI_IO_util
import GUI_theme_util as theme
import html_annotator_dictionary_util
import IO_files_util
import reminders_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________

pd.set_option("display.max_columns", 500)
# DocumentID    DocumentName    SenetenceID     (FullSentence)
# written by Yi Wang April 2020


def zoom_out_from_texts(
    semantic_aggregation_util,
    *,
    outputDir,
    inputFilename,
    inputDir,
    noun_verb,
    knowledge_base,
    WordNetDir,
    config_filename,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    keywords,
):
    """Zoom OUT/UP from the texts: the nouns or verbs of the corpus's CoNLL table (the newest found, parsed with
    the package set in the setup), aggregated as the "lemmatized words in csv file" option does. Returns the
    files written, or None when there is no CoNLL table (the user is offered Parsers & annotators)."""
    conlls = CoNLL_util.find_corpus_CoNLL(outputDir, inputFilename, inputDir)
    if not conlls:
        if mb.askyesno(
            title="No CoNLL table",
            message="Zoom OUT/UP from the texts reads the nouns and verbs of a CoNLL table of your corpus, and "
            "none was found.\n\nOpen Parsers & annotators now to parse the corpus?\n\n"
            "(Then come back and press Run again: this option finds the CoNLL table itself.)",
        ):
            run_script_util.run_script("parsers_annotators_main.py")
        return None
    _noun_form, noun_lemma, _verb_form, verb_lemma = CoNLL_util.get_nouns_verbs_CoNLL(conlls[0], outputDir)
    lemma_csv = noun_lemma if noun_verb == "NOUN" else verb_lemma
    outputFiles = semantic_aggregation_util.aggregate(
        knowledge_base,
        WordNetDir,
        lemma_csv,
        outputDir,
        config_filename,
        noun_verb,
        openOutputFiles,
        chartPackage,
        dataTransformation,
        "English",  # WordNet, VerbNet and FrameNet are English
        keywords,
    )
    if isinstance(outputFiles, str):
        outputFiles = [outputFiles]
    return [lemma_csv] + list(outputFiles or [])


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import semantic_aggregation_WordNet_util
    import semantic_aggregation_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    csv_file = csv_file_var.get()
    noun_verb = noun_verb_menu_var.get()
    knowledge_base = knowledge_base_pick()
    disambiguate_var = globals()["disambiguate_var"].get()
    disaggregate_var = globals()["disaggregate_var"].get()
    wordNet_keyword_list = globals()["wordNet_keyword_list"]
    annotate_file_var = globals()["annotate_file_var"].get()
    aggregate_lemmatized_var = globals()["aggregate_lemmatized_var"].get()
    extract_nouns_verbs_from_CoNLL_var = globals()["extract_nouns_verbs_from_CoNLL_var"].get()
    aggregate_bySentenceID_var = globals()["aggregate_bySentenceID_var"].get()
    dict_WordNet_filename_var = globals()["dict_WordNet_filename_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()
    filesToOpen = []  # Store all files that are to be opened once finished

    # get the NLP package and language options
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()

    language_var = "English"  # WordNet works only for English language

    # NLTK bundles WordNet — no external install needed
    WordNetDir = ""

    # print("noun_verb",noun_verb)

    if (
        disambiguate_var == False
        and disaggregate_var == False
        and annotate_file_var == False
        and aggregate_lemmatized_var == False
        and aggregate_bySentenceID_var == False
        and extract_nouns_verbs_from_CoNLL_var == False
        and not aggregate_POS_var.get()
    ):
        mb.showerror(
            title="Missing required information",
            message="No options have been selected.\n\nPlease, tick one of the available options and try again.",
        )
        return False

    if disaggregate_var == True and len(wordNet_keyword_list) == 0:
        mb.showerror(
            title="Missing required information",
            message="You have selected to run the option 'Zoom in/down to find related words', but you have not entered any keywords required to run the script.\n\nPlease, enter the keywords and try again.",
        )
        return False

    if disaggregate_var == True:
        if knowledge_base == "*" or knowledge_base == "":
            mb.showerror(
                title="Select a specific Knowledge base",
                message="Zoom IN/DOWN builds a list from one category, which belongs to a single resource (a WordNet synset, a VerbNet class, or a FrameNet frame).\n\nPlease choose WordNet, VerbNet, or FrameNet (not *) for the Knowledge base and try again.",
            )
            return False
        filesToOpen = semantic_aggregation_util.disaggregate(
            knowledge_base, WordNetDir, outputDir, wordNet_keyword_list, noun_verb
        )
        if len(filesToOpen) > 0:
            csv_file_var.set(str(filesToOpen[0]))

    if annotate_file_var:
        if IO_libraries_util.check_inputPythonJavaProgramFile("html_annotator_dictionary_util.py") == False:
            return
        else:
            import IO_csv_util

            if csv_file != "":
                headers = IO_csv_util.get_csvfile_headers(csv_file)
            else:
                mb.showerror(
                    title="Option not available",
                    message="You have selected to run the option 'Annotate corpus' but you have not selected a csv input file.\n\nPlease, select an input csv file and try again.",
                )
                return
            sel_col = ""
            # Word is the term used by other scripts; but the WordNet script uses Term; just in case we change that...
            if "Term" == headers[0]:
                sel_col = "Term"
            elif "Word" == headers[0]:
                sel_col = "Word"
            else:
                mb.showerror(
                    title="Wrong input file",
                    message="You have selected to run the option 'Annotate corpus' but the selected input csv file is not a file generated by the Zoom IN/DOWN algorithm. Only that type of csv file is admitted; that file should have the header 'Term'.\n\nPlease, select the expected csv file and try again.",
                )
                return

        csvValue_color_list = []
        bold_var = True
        color_palette_dict_var = "red"  # default color, if forgotten

        tagAnnotations = ['<span style="color: ' + color_palette_dict_var + '; font-weight: bold">', "</span>"]

        filesToOpen = html_annotator_dictionary_util.dictionary_annotate(
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            csv_file,
            sel_col,
            csvValue_color_list,
            bold_var,
            tagAnnotations,
            ".txt",
            "WordNet_" + noun_verb,
            lemmatize=True,
        )

    if aggregate_lemmatized_var == True:
        if len(csv_file) == 0:
            mb.showerror(
                title="Missing required information",
                message="You have selected to run the option 'Zoom out/up: classify the lemmatized words of a csv', but you have not selected the Input csv file for "
                + noun_verb
                + " required to run the script.\n\nPlease, select the Input file and try again.",
            )
            return False
        if noun_verb == "NOUN" and "nouns_lemma" not in csv_file:
            if hidden_noun_lemma_csv.get() != "":
                csv_file_var.set(hidden_noun_lemma_csv.get())
            else:
                result = mb.askokcancel(
                    title="Missing required information",
                    message="You have selected to run the option 'Zoom out/up: classify the lemmatized words of a csv' with the 'NOUN' option but the csv file currently selected does not contain the expected subscript 'nouns_lemma'.\n\nIf this an overshigth, click on the Select input csv file button to select a different csv file and try again.",
                )
                if result == False:
                    return
        if noun_verb == "VERB" and "verbs_lemma" not in csv_file:
            if hidden_verb_lemma_csv.get() != "":
                csv_file_var.set(hidden_verb_lemma_csv.get())
            else:
                result = mb.askokcancel(
                    title="Missing required information",
                    message="You have selected to run the option 'Zoom out/up: classify the lemmatized words of a csv' with the 'VERB' option but the csv file currently selected does not contain the expected subscript 'verbs_lemma'.\n\nIf this an overshigth, click on the Select input csv file button to select a different csv file and try again.",
                )
                if result == False:
                    return
        filesToOpen = semantic_aggregation_util.aggregate(
            knowledge_base,
            WordNetDir,
            csv_file,
            outputDir,
            config_filename,
            noun_verb,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            language_var,
            wordNet_keyword_list,
        )

    if extract_nouns_verbs_from_CoNLL_var == True:
        # check that input file is a CoNLL table
        if not CoNLL_util.check_CoNLL(csv_file):
            return
        noun_form_csv, noun_lemma_csv, verb_form_csv, verb_lemma_csv = CoNLL_util.get_nouns_verbs_CoNLL(
            csv_file, outputDir
        )
        filesToOpen.append(noun_form_csv)
        filesToOpen.append(noun_lemma_csv)
        filesToOpen.append(verb_form_csv)
        filesToOpen.append(verb_lemma_csv)

        if noun_verb_menu_var.get() == "NOUN":
            csv_file_var.set(noun_lemma_csv)
        if noun_verb_menu_var.get() == "VERB":
            csv_file_var.set(verb_lemma_csv)
        hidden_verb_lemma_csv.set(verb_lemma_csv)
        hidden_noun_lemma_csv.set(noun_lemma_csv)

    if aggregate_bySentenceID_var == 1:
        # check that input file is a CoNLL table
        if not CoNLL_util.check_CoNLL(csv_file):
            return
        outputFilename = IO_files_util.generate_output_file_name(csv_file, "", outputDir, ".csv", "WordNet", "conll")
        filesToOpen.append(outputFilename)
        outputFiles = semantic_aggregation_WordNet_util.Wordnet_bySentenceID(
            csv_file,
            dict_WordNet_filename_var,
            outputFilename,
            outputDir,
            noun_verb,
            openOutputFiles,
            chartPackage,
            dataTransformation,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    if aggregate_POS_var.get():
        outputFiles = zoom_out_from_texts(
            semantic_aggregation_util,
            outputDir=outputDir,
            inputFilename=inputFilename,
            inputDir=inputDir,
            noun_verb=noun_verb,
            knowledge_base=knowledge_base,
            WordNetDir=WordNetDir,
            config_filename=config_filename,
            openOutputFiles=openOutputFiles,
            chartPackage=chartPackage,
            dataTransformation=dataTransformation,
            keywords=wordNet_keyword_list,
        )
        if outputFiles is None:
            return
        filesToOpen = list(filesToOpen or []) + outputFiles

    if disambiguate_var == True:
        # Word Sense Disambiguation (WordNet): disambiguate each noun/verb IN CONTEXT (Lesk) from a CoNLL
        # table, then aggregate to the context-correct WordNet supersense - the precision alternative to the
        # bare-lemma first-sense aggregation. WordNet-only (VerbNet/FrameNet use the SRL/SemLink route).
        # NB: distinct from the Word2Vec GUI's BERT Word Sense INDUCTION (discovers senses, no inventory) -
        # see docs/Semantic_Aggregation_GUI_design.md section 8 (WSD vs WSI).
        if not CoNLL_util.check_CoNLL(csv_file):
            mb.showerror(
                title="Word sense disambiguation",
                message="Word sense disambiguation needs a CoNLL table in input (it disambiguates each "
                "noun/verb using its sentence as context).\n\nPlease select a CoNLL table via the "
                "Select input csv file button and try again.",
            )
            return
        outputFiles = semantic_aggregation_util.wsd_aggregate_WordNet(
            csv_file, outputDir, noun_verb, chartPackage, dataTransformation
        )
        if outputFiles:
            filesToOpen.extend(outputFiles)

    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# the values of the GUI widgets MUST be entered in the command as widget.get() otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=560,  # height at brief display
    GUI_height_full=600,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for FrameNet, VerbNet and WordNet"
head, scriptName = os.path.split(os.path.basename(__file__))
# hardcode the default config at module init: config_filename_selected_config is empty this early,
# which would make the startup I/O check falsely report the INPUT/OUTPUT fields as missing
config_filename = "NLP_default_IO_config.csv"

# The 4 values of config_option refer to:
#   input file
# 1 for CoNLL file
# 2 for TXT file
# 3 for csv file
# 4 for any type of file
# 5 for txt or html
# 6 for txt or csv
#   input dir
#   input secondary dir
#   outputFiles dir
config_input_output_numeric_options = [2, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
# config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
# config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path
outputDir = GUI_util.output_dir_path

openOutputFiles = GUI_util.open_csv_output_checkbox.get()
# createCharts = GUI_util.create_chart_output_checkbox.get()

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

wordNet_keyword_list = []
hidden_noun_lemma_csv = tk.StringVar()
hidden_verb_lemma_csv = tk.StringVar()

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()

knowledge_base_menu_var = tk.StringVar()
run_parser_var = tk.IntVar()
# options run() still reads, with no row of their own (the CoNLL table analyzer has them); the tool sweep sets them
disambiguate_var = tk.IntVar()
extract_nouns_verbs_from_CoNLL_var = tk.IntVar()
aggregate_bySentenceID_var = tk.IntVar()
dict_WordNet_filename_var = tk.StringVar()

aggregate_POS_var = tk.IntVar()
noun_verb_menu_var = tk.StringVar()
noun_verb_menu_var.set("NOUN")
disaggregate_var = tk.IntVar()
keyWord_entry_var = tk.StringVar()
aggregate_lemmatized_var = tk.IntVar()
annotate_file_var = tk.IntVar()
csv_file_var = tk.StringVar()


def find_semagg_csv(outputDir, inputFilename="", inputDir=""):
    """Newest-first list of semantic-aggregation input csvs for the corpus: lemma lists
    (*_nouns_lemma.csv / *_verbs_lemma.csv, for Zoom OUT/UP) and Zoom IN/DOWN word lists
    (NLP_VerbNet_DOWN_wordlist.csv, NLP_WordNet_DOWN_person.csv: for Annotate, not the -verbose file). Matched by
    filename marker (Suite-produced, so the name is reliable). Thin wrapper over the shared
    CoNLL_util.find_corpus_csv discovery (no stem-narrowing)."""
    return CoNLL_util.find_corpus_csv(
        outputDir, inputFilename, inputDir, path_filter=is_semagg_csv, narrow_by_stem=False
    )


def is_semagg_csv(path):
    """A lemma list or a Zoom IN/DOWN word list, by its file name."""
    name = os.path.basename(path).lower()
    if "nouns_lemma" in name or "verbs_lemma" in name:
        return True
    return "_down_" in name and not name.endswith("-verbose.csv")


def select_input_csv(window):
    """'Select INPUT csv file' button handler: offer the semantic-aggregation csvs found for the corpus
    (lemma lists + Zoom IN/DOWN word lists); fall back to a file dialog if none are found or the user browses."""
    chosen = IO_files_util.select_path_from_list(
        window,
        find_semagg_csv(
            GUI_util.output_dir_path.get(), GUI_util.inputFilename.get(), GUI_util.input_main_dir_path.get()
        ),
        "Select a semantic-aggregation csv (a lemma list, or a Zoom IN/DOWN word-list dictionary), or browse for another file:",
        title="Available semantic-aggregation csv files",
    )
    if chosen is None:
        return ""
    if chosen != "__BROWSE__":
        filePath = chosen
    else:
        filePath = tk.filedialog.askopenfilename(
            title="Select input csv file",
            initialdir=os.path.dirname(os.path.abspath(__file__)),
            filetypes=[("dictionary files", "*.csv")],
        )
    if len(filePath) > 0:
        csv_file_var.set(filePath)
    return filePath


P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("semantic_aggregation", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


input_row = theme.row_frame(P)
csv_file_button = pack(theme.button(input_row, "Select input csv file", lambda: select_input_csv(window)), 10)
csv_file = pack(theme.file_field(input_row, csv_file_var), 0)
csv_file.config(state="disabled")
place_row(input_row, "input_csv")

OTHER_TOOLS = GUI_IO_util.other_tools(
    "parsers_annotators_main.py",
    "CoNLL_table_analyzer_main.py",
    "word2vec_main.py",
)


def open_GUI(*args):
    script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
    if script:
        run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)
extra_GUIs_var.set(0)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info=GUI_IO_util.help_text("semantic_aggregation", "other_tools"),
)


def knowledge_base_pick():
    """The Knowledge base menu's pick as run() and the util take it: "All" is "*"."""
    value = knowledge_base_menu_var.get()
    return "*" if value in ("All", "*", "") else value


knowledge_base_menu_var.set("All")
words_row = theme.row_frame(P)
pack(theme.label(words_row, "Words"), 10)
noun_verb_menu = pack(theme.menu_button(words_row, ["NOUN", "VERB"], noun_verb_menu_var))
pack(theme.label(words_row, "Knowledge base"), 10)
knowledge_base_menu = pack(
    theme.menu_button(words_row, ["All", "FrameNet", "VerbNet", "WordNet"], knowledge_base_menu_var), 0
)
place_row(words_row, "words")

run_parser_var.set(0)
conll_row = theme.row_frame(P)
CoNLL_button = pack(
    theme.button(
        conll_row,
        "CoNLL table analyzer",
        lambda: CoNLL_util.open_analyzer_for_current_corpus(run_parser_var.get()),
    )
)
run_parser_checkbox = pack(theme.checkbox(conll_row, "Parse the corpus first", run_parser_var), 0)
place_row(conll_row, "conll")


def categories():
    import semantic_aggregation_util

    return list(semantic_aggregation_util.get_categories(knowledge_base_pick(), noun_verb_menu_var.get()))


def add_categories(*_args):
    """Add the category picked or typed (several typed with commas) to the chosen ones, the + of old."""
    new = [x.strip() for x in keyWord_entry_var.get().split(",") if x.strip() and x.strip() not in wordNet_keyword_list]
    keyWord_entry_var.set("")
    if not new:
        return
    options = [option for option in chosen_menu.variables if option not in new] + new
    chosen = wordNet_keyword_list + new
    chosen_menu.set_options(options)
    wordNet_keyword_list[:] = chosen
    chosen_menu.refresh()


def clear_categories(*_args):
    wordNet_keyword_list.clear()
    keyWord_entry_var.set("")
    chosen_menu.set_options([])


disaggregate_var.set(0)
zoom_in_row = theme.row_frame(P)
disaggregate_checkbox = pack(theme.checkbox(zoom_in_row, "Zoom in/down to find related words", disaggregate_var))
category_label = pack(theme.label(zoom_in_row, "Category"), 10)
keyWord_entry = pack(theme.combo(zoom_in_row, [], keyWord_entry_var, command=add_categories, width=200), 10)
keyWord_entry.bind("<Return>", add_categories)
chosen_menu = pack(theme.tick_menu(zoom_in_row, [], wordNet_keyword_list, defaults=[], empty="None chosen"), 0)
place_row(zoom_in_row, "zoom_in")
GUI_IO_util.show_when(disaggregate_var.get, [disaggregate_var], category_label, keyWord_entry, chosen_menu)


def filter_categories(event=None):
    """Narrow the category list to the ones holding what is typed (FrameNet has over a thousand frames)."""
    if event is not None and event.keysym in ("Return", "Up", "Down"):
        return
    typed = keyWord_entry_var.get().strip().lower()
    full = categories()
    keyWord_entry.configure(values=[v for v in full if typed in v.lower()] if typed else full)


keyWord_entry.bind("<KeyRelease>", filter_categories, add="+")

annotate_file_var.set(0)
annotate_row = theme.row_frame(P)
annotate_file_checkbox = pack(
    theme.checkbox(annotate_row, "Annotate the corpus with the words of a zoom in/down csv", annotate_file_var), 0
)
place_row(annotate_row, "annotate", GUI_IO_util.labels_x_indented_coordinate)

aggregate_lemmatized_var.set(0)
zoom_out_csv_row = theme.row_frame(P)
aggregate_lemmatized_checkbox = pack(
    theme.checkbox(zoom_out_csv_row, "Zoom out/up: classify the lemmatized words of a csv", aggregate_lemmatized_var),
    0,
)
place_row(zoom_out_csv_row, "zoom_out_csv")

aggregate_POS_var.set(0)
zoom_out_texts_row = theme.row_frame(P)
aggregate_POS_checkbox = pack(
    theme.checkbox(
        zoom_out_texts_row, "Zoom out/up: classify the nouns or verbs of the input texts", aggregate_POS_var
    ),
    0,
)
place_row(zoom_out_texts_row, "zoom_out_texts")


def clear(e):
    disaggregate_var.set(0)
    annotate_file_var.set(0)
    aggregate_lemmatized_var.set(0)
    aggregate_POS_var.set(0)
    run_parser_var.set(0)
    clear_categories()
    dict_WordNet_filename_var.set("")
    csv_file_var.set("")
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def setNounVerbMenu(*args):
    """A new Words or Knowledge base pick: list its categories, clear the chosen ones, and swap in the lemma list
    of the other part of speech when Extract nouns & verbs made both."""
    if noun_verb_menu_var.get() == "NOUN" and hidden_noun_lemma_csv.get() != "":
        csv_file_var.set(hidden_noun_lemma_csv.get())
    if noun_verb_menu_var.get() == "VERB" and hidden_verb_lemma_csv.get() != "":
        csv_file_var.set(hidden_verb_lemma_csv.get())
    keyWord_entry.configure(values=categories())
    clear_categories()


noun_verb_menu_var.trace_add("write", setNounVerbMenu)
knowledge_base_menu_var.trace_add("write", setNounVerbMenu)
setNounVerbMenu()


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start: the popups run() and the ticks gave."""
    zoom_in, annotate, zoom_out_csv = disaggregate_var.get(), annotate_file_var.get(), aggregate_lemmatized_var.get()
    if not (
        zoom_in
        or annotate
        or zoom_out_csv
        or aggregate_POS_var.get()
        or disambiguate_var.get()
        or extract_nouns_verbs_from_CoNLL_var.get()
        or aggregate_bySentenceID_var.get()
    ):
        return "Tick an option"
    if zoom_in and knowledge_base_pick() == "*":
        return "Choose a knowledge base"  # Zoom IN/DOWN starts from one resource's category
    if zoom_in and not wordNet_keyword_list:
        return "Choose a category"
    if annotate and zoom_out_csv:
        return "Annotate or zoom out/up a csv"  # both read the INPUT csv, of different kinds
    if (annotate or zoom_out_csv) and not csv_file_var.get().lower().endswith(".csv"):
        return "Choose the input csv file"
    return ""


GUI_util.run_requirement = run_reason


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Lexical databases (WordNet, VerbNet, FrameNet)": "TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf",
    "The world of emotions and sentiments": "TIPS_NLP_The world of emotions and sentiments.pdf",
}
TIPS_options = (
    "csv files - Problems & solutions",
    "Statistical measures",
    "Lexical databases (WordNet, VerbNet, FrameNet)",
    "The world of emotions and sentiments",
)

# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.
webSearch = "\n\nYou can search terms directly on the WordNet website at http://wordnetweb.princeton.edu/perl/webwn?s=&sub=Search+WordNet."


# change the value of the readMe_message

# GUI_util.select_inputFilename_button.configure(state="disabled")
readMe_message = GUI_IO_util.help_text("read_me", "semantic_aggregation", webSearch=webSearch)
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
# the file fields have their own ↗ (1.6.58)

GUI_util.GUI_bottom(
    config_filename,
    config_input_output_numeric_options,
    y_multiplier_integer,
    readMe_command,
    videos_lookup,
    videos_options,
    TIPS_lookup,
    TIPS_options,
    IO_setup_display_brief,
    scriptName,
)

# GUI_bottom's activateRunButton would disable RUN until an I/O file is selected, but this hub
# validates the per-option input at RUN time (Zoom IN/DOWN needs none), so keep RUN enabled (grey at once while
# run_reason holds it: configured directly, it showed red for half a second at opening)
GUI_util.enable_run()

reminders_util.checkReminder(
    config_filename,
    reminders_util.title_options_English_language_WordNet,
    reminders_util.message_English_language_WordNet,
    True,
)

do_not_repeat_language_warning = False


def activate_NLP_options(*args):
    global \
        error, \
        package_basics, \
        package, \
        language, \
        language_var, \
        language_list, \
        y_multiplier_integer, \
        do_not_repeat_language_warning
    # after update no display
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        package_display_area_value_new,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = GUI_util.setup_parsers_annotators(y_multiplier_integer, scriptName)
    language_list = [language]
    if language != "English":
        if language != "English" and not do_not_repeat_language_warning:
            mb.showwarning(
                title="Warning",
                message="The WordNet algorithms only work for the English language. Your selected language is "
                + language
                + '.\n\nYou can use the Setup dropdown menu at the bottom of this GUI and select "Setup NLP package (parsers & annotators) and corpus language" option to select English if your corpus is in English.',
            )
        do_not_repeat_language_warning = True


GUI_util.setup_menu.trace_add("write", activate_NLP_options)

activate_NLP_options()
GUI_util.window.mainloop()
