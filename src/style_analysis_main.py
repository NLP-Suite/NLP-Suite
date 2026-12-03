# written by Roberto Franzosi (Spring/summer 2020)

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "style_analysis_main.py", ["os", "csv", "tkinter", "ntpath", "collections", "subprocess"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import config_util
import GUI_IO_util
import IO_files_util
import reminders_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import style_analysis_abstract_concreteness_analysis_util
    import file_spell_checker_util
    import statistics_txt_util
    import Stanza_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    extra_GUIs_var = globals()["extra_GUIs_var"].get()
    extra_GUIs_menu_var = globals()["extra_GUIs_menu_var"].get()
    complexity_readability_analysis_var = globals()["complexity_readability_analysis_var"].get()
    complexity_readability_analysis_menu_var = globals()["complexity_readability_analysis_menu_var"].get()
    vocabulary_analysis_var = globals()["vocabulary_analysis_var"].get()
    vocabulary_analysis_menu_var = globals()["vocabulary_analysis_menu_var"].get()
    gender_guesser_var = globals()["gender_guesser_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()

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

    # get the date options from filename
    # filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = config_util.get_date_options(
    #     config_filename, config_input_output_numeric_options)
    # extract_date_from_text_var = 0

    if package_display_area_value == "":
        mb.showwarning(
            title="No setup for NLP package and language",
            message="The default NLP package and language has not been setup.\n\nPlease, use the Setup dropdown menu at the bottom of this GUI, select 'Setup NLP package (parsers & annotators) and corpus language' and try again.",
        )
        return

    openOutputFilesSV = openOutputFiles
    outputDir_style = outputDir

    if (
        extra_GUIs_var == False
        and complexity_readability_analysis_var == False
        and vocabulary_analysis_var == False
        and gender_guesser_var == False
    ):
        mb.showwarning("Warning", "No options have been selected.\n\nPlease, select an option and try again.")
        return

    # complexity_readability    ---------------------------------------------------------------------

    if complexity_readability_analysis_var == True:
        if "*" in complexity_readability_analysis_menu_var or "Sentence" in complexity_readability_analysis_menu_var:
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
        if "*" in complexity_readability_analysis_menu_var or "Text" in complexity_readability_analysis_menu_var:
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

        if complexity_readability_analysis_menu_var == "":
            mb.showwarning(
                "Warning",
                "No option has been selected for Complexity/readability analysis.\n\nPlease, select an option from the dropdown menu and try again.",
            )
            return

    # vocabulary analysis    ---------------------------------------------------------------------

    if vocabulary_analysis_var == True:
        openOutputFilesSV = openOutputFiles
        openOutputFiles = False  # to make sure files are only opened at the end of this multi-tool script
        if vocabulary_analysis_menu_var == "":
            mb.showwarning(
                "Warning",
                "No option has been selected for Vocabulary analysis.\n\nPlease, select an option and try again.",
            )
            return

        if "*" == vocabulary_analysis_menu_var:
            outputDir_style = IO_files_util.make_output_subdirectory(
                inputFilename, inputDir, outputDir, label="style", silent=True
            )
            if outputDir_style == "":
                return
        else:
            outputDir_style = outputDir

        if "*" in vocabulary_analysis_menu_var or "Vocabulary (via unigrams)" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "unigrams",
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Hapax legomena" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "Hapax legomena",
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        # Added this option to be able to test the subjectivity/objectivity output (Naman Sahni 10/01/2022)
        if (
            "*" in vocabulary_analysis_menu_var
            or "Objectivity/subjectivity (via spaCy)" in vocabulary_analysis_menu_var
        ):
            if "*" in vocabulary_analysis_menu_var:
                silent = True
            else:
                silent = False

            # annotator_available = spaCy_util.check_spaCy_annotator_availability(['Objectivity/subjectivity'], language,
            #                                                                     silent)
            annotator_available = True
            if annotator_available:
                outputFiles = statistics_txt_util.process_words(
                    window,
                    config_filename,
                    inputFilename,
                    inputDir,
                    outputDir_style,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    "Objectivity/subjectivity (via spaCy)",
                    language,
                )
                if outputFiles != None:
                    if isinstance(outputFiles, str):
                        filesToOpen.append(outputFiles)
                    else:
                        filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Repetition: Words" in vocabulary_analysis_menu_var:
            if "*" in vocabulary_analysis_menu_var:
                # this will force a deafault setting of k_str = '4' to avoid stopping all algorithms
                process = "*Repetition: Words in first K and last K sentences"
            else:
                process = "Repetition: Words in first K and last K sentences"
            # a reminder about CoNLL table analyzer option is posted in process_words
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                process,
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Repetition: Last" in vocabulary_analysis_menu_var:
            if "*" in vocabulary_analysis_menu_var:
                # this will force a deafault setting of k_str = '4' to avoid stopping all algorithms
                process = "*Repetition: Last K words of a sentence/First K words of next sentence"
            else:
                process = "Repetition: Last K words of a sentence/First K words of next sentence"
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                process,
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Repetition across" in vocabulary_analysis_menu_var:
            if "*" in vocabulary_analysis_menu_var:
                process = "*Repetition across sentences (special ngrams)"
            else:
                process = "Repetition across sentences (special ngrams)"
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                process,
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Stanza" in vocabulary_analysis_menu_var:
            annotator = "Lemma"
            language_list = ["English"]
            memory_var = 8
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
                annotator,
                False,
                language_list,
                memory_var,
                document_length_var,
                limit_sentence_length_var,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "capital" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "capital",
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Sentence length" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.compute_sentence_length(
                inputFilename, inputDir, outputDir, config_filename, chartPackage, dataTransformation
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Word length" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "Word length",
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Vowel" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "Vowel",
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "pathos" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "pathos",
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" == vocabulary_analysis_menu_var or "NLTK" in vocabulary_analysis_menu_var:
            outputFiles = file_spell_checker_util.nltk_unusual_words(
                window,
                inputFilename,
                inputDir,
                outputDir_style,
                config_filename,
                False,
                chartPackage,
                dataTransformation,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" == vocabulary_analysis_menu_var or "Abstract" in vocabulary_analysis_menu_var:
            if language == "English":
                mode = "both"  # mean, median, both (calculates both mean and median)
                outputFiles = style_analysis_abstract_concreteness_analysis_util.main(
                    GUI_util.window,
                    inputFilename,
                    inputDir,
                    outputDir_style,
                    config_filename,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    processType="",
                )
                if outputFiles != None:
                    if isinstance(outputFiles, str):
                        filesToOpen.append(outputFiles)
                    else:
                        filesToOpen.extend(outputFiles)
            elif not "*" == vocabulary_analysis_menu_var:
                mb.showwarning(
                    title="Warning",
                    message="The Abstract/concrete vocabulary analysis algorithm is only available for the English language.",
                )

        if "*" == vocabulary_analysis_menu_var or "Iconic" in vocabulary_analysis_menu_var:
            if language == "English":
                mode = "both"  # mean, median, both (calculates both mean and median)
                import style_analysis_iconicity_analysis_util

                outputFiles = style_analysis_iconicity_analysis_util.main(
                    GUI_util.window,
                    inputFilename,
                    inputDir,
                    outputDir_style,
                    config_filename,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    processType="",
                )
                if outputFiles != None:
                    if isinstance(outputFiles, str):
                        filesToOpen.append(outputFiles)
                    else:
                        filesToOpen.extend(outputFiles)
            elif not "*" == vocabulary_analysis_menu_var:
                mb.showwarning(
                    title="Warning",
                    message="The Iconicity analysis algorithm is only available for the English language.",
                )

        if "*" == vocabulary_analysis_menu_var or "Yule" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.yule(window, inputFilename, inputDir, outputDir, config_filename)
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "detection" in vocabulary_analysis_menu_var:
            outputFiles = file_spell_checker_util.language_detection(
                window,
                inputFilename,
                inputDir,
                outputDir_style,
                config_filename,
                openOutputFiles,
                chartPackage,
                dataTransformation,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "TF-IDF" in vocabulary_analysis_menu_var:
            import statistics_corpus_tfidf_util

            outputFiles = statistics_corpus_tfidf_util.compute_tfidf(
                inputFilename, inputDir, outputDir_style, chartPackage, dataTransformation
            )
            if outputFiles is not None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Lexical diversity" in vocabulary_analysis_menu_var:
            import statistics_corpus_lexical_diversity_util

            outputFiles = statistics_corpus_lexical_diversity_util.compute_lexical_diversity(
                inputFilename, inputDir, outputDir_style, chartPackage, dataTransformation
            )
            if outputFiles is not None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Word frequency distribution" in vocabulary_analysis_menu_var:
            import statistics_corpus_word_frequency_util

            outputFiles = statistics_corpus_word_frequency_util.compute_word_frequency(
                inputFilename, inputDir, outputDir_style, chartPackage, dataTransformation
            )
            if outputFiles is not None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

    if gender_guesser_var == True:
        mb.showwarning(
            "Warning",
            'When the Gender Guesser (Hacker Factor) webpage opens, make sure to read carefully the page content in order to understand:\n1. how this sophisticated neural network Java tool can guess the gender identity of a text writer (male or female);\n2. the difference between formal and informal text genre;\n3. the meaning of the gender estimate as "Weak emphasis could indicate European";\n4. the limits of the algorithms (about 60-70% accuraracy).\n\nYou can also read Argamon, Shlomo, Moshe Koppel, Jonathan Fine, and Anat Rachel Shimoni. 2003. "Gender, Genre, and Writing Style in Formal Written Texts," Text, Vol. 23, No. 3, pp. 321–346.',
        )
        IO_files_util.runScript_fromMenu_option(
            "Gender guesser", 0, inputFilename, inputDir, outputDir, openOutputFiles, chartPackage, dataTransformation
        )
        return

    openOutputFiles = openOutputFilesSV
    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir_style, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=400,  # height at brief display
    GUI_height_full=360,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Style Analysis"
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
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)


def clear(e):

    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")

    complexity_readability_analysis_var.set(0)
    vocabulary_analysis_var.set(0)

    complexity_readability_analysis_menu_var.set("*")
    vocabulary_analysis_menu_var.set("*")

    activate_all_options()
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

# GUI CHANGES cut/paste special GUI widgets from GUI_util

ngrams_list = []

bySentenceIndex_var = tk.IntVar()

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()
complexity_readability_analysis_var = tk.IntVar()
vocabulary_analysis_var = tk.IntVar()
gender_guesser_var = tk.IntVar()

# CoNLL_table_analysis_menu_var=tk.StringVar()
complexity_readability_analysis_menu_var = tk.StringVar()
vocabulary_analysis_menu_var = tk.StringVar()

extra_GUIs_var.set(0)
extra_GUIs_checkbox = tk.Checkbutton(
    window,
    text="GUIs available for style analysis ",
    variable=extra_GUIs_var,
    onvalue=1,
    offvalue=0,
    command=lambda: activate_all_options(),
)
# extra_GUIs_checkbox.configure(state='disabled')
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, extra_GUIs_checkbox, True
)

extra_GUIs_menu_var.set("")
extra_GUIs_menu = tk.OptionMenu(
    window,
    extra_GUIs_menu_var,
    "Spelling/grammar checker (Open GUI)",
    "Corpus statistics (Open GUI)",
    "N-grams & Co-Occurrences (Open GUI)",
    "Nominalization (Open GUI)",
    "CoNLL table analyzer (Open GUI)",
    "WordNet (Open GUI)",
    "Corpus Profiler (Open GUI)",
)
extra_GUIs_menu.configure(state="disabled")
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.IO_configuration_menu,
    y_multiplier_integer,
    extra_GUIs_menu,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.IO_configuration_menu,
    "Select other related types of analysis you wish to perform"
    "\nThe selected GUI will open without having to press RUN",
)


def open_GUI(*args):
    if extra_GUIs_var.get():
        extra_GUIs_menu.configure(state="normal")
    if extra_GUIs_menu_var.get():
        if "Spelling" in extra_GUIs_menu_var.get():
            run_script_util.run_script("file_spell_checker_main.py")
        if "statistics" in extra_GUIs_menu_var.get():
            run_script_util.run_script("statistics_txt_main.py")
        if "N-grams" in extra_GUIs_menu_var.get():
            run_script_util.run_script("NGrams_CoOccurrences_main.py")
        if "Nominalization" in extra_GUIs_menu_var.get():
            run_script_util.run_script("nominalization_main.py")
        if "CoNLL" in extra_GUIs_menu_var.get():
            run_script_util.run_script("CoNLL_table_analyzer_main.py")
        if "WordNet" in extra_GUIs_menu_var.get():
            run_script_util.run_script("semantic_aggregation_main.py")
        if "Profile" in extra_GUIs_menu_var.get():
            run_script_util.run_script("corpus_profiler_main.py")


extra_GUIs_menu_var.trace_add("write", open_GUI)

complexity_readability_analysis_var.set(0)
complexity_readability_analysis_checkbox = tk.Checkbutton(
    window,
    text="Complexity/readability analysis",
    variable=complexity_readability_analysis_var,
    onvalue=1,
    offvalue=0,
    command=lambda: activate_all_options(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, complexity_readability_analysis_checkbox, True
)

complexity_readability_analysis_menu_var.set("*")
# complexity_readability_analysis_lb = tk.Label(window, text='Select the complexity/readability analysis you wish to perform')
# y_multiplier_integer=GUI_IO_util.placeWidget(window,GUI_IO_util.IO_configuration_menu,y_multiplier_integer,complexity_readability_analysis_lb,True)
complexity_readability_analysis_menu = tk.OptionMenu(
    window, complexity_readability_analysis_menu_var, "*", "Sentence complexity", "Text readability"
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.IO_configuration_menu,
    y_multiplier_integer,
    complexity_readability_analysis_menu,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.IO_configuration_menu,
    "Select the complexity/readability analysis you wish to perform (* for all); widget disabled until checkbox ticked.",
)

vocabulary_analysis_var.set(0)
vocabulary_analysis_checkbox = tk.Checkbutton(
    window,
    text="Vocabulary analysis",
    variable=vocabulary_analysis_var,
    onvalue=1,
    offvalue=0,
    command=lambda: activate_all_options(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, vocabulary_analysis_checkbox, True
)

# # vocabulary_analysis_menu_var.set('*')
# # vocabulary_analysis_lb = tk.Label(window, text='Select the vocabulary analysis you wish to perform')
# y_multiplier_integer=GUI_IO_util.placeWidget(window,GUI_IO_util.IO_configuration_menu,y_multiplier_integer,vocabulary_analysis_lb,True)
vocabulary_analysis_menu = tk.OptionMenu(
    window,
    vocabulary_analysis_menu_var,
    "*",
    "Vocabulary (via unigrams) - List of all words/tokens in input document(s)",
    "Vocabulary (via Hapax legomena, once-occurring words)",
    "Vocabulary (via Hapax legomena, once-occurring unigrams)",
    "Vocabulary (via Stanza multilanguage lemmatizer) - List of all words/tokens in input document(s)",
    "Vocabulary (via NLTK unusual words)",
    "Vocabulary richness (word type/token ratio or Yule’s K)",
    "Abstract/concrete vocabulary",
    # "Iconic vocabulary" is out of the menu until it works on its own: it only answered "not available yet"
    # (#1723). '*' still runs the iconicity analysis.
    "Objectivity/subjectivity (via spaCy)",
    "Punctuation as figures of pathos (? !)",
    "Sentence length",
    "Word length",
    "Vowel words",
    "Words with capital initial (proper nouns)",
    "Language detection",
    "TF-IDF (most distinctive words per document)",
    "Lexical diversity (TTR, MTLD, vocd-D)",
    "Word frequency distribution (Zipf's Law)",
    "Repetition: Words in first K and last K sentences",
    "Repetition: Last K words of a sentence/First K words of next sentence",
    "Repetition across sentences (special ngrams)",
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.IO_configuration_menu,
    y_multiplier_integer,
    vocabulary_analysis_menu,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.IO_configuration_menu,
    "Select the vocabulary analysis you wish to perform (* for all); widget disabled until checkbox ticked,",
)
# y_multiplier_integer=GUI_IO_util.placeWidget(window,GUI_IO_util.style_vocabulary_analysis_menu_pos, y_multiplier_integer,vocabulary_analysis_menu)

gender_guesser_var.set(0)
gender_guesser_checkbox = tk.Checkbutton(
    window,
    text="Who wrote the text - Gender guesser",
    variable=gender_guesser_var,
    onvalue=1,
    offvalue=0,
    command=lambda: activate_all_options(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, gender_guesser_checkbox
)
gender_guesser_checkbox.configure(state="normal")


def activate_all_options(*args):
    extra_GUIs_checkbox.configure(state="normal")
    extra_GUIs_menu.configure(state="disabled")
    complexity_readability_analysis_checkbox.configure(state="normal")
    complexity_readability_analysis_menu.configure(state="disabled")
    vocabulary_analysis_checkbox.configure(state="normal")
    vocabulary_analysis_menu.configure(state="disabled")
    gender_guesser_checkbox.configure(state="normal")
    if extra_GUIs_var.get():
        # extra_GUIs_checkbox.configure(state='normal')
        extra_GUIs_menu.configure(state="normal")
        complexity_readability_analysis_checkbox.configure(state="disabled")
        complexity_readability_analysis_menu.configure(state="disabled")
        vocabulary_analysis_checkbox.configure(state="disabled")
        vocabulary_analysis_menu.configure(state="disabled")
        gender_guesser_checkbox.configure(state="disabled")
    # place widget with hover-over info
    if complexity_readability_analysis_var.get() == True:
        complexity_readability_analysis_menu.configure(state="normal")
        extra_GUIs_checkbox.configure(state="disabled")
        extra_GUIs_menu.configure(state="disabled")
        vocabulary_analysis_checkbox.configure(state="disabled")
        vocabulary_analysis_menu.configure(state="disabled")
        gender_guesser_checkbox.configure(state="disabled")
    if vocabulary_analysis_var.get() == True:
        vocabulary_analysis_menu.configure(state="normal")
        extra_GUIs_checkbox.configure(state="disabled")
        extra_GUIs_menu.configure(state="disabled")
        complexity_readability_analysis_checkbox.configure(state="disabled")
        complexity_readability_analysis_menu.configure(state="disabled")
        gender_guesser_checkbox.configure(state="disabled")
    if gender_guesser_var.get() == True:
        extra_GUIs_checkbox.configure(state="disabled")
        extra_GUIs_menu.configure(state="disabled")
        complexity_readability_analysis_checkbox.configure(state="disabled")
        complexity_readability_analysis_menu.configure(state="disabled")
        vocabulary_analysis_checkbox.configure(state="disabled")
        vocabulary_analysis_menu.configure(state="disabled")


activate_all_options()

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Style analysis": "TIPS_NLP_Style analysis.pdf",
    "English Language Benchmarks": "TIPS_NLP_English Language Benchmarks.pdf",
    "Things to do with words: Overall view": "TIPS_NLP_Things to do with words Overall view.pdf",
    "Clause analysis": "TIPS_NLP_Clause analysis.pdf",
    "Text readability": "TIPS_NLP_Text readability.pdf",
    "Sentence complexity": "TIPS_NLP_Sentence complexity.pdf",
    "Yule measures of vocabulary richness": "TIPS_NLP_Yule - Measures of vocabulary richness.pdf",
    "Abstract/concrete language": "TIPS_NLP_Language concreteness analysis.pdf",
    "Iconic language": "TIPS_NLP_Iconic language.pdf",
    "Objective/subjective language": "TIPS_NLP_Objectivity_subjectivity (via spaCy and TextBlob).pdf",
    "Nominalization": "TIPS_NLP_Nominalization.pdf",
    "CoNLL Table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
    "POSTAG (Part of Speech Tags)": "TIPS_NLP_POSTAG (Part of Speech Tags) Stanford CoreNLP.pdf",
    "DEPREL (Stanford Dependency Relations)": "TIPS_NLP_DEPREL (Dependency Relations) Stanford CoreNLP.pdf",
    "NLP Searches": "TIPS_NLP_NLP searches.pdf",
    "N-Grams (word & character)": "TIPS_NLP_Ngram (word & character).pdf",
    "NLP Ngram and Word Co-Occurrence VIEWER": "TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf",
    "Google Ngram Viewer": "TIPS_NLP_Ngram Google Ngram Viewer.pdf",
    "The world of emotions and sentiments": "TIPS_NLP_The world of emotions and sentiments.pdf",
    "Excel smoothing data series": "TIPS_NLP_Excel smoothing data series.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Stopwords": "TIPS_NLP_Stopwords.pdf",
}

TIPS_options = (
    "Style analysis",
    "English Language Benchmarks",
    "Things to do with words: Overall view",
    "Clause analysis",
    "Sentence complexity",
    "Text readability",
    "Yule measures of vocabulary richness",
    "Abstract/concrete language",
    "Iconic language",
    "Objective/subjective language",
    "Nominalization",
    "CoNLL Table",
    "POSTAG (Part of Speech Tags)",
    "DEPREL (Stanford Dependency Relations)",
    "NLP Searches",
    "N-Grams (word & character)",
    "NLP Ngram and Word Co-Occurrence VIEWER",
    "Google Ngram Viewer",
    "The world of emotions and sentiments",
    "Excel smoothing data series",
    "csv files - Problems & solutions",
    "Statistical measures",
    "Stopwords",
)


# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.
def help_buttons(window, help_button_x_coordinate, y_multiplier_integer):
    if not IO_setup_display_brief:
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_csv_txtFile
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_corpusData
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_outputDirectory
        )
    else:
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_IO_setup
        )

    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        "Please, tick the 'GUIs available' checkbox if you wish to see and select the range of other available tools suitable for stylistic analysis.",
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        'Please, tick the \'Complexity/readability analysis\' checkbox if you wish to analyze the complexity or readability of sentences and documents.\n\nUse the dropdown menu to select the type of analysis to run.\n\n   1. Sentence complexity to provide different measures of sentence complexity: Yngve Depth, Frazier Depth, and Frazier Sum. These measures are closely associated to the sentence clause structure. The Frazier and Yngve scores are very similar, with one key difference: while the Frazier score measures the depth of a syntactic tree, the Yngve score measures the breadth of the tree.\n\nTHE SENTENCE COMPLEXITY ALGORITHM IS BASED ON STANZA.\n\n   2. Text readability to compute various measures of text readability.\n 12 readability score requires HIGHSCHOOL education;\n 16 readability score requires COLLEGE education;\n 18 readability score requires MASTER education;\n 24 readability score requires DOCTORAL education;\n >24 readability score requires POSTDOC education.\n\nTHE TEXT READABILITY ALGORITHM IS BASED ON TEXTSTAT.\n\nWHY READABILITY SCORES CAN BE NEGATIVE OR EXTREME\n\nThe readability formulas (Flesch Reading Ease, Flesch-Kincaid Grade, Gunning Fog, Coleman-Liau, ARI) were calibrated in the 1940s-1970s for typical English prose. Edge cases can produce unexpected values:\n\n• Flesch Reading Ease uses the formula 206.835 - 1.015*(words/sentences) - 84.6*(syllables/words). Very long sentences with many polysyllabic words push the score below zero. Academic and legal texts routinely produce low or negative raw scores.\n\n• Flesch-Kincaid Grade can go negative for extremely short, simple texts (e.g., one-word sentences like "Stop. Go. Run.").\n\n• Gunning Fog penalizes polysyllabic words (3+ syllables). Scientific writing with technical vocabulary (e.g., "electromagnetic", "photosynthesis") produces very high Fog scores, even when the prose is otherwise clear.\n\nThe NLP Suite clamps all scores to sensible ranges (Flesch Reading Ease: 0-121; grade-level indices: 0-30). A score of 0 may indicate the raw formula produced a negative value that was clamped.\n\nReadability scores are most useful for COMPARING documents within a corpus, not for absolute judgments. Look at the range, trends, and outliers across your documents.',
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        "Please, tick the 'Vocabulary analysis' checkbox if you wish to analyze the vocabulary used in your corpus.\n\nUse the dropdown menu to select the type of analysis to run.\n\n   1. Abstract/concrete vocabulary, The script uses the concreteness ratings by Brysbaert, Warriner, Kuperman, Concreteness Ratings for 40 Thousand Generally Known English Word Lemmas, Behavioral Research (2014) 46:904–911.\nMean/median Concreteness values are calculated for each sentence on a 5-point scale going from abstract (0) to concrete (5).\n\n   2. Vocabulary richness (word type/token ratio or Yule’s K). C.U. Yule. 1944. The statistical study of literary vocabulary. Cambridge: Cambridge University Press. The larger Yule K, the smaller the diversity of the vocabulary (and thus, arguably, the easier the text).\n\n   3. Word length to compute the number of characters per word and list the words.\n\n   4. Vowel words to compute the number of words that start with a vowel (vowel words) and list them.\n\n   5. Unusual, or misspelled, words (via NLTK).\n\n   6. Language detection. Language detection is carried out via LANGDETECT, LANGID, SPACY. Languages are exported via the ISO 639 two-letter code. ISO 639 is a standardized nomenclature used to classify languages (check here for the list https://en.wikipedia.org/wiki/List_of_ISO_639-1_codes).\nAll language detection algorithms, except for Stanza, export the probability of detection of a specific detected language.",
    )
    # y_multiplier_integer = GUI_IO_util.place_help_button(window,help_button_x_coordinate,y_multiplier_integer,"NLP Suite Help",'Please, tick the \'N-grams analysis\' checkbox if you wish to compute various types of n-grams.\n\nUse the dropdown menu to select the type of analysis to run.\n\n   1. Characters\n   2. Words\n   3. Hapax legomena (once-occurring words)\n   4. DEPREL\n   5. POSTAG\n   6. NER.')
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        "Please, tick the 'Who wrote the text' checkbox if you wish to run the Gender Guesser algorithm to determine an author's gender based on the words used.\n\nYou will need to copy and paste a document content to the website http://www.hackerfactor.com/GenderGuesser.php#About\n\nYou need to be connected to the internet.",
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_openOutputFiles
    )
    return y_multiplier_integer - 1


y_multiplier_integer = help_buttons(window, GUI_IO_util.help_button_x_coordinate, 0)

# change the value of the readMe_message
readMe_message = "The Python 3 scripts analyze different aspects of style, from the analysis of CoNLL table tags (POSTAG, DEPREL, NER), to sentence complexity and readability, vocabulary analysis (word length and vowel words, abstract/concrete words, unusual words, vocabulary richness (Yule's K))."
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
    mb.showwarning(
        title="Warning",
        message="The config file 'NLP_default_package_language_config.csv' could not be found in the sub-directory 'config' of your main NLP Suite folder.\n\nThe Parser & language setup window opens next (it may be behind this one). Choose the options and CLOSE it: this window waits until then.",
    )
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
