import sys

import GUI_util
import IO_libraries_util

if not IO_libraries_util.install_all_Python_packages(
    GUI_util.window,
    "spell-checker_main.py",
    ["os", "re", "nltk", "pandas", "collections", "subprocess", "time", "tkinter"],
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import GUI_IO_util
import GUI_theme_util as theme
import GUI_util
import IO_files_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run(
    inputFilename,
    inputDir,
    outputDir,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    by_all_words_var,
    bydictionary_value_var,
    selectedCsvFile_var,
    byNER_value_var,
    NER_list,
    similarity_value,
    check_withinSubDir,
    spelling_checker_var,
    checker_value_var,
    check_withinSubDir_spell_checker_var,
):

    import file_spell_checker_util

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []
    df_list = []
    df = []

    # spell checking by Python NLTK unusual words algorithms -------------------------------------------------------------------------------------------------

    if spelling_checker_var:
        if checker_value_var == "*" or checker_value_var == "Spell checker (NLTK unusual words)":
            # openOutputFiles=False
            filesToOpen = file_spell_checker_util.nltk_unusual_words(
                GUI_util.window,
                inputFilename,
                inputDir,
                outputDir,
                config_filename,
                False,
                chartPackage,
                dataTransformation,
            )
            if filesToOpen is None:  # no txt files in input
                filesToOpen = []

        if checker_value_var == "*" or "detector" in checker_value_var:
            file_spell_checker_util.language_detection(
                window,
                inputFilename,
                inputDir,
                outputDir,
                config_filename,
                openOutputFiles,
                chartPackage,
                dataTransformation,
            )

        if (
            checker_value_var == "*"
            or "autocorrect" in checker_value_var
            or "pyspellchecker" in checker_value_var
            or "textblob" in checker_value_var
        ):
            autocorrect_df, pyspellchecker_df, textblob_df = file_spell_checker_util.spellcheck(
                inputFilename, inputDir, checker_value_var, check_withinSubDir_spell_checker_var
            )
        if checker_value_var == "*" or "autocorrect" in checker_value_var:
            autocorrect_file_name = IO_files_util.generate_output_file_name(
                inputFilename, inputDir, outputDir, ".csv", "spell_autocorrect"
            )
            autocorrect_df.to_csv(autocorrect_file_name, encoding="utf-8", index=False)
            filesToOpen.append(autocorrect_file_name)
        if "BERT" in checker_value_var:
            # BERT_util.spell_checker_bert no longer exists (the pre-processing pipeline dropped it too); the
            # option was still in the menu, and "*" stopped there with AttributeError, so nothing after it ran
            mb.showwarning(
                title="Option not available",
                message="The BERT spell checker is no longer available.\n\nPlease, select another spell checker "
                "(or * for all of them) and try again.",
            )
            return
        if checker_value_var == "*" or "pyspellchecker" in checker_value_var:
            pyspellchecker_file_name = IO_files_util.generate_output_file_name(
                inputFilename, inputDir, outputDir, ".csv", "spell_pyspellchecker"
            )
            pyspellchecker_df.to_csv(pyspellchecker_file_name, encoding="utf-8", index=False)
            filesToOpen.append(pyspellchecker_file_name)
        if checker_value_var == "*" or "textblob" in checker_value_var:
            textblob_file_name = IO_files_util.generate_output_file_name(
                inputFilename, inputDir, outputDir, ".csv", "spell_textblob"
            )
            textblob_df.to_csv(textblob_file_name, encoding="utf-8", index=False)
            filesToOpen.append(textblob_file_name)
        if "Replace" in checker_value_var:
            file_spell_checker_util.spelling_checker_cleaner(
                window, inputFilename, inputDir, outputDir, openOutputFiles, config_filename
            )

        if checker_value_var == "Spell checker (Java tool)":
            mb.showwarning(
                title="Option not available",
                message="The 'Spell checker (Java tool)' is not available.\n\nPlease, select one of the other available options and try again.\n\nSorry!",
            )
            return

    # spell checking by CoreNLP algorithms -------------------------------------------------------------------------------------------------

    else:
        if bydictionary_value_var and selectedCsvFile_var == "":
            mb.showwarning(
                title="No dictionary file",
                message="Select the csv file whose first column lists the correct words, and try again.",
            )
            return
        if (
            by_all_words_var == False
            and byNER_value_var == False
            and spelling_checker_var == False
            and bydictionary_value_var == False
        ):
            mb.showwarning(
                title="No selected options",
                message="No options have been seleced.\n\nPlease, select one of the available options and try again.",
            )
            return

        if inputFilename != "":
            mb.showwarning(
                title="Input warning",
                message="The Levenshtein's distance can only be computed for documents in a directory and/or sub-directories.\n\nPlease, select a directory in input and try again.",
            )
            return

        dictionary_file = selectedCsvFile_var if bydictionary_value_var else ""  # a file selected, then unticked
        if check_withinSubDir and (not spelling_checker_var):
            outputFiles = file_spell_checker_util.check_for_typo_sub_dir(
                inputDir,
                outputDir,
                dictionary_file,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                NER_list,
                similarity_value,
                by_all_words_var,
                spelling_checker_var,
            )
        else:
            outputFiles = file_spell_checker_util.check_for_typo(
                inputDir,
                outputDir,
                dictionary_file,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                NER_list,
                similarity_value,
                by_all_words_var,
            )

        if outputFiles:
            filesToOpen.extend(outputFiles)

    if openOutputFiles:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
run_similarity_command = lambda: run(
    GUI_util.inputFilename.get(),
    GUI_util.input_main_dir_path.get(),
    GUI_util.output_dir_path.get(),
    GUI_util.open_csv_output_checkbox.get(),
    GUI_util.charts_package_options_widget.get(),
    GUI_util.data_transformation_options_widget.get(),
    by_all_words_var.get(),
    bydictionary_value_var.get(),
    selectedCsvFile_var.get(),
    byNER_value_var.get(),
    NER_list,
    whole_number(similarity_value_var, 80),
    check_withinSubDir_var.get(),
    spelling_checker_var.get(),
    checker_value_var.get(),
    check_withinDir_spell_checker_var.get(),
)

GUI_util.run_button.configure(command=run_similarity_command)

# GUI section ______________________________________________________________________________________________________________________________________________________
# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_width = GUI_IO_util.get_GUI_width(3)
GUI_height = 640  # height of GUI with full I/O display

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

GUI_label = "Graphical User Interface (GUI) for Spell Checker and Word Similarity"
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
# config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
# config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("file_spell_checker", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


NER_list = []  # the NER tags ticked (none: all); a list of tags, where the old menu joined them in one string
Levenshtein_distance_var = tk.IntVar()
by_all_words_var = tk.IntVar()
bydictionary_value_var = tk.IntVar()
selectedCsvFile_var = tk.StringVar()
byNER_value_var = tk.IntVar()
similarity_value_var = tk.IntVar()
check_withinSubDir_var = tk.IntVar()
spelling_checker_var = tk.IntVar()
checker_value_var = tk.StringVar()
check_withinDir_spell_checker_var = tk.IntVar()
method_var = tk.StringVar()
compare_var = tk.StringVar()
algorithm_var = tk.StringVar()

# the analysis, and the Levenshtein comparison: menus in place of ticks that excluded each other (1.6.58); they set
# the tick variables run() and the tool sweep's recipes read
METHODS = {"Spelling checkers": spelling_checker_var, "Levenshtein edit distance": Levenshtein_distance_var}
COMPARE = {
    "Words by their NER tag": byNER_value_var,
    "All words against one another": by_all_words_var,
    'A dictionary\'s "true" values': bydictionary_value_var,
}
ALGORITHMS = {  # menu label -> the value run() reads ("*" for all)
    "All": "*",
    "Language detector": "Language detector",
    "autocorrect": "Spell checker (autocorrect)",
    "NLTK unusual words": "Spell checker (NLTK unusual words)",
    "pyspellchecker": "Spell checker (pyspellchecker)",
    "TextBlob": "Spell checker (textblob)",
    "Find & replace strings (from a csv file)": "Find & replace strings (from a csv file)",
}


def menu_chosen(menu_var, options):
    def write(*args):
        for label, variable in options.items():
            variable.set(1 if menu_var.get() == label else 0)

    return write


method_row = theme.row_frame(P)
pack(theme.label(method_row, "Check with"), 10)
pack(theme.menu_button(method_row, list(METHODS), method_var, placeholder="Choose"), 0)
place_row(method_row, "method")
method_var.trace_add("write", menu_chosen(method_var, METHODS))

# spelling checkers
algorithm_var.set("All")
checker_value_var.set("*")
check_withinDir_spell_checker_var.set(1)
spelling_row = theme.row_frame(P)
algorithm_label = pack(theme.label(spelling_row, "Algorithm"), 10)
algorithm_menu = pack(theme.menu_button(spelling_row, list(ALGORITHMS), algorithm_var))
within_dir_checkbox = pack(
    theme.checkbox(spelling_row, "Check within the main folder only", check_withinDir_spell_checker_var), 0
)
place_row(spelling_row, "algorithm", GUI_IO_util.labels_x_indented_coordinate)
algorithm_var.trace_add("write", lambda *args: checker_value_var.set(ALGORITHMS.get(algorithm_var.get(), "*")))
GUI_IO_util.show_when(
    lambda: bool(spelling_checker_var.get()),
    [spelling_checker_var],
    algorithm_label,
    algorithm_menu,
    within_dir_checkbox,
)

# Levenshtein edit distance
compare_var.set("")
similarity_value_var.set(80)
compare_row = theme.row_frame(P)
compare_label = pack(theme.label(compare_row, "Compare"), 10)
compare_menu = pack(theme.menu_button(compare_row, list(COMPARE), compare_var, placeholder="Choose"))
similarity_label = pack(theme.label(compare_row, "Similarity %"), 6)
similarity_value = pack(theme.stepper(compare_row, similarity_value_var, low=1, high=100), 0)
place_row(compare_row, "compare", GUI_IO_util.labels_x_indented_coordinate)
compare_var.trace_add("write", menu_chosen(compare_var, COMPARE))


def levenshtein():
    return bool(Levenshtein_distance_var.get())


GUI_IO_util.show_when(
    levenshtein, [Levenshtein_distance_var], compare_label, compare_menu, similarity_label, similarity_value
)

NER_row = theme.row_frame(P)
NER_label = pack(theme.label(NER_row, "NER tags"), 10)
NER_menu = pack(
    theme.tick_menu(
        NER_row,
        ["CITY", "COUNTRY", "STATE_OR_PROVINCE", "LOCATION", "ORGANIZATION", "PERSON"],
        NER_list,
        defaults=[],
        empty="All",
    ),
    0,
)
place_row(NER_row, "NER", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(
    lambda: levenshtein() and bool(byNER_value_var.get()),
    [Levenshtein_distance_var, byNER_value_var],
    NER_label,
    NER_menu,
)


def get_dictionary_file():
    from tkinter import filedialog

    initialFolder = os.path.dirname(selectedCsvFile_var.get()) or os.path.dirname(os.path.abspath(__file__))
    filePath = filedialog.askopenfilename(
        title="Select input dictionary file", initialdir=initialFolder, filetypes=[("dictionary files", "*.csv")]
    )
    if filePath:
        selectedCsvFile_var.set(filePath)


dictionary_row = theme.row_frame(P)
dictionary_button = pack(theme.button(dictionary_row, "Select dictionary file", get_dictionary_file), 10)
selectedCsvFile = pack(theme.file_field(dictionary_row, selectedCsvFile_var), 0)
selectedCsvFile.config(state="disabled")
place_row(dictionary_row, "dictionary", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(
    lambda: levenshtein() and bool(bydictionary_value_var.get()),
    [Levenshtein_distance_var, bydictionary_value_var],
    dictionary_button,
    selectedCsvFile,
)

check_withinSubDir_var.set(0)
subdir_row = theme.row_frame(P)
check_withinSubDir_checkbox = pack(
    theme.checkbox(subdir_row, "Check within each subfolder only", check_withinSubDir_var), 0
)
place_row(subdir_row, "subdirs", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(levenshtein, [Levenshtein_distance_var], check_withinSubDir_checkbox)


def clear(e):
    method_var.set("")
    compare_var.set("")
    algorithm_var.set("All")
    selectedCsvFile_var.set("")
    NER_list.clear()
    NER_menu.refresh()
    similarity_value_var.set(80)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def whole_number(variable, default):
    """An IntVar's value, or default when its field is empty or holds a letter (IntVar.get() raises then)."""
    try:
        return variable.get()
    except tk.TclError:
        return default


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the warnings run() gave after starting, before."""
    if not (spelling_checker_var.get() or Levenshtein_distance_var.get()):
        return "Choose what to check with"
    if Levenshtein_distance_var.get():
        if not (by_all_words_var.get() or bydictionary_value_var.get() or byNER_value_var.get()):
            return "Choose what to compare"
        if bydictionary_value_var.get() and not selectedCsvFile_var.get():
            return "Select the dictionary file"
        if GUI_util.inputFilename.get():
            return "Levenshtein needs a folder in input"
    return ""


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
readMe_message = GUI_IO_util.help_text("read_me", "file_spell_checker")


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
