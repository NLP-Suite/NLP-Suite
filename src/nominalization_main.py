# written by Catherine Xiao, Apr 2018
# edited by Elaine Dong, Dec 04 2019
# edited by Roberto Franzosi, Nov 2019, October 2020

# https://stackoverflow.com/questions/2836959/adjective-nominalization-in-python-nltk
# https://stackoverflow.com/questions/45109767/get-verb-from-noun-wordnet-python

# https://github.com/topics/nominalization
# https://pypi.org/project/qanom/0.0.1/

import os
import tkinter as tk
import tkinter.messagebox as mb

import GUI_IO_util
import GUI_theme_util as theme
import GUI_util
import IO_files_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    check_ending = check_nom_verb_ending_var.get()

    config_filename = GUI_util.config_filename_selected_config.get()
    filesToOpen = []

    import nominalization_util

    outputFiles = nominalization_util.nominalization(
        inputFilename,
        inputDir,
        outputDir,
        config_filename,
        config_input_output_numeric_options,
        openOutputFiles,
        chartPackage,
        dataTransformation,
        check_ending,
        conll_file=csv_file_var.get(),
    )

    if outputFiles != None:
        if isinstance(outputFiles, str):
            filesToOpen.append(outputFiles)
        else:
            filesToOpen.extend(outputFiles)

    if openOutputFiles == 1:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)


# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=360,  # height at brief display
    GUI_height_full=440,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Nominalization"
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

csv_file_var = tk.StringVar()

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()

check_nom_verb_ending_var = tk.IntVar()


csv_file_button = theme.button(
    GUI_IO_util.tool_parent(window),
    "Select input csv file",
    command=lambda: IO_files_util.get_corpus_CoNLL_csv(
        window, csv_file_var, "Select input csv CoNLL table file", [("csv files", "*.csv")], True
    ),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    csv_file_button,
    True,
    row_help=GUI_IO_util.help_text("nominalization", "csv_file_button"),
)

# setup a button to open Windows Explorer on the selected input directory
openInputFile_button = theme.open_button(
    GUI_IO_util.tool_parent(window), lambda: IO_files_util.openFile(window, csv_file_var.get())
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.IO_configuration_menu,
    y_multiplier_integer,
    openInputFile_button,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.IO_configuration_menu,
    "Open input csv CoNLL table file",
)

csv_file = theme.file_field(GUI_IO_util.tool_parent(window), csv_file_var)
csv_file.configure(state="disabled")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.entry_box_x_coordinate, y_multiplier_integer, csv_file
)


extra_GUIs_var.set(0)
OTHER_TOOLS = GUI_IO_util.other_tools(
    "semantic_analysis_main.py",
    "parsers_annotators_main.py",
    "NGrams_CoOccurrences_main.py",
    "CoNLL_table_analyzer_main.py",
    "semantic_aggregation_main.py",
    "corpus_profiler_main.py",
)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
)


def open_GUI(*args):
    import run_script_util

    if extra_GUIs_menu_var.get():
        script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
        if script:
            run_script_util.run_script(script)
        else:
            mb.showwarning(
                title="Warning",
                message="The selected option is not available.\n\nPlease, select a different option and try again.",
            )


extra_GUIs_menu_var.trace_add("write", open_GUI)

check_nom_verb_ending_var.set(1)
check_nom_verb_ending_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Check the nominalized verb ending", check_nom_verb_ending_var
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    check_nom_verb_ending_checkbox,
    False,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "The checkbox, when ticked, checks nominalized verbs (i.e., nouns) for the typical ending of nominalized verbs (nment, ing, ion, ance, ence)\n"
    "and for the values listed in the nominalized-verbs-list.csv in the lib/wordList subdirectory that users can edit",
    row_help=GUI_IO_util.help_text("nominalization", "check_nom_verb_ending_checkbox"),
)

# y_multiplier_integer=GUI_IO_util.placeWidget(window,GUI_IO_util.labels_x_coordinate,y_multiplier_integer,check_nom_verb_ending_checkbox)

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Nominalization": "TIPS_NLP_Nominalization.pdf",
    "Lexical databases (WordNet, VerbNet, FrameNet)": "TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf",
    "Style analysis": "TIPS_NLP_Style analysis.pdf",
    "CoNLL Table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
}
TIPS_options = "Nominalization", "Lexical databases (WordNet, VerbNet, FrameNet)", "Style analysis", "CoNLL Table"


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "nominalization")
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
# the chosen file right after its button, not in a column spread to line up with other rows (1.6.58)
GUI_IO_util.keep_together(csv_file_button, csv_file, gap=12)
# the file fields have their own ↗ (1.6.58)
GUI_IO_util.hide(openInputFile_button)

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
