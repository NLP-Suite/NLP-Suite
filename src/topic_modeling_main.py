# command line tool for implementing gensim
# by Jack Hester
# code partly based on "https://www.machinelearningplus.com/nlp/topic-modeling-gensim-python/"
# OFFICIAL DOCUMENTATION https://pyldavis.readthedocs.io/en/latest/modules/API.html

# last updated 11/3/2019
# TODO: make GUI and save topics to a single text file separate from html
# WARNING: you may need to comment out matplotlib.use(...) especially if on windows

# TODO
# https://radimrehurek.com/gensim/models/ldamodel.html
# get_document_topics(bow, minimum_probability=None, minimum_phi_value=None, per_word_topics=False)
# Get the topic distribution for the given document.

# Parameters
# bow (corpus : list of (int, float)) – The document in BOW format.
# minimum_probability (float) – Topics with an assigned probability lower than this threshold will be discarded.
# minimum_phi_value (float) –
# If per_word_topics is True, this represents a lower bound on the term probabilities that are included.
# If set to None, a value of 1e-8 is used to prevent 0s.
# per_word_topics (bool) – If True, this function will also return two extra lists as explained in the “Returns” section.
# Returns
# list of (int, float) – Topic distribution for the whole document. Each element in the list is a pair of a topic’s id, and the probability that was assigned to it.
# list of (int, list of (int, float), optional – Most probable topics per word. Each element in the list is a pair of a word’s id, and a list of topics sorted by their relevance to this word. Only returned if per_word_topics was set to True.
# list of (int, list of float), optional – Phi relevance values, multiplied by the feature length, for each word-topic combination. Each element in the list is a pair of a word’s id and a list of the phi values between this word and each topic. Only returned if per_word_topics was set to True.

import sys

import GUI_util
import IO_libraries_util

# @@@
# if IO_libraries_util.install_all_Python_packages(GUI_util.window,"topic_modeling_main.py",['nltk','os','tkinter','multiprocessing','pandas','gensim','spacy','pyLDAvis','matplotlib','logging','IPython','bertopic'])==False:
#     sys.exit(0)

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window,
        "topic_modeling_main.py",
        ["nltk", "os", "tkinter", "multiprocessing", "pandas", "gensim", "spacy", "pyLDAvis", "matplotlib", "logging"],
    )
    == False
):
    sys.exit(0)

# necessary to avoid opening the GUI repeatedly
from multiprocessing import current_process
import os
import tkinter as tk
import tkinter.messagebox as mb

# python -m spacy download en_core_web_sm)
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import IO_internet_util
import reminders_util

# @@@
# import topic_modeling_bert_util

# RUN section ______________________________________________________________________________________________________________________________________________________

"""
# get CLAs of input dir and output file name
parser = argparse.ArgumentParser()
parser.add_argument("-i", "--inputDir", help="Directs the input to your text directory")
parser.add_argument("-o", "--outputFilename", help="Directs the output to a file name and path of your choice, MUST end in .html")
args = parser.parse_args()
"""


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import topic_modeling_gensim_util
    import topic_modeling_mallet_util

    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    # what is typed, as a whole number of at least 2 (an IntVar's get() failed on anything else)
    num_topics = theme.step_value(num_topics_entry.get(), 0, low=2)
    num_topics_var.set(num_topics)
    BERT_var = globals()["BERT_var"].get()
    split_docs_var = globals()["split_docs_var"].get()
    MALLET_var = globals()["MALLET_var"].get()
    optimize_intervals_var = globals()["optimize_intervals_var"].get()
    Gensim_var = globals()["Gensim_var"].get()
    remove_stopwords_var = globals()["remove_stopwords_var"].get()
    lemmatize_var = globals()["lemmatize_var"].get()
    nounsOnly_var = globals()["nounsOnly_var"].get()

    if not BERT_var and not MALLET_var and not Gensim_var:
        mb.showwarning(
            title="Warning",
            message="There are no options selected.\n\nPlease, select one of the available options (BERTopic, MALLET or Gensim) and try again.",
        )
        return

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []

    if BERT_var:
        label = "BERTopic"
    if MALLET_var:
        label = "MALLET"
    if Gensim_var:
        label = "Gensim"

    # Gensim and MALLET run on this computer; ask about the internet only when something must be downloaded:
    # MALLET in a source checkout, Gensim's spaCy model. BERTopic's embedding model asks when it loads.
    if MALLET_var:
        missing = IO_libraries_util.bundled_MALLET_dir() is None
    elif Gensim_var:
        missing = IO_internet_util.parser_model_missing("spaCy", "en")
    else:
        missing = False
    if not IO_internet_util.internet_needed(label + " Topic Modeling", missing):
        return

    if num_topics == 20:
        reminders_util.checkReminder(
            scriptName,
            reminders_util.title_options_topic_modelling_number_of_topics,
            reminders_util.message_topic_modelling_number_of_topics,
            True,
        )

    # create a subdirectory of the output directory
    outputDir = IO_files_util.make_output_subdirectory("", inputDir, outputDir, label="TM-" + label, silent=True)
    if outputDir == "":
        return
    if BERT_var:
        import topic_modeling_bert_util

        filesToOpen = topic_modeling_bert_util.run_BERTopic(inputDir, outputDir, openOutputFiles, split_docs_var)
    if MALLET_var:
        filesToOpen = topic_modeling_mallet_util.run_MALLET(
            inputDir, outputDir, openOutputFiles, chartPackage, dataTransformation, optimize_intervals_var, num_topics
        )
    if Gensim_var:
        filesToOpen = topic_modeling_gensim_util.run_Gensim(
            GUI_util.window,
            inputDir,
            outputDir,
            config_filename,
            num_topics,
            remove_stopwords_var,
            lemmatize_var,
            nounsOnly_var,
            openOutputFiles,
            chartPackage,
            dataTransformation,
        )

    if openOutputFiles:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=640,  # height at brief display
    GUI_height_full=680,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Topic Modeling with BERTopic, MALLET and Gensim"

head, scriptName = os.path.split(os.path.basename(__file__))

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
#   output dir
config_filename = "NLP_default_IO_config.csv"
config_input_output_numeric_options = [0, 1, 0, 1]

# necessary to avoid opening the GUI repeatedly
if current_process().name == "MainProcess":
    GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)
    window = GUI_util.window
    # config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
    # config_filename = GUI_util.config_filename
    inputFilename = GUI_util.inputFilename

    GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

    num_topics_var = tk.IntVar()
    method_var = tk.StringVar()
    BERT_var = tk.IntVar()
    split_docs_var = tk.IntVar()
    Gensim_var = tk.IntVar()
    MALLET_var = tk.IntVar()
    remove_stopwords_var = tk.IntVar()
    lemmatize_var = tk.IntVar()
    nounsOnly_var = tk.IntVar()
    optimize_intervals_var = tk.IntVar()

    # one Method menu in place of three ticks that excluded one another (1.6.58, batch 2 review question 4); it sets
    # BERT_var, MALLET_var and Gensim_var, which run() reads
    METHODS = {"BERTopic": BERT_var, "MALLET (LDA)": MALLET_var, "Gensim (LDA)": Gensim_var}

    def method_chosen(*_):
        for name, var in METHODS.items():
            var.set(1 if method_var.get() == name else 0)

    method_var.trace_add("write", method_chosen)
    method_row = theme.row_frame(GUI_IO_util.tool_parent(window))
    theme.label(method_row, "Method").pack(side="left", padx=(0, 10))
    method_menu = theme.menu_button(method_row, list(METHODS), method_var)
    method_menu.pack(side="left")
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_coordinate,
        y_multiplier_integer,
        method_row,
        row_help=GUI_IO_util.help_text("topic_modeling", "method_row"),
    )

    # the label and its number in one frame, so the grid keeps them together
    num_topics_var.set(20)
    num_topics_row = theme.row_frame(GUI_IO_util.tool_parent(window))
    num_topics_lb = theme.label(num_topics_row, "Number of topics")
    num_topics_lb.pack(side="left", padx=(0, 10))
    # a whole number with ▲ ▼ (1.6.58), in place of a 5-character entry
    num_topics_entry = theme.stepper(num_topics_row, num_topics_var, low=2)
    num_topics_entry.pack(side="left")
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_indented_coordinate,
        y_multiplier_integer,
        num_topics_row,
        row_help=GUI_IO_util.help_text("topic_modeling", "num_topics_row"),
    )

    split_docs_var.set(0)
    split_docs_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window),
        "Split documents into sentences (recommended for datasets consisting of a small number of long documents)",
        split_docs_var,
    )
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_indented_coordinate,
        y_multiplier_integer,
        split_docs_checkbox,
        row_help=GUI_IO_util.help_text("topic_modeling", "split_docs_checkbox"),
    )

    optimize_intervals_var.set(1)
    optimize_intervals_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window), "Optimize topic intervals", optimize_intervals_var
    )
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_indented_coordinate,
        y_multiplier_integer,
        optimize_intervals_checkbox,
        row_help=GUI_IO_util.help_text("topic_modeling", "optimize_intervals_checkbox"),
    )

    remove_stopwords_var.set(1)
    remove_stopwords_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window), "Remove stopwords", remove_stopwords_var
    )
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_indented_coordinate,
        y_multiplier_integer,
        remove_stopwords_checkbox,
        row_help=GUI_IO_util.help_text("topic_modeling", "remove_stopwords_checkbox"),
    )

    lemmatize_var.set(1)
    lemmatize_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window), "Lemmatize words (Nouns, verbs, adverbs, adjectives)", lemmatize_var
    )
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_indented_coordinate,
        y_multiplier_integer,
        lemmatize_checkbox,
        row_help=GUI_IO_util.help_text("topic_modeling", "lemmatize_checkbox"),
    )

    nounsOnly_var.set(0)
    nounsOnly_checkbox = theme.checkbox(GUI_IO_util.tool_parent(window), "Use nouns only (lemmatized)", nounsOnly_var)
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_indented_coordinate,
        y_multiplier_integer,
        nounsOnly_checkbox,
        row_help=GUI_IO_util.help_text("topic_modeling", "nounsOnly_checkbox"),
    )

    def nothing_chosen():
        """Why Run waits (GUI_util.run_requirement), or "" once a method is chosen."""
        return "" if method_var.get() else "Choose a method"

    GUI_util.run_requirement = nothing_chosen

    videos_lookup = {"No videos available": ""}
    videos_options = "No videos available"

    TIPS_lookup = {
        "Topic modeling": "TIPS_NLP_Topic modeling.pdf",
        "Lemmas & stopwords": "TIPS_NLP_NLP Basic language.pdf",
        "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
        "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
        "Stopwords": "TIPS_NLP_Stopwords.pdf",
    }
    TIPS_options = (
        "Topic modeling",
        "Lemmas & stopwords",
        "csv files - Problems & solutions",
        "Statistical measures",
        "Stopwords",
    )

    # change the value of the readMe_message
    readMe_message = GUI_IO_util.help_text("read_me", "topic_modeling")
    readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
    # only the chosen method's options show (1.6.58, the pilot's rule); BERTopic finds its own number of topics
    GUI_IO_util.show_when(lambda: MALLET_var.get() or Gensim_var.get(), [method_var], num_topics_row)
    GUI_IO_util.show_when(BERT_var.get, [method_var], split_docs_checkbox)
    GUI_IO_util.show_when(MALLET_var.get, [method_var], optimize_intervals_checkbox)
    GUI_IO_util.show_when(Gensim_var.get, [method_var], remove_stopwords_checkbox, lemmatize_checkbox)
    # nouns only works on the lemmas: unlemmatized, it was ignored (topic_modeling_gensim_util)
    GUI_IO_util.show_when(
        lambda: Gensim_var.get() and lemmatize_var.get(), [method_var, lemmatize_var], nounsOnly_checkbox
    )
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

    reminders_util.checkReminder(
        scriptName,
        reminders_util.title_options_English_language_Gensim,
        reminders_util.message_English_language_Gensim,
        True,
    )

    GUI_util.window.mainloop()
