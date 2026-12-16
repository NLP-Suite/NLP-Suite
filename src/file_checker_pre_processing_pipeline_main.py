# written by Roberto Franzosi November 2023

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "file_checker_pre_processing_pipeline_main", ["os", "tkinter", "subprocess"]
    )
    == False
):
    sys.exit(1)

import os
import tkinter as tk
import tkinter.messagebox as mb

import pandas as pd

import config_util
import file_checker_util
import file_cleaner_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import file_spell_checker_util
    import statistics_txt_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    utf8_var = globals()["utf8_var"].get()
    ASCII_var = globals()["ASCII_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []
    openOutputFiles = False  # to make sure files are only opened at the end of this multi-tool script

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
    language_var = language
    language_list = [language]

    # # get the date options from filename
    # filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = config_util.get_date_options(
    #     config_filename, config_input_output_numeric_options)
    # extract_date_from_text_var = 0

    if package_display_area_value == "":
        mb.showwarning(
            title="Parser and language not set up",
            message="The NLP package and the corpus language are not set up.\n\nIn the Setup menu at the bottom of this window, choose 'Setup NLP package (parsers & annotators) and corpus language', then try again.",
        )
        return

    if (
        utf8_var == False
        and ASCII_var == False
        and language_detect_var.get() == False
        and spelling_var.get() == False
        and NLTK_unusual_var.get() == False
        and lower_case_words_after_end_of_sentence_var.get() == False
        and word_length_var.get() == False
        and sentence_length_var.get() == False
    ):
        mb.showwarning(
            title="No options selected",
            message="No options have been selected.\n\nPlease, select an option and try again.",
        )
        return

    outputDir = IO_files_util.make_output_subdirectory(
        inputFilename, inputDir, outputDir, label="data_quality", silent=True
    )
    if outputDir == "":
        return

    # utf-8 compliance ---------------------------------------------------------------------

    if utf8_var == True:
        file_checker_util.check_utf8_compliance(
            GUI_util.window, inputFilename, inputDir, outputDir, openOutputFiles, True
        )

    if ASCII_var == True:
        result = file_cleaner_util.convert_2_ASCII(GUI_util.window, inputFilename, inputDir, outputDir, config_filename)
        if result == False:
            return

    # detect language  ----------------------------------------------------

    if language_detect_var.get():
        output = file_spell_checker_util.language_detection(
            window,
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            openOutputFiles,
            chartPackage,
            dataTransformation,
        )
        if output != None:
            if isinstance(output, str):
                filesToOpen.append(output)
            else:
                filesToOpen.extend(output)

    # check lower-case word after end-of-sentence punctuation !.? ----------------------------------------------------

    if lower_case_words_after_end_of_sentence_var.get():
        # @@@ case_sensitive
        output = statistics_txt_util.process_words(
            GUI_util.window,
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            processType="Lower case words after end-of-sentence punctuation",
            language="English",
            excludeStopWords=True,
            word_length=3,
            excludePunctuation=True,
            excludeArticles=True,
            wordgram=1,
            lemmatize=False,
            case_sensitive=False,
        )
        if output != None:
            if isinstance(output, str):
                filesToOpen.append(output)
            else:
                filesToOpen.extend(output)

    # if 'capital' in corpus_statistics_options_menu_var:
    #     output = statistics_txt_util.process_words(window, config_filename, inputFilename, inputDir, outputDir, config_filename,
    #                                                            openOutputFiles, chartPackage, dataTransformation, corpus_statistics_options_menu_var)
    #     if output != None:
    #         if isinstance(output, str):
    #             filesToOpen.append(output)
    #         else:
    #             filesToOpen.extend(output)

    # spelling checker --------------------------------------------------------------------------

    if spelling_var.get():
        pyspellchecker_file_name = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputDir, ".csv", "spell_pyspellchecker"
        )
        # import BERT_util
        # BERT_output = BERT_util.spell_checker_bert(window, inputFilename, inputDir, outputDir, '', chartPackage, dataTransformation)
        # filesToOpen.append(BERT_output)

        autocorrect_df = pd.DataFrame({"Original": [], "Corrected": [], "Document ID": [], "Document": []})

        pyspellchecker_df = autocorrect_df.copy()
        textblob_df = autocorrect_df.copy()

        pyspellchecker_file_name = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputDir, ".csv", "spell_pyspellchecker"
        )
        pyspellchecker_df.to_csv(pyspellchecker_file_name, encoding="utf-8", index=False)
        filesToOpen.append(pyspellchecker_file_name)

        textblob_file_name = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputDir, ".csv", "spell_textblob"
        )
        textblob_df.to_csv(textblob_file_name, encoding="utf-8", index=False)
        filesToOpen.append(textblob_file_name)

    # NLTK unusual words -----------------------------------------------------------------

    if NLTK_unusual_var.get():
        output = file_spell_checker_util.nltk_unusual_words(
            window, inputFilename, inputDir, outputDir, config_filename, False, chartPackage, dataTransformation
        )
        if output != None:
            if isinstance(output, str):
                filesToOpen.append(output)
            else:
                filesToOpen.extend(output)

    # compute word length ----------------------------------------------------

    if word_length_var.get():
        # @@@ case_sensitive=False
        output = statistics_txt_util.process_words(
            GUI_util.window,
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            processType="word length",
            language="English",
            excludeStopWords=True,
            word_length=3,
            excludePunctuation=True,
            excludeArticles=True,
            wordgram=1,
            lemmatize=False,
            case_sensitive=False,
        )
        if output != None:
            if isinstance(output, str):
                filesToOpen.append(output)
            else:
                filesToOpen.extend(output)

    # compute sentence length ----------------------------------------------------

    if sentence_length_var.get():
        output = statistics_txt_util.compute_sentence_length(
            inputFilename, inputDir, outputDir, config_filename, chartPackage, dataTransformation
        )
        if output != None:
            if isinstance(output, str):
                filesToOpen.append(output)
            else:
                filesToOpen.extend(output)

    openOutputFiles = True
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
    GUI_height_brief=600,  # height at brief display
    GUI_height_full=640,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Pre-processing Pipeline: Data Checking and Cleaning"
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
config_input_output_numeric_options = [2, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        x,
        y_multiplier_integer,
        row,
        row_help=GUI_IO_util.help_text("file_checker_pre_processing_pipeline", key),
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


utf8_var = tk.IntVar()
ASCII_var = tk.IntVar()
extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()
language_detect_var = tk.IntVar()
spelling_var = tk.IntVar()
NLTK_unusual_var = tk.IntVar()
lower_case_words_after_end_of_sentence_var = tk.IntVar()
word_length_var = tk.IntVar()
sentence_length_var = tk.IntVar()


def clear(e):
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

OTHER_TOOLS = GUI_IO_util.other_tools(
    "file_checker_converter_cleaner_main.py",
    "file_spell_checker_main.py",
    "file_splitter_main.py",
    "file_search_byWord_main.py",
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
    text_info=GUI_IO_util.help_text("file_checker_pre_processing_pipeline", "other_tools"),
)

# the eight steps, all ticked by default, three rows of related steps in place of one row each (1.6.58); the
# "Spelling auto-correct" tick, always greyed and never read, is gone
STEPS = (
    (
        "encoding",
        [
            ("Check utf-8 encoding", utf8_var),
            ("Convert non-ASCII apostrophes & quotes, and % to percent", ASCII_var),
        ],
    ),
    (
        "language",
        [
            ("Detect the language", language_detect_var),
            ("Spelling checkers", spelling_var),
            ("NLTK unusual words", NLTK_unusual_var),
        ],
    ),
    (
        "lengths",
        [
            ("Lower-case words after . ? !", lower_case_words_after_end_of_sentence_var),
            ("Word length", word_length_var),
            ("Sentence length", sentence_length_var),
        ],
    ),
)
for key, ticks in STEPS:
    row = theme.row_frame(P)
    for i, (text, variable) in enumerate(ticks):
        variable.set(1)
        pack(theme.checkbox(row, text, variable), 0 if i == len(ticks) - 1 else 16)
    place_row(row, key)


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the "No options have been selected" popup of old."""
    return "" if any(variable.get() for _key, ticks in STEPS for _text, variable in ticks) else "Tick a step"


GUI_util.run_requirement = run_reason


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Word similarity (Levenshtein edit distance)": "TIPS_NLP_Word similarity (Levenshtein edit distance).pdf",
    "File checker, converter, cleaner": "TIPS_NLP_File checker & converter & cleaner.pdf",
    "Filename checker": "TIPS_NLP_Filename checker.pdf",
    "utf-8 text encoding": "TIPS_NLP_Text encoding (utf-8).pdf",
    "Spelling checker": "TIPS_NLP_Spelling checker.pdf",
}
TIPS_options = (
    "utf-8 text encoding",
    "Spelling checker",
    "Word similarity (Levenshtein edit distance)",
    "File checker, converter, cleaner",
    "Filename checker",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "file_checker_pre_processing_pipeline")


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

config_filename = GUI_util.config_filename_selected_config.get()

# if GUI_util.setup_IO_menu_var.get() == 'Default I/O configuration':
#     config_filename = 'NLP_default_IO_config.csv'
filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = (
    config_util.get_date_options(config_filename, config_input_output_numeric_options)
)
extract_date_from_text_var = 0

GUI_util.window.mainloop()
