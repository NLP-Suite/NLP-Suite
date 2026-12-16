# written by Roberto Franzosi October 2019, edited Spring 2020
# the script checks the CONTENT of txt files with various options:
#   utf-compliance
#   spelling
# the script also converts files types (pdf-->txt; pdf-->docx; docx-->txt)

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "file_checker_converter_cleaner_main.py", ["tkinter", "importlib"]
    )
    == False
):
    sys.exit(0)

import importlib
import os
import tkinter as tk
import tkinter.messagebox as mb

import config_util
import file_checker_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import reminders_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def function_for(option):
    """(module, function) that runs a menu option, or None after a warning (an option with no function yet)."""
    try:
        val = pydict[option]
    except KeyError:
        mb.showwarning(
            title="Warning",
            message="The selected option "
            + option
            + " was not found in the list of options of this GUI.\n\nPlease, inform the NLP Suite developers of the problem.\n\nSorry!",
        )
        return None
    if val[0] == "":
        mb.showwarning(title="Warning", message="The selected option " + option + " is not available yet.\n\nSorry!")
        return None
    script_to_run, function_to_run = val[0].split(".", 1)
    if "check_for_typo" in function_to_run:
        mb.showwarning(
            title="Option not available",
            message="The Levenshtein's distance option is not available from this GUI.\n\nPlease, run the script from the spell_checker_main.",
        )
        return None
    return script_to_run, function_to_run


def run_option(option, inputFilename, inputDir, outputDir, common):
    """Run one menu option on the files given; returns the output files to open, or None when it could not start.
    common: (config_filename, openOutputFiles, chartPackage, dataTransformation), the same for every option."""
    found = function_for(option)
    if found is None:
        return None
    script_to_run, function_to_run = found
    if not IO_libraries_util.check_inputPythonJavaProgramFile(script_to_run + ".py"):
        return None
    func = getattr(importlib.import_module(script_to_run), function_to_run)
    # different functions take different arguments; file_checker_util.dispatcher_arguments has the list
    #   (tests/test_file_checker_dispatch.py checks it against every function in pydict)
    args = file_checker_util.dispatcher_arguments(
        function_to_run,
        GUI_util.window,
        inputFilename,
        inputDir,
        outputDir,
        *common,
    )
    if function_to_run == "spelling_checker_cleaner":
        args = (*args, selectedCsvFile_var.get())  # the csv selected in the GUI; empty, a dialog asks (#1524)
    result = func(*args)
    if "sentence_length" in function_to_run and result:
        return [result] if isinstance(result, str) else list(result)
    return []


def run():
    """Every option chosen runs, in the order convert, check, clean (Cora, 10 Dec: one at a time was confusing).
    After a conversion the check and the cleaning read the converted txt files, written to a fresh "converted"
    subfolder of the output folder, not the originals."""
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    check_tools = chosen(check_tools_var)
    convert_tools = chosen(convert_tools_var)
    clean_tools = chosen(clean_tools_var)
    config_filename = GUI_util.config_filename_selected_config.get()
    filesToOpen = []

    steps = file_checker_util.steps_in_order(check_tools, convert_tools, clean_tools)
    if not steps:
        mb.showwarning(
            title="No options selected",
            message="No options have been selected.\n\nPlease, select one of the available options and try again.",
        )
        return
    if inputDir == "" and inputFilename == "":
        mb.showwarning(
            title="Input error",
            message="The selected options require either a file or a directory in input.\n\nPlease, select a file or directory and try again.",
        )
        return

    # the files the check and the cleaning read: the input, or the converted files once there was a conversion
    txt_inputs = [(inputFilename, inputDir)]
    common = (config_filename, openOutputFiles, chartPackage, dataTransformation)
    for kind, option in steps:
        if kind == "convert":
            more_steps = bool(check_tools or clean_tools)
            convert_out = outputDir
            if more_steps:
                convert_out = IO_files_util.make_output_subdirectory(
                    inputFilename, inputDir, outputDir, label="converted", silent=True
                )
                if convert_out == "":
                    return
            files = run_option(option, inputFilename, inputDir, convert_out, common)
            if files is None:
                return
            filesToOpen.extend(files)
            if more_steps:
                folders = file_checker_util.txt_folders(convert_out)
                if not folders:
                    mb.showwarning(
                        title="Nothing to check or clean",
                        message="The conversion wrote no txt file, so there is nothing to check or clean.\n\n" + option,
                    )
                    break
                txt_inputs = [("", folder) for folder in folders]
        else:  # check or clean, on the input or the converted files
            for txt_filename, txt_dir in txt_inputs:
                files = run_option(option, txt_filename, txt_dir, outputDir, common)
                if files is None:
                    return
                filesToOpen.extend(files)

    if openOutputFiles:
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
    GUI_height_brief=440,
    # height at brief display
    GUI_height_full=520,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,
    # to be added for full display
    increment=2,
)  # to be added for full display


GUI_label = "Graphical User Interface (GUI) for File Checker, Converter and Cleaner"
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
config_input_output_numeric_options = [4, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputDir = GUI_util.input_main_dir_path
outputDir = GUI_util.output_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)


pydict = {}
# "Document converter (csv --> txt)" is not offered: file_converter_util's csv converter is unfinished (#1768)
pydict["Document converter (docx --> txt)"] = ["file_converter_util.docx_converter"]
pydict["Document converter (pdf --> txt) (pdfminer)"] = ["file_converter_util.pdf_converter"]
pydict["Document converter (scanned pdf --> txt) (OCR with pytesseract)"] = ["file_converter_util.pdf_OCR_converter"]
pydict["Document converter (pdf --> docx) (text & images; pdfminer, pypdf)"] = [
    "file_converter_util.pdf_to_docx_converter"
]
pydict["Document converter (rtf --> txt)"] = ["file_converter_util.rtf_converter"]
pydict["Check utf-8 encoding compliance"] = ["file_checker_util.check_utf8_compliance"]
pydict["Check end-of-line typesetting hyphenation"] = ["file_cleaner_util.check_typesetting_hyphenation"]
pydict["Check empty file"] = ["file_checker_util.check_empty_file"]
pydict["Check sentence length (extracting sentences)"] = ["statistics_txt_util.compute_sentence_length"]
pydict["Language detector"] = ["file_spell_checker_util.language_detection"]
pydict["Predict encoding (chardet)"] = ["file_checker_util.predict_encoding"]
pydict["Unusual words (NLTK)"] = ["file_spell_checker_util.nltk_unusual_words"]
pydict["Spelling checker (SpellChecker)"] = ["file_spell_checker_util.check_for_typo"]
pydict["Change to ASCII non-ASCII apostrophes & quotes and % to percent"] = ["file_cleaner_util.convert_2_ASCII"]
pydict["Remove blank lines from text file(s)"] = ["file_cleaner_util.remove_blank_lines"]
pydict["Remove all characters between a set of characters (e.g., []) from text file(s)"] = [
    "file_cleaner_util.remove_characters_between_characters"
]
pydict["Remove end-of-line typesetting hyphenation and join split parts"] = [
    "file_cleaner_util.remove_typeseting_hyphenation"
]
pydict["Remove all end-of-line hard carriage returns"] = ["file_cleaner_util.remove_hard_carriage_returns"]
pydict["Find & replace strings"] = ["file_cleaner_util.find_replace_string"]
pydict["Find & replace strings (from a csv file)"] = ["file_spell_checker_util.spelling_checker_cleaner"]
pydict["Separate titles from documents (newspaper articles)"] = ["file_cleaner_util.newspaper_titles"]
pydict["Add missing blank after punctuation (e.g., blank between wrongly joined sentences)"] = [
    "file_cleaner_util.add_missing_blank_after_punctuation"
]
pydict["Add full stop (.) at the end of paragraphs without end-of-paragraph punctuation"] = [
    "file_cleaner_util.add_full_stop_to_paragraph"
]
# pydict["Vocabulary richness (Yule\'s K)"] = ["style_analysis_main.Vocabulary richness"]
# pydict["Short words"] = ["style_analysis_main.Short words"]
# pydict["Vowel words"] = ["style_analysis_main.Vowel words"]

# what the three menus show until an option is picked; it reads as nothing chosen (they were blank, UI review 7 Dec)
P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("file_checker_converter_cleaner", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


CHOOSE = ""  # a menu with nothing picked shows "Choose…" (theme.menu_button's placeholder)


def chosen(var):
    """The option picked in a menu, or "" for none."""
    return var.get()


check_tools_var = tk.StringVar()
convert_tools_var = tk.StringVar()
clean_tools_var = tk.StringVar()
selectedCsvFile_var = tk.StringVar()


def clear(e):
    check_tools_var.set(CHOOSE)
    convert_tools_var.set(CHOOSE)
    clean_tools_var.set(CHOOSE)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

# "Spelling checker (SpellChecker)" is not offered: run() only said to use the Spell checker for it
MENUS = (
    (
        "check",
        "Check",
        check_tools_var,
        [
            "Check utf-8 encoding compliance",
            "Check end-of-line typesetting hyphenation",
            "Check empty file",
            "Check sentence length (extracting sentences)",
            "Language detector",
            "Predict encoding (chardet)",
            "Unusual words (NLTK)",
        ],
    ),
    (
        "convert",
        "Convert",
        convert_tools_var,
        [
            "Document converter (docx --> txt)",
            "Document converter (pdf --> txt) (pdfminer)",
            "Document converter (scanned pdf --> txt) (OCR with pytesseract)",
            "Document converter (pdf --> docx) (text & images; pdfminer, pypdf)",
            "Document converter (rtf --> txt)",
        ],
    ),
    (
        "clean",
        "Clean",
        clean_tools_var,
        [
            "Change to ASCII non-ASCII apostrophes & quotes and % to percent",
            "Find & replace strings",
            "Find & replace strings (from a csv file)",
            "Remove blank lines from text file(s)",
            "Remove all end-of-line hard carriage returns",
            "Remove end-of-line typesetting hyphenation and join split parts",
            "Remove all characters between a set of characters (e.g., []) from text file(s)",
            "Add missing blank after punctuation (e.g., blank between wrongly joined sentences)",
            "Add full stop (.) at the end of paragraphs without end-of-paragraph punctuation",
            "Separate titles from documents (newspaper articles)",
        ],
    ),
)
label_width = max(int(theme.font(13).measure(title)) for _key, title, _var, _values in MENUS) + 6
for key, title, var, values in MENUS:
    var.set(CHOOSE)
    row = theme.row_frame(P)
    pack(theme.label(row, title), 10).configure(width=label_width, anchor="w")
    pack(theme.menu_button(row, values, var, placeholder="Choose…"), 0)
    place_row(row, key)

# the csv of Find & Replace via csv file, shown when that option is picked (a tick before, always greyed)
csv_row = theme.row_frame(P)


def get_dictionary_file():
    from tkinter import filedialog

    initialFolder = os.path.dirname(selectedCsvFile_var.get()) or os.path.dirname(os.path.abspath(__file__))
    filePath = filedialog.askopenfilename(
        title="Select input string replace file", initialdir=initialFolder, filetypes=[("csv files", "*.csv")]
    )
    if filePath:
        selectedCsvFile_var.set(filePath)


dictionary_button = pack(theme.button(csv_row, "Select csv file", get_dictionary_file), 10)
selectedCsvFile = pack(theme.file_field(csv_row, selectedCsvFile_var), 0)
selectedCsvFile.config(state="disabled")
place_row(csv_row, "csv", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(
    lambda: clean_tools_var.get() == "Find & replace strings (from a csv file)",
    [clean_tools_var],
    dictionary_button,
    selectedCsvFile,
)


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the "No options have been selected" popup of old."""
    if not any(var.get() for _key, _title, var, _values in MENUS):
        return "Choose an option"
    return ""


GUI_util.run_requirement = run_reason


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "File manager": "TIPS_NLP_File manager.pdf",
    "File handling in NLP Suite": "TIPS_NLP_File handling in NLP Suite.pdf",
    "Filename checker": "TIPS_NLP_Filename checker.pdf",
    "Filename matcher": "TIPS_NLP_Filename matcher.pdf",
    "File classifier (By date)": "TIPS_NLP_File classifier (By date).pdf",
    "File classifier (By NER)": "TIPS_NLP_File classifier (By NER).pdf",
    "File content checker & converter & cleaner": "TIPS_NLP_File checker & converter & cleaner.pdf",
    "pdf converters (including OCR)": "TIPS_NLP_pdf converters.pdf",
    "Text encoding (utf-8)": "TIPS_NLP_Text encoding (utf-8).pdf",
    "Spelling checker": "TIPS_NLP_Spelling checker.pdf",
    "File merger": "TIPS_NLP_File merger.pdf",
    "File splitter": "TIPS_NLP_File splitter.pdf",
    "Newspaper titles (separate titles from articles)": "TIPS_NLP_Newspaper title.pdf",
}
TIPS_options = (
    "File content checker & converter & cleaner",
    "pdf converters (including OCR)",
    "File handling in NLP Suite",
    "File manager",
    "Filename checker",
    "Filename matcher",
    "File classifier (By date)",
    "File classifier (By NER)",
    "Text encoding (utf-8)",
    "Spelling checker",
    "File merger",
    "File splitter",
    "Newspaper titles (separate titles from articles)",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "file_checker_converter_cleaner")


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


def activate_NLP_options(*args):
    global error, package_basics, package, language, language_var, language_list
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


GUI_util.setup_menu.trace_add("write", activate_NLP_options)
activate_NLP_options()

if error:
    # the config could not be read (it is copied from lib/config_defaults when missing): open the setup window,
    # no warning dialog first (future-work, UI overhaul #9)
    print("The parser & language config could not be read: opening the Parser & language setup window.")
    run_script_util.run_script("NLP_setup_package_language_main.py")
    # this will display the correct hover-over info after the python call, in case options were changed
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value_new,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()

title = ["NLP setup options"]
message = (
    "Some of the algorithms behind this GUI rely on a specific NLP package to carry out basic NLP functions (e.g., sentence splitting, tokenizing, lemmatizing) for a specific language your corpus is written in.\n\nYour selected corpus language is "
    + str(language)
    + ".\nYour selected NLP package for basic functions (e.g., sentence splitting, tokenizing, lemmatizing) is "
    + str(package_basics)
    + ".\n\nYou can always view your default selection saved in the config file NLP_default_package_language_config.csv by hovering over the Setup widget at the bottom of this GUI and change your default options by selecting Setup NLP package (parsers & annotators) and corpus language."
)
reminders_util.checkReminder(scriptName, title, message)

GUI_util.window.mainloop()
