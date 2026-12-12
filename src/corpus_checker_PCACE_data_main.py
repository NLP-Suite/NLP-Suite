# Written by Roberto Franzosi

# Modified by Cynthia Dong and Elaine Dong (Oct 24 2019; Feb 6 2020)
# Modified by Claude Code, July 2026

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "Corpus Checker (PC-ACE data)", ["os", "tkinter", "subprocess", "csv"]
    )
    == False
):
    sys.exit(0)

import csv
import os
import tkinter as tk
import tkinter.messagebox as mb

import config_aware_parser_util
import file_find_non_related_documents_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import IO_user_interface_util
import lib_util
import reminders_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def check_filename(outputDir):
    if IO_libraries_util.check_inputPythonJavaProgramFile("file_checker_converter_cleaner_main.py") == False:
        return
    # the same launcher on every platform: Mac and Linux ran "sudo Python ..." (no terminal for the password)
    run_script_util.run_script("file_manager_main.py")
    # files are opened in the file_filename_checker_main GUI


def character(outputDir):
    if IO_libraries_util.check_inputPythonJavaProgramFile("semantic_aggregation_main.py") == False:
        return
    # the same launcher on every platform: Mac and Linux ran "sudo Python ..." (no terminal for the password)
    run_script_util.run_script("semantic_aggregation_main.py", "character")
    # files are opened in the WordNet GUI


def find_character_home(outputDir):
    if IO_libraries_util.check_inputPythonJavaProgramFile("file_classifier_main.py") == False:
        return
    # the same launcher on every platform: Mac and Linux ran "sudo Python ..." (no terminal for the password)
    run_script_util.run_script("file_classifier_main.py", "character", "home")
    # files are opened in the file_classifier_main.py GUI


def missing_character(
    CoreNLPdir,
    inputDir,
    input_secondary_dir_path,
    outputDir,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    checkNER,
):
    import file_summary_checker_util

    if IO_libraries_util.check_inputPythonJavaProgramFile("file_summary_checker_util.py") == False:
        return
    Excel_outputFile = file_summary_checker_util.main(
        CoreNLPdir,
        inputDir,
        input_secondary_dir_path,
        outputDir,
        openOutputFiles,
        chartPackage,
        dataTransformation,
        checkNER,
    )
    if Excel_outputFile != "":
        filesToOpen.append(Excel_outputFile)


def intruder(
    CoreNLPdir, inputDir, outputDir, openOutputFiles, chartPackage, dataTransformation, similarityIndex_Intruder_var
):
    if IO_libraries_util.check_inputPythonJavaProgramFile("file_find_non_related_documents_util.py") == False:
        return
    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis start", "Started running INTRUDER at", True, "", True, "", True
    )
    # Windows...
    outputFiles = file_find_non_related_documents_util.main(
        CoreNLPdir, inputDir, outputDir, openOutputFiles, chartPackage, dataTransformation, similarityIndex_Intruder_var
    )

    if outputFiles != "":
        filesToOpen.append(outputFiles)
    # Nothing to plot; only one line in the output csv file
    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis end", "Finished running INTRUDER at", True, "", True, startTime, True
    )


def ancestor(inputDir, outputDir):
    if IO_libraries_util.check_inputPythonJavaProgramFile("semantic_aggregation_main.py") == False:
        return
    # the same launcher on every platform: Mac and Linux ran "sudo Python ..." (no terminal for the password)
    run_script_util.run_script("semantic_aggregation_main.py", "ancestor")
    # files are opened in the WordNet GUI


"""
This function read in document_similarity_document_classes_freq.csv and group articles from the same newspaper together.
The result csv file showcase for every newspaper, the distribution of plagiarism score.

Key: The way we compute distribution of plagiarism score for newspaper is by adding up all scores for the same 
newspaper and take the average
"""


def group_newspaper(document_class_csv, outputFilename):
    newspaper_frequency_classes = {}  # accumulate frequency for different classes for each newspaper
    newspaper_frequency = {}  # count the # of times this newspaper occurs
    newspaper_names = []  # list of unique newspaper names
    with open(document_class_csv) as csv_file:
        csv_lines = csv.reader(csv_file)
        next(csv_lines)  # skip header
        for row in csv_lines:
            # process article name
            if "_" in row[0]:
                newspaper = row[0].split("_")[0]
            else:
                newspaper = row[0]
            # count newspaper frequency and accumulates count for each newspaper based on classes
            if newspaper in newspaper_frequency_classes:
                newspaper_frequency[newspaper] += 1
                for i in range(1, 11):
                    newspaper_frequency_classes[newspaper][i - 1] += int(row[i])
            else:
                newspaper_frequency[newspaper] = 1
                newspaper_names.append(newspaper)
                newspaper_frequency_classes[newspaper] = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  # initialize as 10 zeros
                for i in range(1, 11):
                    newspaper_frequency_classes[newspaper][i - 1] += int(row[i])
    newspaper_names.sort()  # sort by newspaper name
    # write to output csv file
    with open(outputFilename, "w", newline="", encoding="utf-8", errors="ignore") as f:
        writer = csv.writer(f)
        # write header
        header = [
            "Newspaper Name",
            "0-10%",
            "10-20%",
            "20-30%",
            "30-40%",
            "40-50%",
            "50-60%",
            "60-70%",
            "70-80%",
            "80-90%",
            "90-100%",
        ]
        writer.writerow(header)
        for newspaper_name in newspaper_names:
            to_write = [newspaper_name]
            frequency_count = newspaper_frequency_classes[newspaper_name]
            for i in range(0, 10):
                to_write.append(int(frequency_count[i] / newspaper_frequency[newspaper_name]))
            writer.writerow(to_write)


def plagiarist(
    inputDir,
    outputDir,
    open_csv_output_checkbox,
    chartPackage,
    dataTransformation,
    similarityIndex_Plagiarist_var,
    fileName_embeds_date,
    DateFormat,
    DatePosition,
    DateCharacterSeparator,
):
    import plagiarist_util
    import charts_util

    if similarityIndex_Plagiarist_var < 0.8:
        mb.showwarning(
            title="Similarity Index warning",
            message="The level of similarity was set at "
            + str(similarityIndex_Plagiarist_var)
            + ".\n\nCaveat! The default threshold for similarity is normally set at 80%.\n\nBe aware that lowering the default level may result in too many documents wrongly classified as similar; conversely, raising the level may exclude too many documents.",
        )

    lib_stopwords = lib_util.check_lib_stopwords()

    if fileName_embeds_date and len(DateCharacterSeparator) == 0:
        tk.messagebox.showinfo(
            "Plagiarist",
            "The filenames are marked as embedding a date, but no date character "
            "separator was entered.\n\nPlease enter the separator and try again.",
        )
        return

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis start", "Started running PLAGIARIST at", True, "", True, "", True
    )

    # scikit-learn TF-IDF + cosine similarity; writes the document-similarity output
    # files consumed by the charting below.
    result = plagiarist_util.run(
        inputDir,
        outputDir,
        lib_stopwords,
        similarityIndex_Plagiarist_var,
        fileName_embeds_date,
        DateFormat,
        DatePosition,
        DateCharacterSeparator,
    )
    if result is None:
        return

    filesToOpen.append(outputDir + os.sep + "document_duplicates.txt")

    outputFilenameCSV_1 = outputDir + os.sep + "document_similarity_classes_freq.csv"
    filesToOpen.append(outputFilenameCSV_1)

    outputFilenameCSV_2 = outputDir + os.sep + "document_similarity_classes_time_freq.csv"
    if fileName_embeds_date and os.path.isfile(outputFilenameCSV_2):
        filesToOpen.append(outputFilenameCSV_2)

    outputFilenameCSV_3 = outputDir + os.sep + "document_similarity_document_instance_classes_freq.csv"
    filesToOpen.append(outputFilenameCSV_3)

    outputFilenameCSV_4 = outputDir + os.sep + "document_similarity_Document_classes_freq.csv"
    group_newspaper(outputFilenameCSV_3, outputFilenameCSV_4)
    filesToOpen.append(outputFilenameCSV_4)

    if chartPackage != "No charts":
        # document_similarity_classes_freq.csv; outputFilenameCSV_1
        outputDir = outputDir
        inputFilename = outputFilenameCSV_1
        columns_to_be_plotted_xAxis = []
        columns_to_be_plotted_yAxis = [[0, 1]]
        hover_label = ["List of Documents in Category"]
        outputFiles = charts_util.run_all(
            columns_to_be_plotted_yAxis,
            inputFilename,
            outputDir,
            outputFileLabel="SSR_plagiar",
            chartPackage=chartPackage,
            dataTransformation=dataTransformation,
            chart_type_list=["bar"],
            chart_title="Frequency of Plagiarism by Classes of % Duplication",
            column_xAxis_label_var="Classes of percentage duplication",
            hover_info_column_list=hover_label,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        # Plot document_similarity_classes_time_freq.csv line plot (temporal plot); outputFilenameCSV_2
        if fileName_embeds_date and os.path.isfile(outputFilenameCSV_2):
            # columns_to_be_plotted_xAxis=[], columns_to_be_plotted_yAxis=[[0,1], [0,2], [0,3], [0,4], [0,5], [0,6],[0,7], [0,8], [0,9],[0,10]]
            # hover_label=['','','','','','','','','','']
            inputFilename = outputFilenameCSV_2
            columns_to_be_plotted_xAxis = []
            columns_to_be_plotted_yAxis = [[0, 1], [0, 2], [0, 3]]
            hover_label = ["", "", ""]
            outputFiles = charts_util.run_all(
                columns_to_be_plotted_yAxis,
                inputFilename,
                outputDir,
                outputFileLabel="SSR_plagiar",
                chartPackage=chartPackage,
                dataTransformation=dataTransformation,
                chart_type_list=["line"],
                chart_title="Frequency of Plagiarism by Year",
                column_xAxis_label_var="Year",
                hover_info_column_list=hover_label,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        # No plot for document_similarity_document_classes_freq.csv
        #   because it could potentially have thousands of documents
        # 	inputFilename = outputFilenameCSV_3

        # document_similarity_Document_classes_freq.csv; outputFilenameCSV_4
        columns_to_be_plotted_xAxis = []
        columns_to_be_plotted_yAxis = [[0, 1], [0, 2], [0, 3]]
        hover_label = [""]
        inputFilename = outputFilenameCSV_4
        outputFiles = charts_util.run_all(
            columns_to_be_plotted_yAxis,
            inputFilename,
            outputDir,
            outputFileLabel="SSR_plagiar",
            chartPackage=chartPackage,
            dataTransformation=dataTransformation,
            chart_type_list=["bar"],
            chart_title="Frequency of Plagiarism by Document Name & Classes",
            column_xAxis_label_var="",
            hover_info_column_list=hover_label,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis end", "Finished running PLAGIARIST at", True, "", True, startTime
    )


def Levenshtein():
    if IO_libraries_util.check_inputPythonJavaProgramFile("file_spell_checker_main.py") == False:
        return
    # the same launcher on every platform: Mac and Linux ran "sudo Python ..." (no terminal for the password)
    run_script_util.run_script("file_spell_checker_main.py")
    # files are opened in the spell_checker_main


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputDir = GUI_util.input_main_dir_path.get()
    input_secondary_dir_path = GUI_util.input_secondary_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    fileName_embeds_date = globals()["fileName_embeds_date"].get()
    DateFormat = date_format.get()
    DatePosition = date_position_var.get()
    DateCharacterSeparator = items_separator_var.get()
    check_filename_var = globals()["check_filename_var"].get()
    character_var = globals()["character_var"].get()
    character_home_var = globals()["character_home_var"].get()
    missing_character_var = globals()["missing_character_var"].get()
    NER_var = globals()["NER_var"].get()
    intruder_var = globals()["intruder_var"].get()
    similarityIndex_Intruder_var = globals()["similarityIndex_Intruder_var"].get()
    ancestor_var = globals()["ancestor_var"].get()
    nouns_verbs = ancestor_menu_var.get()
    plagiarist_var = globals()["plagiarist_var"].get()
    similarityIndex_Plagiarist_var = globals()["similarityIndex_Plagiarist_var"].get()
    Levenshtein_var = globals()["Levenshtein_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()

    global filesToOpen
    filesToOpen = []
    # Both parsing tools in this GUI ('Find the missing character' and 'Find the intruder') are now
    # config-aware (Stanford CoreNLP / Stanza / spaCy); every other option either opens another GUI or is
    # pure Python (the plagiarist uses scikit-learn TF-IDF). So the Stanford CoreNLP directory is required
    # ONLY when CoreNLP is the package selected in the NLP Suite setup -- Stanza/spaCy users are no longer
    # forced to install CoreNLP to use this GUI.
    CoreNLPdir = ""
    if config_aware_parser_util.requires_CoreNLP():
        # check that the CoreNLPdir has been setup
        CoreNLPdir, existing_software_config, errorFound = IO_libraries_util.external_software_install(
            "corpus_checker_PCACE_data_main", "Stanford CoreNLP", "", silent=False, errorFound=False
        )
        if CoreNLPdir == None or CoreNLPdir == "":
            return filesToOpen

    if (
        check_filename_var == False
        and character_var == False
        and character_home_var == False
        and missing_character_var == False
        and intruder_var == False
        and Levenshtein_var == False
        and ancestor_var == False
        and plagiarist_var == False
    ):
        mb.showwarning(
            title="No options selected",
            message="No options have been selected.\n\nPlease, select an option and try again.",
        )
        return

    if check_filename_var == True:
        check_filename(outputDir)
    elif character_var == True:
        character(outputDir)
    elif character_home_var == True:
        find_character_home(outputDir)
    elif missing_character_var == True:
        missing_character(
            CoreNLPdir,
            inputDir,
            input_secondary_dir_path,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            NER_var,
        )
    elif intruder_var == True:
        intruder(
            CoreNLPdir,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            similarityIndex_Intruder_var,
        )
    elif ancestor_var == True:
        ancestor(inputDir, outputDir)
    elif plagiarist_var == True:
        plagiarist(
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            similarityIndex_Plagiarist_var,
            fileName_embeds_date,
            DateFormat,
            DatePosition,
            DateCharacterSeparator,
        )
    elif Levenshtein_var == True:
        Levenshtein()
    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = False
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=600,  # height at brief display
    GUI_height_full=680,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for PC-ACE Corpus Checker"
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
config_input_output_numeric_options = [0, 1, 1, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
# config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
# config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("corpus_checker_PCACE", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


check_filename_var = tk.IntVar()
character_var = tk.IntVar()
missing_character_var = tk.IntVar()
character_home_var = tk.IntVar()
NER_var = tk.IntVar()
intruder_var = tk.IntVar()
similarityIndex_Intruder_var = tk.DoubleVar(value=0.2)
plagiarist_var = tk.IntVar()
similarityIndex_Plagiarist_var = tk.DoubleVar(value=0.8)
Levenshtein_var = tk.IntVar()
fileName_embeds_date = tk.IntVar()
date_format = tk.StringVar(value="mm-dd-yyyy")
items_separator_var = tk.StringVar(value="_")
date_position_var = tk.IntVar(value=2)
keyWord_var = tk.StringVar()
keyWord_entry_var = tk.StringVar()
ancestor_var = tk.IntVar()
ancestor_menu_var = tk.StringVar()
selectedFile_var = tk.StringVar()  # the noun/verb file to be used for ancestor
extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()

OTHER_TOOLS = GUI_IO_util.other_tools(
    "DB_PCACE_data_analysis_main.py",
    "DB_PCACE_data_validation_main.py",
)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info=GUI_IO_util.help_text("corpus_checker_PCACE", "other_tools"),
)


def open_GUI(*args):
    if not extra_GUIs_var.get():
        return
    script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
    if script:
        run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)

# seven ticks, each greying the other six (1.6.58: one menu writing them)
CHECKS = {
    "Check the filenames' well-formedness": "check_filename_var",
    "Find the character and the ancestor (WordNet, VerbNet, FrameNet)": "character_var",
    "Find the missing character": "missing_character_var",
    "Check the character's name tag": "Levenshtein_var",
    "Find the character's home": "character_home_var",
    "Find the intruder": "intruder_var",
    "Find the plagiarist": "plagiarist_var",
}
check_var = tk.StringVar()


def check_chosen(*args):
    chosen = CHECKS.get(check_var.get(), "")
    for name in CHECKS.values():
        globals()[name].set(1 if name == chosen else 0)
    if chosen != "missing_character_var":
        NER_var.set(0)
    if chosen not in ("check_filename_var", "plagiarist_var"):
        fileName_embeds_date.set(0)
    if chosen == "check_filename_var":
        reminders_util.checkReminder(scriptName, ["Filename checker"], "", True)
    elif chosen == "plagiarist_var":
        reminders_util.checkReminder(scriptName, ["Plagiarist"], "", True)


check_var.trace_add("write", check_chosen)
check_row = theme.row_frame(P)
pack(theme.label(check_row, "Check"), 6)
pack(theme.menu_button(check_row, list(CHECKS), check_var, placeholder="Choose…"), 0)
place_row(check_row, "check")

options_row = theme.row_frame(P)
NER_checkbox = pack(theme.checkbox(options_row, "Also by NER values", NER_var))
intruder_label = pack(theme.label(options_row, "Relativity threshold"), 6)
similarityIndex_Intruder_menu = pack(
    theme.menu_button(options_row, [f"{v / 100:g}" for v in range(10, 95, 5)], similarityIndex_Intruder_var)
)
plagiarist_label = pack(theme.label(options_row, "Similarity threshold"), 6)
similarityIndex_Plagiarist_menu = pack(
    theme.menu_button(options_row, [f"{v / 100:g}" for v in range(40, 95, 5)], similarityIndex_Plagiarist_var), 0
)
place_row(options_row, "thresholds", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(lambda: missing_character_var.get() == 1, [missing_character_var], NER_checkbox)
GUI_IO_util.show_when(
    lambda: missing_character_var.get() == 1 or intruder_var.get() == 1,
    [missing_character_var, intruder_var],
    intruder_label,
    similarityIndex_Intruder_menu,
)
GUI_IO_util.show_when(
    lambda: plagiarist_var.get() == 1, [plagiarist_var], plagiarist_label, similarityIndex_Plagiarist_menu
)

date_row = theme.row_frame(P)
fileName_embeds_date_checkbox = pack(theme.checkbox(date_row, "Filenames embed a date", fileName_embeds_date))
date_format_lb = pack(theme.label(date_row, "Format"), 6)
date_format_menu = pack(
    theme.menu_button(
        date_row, ["mm-dd-yyyy", "dd-mm-yyyy", "yyyy-mm-dd", "yyyy-dd-mm", "yyyy-mm", "yyyy"], date_format
    )
)
items_separator_var_lb = pack(theme.label(date_row, "Separator"), 6)
items_separator_var_menu = pack(theme.text_field(date_row, items_separator_var, 2))
date_position_var_menu_lb = pack(theme.label(date_row, "Position"), 6)
date_position_var_menu = pack(theme.menu_button(date_row, ["1", "2", "3", "4", "5"], date_position_var), 0)
place_row(date_row, "date", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(
    lambda: check_filename_var.get() == 1 or plagiarist_var.get() == 1,
    [check_filename_var, plagiarist_var],
    fileName_embeds_date_checkbox,
)
GUI_IO_util.show_when(
    lambda: (check_filename_var.get() == 1 or plagiarist_var.get() == 1) and fileName_embeds_date.get() == 1,
    [check_filename_var, plagiarist_var, fileName_embeds_date],
    *date_row.winfo_children()[1:],
)


def clear(e):
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")
    check_var.set("")
    similarityIndex_Intruder_var.set(0.2)
    similarityIndex_Plagiarist_var.set(0.8)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def run_reason():
    """Why Run waits (GUI_util.run_requirement)."""
    if not any(globals()[name].get() for name in CHECKS.values()):
        return "Choose a check"
    return ""


GUI_util.run_requirement = run_reason


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Corpus checker (PC-ACE data) - the whole pipeline": "TIPS_NLP_Corpus checker (PC-ACE data).pdf",
    "Check the character's name tag": "TIPS_NLP_Word similarity (Levenshtein edit distance).pdf",
    "Filename well-formedness": "TIPS_NLP_Filename checker.pdf",
    "WordNet": "TIPS_NLP_WordNet.pdf",
    "Lexical databases (WordNet, VerbNet, FrameNet)": "TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf",
    "Find the character's home (By date)": "TIPS_NLP_File classifier (By date).pdf",
    "Find the character's home (By NER)": "TIPS_NLP_File classifier (By NER).pdf",
    "NER (Named Entity Recognition)": "TIPS_NLP_NER (Named Entity Recognition).pdf",
    "Find the intruder, the missing character, the plagiarist": "TIPS_NLP_Find the intruder, the missing character, the plagiarist.pdf",
    "CoNLL Table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
    "POSTAG (Part of Speech Tags)": "TIPS_NLP_POSTAG (Part of Speech Tags) Stanford CoreNLP.pdf",
}
# 'Running from source (Python, Java)': 'TIPS_NLP_Running from source.pdf'}
TIPS_options = (
    "Corpus checker (PC-ACE data) - the whole pipeline",
    "Filename well-formedness",
    "WordNet",
    "Lexical databases (WordNet, VerbNet, FrameNet)",
    "Find the character's home (By date)",
    "Find the character's home (By NER)",
    "NER (Named Entity Recognition)",
    "Find the intruder, the missing character, the plagiarist",
    "Check the character's name tag",
    "CoNLL Table",
    "POSTAG (Part of Speech Tags)",
)  # , 'Running from source (Python, Java)'


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "corpus_checker_PCACE_data")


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
