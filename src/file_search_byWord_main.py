# written by Roberto Franzosi October 2019, edited Spring 2020

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(GUI_util.window, "file_search_byWord_main.py", ["os", "tkinter"])
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import config_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import IO_user_interface_util
import reminders_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import file_search_byWord_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    search_by_dictionary = search_by_dictionary_var.get()
    selectedCsvFile = selectedCsvFile_var.get()
    search_by_keyword = search_by_keyword_var.get()
    search_keyword_values = keyword_value_var.get()
    minus_K_words_sentences_var = whole_number(globals()["minus_K_words_sentences_var"])
    plus_K_words_sentences_var = whole_number(globals()["plus_K_words_sentences_var"])
    extract_sentences_var = globals()["extract_sentences_var"].get()
    coOccurring_keywords_var = globals()["coOccurring_keywords_var"].get()
    create_subcorpus_var = globals()["create_subcorpus_var"].get()  # ,
    # extract_sentences_search_words_var_str):

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []

    if extra_GUIs_var.get() == False and search_by_dictionary == False and search_by_keyword == False:
        mb.showwarning(
            title="Input error",
            message="No search options have been selected.\n\nPlease, select a search option and try again.",
        )
        return

    # if extra_GUIs_var.get():
    #     if 'CoNLL' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("CoNLL_table_analyzer_main.py")
    #     if 'Style' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("style_analysis_main.py")
    #     if 'Ngrams searches' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("NGrams_CoOccurrences_main.py")
    #     if 'Wordnet' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("semantic_aggregation_main.py")

    # # create a subdirectory of the output directory
    # outputDir = IO_files_util.make_output_subdirectory(inputFilename, inputDir, outputDir, label='search',
    #                                                    silent=False)
    # if outputDir == '':
    #     return

    if "Search within document" not in search_options_list:
        if "Search within sentence (default)" not in search_options_list:
            search_options_list.append("Search within sentence (default)")

    if "Lemmatize" in str(search_options_list):
        useLemma = True
    else:
        useLemma = False

    if search_by_dictionary:
        label = "SEARCH word(s) by values in dictionary file: " + selectedCsvFile
    else:
        label = "SEARCH word(s): " + search_keyword_values
    # @@
    IO_user_interface_util.timed_alert(
        GUI_util.window,
        2000,
        "Word/collocation search start",
        "Started running Word/collocation search at",
        True,
        "SEARCH options: " + str(search_options_list) + "\n" + label,
        True,
        "",
        True,
    )

    if search_by_dictionary or search_by_keyword:
        # print('Search options:', search_options_list)
        # print('-K +K ',minus_K_words_sentences_var, plus_K_words_sentences_var)
        if coOccurring_keywords_var:
            import NGrams_CoOccurrences_util

            outputFiles = NGrams_CoOccurrences_util.NGrams_coOccurrences_VIEWER(
                inputDir,
                outputDir,
                config_filename,
                chartPackage,
                dataTransformation,
                0,  # n-grams VIEWER
                1,  # coOccurring_keywords_var
                search_keyword_values,
                minus_K_words_sentences_var,
                plus_K_words_sentences_var,
                language_list,
                useLemma,
                0,
                "",
                0,
                "",
                "",
                0,
                search_options_list,
                0,
                "",
                "",
            )

            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)
        else:
            filesToOpen = file_search_byWord_util.search_sentences_documents(
                inputFilename,
                inputDir,
                outputDir,
                config_filename,
                search_by_dictionary,
                selectedCsvFile,
                search_by_keyword,
                search_keyword_values,
                minus_K_words_sentences_var,
                plus_K_words_sentences_var,
                extract_sentences_var,
                create_subcorpus_var,
                search_options_list,
                language,
                chartPackage,
                dataTransformation,
            )

    # if extract_sentences_var:
    #     if coOccurring_keywords_var:
    #         import NGrams_CoOccurrences_util
    #         outputFiles = NGrams_CoOccurrences_util.NGrams_coOccurrences_VIEWER(
    #             inputDir,
    #             outputDir,
    #             config_filename,
    #             chartPackage, dataTransformation,
    #             0, # n-grams VIEWER
    #             1, # coOccurring_keywords_var
    #             extract_sentences_search_words_var_str,
    #             minus_K_words_sentences_var,
    #             plus_K_words_sentences_var,
    #             language_list,
    #             useLemma,
    #             0,
    #             '',
    #             0,
    #             '',
    #             '',
    #             0,
    #             search_options_list,
    #             0, '', '')
    #
    #         if outputFiles != None:
    #             if isinstance(outputFiles, str):
    #                 filesToOpen.append(outputFiles)
    #             else:
    #                 filesToOpen.extend(outputFiles)

    if openOutputFiles == True:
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
    GUI_height_brief=440,  # height at brief display
    GUI_height_full=520,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Search by Word or Collocation"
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
config_input_output_numeric_options = [0, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputDir = GUI_util.input_main_dir_path
outputDir = GUI_util.output_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("file_search_byWord", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


language_list = []

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()
search_by_dictionary_var = tk.IntVar()
selectedCsvFile_var = tk.StringVar()
search_by_keyword_var = tk.IntVar()
keyword_value_var = tk.StringVar()
search_options_list = ["Case sensitive (default)", "Search within sentence (default)", "Exact match (default)"]
minus_K_words_sentences_var = tk.IntVar()
plus_K_words_sentences_var = tk.IntVar()
extract_sentences_var = tk.IntVar()
coOccurring_keywords_var = tk.IntVar()
create_subcorpus_var = tk.IntVar()
search_by_var = tk.StringVar()
within_document_var = tk.IntVar()  # "Search within document" ticked in the options menu: -K +K do not apply

OTHER_TOOLS = GUI_IO_util.other_tools(
    "file_spell_checker_main.py",
    "CoNLL_table_analyzer_main.py",
    "NGrams_CoOccurrences_main.py",
    "semantic_aggregation_main.py",
    "style_analysis_main.py",
)


def open_GUI(*args):
    script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
    if extra_GUIs_var.get() and script:
        run_script_util.run_script(script)


extra_GUIs_var.set(0)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info=GUI_IO_util.help_text("file_search_byWord", "other_tools"),
)
extra_GUIs_menu_var.trace_add("write", open_GUI)

# a menu of ticks in place of a menu, +, Reset and Show (1.6.58), as in the N-grams viewer
DEFAULT_OPTIONS = ["Case sensitive (default)", "Search within sentence (default)", "Exact match (default)"]
options_row = theme.row_frame(P)
pack(theme.label(options_row, "Search options"), 10)
search_options_menu = pack(
    theme.tick_menu(
        options_row,
        ["Case insensitive", "Lemmatize", "Partial match", "Search within document"],
        search_options_list,
        switches={
            "Case insensitive": "Case sensitive (default)",
            "Partial match": "Exact match (default)",
            "Search within document": "Search within sentence (default)",
        },
        defaults=DEFAULT_OPTIONS,
        empty="Defaults",
        command=lambda *args: within_document_var.set(int("Search within document" in search_options_list)),
    ),
    0,
)
place_row(options_row, "search_options")

# by word(s) or by a dictionary's values: one menu in place of two ticks that excluded each other; it sets the
# tick variables run() and the tool sweep's recipes read
SEARCH_BY = {"Word(s)": search_by_keyword_var, "A dictionary's values (csv file)": search_by_dictionary_var}


def search_by_chosen(*args):
    for label, variable in SEARCH_BY.items():
        variable.set(1 if search_by_var.get() == label else 0)


search_by_row = theme.row_frame(P)
pack(theme.label(search_by_row, "Search by"), 10)
pack(theme.menu_button(search_by_row, list(SEARCH_BY), search_by_var, placeholder="Choose"), 0)
place_row(search_by_row, "search_by")
search_by_var.trace_add("write", search_by_chosen)


def by_words():
    return bool(search_by_keyword_var.get())


words_row = theme.row_frame(P)
keyword_value_var.set("")
keyword_value = pack(theme.text_field(words_row, keyword_value_var, 36), 16)
minus_K_label = pack(theme.label(words_row, "-K words"), 6)
minus_K_words_entry = pack(theme.stepper(words_row, minus_K_words_sentences_var), 16)
plus_K_label = pack(theme.label(words_row, "+K words"), 6)
plus_K_words_entry = pack(theme.stepper(words_row, plus_K_words_sentences_var), 0)
place_row(words_row, "words", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(by_words, [search_by_keyword_var], keyword_value)
# -K +K apply to searches within sentences only
GUI_IO_util.show_when(
    lambda: by_words() and not within_document_var.get(),
    [search_by_keyword_var, within_document_var],
    minus_K_label,
    minus_K_words_entry,
    plus_K_label,
    plus_K_words_entry,
)

words_options_row = theme.row_frame(P)
extract_sentences_checkbox = pack(theme.checkbox(words_options_row, "Extract -K +K sentences", extract_sentences_var))
coOccurring_keywords_checkbox = pack(theme.checkbox(words_options_row, "Words must co-occur", coOccurring_keywords_var))
create_subcorpus_checkbox = pack(
    theme.checkbox(words_options_row, "Create a subcorpus of the files found", create_subcorpus_var), 0
)
place_row(words_options_row, "words_options", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(
    lambda: by_words() and not within_document_var.get(),
    [search_by_keyword_var, within_document_var],
    extract_sentences_checkbox,
)
GUI_IO_util.show_when(by_words, [search_by_keyword_var], coOccurring_keywords_checkbox, create_subcorpus_checkbox)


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
    lambda: bool(search_by_dictionary_var.get()), [search_by_dictionary_var], dictionary_button, selectedCsvFile
)


def untick_hidden(*args):
    """-K +K and their sentences do not apply within documents: not passed to the search once hidden."""
    if within_document_var.get() or not search_by_keyword_var.get():
        extract_sentences_var.set(0)
        minus_K_words_sentences_var.set(0)
        plus_K_words_sentences_var.set(0)
    if not search_by_keyword_var.get():
        coOccurring_keywords_var.set(0)
        create_subcorpus_var.set(0)


within_document_var.trace_add("write", untick_hidden)
search_by_keyword_var.trace_add("write", untick_hidden)


def clear(e):
    GUI_util.clear("Escape")
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")
    search_options_list[:] = DEFAULT_OPTIONS
    search_options_menu.refresh()
    within_document_var.set(0)
    search_by_var.set("")
    keyword_value_var.set("")
    selectedCsvFile_var.set("")


window.bind("<Escape>", clear)


def whole_number(variable):
    """An IntVar's value, or 0 when its field is empty or holds a letter (IntVar.get() raises then)."""
    try:
        return variable.get()
    except tk.TclError:
        return 0


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the "No search options" popup of old."""
    if not (search_by_keyword_var.get() or search_by_dictionary_var.get()):
        return "Choose what to search by"
    if search_by_keyword_var.get() and not keyword_value_var.get().strip():
        return "Type the word(s)"
    if search_by_dictionary_var.get() and not selectedCsvFile_var.get():
        return "Select the dictionary file"
    return ""


GUI_util.run_requirement = run_reason


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "English Language Benchmarks": "TIPS_NLP_English Language Benchmarks.pdf",
    "Things to do with words: Overall view": "TIPS_NLP_Things to do with words Overall view.pdf",
}
TIPS_options = "English Language Benchmarks", "Things to do with words: Overall view"


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "file_search_byWord")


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

# a reminder is in file_manager_merger_splitter_main
#   reminders_util.checkReminder("Split output files")


def activate_NLP_options(*args):
    global error, package_basics, package, language, language_var, language_list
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
