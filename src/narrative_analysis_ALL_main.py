# written by Roberto Franzosi August 2020

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "narrative-analysis", ["os", "tkinter", "subprocess"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk

import GUI_IO_util
import GUI_theme_util as theme
import reminders_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


# the tool RUN opens for each tick, in the order run() opened them; a tool opens once however many ticks name it
SCRIPTS = {
    "characters_NER_var": "NER_main.py",
    "time_NER_var": "NER_main.py",
    "space_NER_var": "NER_main.py",
    "characters_WordNet_var": "semantic_aggregation_main.py",
    "space_WordNet_var": "semantic_aggregation_main.py",
    "action_WordNet_var": "semantic_aggregation_main.py",
    "action_VerbNet_var": "semantic_aggregation_main.py",
    "action_FrameNet_var": "semantic_aggregation_main.py",
    "characters_DBpedia_YAGO_var": "knowledge_graphs_main.py",
    "space_DBpedia_YAGO_var": "knowledge_graphs_main.py",
    "action_DBpedia_YAGO_var": "knowledge_graphs_main.py",
    "characters_byGender_CoreNLP_var": "html_annotator_gender_main.py",
    "characters_byGender_dict_var": "html_annotator_gender_main.py",
    "characters_sentiment_arcs_var": "sentiment_analysis_main.py",
    "characters_movement_var": "GIS_main.py",
    "dialogue_quotes_var": "parsers_annotators_main.py",
    "dialogue_coref_var": "coreference_main.py",
    "characters_semantic_space_var": "word2vec_main.py",
    "story_plot_var": "parsers_annotators_main.py",
    "action_POS_var": "parsers_annotators_main.py",
    "space_GIS_var": "GIS_main.py",
    "SVO_var": "SVO_main.py",
    "shape_stories_var": "shape_of_stories_main.py",
}


def scripts_to_open(ticked):
    """The tools to open for the ticked variables' names, each once, in SCRIPTS' order. (Characters via
    DBpedia/YAGO opened the gender annotator too, from a slip in the gender condition.)"""
    scripts = []
    for name, script in SCRIPTS.items():
        if name in ticked and script not in scripts:
            scripts.append(script)
    return scripts


def run():
    ticked = {name for name in SCRIPTS if globals()[name].get()}
    for script in scripts_to_open(ticked):
        if not IO_libraries_util.check_inputPythonJavaProgramFile(script):
            return
        run_script_util.run_script(script)


GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=560,  # height at brief display
    GUI_height_full=520,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Narrative Analysis"
head, scriptName = os.path.split(os.path.basename(__file__))
# hardcode the default config here (as every other GUI does): at module-init time
# GUI_util.config_filename_selected_config is not yet populated and .get() returns '', which makes
# the startup I/O check read an empty config and falsely report the INPUT/OUTPUT fields as missing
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
#   output dir
config_input_output_numeric_options = [2, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

characters_NER_var = tk.IntVar()
characters_WordNet_var = tk.IntVar()
characters_DBpedia_YAGO_var = tk.IntVar()

characters_byGender_var = tk.IntVar()
characters_byGender_CoreNLP_var = tk.IntVar()
characters_byGender_dict_var = tk.IntVar()
characters_sentiment_arcs_var = tk.IntVar()
characters_movement_var = tk.IntVar()
dialogue_quotes_var = tk.IntVar()
dialogue_coref_var = tk.IntVar()
characters_semantic_space_var = tk.IntVar()

time_NER_var = tk.IntVar()
story_plot_var = tk.IntVar()

space_NER_var = tk.IntVar()
space_GIS_var = tk.IntVar()
space_WordNet_var = tk.IntVar()
space_DBpedia_YAGO_var = tk.IntVar()

action_var = tk.IntVar()
action_POS_var = tk.IntVar()
action_WordNet_var = tk.IntVar()
action_VerbNet_var = tk.IntVar()
action_FrameNet_var = tk.IntVar()
action_DBpedia_YAGO_var = tk.IntVar()

SVO_var = tk.IntVar()
shape_stories_var = tk.IntVar()
story_parts_var = tk.IntVar()

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()

# ── 0. GUIs available for narrative analysis ──

extra_GUIs_var.set(0)
OTHER_TOOLS = GUI_IO_util.other_tools(
    "topic_modeling_main.py",
    "style_analysis_main.py",
    "NGrams_CoOccurrences_main.py",
    "sentiment_analysis_main.py",
    "word2vec_main.py",
    "semantic_aggregation_main.py",
    "corpus_profiler_main.py",
)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info=GUI_IO_util.help_text("narrative_analysis_ALL", "other_tools"),
)


def open_extra_GUI(*args):
    if extra_GUIs_var.get() and extra_GUIs_menu_var.get():
        script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
        if script:
            run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_extra_GUI)

# ── 1. Characters: who & whom ──

P = GUI_IO_util.tool_parent(window)
section_menus = []


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("narrative_analysis_ALL", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


# Each heading is one row: the heading and a menu of its ticks (1.6.58, batch 7), in place of 24 ticks placed by
# pixel. A tick only names the tool RUN opens for it (SCRIPTS); "Narrative elements" (Labov) had no tool behind it
# and opened nothing, so it is not offered.
SECTIONS = [
    (
        "characters",
        "Characters: who & whom",
        [
            ("Via NER", "characters_NER_var"),
            ("Via WordNet", "characters_WordNet_var"),
            ("Via DBpedia/YAGO", "characters_DBpedia_YAGO_var"),
            ("By gender, with CoreNLP", "characters_byGender_CoreNLP_var"),
            ("By gender, with dictionaries", "characters_byGender_dict_var"),
            ("Who are all those he/she? (coreference)", "dialogue_coref_var"),
            ("In their semantic space (BERT)", "characters_semantic_space_var"),
        ],
    ),
    (
        "action",
        "Action: What",
        [
            ("Via POS verb tags", "action_POS_var"),
            ("Via WordNet", "action_WordNet_var"),
            ("Via VerbNet", "action_VerbNet_var"),
            ("Via FrameNet", "action_FrameNet_var"),
            ("Via DBpedia/YAGO", "action_DBpedia_YAGO_var"),
        ],
    ),
    (
        "in_action",
        "Characters in action: who does or says what",
        [
            ("SVOs (who, what, whom)", "SVO_var"),
            ("Dialogues (CoreNLP)", "dialogue_quotes_var"),
        ],
    ),
    (
        "scenes",
        "Scenes & settings: when & where",
        [
            ("Time (NER)", "time_NER_var"),
            ("Story & plot (CoreNLP)", "story_plot_var"),
            ("Space (NER)", "space_NER_var"),
            ("Space on a map (GIS)", "space_GIS_var"),
            ("Space, with WordNet", "space_WordNet_var"),
            ("Space, with DBpedia or YAGO", "space_DBpedia_YAGO_var"),
            ("Characters moving in time and space", "characters_movement_var"),
        ],
    ),
    (
        "emotions",
        "Characters & emotions: How they feel",
        [
            ("Sentiment arcs by character", "characters_sentiment_arcs_var"),
            ("Shape of stories", "shape_stories_var"),
        ],
    ),
]

heading_width = max(int(theme.font(13, "bold").measure(title)) for _key, title, _ticks in SECTIONS) + 16
chosen_by_section = {}


def tick_menu_command(ticks):
    """A section's menu writes its ticks back to the variables run() reads."""

    def write(chosen):
        for label, name in ticks:
            globals()[name].set(1 if label in chosen else 0)

    return write


for key, title, ticks in SECTIONS:
    chosen = chosen_by_section[key] = []
    row = theme.row_frame(P)
    pack(theme.label(row, title, bold=True), 10).configure(width=heading_width)
    menu = pack(
        theme.tick_menu(
            row, [label for label, _name in ticks], chosen, defaults=[], empty="None", command=tick_menu_command(ticks)
        ),
        0,
    )
    place_row(row, key)
    section_menus.append((ticks, chosen, menu))


def clear(e):
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")
    for name in SCRIPTS:
        globals()[name].set(0)
    story_parts_var.set(0)
    for _ticks, chosen, menu in section_menus:
        chosen.clear()
        menu.refresh()
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the "No options have been selected" popup of old."""
    return "" if any(globals()[name].get() for name in SCRIPTS) else "Tick an option"


GUI_util.run_requirement = run_reason


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Narrative analysis": "TIPS_NLP_Things to do with words Narrative analysis.pdf",
    "WordNet": "TIPS_NLP_WordNet.pdf",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)": "TIPS_NLP_Stanford CoreNLP annotators.pdf",
    "SVO (Subject-Verb-Object extractor)": "TIPS_NLP_SVO extraction and visualization.pdf",
    "Shape of stories": "TIPS_NLP_Shape of stories.pdf",
    "Annotator": "TIPS_NLP_Annotator.pdf",
    "DBpedia": "TIPS_NLP_Annotator DBpedia.pdf",
    "YAGO": "TIPS_NLP_YAGO.pdf",
    "DBpedia ontology classes": "TIPS_NLP_Annotator DBpedia ontology classes.pdf",
    "YAGO (schema.org) ontology classes": "TIPS_NLP_Annotator YAGO (schema.org) ontology classes.pdf",
    "Annotator (dictionary)": "TIPS_NLP_Annotator dictionary.pdf",
    "English Language Benchmarks": "TIPS_NLP_English Language Benchmarks.pdf",
    "Characters moving in time and space": "TIPS_NLP_Characters moving in time and space.pdf",
    "Character emotion arcs": "TIPS_NLP_Character emotion arcs.pdf",
    "Things to do with words: Overall view": "TIPS_NLP_Things to do with words Overall view.pdf",
}
TIPS_options = (
    "Narrative analysis",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)",
    "WordNet",
    "Annotator",
    "DBpedia",
    "DBpedia ontology classes",
    "YAGO",
    "YAGO (schema.org) ontology classes",
    "Annotator (dictionary)",
    "SVO (Subject-Verb-Object extractor)",
    "Shape of stories",
    "Characters moving in time and space",
    "Character emotion arcs",
    "English Language Benchmarks",
    "Things to do with words: Overall view",
)


# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.

# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "narrative_analysis_ALL")
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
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

# On opening, remind the user that this is a launcher: every checkbox opens its own dedicated GUI.
reminders_util.checkReminder(
    scriptName, reminders_util.title_options_narrative_analysis_ALL, reminders_util.message_narrative_analysis_ALL, True
)

GUI_util.window.mainloop()
