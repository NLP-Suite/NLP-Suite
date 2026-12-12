# Semantic analysis (ALL): one GUI that gathers the NLP Suite's existing semantic GUIs, as syntactic_analysis_ALL_main
#   does for the syntactic ones. It runs no analysis of its own: each button opens another GUI.

import sys

import GUI_util
import IO_libraries_util

# returns None when everything is installed, so test for False itself
if (
    IO_libraries_util.install_all_Python_packages(GUI_util.window, "semantic_analysis_ALL_main.py", ["os", "tkinter"])
    is False
):
    sys.exit(0)

import os

import GUI_IO_util

# the GUIs gathered here: button label -> script it opens
# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    """A hub runs nothing: its Run waits, saying "Open a tool above" (run_reason)."""


GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=520,  # height at brief display
    GUI_height_full=600,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Semantic Analysis (ALL)"
config_filename = "NLP_default_IO_config.csv"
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
config_input_output_numeric_options = [
    0,
    0,
    0,
    0,
]  # a hub: it only opens other windows, which have their own I/O (Cora, 8 Dec)

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

TOOLS = [
    ("semantic", "Semantic analysis", "semantic_analysis_main.py", "Word senses (WSI, WSD) and document similarity"),
    ("word2vec", "Word embeddings", "word2vec_main.py", "Words used alike, with Gensim Word2Vec or BERT"),
    ("sbert", "Document embeddings", "semantic_analysis_main.py", "Similarity and clusters of documents (SBERT)"),
    (
        "wordnet",
        "WordNet, VerbNet, FrameNet",
        "semantic_aggregation_main.py",
        "Zoom up to categories, or down to their words",
    ),
    ("srl", "Semantic role labeling", "SRL_main.py", "Who did what to whom, when and where"),
    ("topics", "Topic modeling", "topic_modeling_main.py", "The topics of a corpus, with MALLET or Gensim"),
    ("kg", "Knowledge graphs", "knowledge_graphs_main.py", "Annotate words with DBpedia or YAGO classes"),
]


def clear(e):
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

y_multiplier_integer = GUI_IO_util.hub_rows(window, y_multiplier_integer, TOOLS)

# a hub runs nothing: Run waits, saying so, in place of a run() that printed "Exit" or warned


def run_reason():
    return "Open a tool above"


GUI_util.run_requirement = run_reason

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Word Sense Induction (WSI)": "TIPS_NLP_Word Sense Induction (WSI).pdf",
    "Word Sense Disambiguation (WSD)": "TIPS_NLP_Word Sense Disambiguation (WSD).pdf",
    "Semantic similarity (document embeddings)": "TIPS_NLP_Semantic similarity (document embeddings).pdf",
    "Word2Vec": "TIPS_NLP_Word2Vec.pdf",
    "BERT word embeddings": "TIPS_NLP_BERT word embeddings.pdf",
    "WordNet": "TIPS_NLP_WordNet.pdf",
    "Lexical databases (WordNet, VerbNet, FrameNet)": "TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf",
    "Topic modeling": "TIPS_NLP_Topic modeling.pdf",
    "DBpedia": "TIPS_NLP_Annotator DBpedia.pdf",
    "Things to do with words: Overall view": "TIPS_NLP_Things to do with words Overall view.pdf",
}

TIPS_options = tuple(TIPS_lookup)


# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.

# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "semantic_analysis_ALL")


def readMe_command():
    GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)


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

GUI_util.window.mainloop()
