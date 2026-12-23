# written by Roberto Franzosi October 2019, edited Spring 2020

import sys

import GUI_util
import IO_libraries_util

if IO_libraries_util.install_all_Python_packages(GUI_util.window, "file_splitter_main.py", ["os", "tkinter"]) == False:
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

# import several splitter util scripts under various if statements under Run

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    split_mergedFile = split_mergedFile_var.get()
    split_mergedFile_separator_entry_begin = split_mergedFile_separator_entry_begin_var.get()
    split_mergedFile_separator_entry_end = split_mergedFile_separator_entry_end_var.get()
    extract_BME_K_sentences = extract_BME_K_sentences_var.get()
    Begin_K_sent = whole_number(Begin_K_sent_var)
    End_K_sent = whole_number(End_K_sent_var)
    splitByTOC = TOC_var.get()
    TOC_filename = TOC_filename_var.get()
    splitByFileLength = docLength_var.get()
    split_docLength = split_docLength_var.get()
    splitByKeyword = keyword_var.get()
    keyword_value_var = globals()["keyword_value_var"].get()
    lemmatize_var = globals()["lemmatize_var"].get()
    first_occurrence_var = globals()["first_occurrence_var"].get()
    extract_sentences_var = globals()["extract_sentences_var"].get()
    extract_sentences_search_words_var = globals()["extract_sentences_search_words_var"].get()
    splitByString = string_var.get()
    string_value_var = globals()["string_value_var"].get()
    blankLine_var = globals()["blankLine_var"].get()
    number_var = globals()["number_var"].get()
    post_num_string_value_var = globals()["post_num_string_value_var"].get()
    split_csv_by_documentID_var = globals()["split_csv_by_documentID_var"].get()
    menu_option = globals()["menu_option"]

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []

    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis start", "Started running " + menu_option + " at", True
    )

    if inputDir == "" and inputFilename != "":
        files = [inputFilename]
    elif inputDir != "":
        files = IO_files_util.getFileList(inputFilename, inputDir, "txt", silent=False, configFileName=config_filename)
    if len(files) == 0:
        return

    if extract_sentences_var:
        if extract_sentences_search_words_var.strip() == "":
            mb.showwarning(
                title="Input error",
                message="Please, enter the comma-separated word(s) that a sentence must contain to be extracted and try again.",
            )
            return
        import sentence_analysis_util

        filesToOpen = sentence_analysis_util.extract_sentences(
            window, inputFilename, inputDir, outputDir, extract_sentences_search_words_var, config_filename
        )
        if openOutputFiles and len(filesToOpen) > 0:
            IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)
        return
    # split by Beginning Middle and End K sentences
    elif extract_BME_K_sentences:
        if Begin_K_sent < 1 or End_K_sent < 1:
            mb.showwarning(
                title="Input error",
                message="You must enter a number of sentences to be processed for beginning and end greater than zero.\n\nPlease, enter valid values and try again.",
            )

            return
        import file_splitter_ByBME_K_sentences_util

        filesToOpen = file_splitter_ByBME_K_sentences_util.sample_doc_beginning_middle_end(
            window,
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            Begin_K_sent,
            End_K_sent,
            config_filename,
        )

    else:
        for file in files:
            # print("file",file)
            docname = os.path.split(file)[1]
            title = docname.partition(".")[0]
            keyword_value_var = keyword_value_var.strip()

            # split TOC --------------------------------------------------------------------------------------
            if splitByTOC:
                if TOC_filename == "":
                    mb.showwarning(
                        title="Input error",
                        message="The selected option - "
                        + menu_option
                        + " - requires a Table of Content file in input.\n\nPlease, select the file and try again.",
                    )
                    return
                import file_splitter_ByTOC_util

                file_splitter_ByTOC_util.splitDocument_byTOC(
                    GUI_util.window, file, TOC_filename, outputDir, openOutputFiles
                )
            # split <@# #@> --------------------------------------------------------------------------------------
            elif split_mergedFile:
                subDir = ""
                nFiles = 0
                import file_splitter_merged_txt_util

                subDir, nFiles = file_splitter_merged_txt_util.run(
                    file, split_mergedFile_separator_entry_begin, split_mergedFile_separator_entry_end, outputDir
                )
                mb.showwarning(
                    title="Exported files",
                    message=str(nFiles)
                    + " split files were created in the subdirectory of the output directory\n\n"
                    + subDir,
                )
                return
            # split file length --------------------------------------------------------------------------------------
            elif splitByFileLength:
                import file_splitter_ByLength_util

                try:
                    # beside the document when a single file is the input: with no input folder the path began at the
                    # root of the disk
                    specialOutputPath, short_title = file_splitter_ByLength_util.split_names(
                        inputDir or os.path.dirname(file), "split_files_" + split_docLength + "_", title
                    )
                except file_splitter_ByLength_util.PathTooLongError as e:
                    mb.showerror(title="Path too long", message=str(e))
                    return
                # no matter what the input of outputfile is, it will always generate a subfile that includes all output
                if not os.path.exists(specialOutputPath):
                    os.mkdir(specialOutputPath)
                if splitByFileLength and split_docLength == "":
                    mb.showwarning(
                        title="Input error",
                        message="The selected option - "
                        + menu_option
                        + " - requires a valid number of words for splitting the document.\n\nPlease, enter a value and try again.",
                    )
                    return

                file_splitter_ByLength_util.split_byLength(
                    GUI_util.window,
                    inputDir,
                    file,
                    specialOutputPath,
                    maxLength=int(split_docLength),
                    inSentence=True,
                    title=short_title,
                )
            # split keyword --------------------------------------------------------------------------------------
            elif splitByKeyword:
                # The following reserved characters for Windows filenames and directory names:
                # < (less than)
                # > (greater than)
                # : (colon)
                # " (double quote)
                # / (forward slash)
                # \ (backslash)
                # | (vertical bar or pipe)
                # ? (question mark)
                # * (asterisk)
                # if '<' or '>' or ':' or '"' or '/' or '\\' or '|' or '?' or '*' in keyword_value_var:
                # Strip the keyword_value_var of any character that would leaad to an illegal folder name
                title_var = keyword_value_var
                for letter in title_var:
                    if (
                        letter == "<"
                        or letter == ">"
                        or letter == ":"
                        or letter == '"'
                        or letter == "/"
                        or letter == "\\"
                        or letter == "|"
                        or letter == "?"
                        or letter == "*"
                    ):
                        title_var = title_var.replace(letter, "")
                specialOutputPath = inputDir + os.sep + "split_files_" + title_var + "_" + title
                # no matter what the input of outputfile is, it will always generate a subfile that includes all output
                if not os.path.exists(specialOutputPath):
                    os.mkdir(specialOutputPath)
                if file[-4:] == ".txt":
                    import file_splitter_ByKeyword_txt_util

                    file_splitter_ByKeyword_txt_util.run(
                        file, specialOutputPath, keyword_value_var, first_occurrence_var, lemmatize_var
                    )
                elif file[-4:] == ".csv":
                    import file_splitter_ByKeyword_conll_util

                    file_splitter_ByKeyword_conll_util.run(
                        file, specialOutputPath, keyword_value_var, first_occurrence_var, generateForm=False
                    )

            elif splitByString:  # created for MLK comments
                import file_splitter_ByString_util

                target = "pp."
                spot_one = -7
                spot_two = -5
                file_splitter_ByString_util.splitDocument_byStrings(file, outputDir, target, spot_one, spot_two, True)
            elif blankLine_var:
                import file_splitter_ByString_util

                file_splitter_ByString_util.split_by_blanks(file, outputDir)
            elif number_var:
                import file_splitter_ByNumber_util

                file_splitter_ByNumber_util.run(file, outputDir, post_num_string_value_var)
            elif split_csv_by_documentID_var:
                if file[-4:] != ".csv":
                    mb.showwarning(
                        title="Warning",
                        message="The 'split by Document ID' function expects in input a csv file with at least one field labeled 'Document ID'.\n\nPlerase, select a csv file and try again.",
                    )
                    return
                else:
                    import file_splitter_ByDocumentID_csv_util

                    file_splitter_ByDocumentID_csv_util.split_NLP_Suite_csv_output_by_document_id(file, outputDir)
        # IO_user_interface_util.timed_alert(GUI_util.window, 2000, "Analysis end", "Finished running '" + menu_option + "' at", True)
    if len(filesToOpen) > 0:
        filesToOpenSubset = []
        for file in filesToOpen:
            # open all charts, all Google Earth and Google Maps maps, Gephi gexf network graph, html files, and wordclouds png files
            if file[-4:] == ".txt":
                filesToOpenSubset.append(file)
        filesToOpenSubset_string = ", \n   ".join(filesToOpenSubset)
        print("Subset of the " + str(len(filesToOpenSubset)) + " txt files ")
        IO_files_util.OpenOutputFiles(
            GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName, filesToOpenSubset
        )
        # IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# GUI section ______________________________________________________________________________________________________________________________________________________
# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=640,  # height at brief display
    GUI_height_full=720,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display


GUI_label = "Graphical User Interface (GUI) for File Splitter"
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
# config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
# config_filename = GUI_util.config_filename
inputDir = GUI_util.input_main_dir_path
outputDir = GUI_util.output_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

menu_option = ""

split_mergedFile_var = tk.IntVar()
split_mergedFile_separator_entry_begin_var = tk.StringVar()
split_mergedFile_separator_entry_end_var = tk.StringVar()
extract_BME_K_sentences_var = tk.IntVar()
Begin_K_sent_var = tk.IntVar()
End_K_sent_var = tk.IntVar()
TOC_var = tk.IntVar()
TOC_filename_var = tk.StringVar()
split_docLength_var = tk.StringVar()
docLength_var = tk.IntVar()
current_docLength_var = tk.StringVar()
keyword_var = tk.IntVar()
keyword_value_var = tk.StringVar()
lemmatize_var = tk.IntVar()
first_occurrence_var = tk.IntVar()
string_var = tk.IntVar()
string_value_var = tk.StringVar()
extract_sentences_var = tk.IntVar()
extract_sentences_search_words_var = tk.StringVar()
blankLine_var = tk.IntVar()
number_var = tk.IntVar()
post_num_string_value_var = tk.StringVar()
split_csv_by_documentID_var = tk.IntVar()
split_csv_by_documentID_var = tk.IntVar()


P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("file_splitter", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


# one menu in place of ten ticks that excluded each other (1.6.58); the menu sets the tick variables run() and the
# tool sweep's recipes read, and the old run messages' names for the methods (menu_option)
METHODS = {
    "Number of words": ("docLength_var", "Split file by number of words"),
    "Beginning, middle and end sentences": ("extract_BME_K_sentences_var", "Extract K sentences (BME)"),
    "Table of contents (TOC)": ("TOC_var", "Split file by TOC"),
    "Word(s)": ("keyword_var", "Split by word(s)"),
    "Word(s), extracting their sentences": ("extract_sentences_var", "Split by word(s) (extract sentences)"),
    "Filenames in separators (a merged file)": ("split_mergedFile_var", "Split merged file"),
    "Blank lines": ("blankLine_var", "Split file by blank line"),
    "Lines that start with a number": ("number_var", "Split file by number (bullet point)"),
    "Page references (pp.)": ("string_var", "Split file by string"),
    "Document ID (a merged csv file)": ("split_csv_by_documentID_var", "Split csv by Document ID"),
}
method_var = tk.StringVar()


def method_chosen(*args):
    global menu_option
    method = method_var.get()
    for label, (name, _old) in METHODS.items():
        globals()[name].set(1 if label == method else 0)
    menu_option = METHODS[method][1] if method in METHODS else ""
    if method == "Number of words":
        getDocLength()


def method_is(label):
    return lambda: method_var.get() == label


method_row = theme.row_frame(P)
pack(theme.label(method_row, "Split by"), 10)
pack(theme.menu_button(method_row, list(METHODS), method_var, placeholder="Choose how to split"), 0)
place_row(method_row, "method")
method_var.trace_add("write", method_chosen)

# the chosen method's own fields, each method on a row of its own under the menu: a row whose widgets are all hidden
# takes no room


def fields_row_placed(row):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, GUI_IO_util.labels_x_indented_coordinate, y_multiplier_integer, row
    )


fields_row = theme.row_frame(P)

split_docLength_var.set("")
words_label = pack(theme.label(fields_row, "Words per file"), 10)
split_docLength = pack(theme.text_field(fields_row, split_docLength_var, 8, digits=True), 10)
current_docLength_label = pack(theme.label(fields_row, "", muted=True), 0)
GUI_IO_util.show_when(method_is("Number of words"), [method_var], words_label, split_docLength, current_docLength_label)

fields_row_placed(fields_row)
fields_row = theme.row_frame(P)
Begin_K_sent_var.set(2)
End_K_sent_var.set(2)
begin_label = pack(theme.label(fields_row, "First"), 6)
Begin_K_sent_entry = pack(theme.stepper(fields_row, Begin_K_sent_var, low=1), 16)
end_label = pack(theme.label(fields_row, "and last"), 6)
End_K_sent_entry = pack(theme.stepper(fields_row, End_K_sent_var, low=1), 10)
sentences_label = pack(theme.label(fields_row, "sentences, and as many from the middle", muted=True), 0)
GUI_IO_util.show_when(
    method_is("Beginning, middle and end sentences"),
    [method_var],
    begin_label,
    Begin_K_sent_entry,
    end_label,
    End_K_sent_entry,
    sentences_label,
)


fields_row_placed(fields_row)
fields_row = theme.row_frame(P)


def getTOCFile():
    from tkinter import filedialog

    filePath = filedialog.askopenfilename(
        title="Select the Table of Contents txt file",
        initialdir=os.path.dirname(TOC_filename_var.get() or GUI_util.inputFilename.get()),
        filetypes=[("txt files", "*.txt")],
    )
    if filePath:
        TOC_filename_var.set(filePath)


TOC_button = pack(theme.button(fields_row, "Select TOC file", getTOCFile), 10)
TOC_filename = pack(theme.file_field(fields_row, TOC_filename_var), 0)
TOC_filename.config(state="disabled")
GUI_IO_util.show_when(method_is("Table of contents (TOC)"), [method_var], TOC_button, TOC_filename)

fields_row_placed(fields_row)
fields_row = theme.row_frame(P)
keyword_value_var.set("")
keyword_value = pack(theme.text_field(fields_row, keyword_value_var, 24), 16)
lemmatize_checkbox = pack(theme.checkbox(fields_row, "Lemmatize", lemmatize_var))
first_occurrence_checkbox = pack(theme.checkbox(fields_row, "First occurrence only", first_occurrence_var), 0)
GUI_IO_util.show_when(method_is("Word(s)"), [method_var], keyword_value, lemmatize_checkbox, first_occurrence_checkbox)

fields_row_placed(fields_row)
fields_row = theme.row_frame(P)
extract_sentences_search_words_var.set("")
search_words_entry = pack(theme.text_field(fields_row, extract_sentences_search_words_var, 36), 0)
GUI_IO_util.show_when(method_is("Word(s), extracting their sentences"), [method_var], search_words_entry)

fields_row_placed(fields_row)
fields_row = theme.row_frame(P)
split_mergedFile_separator_entry_begin_var.set("<@#")
split_mergedFile_separator_entry_end_var.set("#@>")
separators_label = pack(theme.label(fields_row, "Separators"), 10)
split_mergedFile_separator_entry_begin = pack(
    theme.text_field(fields_row, split_mergedFile_separator_entry_begin_var, 6), 6
)
split_mergedFile_separator_entry_end = pack(
    theme.text_field(fields_row, split_mergedFile_separator_entry_end_var, 6), 0
)
GUI_IO_util.show_when(
    method_is("Filenames in separators (a merged file)"),
    [method_var],
    separators_label,
    split_mergedFile_separator_entry_begin,
    split_mergedFile_separator_entry_end,
)

fields_row_placed(fields_row)
fields_row = theme.row_frame(P)
post_num_string_value_var.set("")
post_num_label = pack(theme.label(fields_row, "followed by"), 6)
post_num_string_value = pack(theme.text_field(fields_row, post_num_string_value_var, 4), 0)
GUI_IO_util.show_when(method_is("Lines that start with a number"), [method_var], post_num_label, post_num_string_value)

fields_row_placed(fields_row)


def getDocLength():
    """The input file's number of words, beside the field (a disabled field of its own before)."""
    filename = GUI_util.inputFilename.get()
    if filename[-4:] != ".txt" or not os.path.isfile(filename):
        current_docLength_var.set("")
        current_docLength_label.configure(text="")
        return
    with open(filename, encoding="utf-8", errors="ignore") as F:
        length = len(F.read().split())
    current_docLength_var.set(str(length))
    current_docLength_label.configure(text=f"the input file has {length:,} words")


def clear(e):
    method_var.set("")
    TOC_filename_var.set("")
    keyword_value_var.set("")
    extract_sentences_search_words_var.set("")
    split_docLength_var.set("")
    post_num_string_value_var.set("")
    lemmatize_var.set(0)
    first_occurrence_var.set(0)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def whole_number(variable):
    """An IntVar's value, or 0 when its field is empty or holds a letter (IntVar.get() raises then)."""
    try:
        return variable.get()
    except tk.TclError:
        return 0


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the warnings run() gave after starting, before."""
    method = method_var.get()
    if method not in METHODS and not any(globals()[name].get() for name, _old in METHODS.values()):
        return "Choose how to split"
    if docLength_var.get() and not split_docLength_var.get().strip().isdigit():
        return "Type the number of words"
    if extract_BME_K_sentences_var.get() and (whole_number(Begin_K_sent_var) < 1 or whole_number(End_K_sent_var) < 1):
        return "Type the numbers of sentences"
    if TOC_var.get() and not TOC_filename_var.get():
        return "Select the TOC file"
    if keyword_var.get() and not keyword_value_var.get().strip():
        return "Type the word(s)"
    if extract_sentences_var.get() and not extract_sentences_search_words_var.get().strip():
        return "Type the word(s)"
    return ""


GUI_util.run_requirement = run_reason


def changed_filename(*args):
    getDocLength()


GUI_util.inputFilename.trace_add("write", changed_filename)
changed_filename()


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "File manager": "TIPS_NLP_File manager.pdf",
    "File handling in NLP Suite": "TIPS_NLP_File handling in NLP Suite.pdf",
    "Filename checker": "TIPS_NLP_Filename checker.pdf",
    "Filename matcher": "TIPS_NLP_Filename matcher.pdf",
    "File classifier (By date)": "TIPS_NLP_File classifier (By date).pdf",
    "File classifier (By NER)": "TIPS_NLP_File classifier (By NER).pdf",
    "File content checker & converter": "TIPS_NLP_File checker & converter & cleaner.pdf",
    "Text encoding (utf-8)": "TIPS_NLP_Text encoding (utf-8).pdf",
    "Spelling checker": "TIPS_NLP_Spelling checker.pdf",
    "File merger": "TIPS_NLP_File merger.pdf",
    "File splitter": "TIPS_NLP_File splitter.pdf",
}
TIPS_options = (
    "File splitter",
    "File merger",
    "File handling in NLP Suite",
    "File manager",
    "Filename checker",
    "Filename matcher",
    "File classifier (By date)",
    "File classifier (By NER)",
    "File content checker & converter",
    "Text encoding (utf-8)",
    "Spelling checker",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "file_splitter")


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
