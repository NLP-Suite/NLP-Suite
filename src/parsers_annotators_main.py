# Written by Roberto Franzosi

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(GUI_util.window, "parsers_annotators_main", ["tkinter", "subprocess"])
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
import spacy_model_util

# RUN section ______________________________________________________________________________________________________________________________________________________

# https://stackoverflow.com/questions/45886128/unable-to-set-up-my-own-stanford-corenlp-server-with-error-could-not-delete-shu
# for the Error [Thread-0] INFO CoreNLP - CoreNLP Server is shutting down
# sometimes the error appears but processing actually continues; but rebooting should do the trick if processing does not continue

# dateInclude indicates whether there is date embedded in the file name.
# 1: included 0: not included


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import Stanford_CoreNLP_util
    import Stanford_CoreNLP_coreference_util
    import spaCy_util
    import Stanza_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    extra_GUIs_var = globals()["extra_GUIs_var"].get()
    extra_GUIs_menu_var = globals()["extra_GUIs_menu_var"].get()
    manual_Coref = manual_Coref_var.get()
    open_GUI = open_GUI_var.get()
    parser_var = globals()["parser_var"].get()
    parser_menu_var = globals()["parser_menu_var"].get()
    Json_var = globals()["Json_var"].get()
    single_quote = quote_var.get()
    CoNLL_table_analyzer_var = globals()["CoNLL_table_analyzer_var"].get()
    annotators_var = globals()["annotators_var"].get()
    annotators_menu_var = globals()["annotators_menu_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []
    outputCoNLLfilePath = ""

    if "--------------" in annotators_menu_var:
        mb.showwarning(
            title="Only a label",
            message="Your annotator selection is invalid. It is only a label to make readability of menu options easier.\n\nPlease, select a different option and try again.",
        )
        return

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

    # the new GUI allows user to select the option of exporting Json directly from the parsers_annotators_main
    #   ignoring the choice in setup
    export_json_var = Json_var

    language_var = language
    language_list = [language]
    if package_display_area_value == "":
        mb.showwarning(
            title="No setup for NLP package and language",
            message="The default NLP package and language has not been setup.\n\nPlease, use the Setup dropdown menu at the bottom of this GUI, select 'Setup NLP package (parsers & annotators) and corpus language' and try again.",
        )
        return

    # get the date options from filename
    filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = (
        config_util.get_date_options(config_filename, config_input_output_numeric_options)
    )
    extract_date_from_text_var = 0

    # if extra_GUIs_var and extra_GUIs_menu_var!='':
    #     if 'checking' in extra_GUIs_menu_var:
    #         run_script_util.run_script("file_checker_converter_cleaner_main.py")
    #     elif 'coref' in extra_GUIs_menu_var:
    #         run_script_util.run_script("coreference_main.py")

    if parser_var == 0 and CoNLL_table_analyzer_var == 1:
        mb.showinfo(
            "Warning",
            "You have selected to open the CoNLL table analyser GUI. This option expects to run the parser first.\n\nPlease, tick the parser checkbox and try again.",
        )
        return

    if annotators_var and annotators_menu_var == "":
        mb.showinfo(
            "Warning",
            "You have selected to run a CoreNLP annotator but no annotator has been selected.\n\nPlease, select an annotator and try try again.",
        )
        return

    # Word2Vec has its own GUI (BERT, Gensim); this item used to compare against a label it never had
    if annotators_var and "Word2Vec" in annotators_menu_var:
        run_script_util.run_script("word2vec_main.py")
        return

    # coreference runs here only via Stanford CoreNLP; the Coreference GUI also has Stanza and BERT
    if annotators_var and "Coreference" in annotators_menu_var and (open_GUI or package != "Stanford CoreNLP"):
        run_script_util.run_script("coreference_main.py")
        return

    # CoreNLP-only annotators (gender, quote, normalized-date, OpenIE) require the Stanford CoreNLP parser.
    # If one is selected under a different package (e.g. Stanza), run it via CoreNLP FOR THIS analysis --
    # with a brief timed notice, leaving the user's default package unchanged -- instead of the old
    # "go to Setup, switch package, try again" wall. If CoreNLP is not installed, the CoreNLP branch below
    # warns via its own check_CoreNLPVersion.
    if (
        annotators_var
        and package != "Stanford CoreNLP"
        and annotators_menu_var
        and any(k in annotators_menu_var for k in ("Gender", "Quote", "Normalized NER", "OpenIE"))
    ):
        IO_user_interface_util.timed_alert(
            GUI_util.window,
            5000,
            "Using Stanford CoreNLP",
            "The "
            + annotators_menu_var
            + " runs only via Stanford CoreNLP.\n\nRunning it with Stanford CoreNLP for this analysis; your default package ("
            + package
            + ") is unchanged.",
        )
        package = "Stanford CoreNLP"

    # Stanford CoreNLP ---------------------------------------------------------------------------
    if package == "Stanford CoreNLP":
        if parser_var or (annotators_var and annotators_menu_var != ""):
            annotator = []
            if IO_libraries_util.check_inputPythonJavaProgramFile("Stanford_CoreNLP_util.py") == False:
                return

            if parser_var:
                annotator = Stanford_CoreNLP_util.CoreNLP_parser_annotator(parser_menu_var)
                if annotator == "":
                    mb.showwarning(
                        "Warning",
                        'The selected parser "'
                        + parser_menu_var
                        + '" is not available in Stanford CoreNLP, your default NLP package.\n\n'
                        + "Please, select Probabilistic Context Free Grammar (PCFG) or Neural Network in the parser "
                        + "dropdown menu and try again.",
                    )
                    return
            elif annotators_var and annotators_menu_var != "":
                if "NER annotator" in annotators_menu_var:
                    annotator = "NER"
                # if 'NER annotator' in annotators_menu_var:
                #     annotator = 'NER'
                #     if IO_libraries_util.check_inputPythonJavaProgramFile('NER_main.py') == False:
                #         return
                #     run_script_util.run_script("NER_main.py")
                elif "Sentence splitter (with sentence length)" in annotators_menu_var:
                    annotator = "Sentence"
                elif "Lemma annotator" in annotators_menu_var:
                    annotator = "Lemma"
                elif "POS annotator" in annotators_menu_var:
                    annotator = "All POS"
                elif "Gender" in annotators_menu_var:
                    annotator = "gender"
                elif "Quote" in annotators_menu_var:
                    annotator = "quote"
                elif "Normalized" in annotators_menu_var:
                    annotator = "normalized-date"
                elif "*" in annotators_menu_var:
                    annotator = ["gender", "normalized-date", "quote"]
                elif "Sentiment analysis" in annotators_menu_var:
                    annotator = ["sentiment"]
                elif "SVO" in annotators_menu_var:
                    annotator = ["SVO"]
                elif "OpenIE" in annotators_menu_var:
                    annotator = ["OpenIE"]
                elif "Pronoun coreference resolution" in annotators_menu_var:
                    annotator = []
                    if (
                        IO_libraries_util.check_inputPythonJavaProgramFile("Stanford_CoreNLP_coReference_util.py")
                        == False
                    ):
                        return
                    outputFiles, error_indicator = Stanford_CoreNLP_coreference_util.run(
                        config_filename,
                        inputFilename,
                        inputDir,
                        outputDir,
                        openOutputFiles,
                        chartPackage,
                        dataTransformation,
                        language,
                        memory_var,
                        export_json_var,
                        manual_Coref,
                    )

                    if error_indicator != 0:
                        mb.showinfo(
                            "Coreference Resolution Error",
                            "Since Stanford CoreNLP Co-Reference Resolution throws error, "
                            + "and you either didn't choose manual Co-Reference Resolution or manual Co-Referenece Resolution fails as well, the process ends now.",
                        )
                    if outputFiles:
                        if isinstance(outputFiles, str):
                            filesToOpen.append(outputFiles)
                        else:
                            filesToOpen.extend(outputFiles)
                else:
                    mb.showwarning(
                        "Warning",
                        'The selected annotator "'
                        + annotators_menu_var
                        + '" is not available in Stanford CoreNLP.\n\nPlease, select a different annotator and try again.',
                    )
                    return

            if len(annotator) > 0:
                # all items in red (e.g., filename_embeds_date_var, date_format) are the **kwargs in the function CoreNLP_annotate
                outputFiles = Stanford_CoreNLP_util.CoreNLP_annotate(
                    config_filename,
                    inputFilename,
                    inputDir,
                    outputDir,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    annotator,
                    False,  #'All POS',
                    language,
                    export_json_var,
                    memory_var,
                    document_length_var,
                    limit_sentence_length_var,
                    filename_embeds_date_var=filename_embeds_date_var,
                    date_format=date_format_var,
                    items_separator_var=items_separator_var,
                    date_position_var=date_position_var,
                    single_quote_var=single_quote,
                )

                if outputFiles == None:
                    return
                if "parser" in annotator:
                    reminders_util.checkReminder(
                        scriptName,
                        reminders_util.title_options_CoreNLP_NER_tags,
                        reminders_util.message_CoreNLP_NER_tags,
                        True,
                    )
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

    # spaCy ---------------------------------------------------------------------------
    if spacy_model_util.is_spacy(package):  # "spaCy" or "spaCy (transformer)", which used to run nothing
        if parser_var or (annotators_var and annotators_menu_var != ""):
            if IO_libraries_util.check_inputPythonJavaProgramFile("spaCy_util.py") == False:
                return

        if parser_var:
            # if parser_menu_var == 'Dependency parser':
            #     mb.showwarning('Warning',
            #                    'The selected option is not available yet. Sorry!\n\nPlease, select a different option and try again.')
            #     return
            annotator = "depparse"

        if annotators_var:
            if annotators_menu_var == "":
                mb.showwarning(
                    "Warning",
                    "The option of running a spaCy annotator has been selected but no annotaor has been selected.\n\nPlease, select an annotator option and try again.",
                )
                return
            if "Sentence splitter (with sentence length)" in annotators_menu_var:
                annotator = "Sentence"
            elif "Lemma annotator" in annotators_menu_var:
                annotator = "Lemma"
            elif "POS annotator" in annotators_menu_var:
                annotator = "All POS"
            elif "NER annotator" in annotators_menu_var:  # NER annotator
                annotator = "NER"
            elif "Sentiment analysis" in annotators_menu_var:
                annotator = "sentiment"
            elif "SVO extraction" in annotators_menu_var:
                annotator = "SVO"
            else:
                mb.showwarning(
                    "Warning",
                    "The selected option "
                    + annotators_menu_var
                    + " is not available in spaCy (yet).\n\nPlease, select another annotator and try again.",
                )
                return

        document_length_var = 1
        limit_sentence_length_var = 1000

        outputFiles = spaCy_util.spaCy_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            [annotator],
            False,
            language,
            memory_var,
            document_length_var,
            limit_sentence_length_var,
            filename_embeds_date_var=filename_embeds_date_var,
            date_format=date_format_var,
            items_separator_var=items_separator_var,
            date_position_var=date_position_var,
        )

        if outputFiles == None:
            return
        if "parser" in annotator:
            reminders_util.checkReminder(
                scriptName, reminders_util.title_options_CoreNLP_NER_tags, reminders_util.message_CoreNLP_NER_tags, True
            )
        if isinstance(outputFiles, str):
            filesToOpen.append(outputFiles)
        else:
            filesToOpen.extend(outputFiles)

    # Stanza ---------------------------------------------------------------------------

    if package == "Stanza":
        if parser_var or (annotators_var and annotators_menu_var != ""):
            if IO_libraries_util.check_inputPythonJavaProgramFile("Stanza_util.py") == False:
                return
        if parser_var:
            # Stanza parses dependencies and, for the languages it has a constituency model for, constituents
            # (the clause tags of the CoNLL table) in the same run, so both choices run the same parse
            annotator = "depparse"

        if annotators_var:
            if annotators_menu_var == "":
                mb.showwarning(
                    "Warning",
                    "The option of running a Stanza annotator has been selected but no annotaor has been selected.\n\nPlease, select an annotator option and try again.",
                )
                return
            if "Sentence splitter (with sentence length)" in annotators_menu_var:
                annotator = "Sentence"
            elif "Lemma annotator" in annotators_menu_var:
                annotator = "Lemma"
            elif "POS annotator" in annotators_menu_var:
                annotator = "All POS"
            elif "NER annotator" in annotators_menu_var:  # NER annotator
                annotator = "NER"
            elif "Sentiment analysis" in annotators_menu_var:
                annotator = "sentiment"
            elif "SVO extraction" in annotators_menu_var:
                annotator = "SVO"
            else:
                mb.showwarning(
                    "Warning",
                    "The selected option "
                    + annotators_menu_var
                    + " is not available in Stanza (yet).\n\nPlease, select another annotator and try again.",
                )
                return

        document_length_var = 1
        limit_sentence_length_var = 1000
        outputFiles = Stanza_util.Stanza_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            [annotator],
            False,
            language_list,
            memory_var,
            document_length_var,
            limit_sentence_length_var,
            filename_embeds_date_var=filename_embeds_date_var,
            date_format=date_format_var,
            items_separator_var=items_separator_var,
            date_position_var=date_position_var,
        )

        if outputFiles == None:
            return
        if isinstance(outputFiles, str):
            filesToOpen.append(outputFiles)
        else:
            filesToOpen.extend(outputFiles)
            if "parser" in annotator:
                reminders_util.checkReminder(
                    scriptName,
                    reminders_util.title_options_CoreNLP_NER_tags,
                    reminders_util.message_CoreNLP_NER_tags,
                    True,
                )

    if openOutputFiles:
        filesToOpenSubset = []
        if len(filesToOpen) > 0:
            # add the CoNLL main file
            if "parse" in annotator:
                filesToOpenSubset.append(filesToOpen[0])

        IO_files_util.OpenOutputFiles(
            GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName, filesToOpenSubset
        )

    # CoNLL table analyzer
    if CoNLL_table_analyzer_var:
        if IO_libraries_util.check_inputPythonJavaProgramFile("CoNLL_table_analyzer_main.py") == False:
            return

        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_CoNLL_analyzer, reminders_util.message_CoNLL_analyzer, True
        )

        if "open_analyzer" in sys.argv:
            # launched from the Semantic Aggregation hub's 'Run the default parser': open the analyzer detached
            # and close this transient parser GUI so the user isn't left with it lingering behind the analyzer.
            run_script_util.run_script_detached("CoNLL_table_analyzer_main.py", filesToOpen[0])
            GUI_util.window.destroy()
            return
        run_script_util.run_script("CoNLL_table_analyzer_main.py", filesToOpen[0])


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated

GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True

GUI_label = "Graphical User Interface (GUI) for Parsers and Annotators"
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
config_filename = "NLP_default_IO_config.csv"
head, scriptName = os.path.split(os.path.basename(__file__))

IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=400,  # height at brief display
    GUI_height_full=480,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path


TASK_PARSER = "Parser (CoNLL table)"
TASK_ANNOTATOR = "Annotator"
# the annotators, under three headings the menu greys (picking a heading ran nothing but a warning)
ANNOTATOR_HEADINGS = (
    "Fundamental NLP tools (CoreNLP, spaCy, Stanza)",
    "Special annotators (BERT, CoreNLP, spaCy, Stanza)",
    "More special annotators (CoreNLP only)",
)
ANNOTATORS = [
    ANNOTATOR_HEADINGS[0],
    "Sentence splitter (with sentence length)",
    "Lemma annotator",
    "POS annotator",
    "NER annotator",
    ANNOTATOR_HEADINGS[1],
    "Pronoun coreference resolution (CoreNLP, Stanza, BERT)",
    "Sentiment analysis",
    "OpenIE relation triples (CoreNLP)",
    "SVO extraction (CoreNLP, spaCy, Stanza)",
    ANNOTATOR_HEADINGS[2],
    "Gender annotator (CoreNLP)",
    "Normalized NER date annotator (CoreNLP)",
    "Quote/dialogue annotator (CoreNLP)",
]


def clear(e):
    task_var.set(TASK_PARSER)
    annotators_menu_var.set("")
    Json_var.set(0)
    quote_var.set(0)
    manual_Coref_var.set(0)
    CoNLL_table_analyzer_var.set(0)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

package = tk.StringVar()
language = tk.StringVar()
language_list = []
extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()
manual_Coref_var = tk.IntVar()
open_GUI_var = tk.IntVar()  # run() opens the Coreference GUI with it; that GUI is in Open another tool now
task_var = tk.StringVar()
parser_var = tk.IntVar()
parser_menu_var = tk.StringVar()
Json_var = tk.IntVar()
CoNLL_table_analyzer_var = tk.IntVar()
annotators_var = tk.IntVar()
annotators_menu_var = tk.StringVar()
quote_var = tk.IntVar()

OTHER_TOOLS = GUI_IO_util.other_tools(
    "file_checker_converter_cleaner_main.py",
    "coreference_main.py",
    "word2vec_main.py",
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
    text_info="Open another tool of the NLP Suite: file checking & cleaning before you parse; coreference resolution "
    "with Stanza or BERT besides CoreNLP, and with manual editing; word embeddings with BERT or Gensim. It opens at "
    "once, without Run.",
)

# one Task menu in place of the Parser and Annotators ticks, which excluded one another with a popup (batch 2 review
# question 4, as the Method menus); it sets parser_var and annotators_var, which run() reads
task_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(task_row, "Task").pack(side="left", padx=(0, 10))
task_menu = theme.menu_button(task_row, [TASK_PARSER, TASK_ANNOTATOR], task_var)
task_menu.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    task_row,
    row_help=GUI_IO_util.help_text("parsers_annotators", "task_row"),
)


def task_chosen(*_):
    parser_var.set(1 if task_var.get() == TASK_PARSER else 0)
    annotators_var.set(1 if task_var.get() == TASK_ANNOTATOR else 0)


task_var.trace_add("write", task_chosen)

parser_row = theme.row_frame(GUI_IO_util.tool_parent(window))
# "Parsers for <package>" (the package was a full-width label that kept this window on the old fixed layout)
parser_lb = theme.label(parser_row, "Parsers")
parser_lb.pack(side="left", padx=(0, 10))
parser_menu = theme.menu_button(parser_row, [], parser_menu_var)
parser_menu.pack(side="left", padx=(0, 24))
# CoreNLP's json, only for CoreNLP
parser_Json_checkbox = theme.checkbox(parser_row, "Export json file", Json_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    parser_row,
    row_help=GUI_IO_util.help_text("parsers_annotators", "parser_row"),
)

CoNLL_table_analyzer_var.set(0)
CoNLL_table_analyzer_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Open the CoNLL table analyzer after parsing", CoNLL_table_analyzer_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    CoNLL_table_analyzer_checkbox,
    row_help=GUI_IO_util.help_text("parsers_annotators", "CoNLL_table_analyzer_checkbox"),
)

annotator_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(annotator_row, "Annotator").pack(side="left", padx=(0, 10))
annotators_menu_var.set("")
annotators_menu = theme.menu_button(annotator_row, ANNOTATORS, annotators_menu_var)
annotators_menu.pack(side="left")
for _i, _entry in enumerate(ANNOTATORS):
    if _entry in ANNOTATOR_HEADINGS:
        annotators_menu.menu.entryconfigure(_i, state="disabled")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    annotator_row,
    row_help=GUI_IO_util.help_text("parsers_annotators", "annotator_row"),
)

# what the chosen annotator offers, each shown only for it (they were placed over one another on a fixed row)
annotator_options_row = theme.row_frame(GUI_IO_util.tool_parent(window))
manual_Coref_checkbox = theme.checkbox(
    annotator_options_row, "Manually edit the coreferenced document", manual_Coref_var
)
quote_checkbox = theme.checkbox(annotator_options_row, "Include single quotes", quote_var)
annotator_Json_checkbox = theme.checkbox(annotator_options_row, "Export json file", Json_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    annotator_options_row,
    row_help=GUI_IO_util.help_text("parsers_annotators", "annotator_options_row"),
)


def uses_CoreNLP():
    """Whether the run goes through Stanford CoreNLP: its package, or a CoreNLP-only annotator."""
    if task_var.get() == TASK_ANNOTATOR and "CoreNLP)" in annotators_menu_var.get().replace("CoreNLP, ", ""):
        return True
    return "CoreNLP" in configured_package()


def configured_package():
    try:
        return config_util.read_NLP_package_language_config()[1]
    except Exception:  # noqa: BLE001 (an unreadable setting: RUN says so)
        return ""


def show_options(*_):
    """Pack the options that apply to the task and annotator chosen (show_when shows rows, not widgets in a row)."""
    annotator = annotators_menu_var.get()
    wanted = {
        parser_Json_checkbox: task_var.get() == TASK_PARSER and uses_CoreNLP(),
        manual_Coref_checkbox: "Coreference" in annotator,
        quote_checkbox: "dialogue" in annotator,
        annotator_Json_checkbox: bool(annotator) and uses_CoreNLP(),
    }
    for widget, shown in wanted.items():
        if not shown:
            widget.pack_forget()
            if widget is not annotator_Json_checkbox and widget is not parser_Json_checkbox:
                widget.var.set(0)
        elif not widget.winfo_manager():
            widget.pack(side="left", padx=(0, 24))
    if not wanted[parser_Json_checkbox] and not wanted[annotator_Json_checkbox]:
        Json_var.set(0)
    # coreference by hand needs one file in INPUT
    manual_Coref_checkbox.configure(state="disabled" if input_main_dir_path.get() else "normal")


for _var in (task_var, annotators_menu_var, input_main_dir_path):
    _var.trace_add("write", show_options)

# only what applies shows (1.6.58)
GUI_IO_util.show_when(lambda: task_var.get() == TASK_PARSER, [task_var], parser_row, CoNLL_table_analyzer_checkbox)
GUI_IO_util.show_when(lambda: task_var.get() == TASK_ANNOTATOR, [task_var], annotator_row)
GUI_IO_util.show_when(
    lambda: (
        any(k in annotators_menu_var.get() for k in ("Coreference", "dialogue"))
        or (task_var.get() == TASK_ANNOTATOR and bool(annotators_menu_var.get()) and uses_CoreNLP())
    ),
    [task_var, annotators_menu_var],
    annotator_options_row,
)


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start."""
    if task_var.get() == TASK_ANNOTATOR and not annotators_menu_var.get():
        return "Choose an annotator"
    return ""


GUI_util.run_requirement = run_reason

task_var.set(TASK_PARSER)

videos_lookup = {"Parsers & annotators": "https://youtu.be/ItEVxCXm2rc"}
videos_options = "Parsers & annotators"

TIPS_lookup = {
    "Stanford CoreNLP download": "TIPS_NLP_Setup external software.pdf",
    "Stanford CoreNLP (parser, languages, speed and accuracy, memory)": "TIPS_NLP_Stanford CoreNLP.pdf",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)": "TIPS_NLP_Stanford CoreNLP annotators.pdf",
    "Stanford CoreNLP coreference resolution": "TIPS_NLP_Coreference resolution.pdf",
    "Excel - Enabling Macros": "TIPS_NLP_Excel Enabling macros.pdf",
    "Excel smoothing data series": "TIPS_NLP_Excel smoothing data series.pdf",
    "utf-8 encoding": "TIPS_NLP_Text encoding (utf-8).pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "English Language Benchmarks": "TIPS_NLP_English Language Benchmarks.pdf",
    "Things to do with words: Overall view": "TIPS_NLP_Things to do with words Overall view.pdf",
    "CoNLL Table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
    "CoreNLP NER (Named Entity Recognition)": "TIPS_NLP_NER tags across packages.pdf",
    "POSTAG (Part of Speech Tags)": "TIPS_NLP_POSTAG (Part of Speech Tags) Stanford CoreNLP.pdf",
    "DEPREL (Stanford Dependency Relations)": "TIPS_NLP_DEPREL (Dependency Relations) Stanford CoreNLP.pdf",
    "Sentiment analysis": "TIPS_NLP_Sentiment analysis.pdf",
    "Noun Analysis": "TIPS_NLP_Noun analysis.pdf",
    "Verb Analysis": "TIPS_NLP_Verb analysis.pdf",
    "Function Words Analysis": "TIPS_NLP_Function Words Analysis.pdf",
    "Clause Analysis": "TIPS_NLP_Clause analysis.pdf",
    "Universal dependencies": "TIPS_NLP_Universal dependencies.pdf",
    "Running from source (Python, Java)": "TIPS_NLP_Running from source.pdf",
}
# 'Stanford CoreNLP quote annotator' NOT available
TIPS_options = (
    "utf-8 encoding",
    "Excel - Enabling Macros",
    "Excel smoothing data series",
    "csv files - Problems & solutions",
    "Statistical measures",
    "English Language Benchmarks",
    "Things to do with words: Overall view",
    "Stanford CoreNLP (parser, languages, speed and accuracy, memory)",
    "Stanford CoreNLP download",
    "Stanford CoreNLP coreference resolution",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)",
    "CoNLL Table",
    "POSTAG (Part of Speech Tags)",
    "DEPREL (Stanford Dependency Relations)",
    "CoreNLP NER (Named Entity Recognition)",
    "Sentiment analysis",
    "Things to do with words: Overall view",
)  # , 'Running from source (Python, Java)','Universal dependencies'


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "parsers_annotators")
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
    False,
)


def show_parsers(package_name, parsers_list):
    """The package's name in the parser row's label and its parsers in the menu, the first chosen when the package
    changed (or the chosen one is not the package's)."""
    parser_lb.configure(text="Parsers for " + package_name if package_name else "Parsers")
    names = [p.strip() for p in parsers_list if p.strip()]
    parser_menu.set_values(names)
    if names and parser_menu_var.get() not in names:
        parser_menu_var.set(names[0])
    show_options()


def activate_NLP_options(*args):
    global error, parsers, package, package_display_area_value, language, language_list
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        package_display_area_value_new,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = GUI_util.setup_parsers_annotators(y_multiplier_integer, scriptName)
    language_list = [language]
    show_parsers(package, parsers)


def package_fit(_event=None):
    """Read the package again when the window gets the focus back, as after Parser and language (top right) closes."""
    try:
        config = config_util.read_NLP_package_language_config()
        show_parsers(config[1], config[2])
    except (tk.TclError, Exception):  # noqa: BLE001 (closed window or unreadable setting: RUN says so)
        return


window.bind("<FocusIn>", package_fit, add="+")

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


# CoNLL handoff: when launched from the Semantic Aggregation hub's 'Run the default parser' option, pre-tick
# 'Open the CoNLL table analyzer' so that, after parsing, this GUI opens the analyzer with the fresh CoNLL.
if "open_analyzer" in sys.argv:
    task_var.set(TASK_PARSER)
    CoNLL_table_analyzer_var.set(1)

GUI_util.window.mainloop()
