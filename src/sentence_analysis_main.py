# written by Roberto Franzosi (Spring/summer 2020)
import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "sentence_analysis_main.py", ["tkinter", "subprocess", "ast"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import statistics_txt_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    compute_sentence_length_var = globals()["compute_sentence_length_var"].get()
    visualize_bySentenceIndex_var = globals()["visualize_bySentenceIndex_var"].get()
    visualize_bySentenceIndex_options_var = globals()["visualize_bySentenceIndex_options_var"].get()
    script_to_run = globals()["script_to_run"]
    IO_values = globals()["IO_values"]
    sentence_complexity_var = globals()["sentence_complexity_var"].get()
    text_readability_var = globals()["text_readability_var"].get()
    visualize_sentence_structure_var = globals()["visualize_sentence_structure_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []  # Store all files that are to be opened once finished

    if (
        compute_sentence_length_var == False
        and visualize_bySentenceIndex_var == False
        and sentence_complexity_var == False
        and text_readability_var == False
        and visualize_sentence_structure_var == False
    ):
        mb.showwarning(
            title="No options selected",
            message="No options have been selected.\n\nPlease, select an option and try again.",
        )
        return

    if compute_sentence_length_var:
        filesToOpen = statistics_txt_util.compute_sentence_length(
            inputFilename, inputDir, outputDir, config_filename, chartPackage, dataTransformation
        )

    if visualize_bySentenceIndex_var:
        filesToOpen = IO_files_util.runScript_fromMenu_option(
            script_to_run,
            IO_values,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            visualize_bySentenceIndex_options_var,
        )

    if sentence_complexity_var == True:
        if IO_libraries_util.check_inputPythonJavaProgramFile("statistics_txt_util.py") == False:
            return
        filesToOpen = statistics_txt_util.compute_sentence_complexity(
            GUI_util.window,
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            openOutputFiles,
            chartPackage,
            dataTransformation,
        )
        if filesToOpen == None:
            return

    if text_readability_var == True:
        if IO_libraries_util.check_inputPythonJavaProgramFile("statistics_txt_util.py") == False:
            return
        statistics_txt_util.compute_sentence_text_readability(
            GUI_util.window,
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            openOutputFiles,
            chartPackage,
            dataTransformation,
        )

    if visualize_sentence_structure_var == True:
        # if IO_libraries_util.check_inputPythonJavaProgramFile('DependenSee.Jar')==False:
        #     return
        # errorFound, error_code, system_output = IO_libraries_util.check_java_installation('Sentence structure visualization')
        # if errorFound:
        #     return
        # if inputFilename=='' and inputFilename.strip()[-4:]!='.txt':
        #     mb.showwarning(title='Input file error', message='The Sentence tree viewer script requires a single txt file in input.\n\nPlease, select a txt file and try again.')
        #     return
        # IO_user_interface_util.timed_alert(GUI_util.window,2000,'Analysis start', 'Started running Sentence visualization: Dependency tree viewer (png graphs) at', True, '\n\nYou can follow Sentence Complexity in command line.')
        # subprocess.call(['java', '-jar', 'DependenSee.Jar', inputFilename, outputDir])
        # mb.showwarning(title='Analysis end',message='Finished running the Dependency tree viewer (png graphs).\n\nMake sure to open the png files in output, one graph for each sentence.')

        statistics_txt_util.sentence_structure_tree(inputFilename, outputDir)

    if openOutputFiles == 1:
        if filesToOpen == None:
            return
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_width = GUI_IO_util.get_GUI_width(3)
GUI_height = 560  # height of GUI with full I/O display

if IO_setup_display_brief:
    GUI_height = GUI_height - 80
    y_multiplier_integer = GUI_util.y_multiplier_integer  # IO BRIEF display
    increment = 0  # used in the display of HELP messages
else:  # full display
    # GUI CHANGES add following lines to every special GUI
    # +3 is the number of lines starting at 1 of IO widgets
    # y_multiplier_integer=GUI_util.y_multiplier_integer+2
    y_multiplier_integer = GUI_util.y_multiplier_integer + 2  # IO FULL display
    increment = 2

GUI_size = str(GUI_width) + "x" + str(GUI_height)

GUI_label = "Graphical User Interface (GUI) for Sentence Analysis"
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
config_input_output_numeric_options = [6, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
# config_filename=GUI_util.config_filename
inputFilename = GUI_util.inputFilename


GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

# GUI CHANGES cut/paste special GUI widgets from GUI_util

script_to_run = ""
IO_values = ""

pydict = {}

# if you want to get the value, just call val=pydict[input] where the input is the
# input from the table
# val[0] will be the py file you want and val[1] will be the availability with 1 to be available and 0 to be unexisting
# There are FIVE values in the dictionary:
# 1. the label displayed in any of the menus (the key to be used)
# 2. the name of the python script (to be passed to NLP.py) LEAVE BLANK IF OPTION NOT AVAILABLE
# 3. 0 False 1 True whether the script has a GUI that will check IO items or we need to check IO items here
# 4. 1, 2, 3 (to be chcked when the script has no GUI )
# 1 requires input Dir
# 2 requires input file
# 3 requires either Dir or file
# 5. file extension
# FOR CONVENIENCE, THE DIC ENTRIES ARE IN KEY ALPHABETICAL ORDER

# set all values to null when using a web-based program, as in:
# pydict["Gender guesser"] = ["Gender guesser", 0, 0,'']

# set 2 values to null when option is not available:
# pydict["Male & female names"] = ["", 0]

# when not available
# pydict["Sentence visualization: Dynamic sentence network viewer (Gephi graphs)"] = ["", 0] # not available

# when using a function within a script

pydict["Annotated gender names (GUI)"] = ["html_annotator_gender_main.py", 1]
pydict["Annotated words (DBpedia, YAGO, dictionary) GUI"] = ["html_annotator_main.py", 1]
pydict["Clause analysis (CoNLL) GUI"] = ["CoNLL_table_analyzer_main.py", 1]
pydict["Noun analysis (CoNLL) GUI"] = ["CoNLL_table_analyzer_main.py", 1]
pydict["Verb analysis (CoNLL) GUI"] = ["CoNLL_table_analyzer_main.py", 1]
pydict["Function words analysis (CoNLL) GUI"] = ["CoNLL_table_analyzer_main.py", 1]
pydict["NER tags (e.g., Location, Time) (GUI)"] = ["NER_main.py", 1]
pydict["Words/collocations (GUI)"] = ["file_search_byWord_main.py", 1]
pydict["WordNet categories (GUI)"] = ["semantic_aggregation_main.py", 1]

pydict["Abstract/Concrete vocabulary analysis"] = [
    "style_analysis_abstract_concreteness_analysis_util.main",
    0,
    3,
    "txt",
]
pydict["Dictionary items"] = ["statistics_txt_util.compute_sentence_length", 0, 3, "txt"]
pydict["Hapax legomena (once-occurring words)"] = ["statistics_txt_util.process_words", 0, 3, "txt"]
# pydict["Hapax legomena (once-occurring words)"] = ["statistics_txt_util.compute_character_word_ngrams", 0, 3, 'txt']
pydict["N-grams (word & character)"] = ["statistics_txt_util.process_words", 0, 3, "txt"]
# pydict["N-grams (word & character)"] = ["statistics_txt_util.compute_character_word_ngrams", 0, 3, 'txt']
pydict["Sentence complexity"] = ["statistics_txt_util.sentence_complexity", 0, 3, "txt"]
pydict["Sentence/text readability (textstat)"] = ["statistics_txt_util.sentence_text_readability", 0, 3, "txt"]
pydict["Sentiment analysis (GUI)"] = ["sentiment_analysis_main.py", 1]
pydict["Short words (<4 chars)"] = ["statistics_txt_util.process_words", 0, 3, "txt"]
pydict["Initial-vowel words"] = ["statistics_txt_util.process_words", 0, 3, "txt"]
pydict["Initial-capital words"] = ["statistics_txt_util.process_words", 0, 3, "txt"]
pydict["Unusual words (NLTK)"] = ["file_spell_checker_util.nltk_unusual_words", 0, 3, "txt"]

compute_sentence_length_var = tk.IntVar()
visualize_bySentenceIndex_var = tk.IntVar()
visualize_bySentenceIndex_options_var = tk.StringVar()
visualize_sentence_structure_var = tk.IntVar()
sentence_complexity_var = tk.IntVar()
text_readability_var = tk.IntVar()


def clear(e):
    compute_sentence_length_var.set(0)
    sentence_complexity_var.set(0)
    text_readability_var.set(0)
    visualize_bySentenceIndex_var.set(0)
    visualize_sentence_structure_var.set(0)
    visualize_bySentenceIndex_options_var.set("")
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

# the two "(Open GUI)" buttons, which opened their window at once, are in "Open another tool" (1.6.58)
OTHER_TOOLS = GUI_IO_util.other_tools(
    "style_analysis_main.py",
    "file_search_byWord_main.py",
)
other_tool_var = tk.StringVar()
other_tool_flag = tk.IntVar()


def open_other_tool(*_):
    script = OTHER_TOOLS.get(other_tool_var.get())
    if script:
        run_script_util.run_script(script)


other_tool_var.trace_add("write", open_other_tool)
_, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    other_tool_var,
    other_tool_flag,
    text_info=GUI_IO_util.help_text("sentence_analysis", "other_tools"),
)

TICKS = (
    ("compute_sentence_length", "Compute sentence length", compute_sentence_length_var),
    ("sentence_complexity", "Sentence complexity", sentence_complexity_var),
    ("text_readability", "Sentence/text readability (textstat)", text_readability_var),
    (
        "visualize_sentence_structure",
        "Visualize sentence structure (dependency tree)",
        visualize_sentence_structure_var,
    ),
)
for _key, _text, _var in TICKS:
    _var.set(0)
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_coordinate,
        y_multiplier_integer,
        theme.checkbox(GUI_IO_util.tool_parent(window), _text, _var),
        row_help=GUI_IO_util.help_text("sentence_analysis", _key),
    )


def getScript(script):
    global script_to_run, IO_values
    script_to_run = ""
    IO_values = ""
    script_to_run, IO_values = IO_files_util.getScript(pydict, script)


visualize_bySentenceIndex_options_var.trace_add(
    "write", lambda x, y, z: getScript(visualize_bySentenceIndex_options_var.get())
)


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start: the "No options selected" popup."""
    return "" if any(var.get() for _, _, var in TICKS) else "Tick an option"


GUI_util.run_requirement = run_reason
videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Clause analysis": "TIPS_NLP_Clause analysis.pdf",
    "Sentence complexity": "TIPS_NLP_Sentence complexity.pdf",
    "Text readability": "TIPS_NLP_Text readability.pdf",
    "CoNLL Table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
    "POSTAG (Part of Speech Tags)": "TIPS_NLP_POSTAG (Part of Speech Tags) Stanford CoreNLP.pdf",
    "DEPREL (Stanford Dependency Relations)": "TIPS_NLP_DEPREL (Dependency Relations) Stanford CoreNLP.pdf",
    "NLP Searches": "TIPS_NLP_NLP searches.pdf",
    "N-Grams (word & character)": "TIPS_NLP_Ngram (word & character).pdf",
    "NLP Ngram and Word Co-Occurrence VIEWER": "TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf",
    "Google Ngram Viewer": "TIPS_NLP_Ngram Google Ngram Viewer.pdf",
    "Excel smoothing data series": "TIPS_NLP_Excel smoothing data series.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
}
TIPS_options = (
    "Clause analysis",
    "Sentence complexity",
    "Text readability",
    "CoNLL Table",
    "POSTAG (Part of Speech Tags)",
    "DEPREL (Stanford Dependency Relations)",
    "NLP Searches",
    "N-Grams (word & character)",
    "NLP Ngram and Word Co-Occurrence VIEWER",
    "Google Ngram Viewer",
    "Excel smoothing data series",
    "csv files - Problems & solutions",
    "Statistical measures",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "sentence_analysis")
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

# GUI_IO_util.GUI_frontEnd('Sentence Analysis')

GUI_util.window.mainloop()
