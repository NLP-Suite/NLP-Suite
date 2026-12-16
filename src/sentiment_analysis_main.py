# written by Roberto Franzosi October 2019

import sys

import GUI_util
import IO_libraries_util

if not IO_libraries_util.install_all_Python_packages(
    GUI_util.window, "sentiment_analysis_main.py", ["os", "tkinter", "subprocess"]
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
import lib_util
import reminders_util
import run_script_util
import sentiment_analysis_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # Read the GUI widget values here at RUN time. (Previously these were threaded in via a
    # `run_script_command = lambda: run(...)`; now that the GUI and logic share one script the
    # widgets are all module-level, so that parameter list only added a second arg list to keep
    # in sync.) Options whose value name equals the module-level widget of the same name are read
    # through globals() to avoid the local-shadows-global UnboundLocalError.
    import sentiment_analysis_VADER_util
    import sentiment_analysis_SentiWordNet_util
    import sentiment_analysis_NRC_util
    import sentiment_analysis_hedonometer_util
    import sentiment_analysis_ANEW_util
    import character_emotion_arcs_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    _w = globals()
    mean_var = _w["mean_var"].get()
    median_var = _w["median_var"].get()
    SA_algorithm_var = _w["SA_algorithm_var"].get()
    if SA_algorithm_var == sentiment_analysis_util.ALL_LABEL:
        SA_algorithm_var = "*"  # the code below tests for "*"
    shape_of_stories_var = _w["shape_of_stories_var"].get()
    character_arcs_checkbox_var = _w["character_arcs_checkbox_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()

    usefile = False
    usedir = False
    flag = ""  # used by CoreNLP
    filesToOpen = []  # Store all files that are to be opened once finished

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
    if package_display_area_value == "":
        mb.showwarning(
            title="No setup for NLP package and language",
            message="The default NLP package and language has not been setup.\n\nPlease, use the Setup dropdown menu at the bottom of this GUI, select 'Setup NLP package (parsers & annotators) and corpus language' and try again.",
        )
        return

    if SA_algorithm_var == "":
        mb.showwarning(
            "Warning", "No option has been selected.\n\nPlease, select a Sentiment analysis option and try again."
        )
        return

    if len(inputFilename) > 3:
        usefile = True
        usedir = False

    if len(inputDir) > 3:
        usefile = False
        usedir = True

    mode = "both"
    if mean_var == False and median_var == False:
        mode = "mean"
    elif mean_var == True and median_var == False:
        mode = "mean"
    elif mean_var == False and median_var == True:
        mode = "median"
    elif mean_var == True and median_var == True:
        mode = "both"

    selected = sentiment_analysis_util.selected_algorithms(SA_algorithm_var)
    if not selected:
        mb.showwarning(
            "Warning",
            SA_algorithm_var.lstrip() + " is not available yet. Sorry!\n\nPlease, select another option and try again.",
        )
        return

    if SA_algorithm_var == "*":
        if inputFilename != "":
            inputBaseName = os.path.basename(inputFilename)[0:-4]  # without .txt
        else:
            inputBaseName = os.path.basename(inputDir)
        # create a sentiment subdirectory of the output directory
        outputSentDir = os.path.join(outputDir, "Sentiment_ALL_" + inputBaseName)
        outputSentDir = IO_files_util.make_output_subdirectory("", "", outputSentDir, label="", silent=True)
        if outputSentDir == "":
            return
        outputDir = outputSentDir

    BERT_var = int("BERT" in selected)
    CoreNLP_var = int("CoreNLP" in selected)
    spaCy_var = int("spaCy" in selected)
    Stanza_var = int("Stanza" in selected)
    anew_var = int("ANEW" in selected)
    hedonometer_var = int("hedonometer" in selected)
    nrc_var = int("NRC" in selected)
    SentiWordNet_var = int("SentiWordNet" in selected)
    vader_var = int("VADER" in selected)

    # the csv the 'Shape of stories' hand-off opens, and the algorithms that produced nothing (#1720)
    outputFilename = ""
    failed = []

    # NEURAL NETWORK APPROACHES -------------------------------------------------------------------

    # BERT ---------------------------------------------------------

    if BERT_var == 1:
        import BERT_util

        if "Multilingual" in SA_algorithm_var:
            model_path = "cardiffnlp/twitter-xlm-roberta-base-sentiment"  # multilingual model
        else:
            model_path = "cardiffnlp/twitter-roberta-base-sentiment-latest"  # English language model
        outputFiles = BERT_util.sentiment_main(
            inputFilename, inputDir, outputDir, config_filename, mode, chartPackage, dataTransformation, model_path
        )
        first_file = sentiment_analysis_util.add_outputs(outputFiles, filesToOpen)
        if first_file:
            outputFilename = first_file  # used later by shape_of_stories
        else:
            failed.append("BERT")

    # spaCy  _______________________________________________________

    if SA_algorithm_var == "*" or spaCy_var == 1 and (mean_var or median_var):
        # check internet connection
        import IO_internet_util

        if not IO_internet_util.internet_needed(
            "spaCy Sentiment Analysis",
            IO_internet_util.parser_model_missing(
                package if "spacy" in str(package).lower() else "spaCy", language_var
            ),
        ):
            return
        #     flag="true" do NOT produce individual output files when processing a directory; only merged file produced
        #     flag="false" or flag="" ONLY produce individual output files when processing a directory; NO  merged file produced

        annotator = ["sentiment"]
        import spaCy_util

        outputFiles = spaCy_util.spaCy_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            annotator,
            False,
            language_var,
            memory_var,
            1,  # document length (not used by spaCy)
            1000,  # sentence length (not used by spaCy)
            filename_embeds_date_var=0,
            date_format="",
            items_separator_var="",
            date_position_var=0,
        )

        first_file = sentiment_analysis_util.add_outputs(outputFiles, filesToOpen)
        if first_file:
            outputFilename = first_file  # used later by shape_of_stories
        else:
            failed.append("spaCy")

    # Stanford CORENLP  _______________________________________________________

    if SA_algorithm_var == "*" or CoreNLP_var == 1:
        # CoreNLP runs on this computer, with the models in its own folder: no internet needed
        #     flag="true" do NOT produce individual output files when processing a directory; only merged file produced
        #     flag="false" or flag="" ONLY produce individual output files when processing a directory; NO  merged file produced

        flag = "false"  # the true option does not seem to work

        if IO_libraries_util.check_inputPythonJavaProgramFile("Stanford_CoreNLP_util.py") == False:
            return
        import Stanford_CoreNLP_util

        outputFiles = Stanford_CoreNLP_util.CoreNLP_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            "sentiment",
            False,
            language_var,
            export_json_var,
            memory_var,
            # without these the parser's sentence limit was always 1000 tokens, and the long sentences of
            # unpunctuated text ran the Java heap out of memory (#1721); CoreNLP_annotate turns 0 into its defaults
            document_length=document_length_var,
            sentence_length=limit_sentence_length_var,
        )
        first_file = sentiment_analysis_util.add_outputs(outputFiles, filesToOpen)
        if first_file:
            outputFilename = first_file  # used later by shape_of_stories
        else:
            failed.append("Stanford CoreNLP")

    # Stanza  _______________________________________________________

    if SA_algorithm_var == "*" or Stanza_var == 1 and (mean_var or median_var):
        # check internet connection
        import IO_internet_util

        if not IO_internet_util.internet_needed(
            "Stanza Sentiment Analysis", IO_internet_util.parser_model_missing("Stanza", language_var)
        ):
            return

        annotator = "sentiment"
        import Stanza_util

        outputFiles = Stanza_util.Stanza_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            annotator,
            False,
            [language_var],  # Stanza_util takes language_var as a list
            memory_var,
            1,  # document length (not used by Stanza)
            1000,  # sentence length (not used by Stanza)
            filename_embeds_date_var=0,
            date_format="",
            items_separator_var="",
            date_position_var=0,
        )

        first_file = sentiment_analysis_util.add_outputs(outputFiles, filesToOpen)
        if first_file:
            if not outputFilename:
                outputFilename = first_file  # used later by shape_of_stories
        else:
            failed.append("Stanza")

    # shape of stories ------------------------------------------------------------------------
    #   only for neural network approaches

    if (BERT_var or spaCy_var or CoreNLP_var or Stanza_var) and shape_of_stories_var and not outputFilename:
        mb.showwarning(
            title="Shape of stories",
            message="The sentiment analysis produced no scores, so the 'Shape of stories' GUI was not opened.",
        )
    elif (BERT_var or spaCy_var or CoreNLP_var or Stanza_var) and shape_of_stories_var:
        if IO_libraries_util.check_inputPythonJavaProgramFile("shape_of_stories_main.py") == False:
            return

        # open the shape of stories GUI having saved the new SA output in config so that it opens the right input file
        config_filename_temp = "shape_of_stories_config.csv"
        config_input_output_numeric_options_temp = [3, 0, 0, 1]

        # config_input_output_alphabetic_options is a double list with no headers
        #   with one sublist for each of the four types of IO configurations: filename, input main dir, input secondary dir, output dir
        # each sublist has four items: path, date format, date separator, date position
        # e.g., [['C:/Users/rfranzo/Desktop/NLP-Suite/lib/sampleData/The Three Little Pigs.txt', '', '', ''], ['', '', '', ''], ['', '', '', ''], ['C:\\Program Files (x86)\\NLP_backup\\Output', '', '', '']]
        config_input_output_alphabetic_options_temp, missing_IO, config_file_exists = config_util.read_config_file(
            config_filename_temp, config_input_output_numeric_options_temp
        )
        # add the sentiment csv file to the config file 'shape_of_stories_config.csv'
        config_input_output_alphabetic_options_temp[0][1] = outputFilename
        # add the output directory to the config file 'shape_of_stories_config.csv'
        config_input_output_alphabetic_options_temp[3][1] = outputDir

        # config_input_output_alphabetic_options = [['', outputFilename, '','',outputDir]]
        config_util.write_IO_config_file(
            GUI_util.window,
            config_filename_temp,
            config_input_output_numeric_options_temp,  # was this GUI's own options (#1722)
            config_input_output_alphabetic_options_temp,
            True,
        )

        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_shape_of_stories, reminders_util.message_shape_of_stories, True
        )
        run_script_util.run_script("shape_of_stories_main.py")

    # DICTIONARY APPROACHES -------------------------------------------------------------------

    # ANEW _______________________________________________________

    if anew_var == 1 and (mean_var or median_var):
        if language == "English":
            if (
                lib_util.checklibFile(
                    GUI_IO_util.sentiment_libPath + os.sep + "EnglishShortenedANEW.csv", "sentiment_analysis_ANEW"
                )
                == False
            ):
                return
            if IO_libraries_util.check_inputPythonJavaProgramFile("sentiment_analysis_ANEW_util.py") == False:
                return
            startTime = IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis start",
                "Started running ANEW Sentiment Analysis at",
                True,
                "",
                True,
                "",
                False,
            )

            outputFiles = sentiment_analysis_ANEW_util.main(
                inputFilename, inputDir, outputDir, mode, chartPackage, dataTransformation
            )

            if not sentiment_analysis_util.add_outputs(outputFiles, filesToOpen):
                failed.append("ANEW")

            IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis end",
                "Finished running ANEW Sentiment Analysis at",
                True,
                "",
                True,
                startTime,
            )
        else:
            IO_user_interface_util.timed_alert(
                GUI_util.window,
                4000,
                "Warning",
                "The ANEW algorithm is available only for the English language.\n\nYour currently selected language is "
                + language
                + '.\n\nYou can change the language using the Setup dropdownmenu at the bottom of this GUI and selecting "Setup NLP package (parsers & annotators) and corpus language."',
            )

    # NRC (emotion wheel) _______________________________________________________

    if SA_algorithm_var == "*" or nrc_var == 1:
        if language == "English":
            startTime = IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis start",
                "Started running NRC Emotion Analysis at",
                True,
                "",
                True,
                "",
                False,
            )

            outputFiles = sentiment_analysis_NRC_util.main(
                inputFilename, inputDir, outputDir, chartPackage, dataTransformation
            )
            if not sentiment_analysis_util.add_outputs(outputFiles, filesToOpen):
                failed.append("NRC")

            IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis end",
                "Finished running NRC Emotion Analysis at",
                True,
                "",
                True,
                startTime,
            )
        else:
            IO_user_interface_util.timed_alert(
                GUI_util.window,
                4000,
                "Warning",
                "The NRC Emotion Lexicon algorithm is available only for the English language.\n\nYour currently selected language is "
                + language
                + '.\n\nYou can change the language using the Setup dropdownmenu at the bottom of this GUI and selecting "Setup NLP package (parsers & annotators) and corpus language."',
            )

    # Character Emotion Arcs (NER + NRC), from its tick: the menu entry is gone (1.6.58) _______________________

    if character_arcs_checkbox_var:
        if language == "English":
            startTime = IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis start",
                "Started running Character Emotion Arcs at",
                True,
                "",
                True,
                "",
                False,
            )
            outputFiles = character_emotion_arcs_util.main(
                inputFilename, inputDir, outputDir, chartPackage, dataTransformation
            )
            if not sentiment_analysis_util.add_outputs(outputFiles, filesToOpen):
                failed.append("Character Emotion Arcs")
            IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis end",
                "Finished running Character Emotion Arcs at",
                True,
                "",
                True,
                startTime,
            )
        else:
            IO_user_interface_util.timed_alert(
                GUI_util.window,
                4000,
                "Warning",
                "Character Emotion Arcs is available only for the English language.\n\nYour currently selected language is "
                + language
                + '.\n\nYou can change the language using the Setup dropdownmenu at the bottom of this GUI and selecting "Setup NLP package (parsers & annotators) and corpus language."',
            )

    # HEDONOMETER _______________________________________________________

    if SA_algorithm_var == "*" or hedonometer_var == 1 and (mean_var or median_var):
        if (
            lib_util.checklibFile(
                GUI_IO_util.sentiment_libPath + os.sep + "hedonometer.json", "sentiment_analysis_hedonometer_util.py"
            )
            == False
        ):
            return
        if IO_libraries_util.check_inputPythonJavaProgramFile("sentiment_analysis_hedonometer_util.py") == False:
            return
        if language == "English":
            startTime = IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis start",
                "Started running HEDONOMETER Sentiment Analysis at",
                True,
                "",
                True,
                "",
                False,
            )

            outputFiles = sentiment_analysis_hedonometer_util.main(
                inputFilename, inputDir, outputDir, mode, chartPackage, dataTransformation
            )

            if not sentiment_analysis_util.add_outputs(outputFiles, filesToOpen):
                failed.append("HEDONOMETER")

            IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis end",
                "Finished running HEDONOMETER Sentiment Analysis at",
                True,
                "",
                True,
                startTime,
            )
        else:
            IO_user_interface_util.timed_alert(
                GUI_util.window,
                4000,
                "Warning",
                "The HEDONOMETER algorithm is available only for the English language.\n\nYour currently selected language is "
                + language
                + '.\n\nYou can change the language using the Setup dropdownmenu at the bottom of this GUI and selecting "Setup NLP package (parsers & annotators) and corpus language."',
            )

    # SentiWordNet _______________________________________________________

    if SA_algorithm_var == "*" or SentiWordNet_var == 1 and (mean_var or median_var):
        if language == "English":
            if IO_libraries_util.check_inputPythonJavaProgramFile("sentiment_analysis_SentiWordNet_util.py") == False:
                return
            startTime = IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis start",
                "Started running SentiWordNet Sentiment Analysis at",
                True,
                "",
                True,
                "",
                False,
            )

            outputFiles = sentiment_analysis_SentiWordNet_util.main(
                inputFilename, inputDir, outputDir, config_filename, mode, chartPackage, dataTransformation
            )

            if not sentiment_analysis_util.add_outputs(outputFiles, filesToOpen):
                failed.append("SentiWordNet")

            IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis end",
                "Finished running SentiWordNet Sentiment Analysis at",
                True,
                "",
                True,
                startTime,
            )
        else:
            IO_user_interface_util.timed_alert(
                GUI_util.window,
                4000,
                "Warning",
                "The SentiWordNet algorithm is available only for the English language.\n\nYour currently selected language is "
                + language
                + '.\n\nYou can change the language using the Setup dropdownmenu at the bottom of this GUI and selecting "Setup NLP package (parsers & annotators) and corpus language."',
            )

    # VADER _______________________________________________________

    if SA_algorithm_var == "*" or vader_var == 1 and (mean_var or median_var):
        if language == "English":
            if (
                lib_util.checklibFile(
                    GUI_IO_util.sentiment_libPath + os.sep + "vader_lexicon.txt", "sentiment_analysis_VADER_util.py"
                )
                == False
            ):
                return
            if IO_libraries_util.check_inputPythonJavaProgramFile("sentiment_analysis_VADER_util.py") == False:
                return
            startTime = IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis start",
                "Started running VADER Sentiment Analysis at",
                True,
                "",
                True,
                "",
                False,
            )
            outputFiles = sentiment_analysis_VADER_util.main(
                inputFilename, inputDir, outputDir, mode, chartPackage, dataTransformation
            )

            if not sentiment_analysis_util.add_outputs(outputFiles, filesToOpen):
                failed.append("VADER")

            IO_user_interface_util.timed_alert(
                GUI_util.window,
                2000,
                "Analysis end",
                "Finished running VADER Sentiment Analysis at",
                True,
                "",
                True,
                startTime,
            )
        else:
            IO_user_interface_util.timed_alert(
                GUI_util.window,
                4000,
                "Warning",
                "The VADER algorithm is available only for the English language.\n\nYour currently selected language is "
                + language
                + '.\n\nYou can change the language using the Setup dropdownmenu at the bottom of this GUI and selecting "Setup NLP package (parsers & annotators) and corpus language."',
            )

    if failed:
        mb.showwarning(title="Sentiment analysis", message=sentiment_analysis_util.failed_algorithms_message(failed))

    if len(filesToOpen) > 0:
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
    GUI_height_brief=520,  # height at brief display
    GUI_height_full=600,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Sentiment Analysis"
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
# GUI_util.set_window(GUI_size, GUI_label)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()

mean_var = tk.IntVar()
median_var = tk.IntVar()
SA_algorithm_var = tk.StringVar()

shape_of_stories_var = tk.IntVar()


mean_var.set(1)
median_var.set(1)


def clear(e):
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")
    SA_algorithm_var.set(sentiment_analysis_util.ALL_LABEL)
    score_var.set("Mean and median")
    character_arcs_checkbox_var.set(0)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

# setup GUI widgets

# the ALL options hub, the file checker and statistics in "Open another tool" (batch 2's Semantic analysis); the
# hub was a full-width button of its own (1.6.58)
OTHER_TOOLS = GUI_IO_util.other_tools(
    "sentiments_emotions_ALL_main.py",
    "shape_of_stories_main.py",
    "file_checker_pre_processing_pipeline_main.py",
    "statistics_txt_main.py",
)

extra_GUIs_var.set(0)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info="Open another tool of the NLP Suite: all the tools for sentiments and emotions, the Shape of stories "
    "on an earlier run's scores, file checking & cleaning, or document statistics. It opens at once, without Run.",
)


def open_GUI(*args):
    script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
    if extra_GUIs_var.get() and script:
        run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)

# Legacy entries last; headings greyed in the menu (picking one only warned "only a label"), and the blank spacer
# lines are separators (1.6.58)
SA_HEADINGS = (
    "Large language models (LLM):",
    "Dictionary approaches:",
    "Legacy (older models, kept for comparison):",
)
SA_algorithms = [
    sentiment_analysis_util.ALL_LABEL,
    None,
    SA_HEADINGS[0],
    "BERT (English model)",
    "BERT (Multilingual model)",
    None,
    SA_HEADINGS[1],
    "ANEW",
    "hedonometer",
    "NRC (emotion wheel)",
    "VADER",
    None,
    # older models, kept so earlier results can be reproduced and compared ("All algorithms" still runs them all)
    SA_HEADINGS[2],
    "Stanford CoreNLP",
    "Stanza",
    "spaCy (TextBlob)",
    "SentiWordNet",
]

SA_algorithm_var.set(sentiment_analysis_util.ALL_LABEL)
SA_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(SA_row, "Algorithm").pack(side="left", padx=(0, 10))
SA_algorithm_menu = theme.menu_button(SA_row, SA_algorithms, SA_algorithm_var)
SA_algorithm_menu.pack(side="left", padx=(0, 12))
_entry = 0
for _value in SA_algorithms:  # a separator is an entry of the Tk menu too
    if _value in SA_HEADINGS:
        SA_algorithm_menu.menu.entryconfigure(_entry, state="disabled")
    _entry += 1
# what the popups said when an algorithm was picked, now a line beside the menu (UI overhaul #9)
SA_note = theme.label(SA_row, "", muted=True, size=12)
SA_note.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    SA_row,
    row_help=GUI_IO_util.help_text("sentiment_analysis", "SA_row"),
)

# mean and median were two ticks; with both unticked, ANEW, hedonometer, SentiWordNet, VADER, spaCy or Stanza picked
# alone ran nothing, without a word. One menu, shown for the algorithms that compute both (1.6.58); mean_var and
# median_var stay, for run()
SCORES = {"Mean and median": (1, 1), "Mean": (1, 0), "Median": (0, 1)}
score_var = tk.StringVar(value="Mean and median")


def set_scores(*_):
    mean, median = SCORES.get(score_var.get(), (1, 1))
    mean_var.set(mean)
    median_var.set(median)


score_var.trace_add("write", set_scores)
score_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(score_row, "Sentence value").pack(side="left", padx=(0, 10))
score_menu = theme.menu_button(score_row, list(SCORES), score_var)
score_menu.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    score_row,
    row_help=GUI_IO_util.help_text("sentiment_analysis", "score_row"),
)

shape_of_stories_var.set(0)
shape_of_stories_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "Do sentiments fluctuate across documents? (opens Shape of stories with the scores)",
    shape_of_stories_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    shape_of_stories_checkbox,
    row_help=GUI_IO_util.help_text("sentiment_analysis", "shape_of_stories_checkbox"),
)

character_arcs_checkbox_var = tk.IntVar()
character_arcs_checkbox_var.set(0)
character_arcs_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "Do sentiments fluctuate across actors and/or locations? (Character Emotion Arcs, by NER values)",
    character_arcs_checkbox_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    character_arcs_checkbox,
    row_help=GUI_IO_util.help_text("sentiment_analysis", "character_arcs_checkbox"),
)

# BERT, spaCy, CoreNLP and Stanza scores feed the Shape of stories (run() opens it only for them)
SOS_ALGORITHMS = {"BERT", "spaCy", "CoreNLP", "Stanza"}
SCORE_ALGORITHMS = {"ANEW", "hedonometer"}


def corpus_language():
    try:
        return config_util.read_NLP_package_language_config()[4]
    except Exception:  # noqa: BLE001 (an unreadable setting: the setup window opens)
        return ""


def SA_fit(_event=None):
    """The note beside the menu and the Character Emotion Arcs tick, for the algorithm and the corpus language;
    asked again when the window gets the focus back, as after the Parser and language setup closes."""
    chosen = SA_algorithm_var.get()
    language = corpus_language()
    english = language in ("", "English")
    if "spaCy" in chosen:
        note = "a dictionary approach (TextBlob), not neural"
    elif "VADER" in chosen:
        note = "one compound value per sentence"
    elif "SentiWordNet" in chosen:
        note = "no sentence mean or median, no word list"
    elif "Stanford CoreNLP" in chosen:
        note = "the slowest here, and needs Java"
    else:
        note = ""
    try:
        SA_note.configure(text=note)
        character_arcs_checkbox.configure(state="normal" if english else "disabled")
        if not english:
            character_arcs_checkbox_var.set(0)
    except tk.TclError:
        return  # the window was closed


SA_algorithm_var.trace_add("write", lambda *_: SA_fit())
window.bind("<FocusIn>", SA_fit, add="+")
SA_fit()


def shows_shape_of_stories():
    return bool(input_main_dir_path.get()) and bool(
        sentiment_analysis_util.selected_algorithms(SA_algorithm_var.get()) & SOS_ALGORITHMS
    )


def shows_score():
    return bool(sentiment_analysis_util.selected_algorithms(SA_algorithm_var.get()) & SCORE_ALGORITHMS)


# only what applies shows (1.6.58): the Shape of stories tick was greyed in place, and the mean/median ticks showed
# for algorithms that ignore them
GUI_IO_util.show_when(shows_score, [SA_algorithm_var], score_row)
GUI_IO_util.show_when(shows_shape_of_stories, [SA_algorithm_var, input_main_dir_path], shape_of_stories_checkbox)


def clear_hidden_SOS(*_):
    if not shows_shape_of_stories():
        shape_of_stories_var.set(0)


SA_algorithm_var.trace_add("write", clear_hidden_SOS)
input_main_dir_path.trace_add("write", clear_hidden_SOS)


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "The world of emotions and sentiments": "TIPS_NLP_The world of emotions and sentiments.pdf",
    "Sentiment Analysis": "TIPS_NLP_Sentiment analysis.pdf",
    "Character emotion arcs": "TIPS_NLP_Character emotion arcs.pdf",
    "Excel smoothing data series": "TIPS_NLP_Excel smoothing data series.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "BERT: A brief introduction": "TIPS_NLP_BERT Brief introduction.pdf",
    "BERT: Sentiment analysis": "TIPS_NLP_BERT Sentiment Analysis.pdf",
    # SEANCE is external software, not run by the Suite; the TIPS describes what it offers,
    # in the same way the GIS GUIs document QGIS and Google Earth Pro
    "SEANCE (Sentiment Analysis and Cognition Engine)": "TIPS_NLP_SEANCE.pdf",
}
# 'Running from source (Python, Java)':'TIPS_NLP_Running from source.pdf'
TIPS_options = (
    "The world of emotions and sentiments",
    "Sentiment Analysis",
    "Character emotion arcs",
    "Excel smoothing data series",
    "csv files - Problems & solutions",
    "Statistical measures",
    "BERT: A brief introduction",
    "BERT: Sentiment analysis",
    "SEANCE (Sentiment Analysis and Cognition Engine)",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "sentiment_analysis")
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


GUI_util.window.mainloop()
