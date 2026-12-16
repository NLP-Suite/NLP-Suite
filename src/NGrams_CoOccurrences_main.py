import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window,
        "Ngrams-CoOccurrence_Viewer",
        ["subprocess", "os", "tkinter", "datetime", "pandas", "csv", "glob", "numpy"],
    )
    == False
):
    sys.exit(0)

import datetime
import glob
import os
import tkinter as tk
import tkinter.messagebox as mb

import pandas as pd

import config_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_csv_util
import IO_files_util
import NGrams_CoOccurrences_util
import reminders_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    ngrams_options_list = globals()["ngrams_options_list"]
    Ngrams_compute_var = globals()["Ngrams_compute_var"].get()
    ngrams_menu_var = globals()["ngrams_menu_var"].get()
    ngrams_options_menu_var = globals()["ngrams_options_menu_var"].get()
    ngrams_size = globals()["ngrams_size"].get()
    search_words = search_words_var.get()
    # what is typed, as a whole number (an IntVar's get() failed on anything else)
    minus_K_words_var = theme.step_value(minus_K_words_entry.get(), 0)
    plus_K_words_var = theme.step_value(plus_K_words_entry.get(), 0)
    Ngrams_search_var = globals()["Ngrams_search_var"].get()
    csv_file_var = globals()["csv_file_var"].get()
    ngrams_viewer_var = globals()["ngrams_viewer_var"].get()
    CoOcc_Viewer_var = globals()["CoOcc_Viewer_var"].get()
    date_options = globals()["date_options"].get()
    temporal_aggregation_var = globals()["temporal_aggregation_var"].get()
    viewer_options_list = globals()["viewer_options_list"]

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []

    if csv_file_var != "":
        result = mb.askokcancel(
            "N-grams input",
            "The N-grams will be computed from the csv file\n\n"
            + csv_file_var
            + "\n\nOK goes on. To use the INPUT of the I/O configuration instead, press Cancel, then Esc to clear the csv file, and Run again.",
            default="ok",
        )  # silent/unattended mode proceeds
        if result == False:
            return

    # print(date_options, temporal_aggregation_var, date_format, items_separator_var, date_position_var)

    print("language_list", language_list)

    total_file_number = 0
    error_file_number = 0
    error_filenames = []
    error_flag = False
    ngrams_word_var = True

    # if csv_file_var!='':
    #     result = mb.askokcancel("Warning",
    #                    "This is a reminder that you are now running the N-grams search with the csv input file\n\n"+csv_file_var+'\n\nPress Cancel then Esc to clear the csv file widget if you do not wish to run the N-grams search.')
    #     if result == False:
    #         return

    # if extra_GUIs_var.get() and extra_GUIs_menu_var.get()!='':
    #     if 'CoNLL' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("CoNLL_table_analyzer_main.py")
    #     if 'WordNet' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("semantic_aggregation_main.py")
    #     if 'Word search' in extra_GUIs_menu_var.get():
    #         run_script_util.run_script("file_search_byWord_main.py")

    # get the date options from filename
    filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = (
        config_util.get_date_options(config_filename, config_input_output_numeric_options)
    )
    extract_date_from_text_var = 0

    if (
        extra_GUIs_var.get() == False
        and Ngrams_compute_var == False
        and Ngrams_search_var == False
        and ngrams_viewer_var == False
        and CoOcc_Viewer_var == False
    ):
        mb.showwarning(
            title="Nothing selected",
            message="No option is selected.\n\nSelect an option and try again.",
        )
        return
    if inputDir == "" and (ngrams_viewer_var == True or CoOcc_Viewer_var == True):
        mb.showwarning(
            title="Viewer input",
            message="The viewers need a folder of txt files as INPUT, and your INPUT is a single txt file.\n\nSelect a folder as INPUT, or untick the viewer, and try again.",
        )
        return

    # COMPUTE Ngrams ______________________________________________________________________________

    if Ngrams_compute_var:
        print("N-grams options:", ngrams_options_list)
        # statistics_txt_util.compute_character_word_ngrams computes word N-grams only (its wordgram flag is unused)
        if ngrams_menu_var != "Word":
            mb.showwarning(
                title="N-grams type",
                message="Only word N-grams are available; "
                + ngrams_menu_var.lower()
                + ' N-grams ("'
                + ngrams_menu_var
                + '") are not.\n\nPlease, select "Word" as the N-grams type and try again.',
            )
            return
        ngrams_word_var = False
        ngrams_character_var = False
        lemmatize = False
        normalize = False
        excludePunctuation = False
        excludeArticles = False
        excludeStopwords = False
        bySentenceIndex_word_var = False
        bySentenceIndex_character_var = False
        hapax = False  ## added
        if ngrams_menu_var == "Word":
            ngrams_word_var = True
        else:
            ngrams_character_var = True
        bySentenceIndex_character_var = False
        if "Lemmatize" in str(ngrams_options_list):
            lemmatize = True
        if "Normalize" in str(ngrams_options_list):  # each n-gram's share of its document (it was never read)
            normalize = True
        frequency = None
        if "Hapax" in str(ngrams_options_list) and len(ngrams_options_list) == 1:
            frequency = 1

        case_sensitive = True
        excludePunctuation = False
        excludeArticles = False
        excludeDeterminers = False
        excludeStopWords = False

        # done in statistics_txt_util
        # outputDir = IO_files_util.make_output_subdirectory(inputFilename, inputDir, outputDir, label='N-grams',
        #                                                    silent=False)
        # if outputDir == '':
        #     return

        if "sensitive" in str(ngrams_options_list):
            case_sensitive = True
        if "insensitive" in str(ngrams_options_list):
            case_sensitive = False
        if "punctuation" in str(ngrams_options_list):
            excludePunctuation = True
        if "articles" in str(ngrams_options_list):
            excludeArticles = True
        if "determiners" in str(ngrams_options_list):
            excludeDeterminers = True
        if "stopwords" in str(ngrams_options_list):
            excludeStopWords = True
        if "sentence index" in str(ngrams_options_list):
            if ngrams_menu_var == "Word":
                bySentenceIndex_word_var = True
            else:
                bySentenceIndex_character_var = True

        if (
            "*" in str(ngrams_options_list)
            or "POSTAG" in str(ngrams_options_list)
            or "DEPREL" in str(ngrams_options_list)
            or "NER" in str(ngrams_options_list)
        ):
            mb.showwarning("Not available", "This option is not available yet.")
            return

        if ngrams_word_var or bySentenceIndex_word_var:
            import statistics_txt_util

            if ngrams_word_var or bySentenceIndex_word_var:
                import NGrams_util

                # hapax are always computed: of words only, or of every unigram (numbers, symbols) when chosen
                hapax_words = NGrams_util.hapax_words_only(ngrams_options_list)
                wordgram = ngrams_word_var  # true r false depending upon whether n-grams are for word or character
                bySentenceID = bySentenceIndex_word_var
                outputFiles, outputDir = statistics_txt_util.compute_character_word_ngrams(
                    GUI_util.window,
                    inputFilename,
                    inputDir,
                    outputDir,
                    config_filename,
                    ngrams_size,
                    frequency,
                    hapax_words,
                    normalize,
                    lemmatize,
                    case_sensitive,
                    excludePunctuation,
                    excludeArticles,
                    excludeDeterminers,
                    excludeStopWords,
                    wordgram,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    bySentenceID,
                )
                import statistics_csv_util

                for file in outputFiles:
                    # print(file, 'beginning to process because maybe needed normalization....')
                    if "csv" in file:
                        statistics_csv_util.data_transformation(file, dataTransformation).to_csv(file, index=False)
                        # print("OK DONE TRANSFORMATION")
                        # print('===-=====-====')
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

            # # character n-grams
            # if ngrams_character_var or bySentenceIndex_character_var:
            #     statistics_txt_util.compute_character_word_ngrams(GUI_util.window, inputFilename, inputDir,
            #                                                       outputDir, config_filename,
            #                                                       ngrams_size, frequency, normalize,
            #                                                       excludePunctuation, excludeArticles, excludeDeterminers, excludeStopWords, openOutputFiles,
            #                                                       chartPackage, dataTransformation,
            #                                                       bySentenceIndex_character_var)

    # SEARCH & VIEWER

    # The following set of options apply to both csv-file search and viewer

    if Ngrams_search_var or (ngrams_viewer_var or CoOcc_Viewer_var):
        print("Search/VIEWER options:", viewer_options_list)
        print("Search word(s):", search_words)

        normalize = False
        scaleData = False
        useLemma = False
        fullInfo = False
        if "sensitive" in str(viewer_options_list):
            case_sensitive = True
        if "insensitive" in str(viewer_options_list):
            case_sensitive = False
        if "Normalize" in str(viewer_options_list):
            normalize = True
        if "Scale" in str(viewer_options_list):
            scaleData = True
        if "Lemmatize" in str(viewer_options_list):
            useLemma = True
        if "Partial" in str(viewer_options_list):
            exact_word_match = False
        else:
            exact_word_match = True
        if "within sentence" in str(viewer_options_list):
            within_sentence_co_occurrence_search_var = True
        else:
            within_sentence_co_occurrence_search_var = False

    # Search N-grams csv file ____________________________________________________________________________________________

    if Ngrams_search_var:
        outputFiles = NGrams_CoOccurrences_util.search_ngrams_csv_file(
            csv_file_var,
            inputDir,
            outputDir,
            config_filename,
            search_words,
            plus_K_words_var,
            minus_K_words_var,
            chartPackage,
            dataTransformation,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # VIEWER ____________________________________________________________________________________________

    if ngrams_viewer_var or CoOcc_Viewer_var:
        if date_options:
            new_date_format = date_format_var.replace("yyyy", "%Y").replace("mm", "%m").replace("dd", "%d")
            for folder, subs, files in os.walk(inputDir):
                for filename in files:
                    if not filename.endswith(".txt"):
                        continue
                    filename = filename.replace(".txt", "")
                    total_file_number = total_file_number + 1
                    try:
                        date_text = ""
                        date_text = filename.split(items_separator_var)[date_position_var - 1]
                    except Exception:  # if a file in the folder has no date it will break the code
                        pass
                    try:
                        datetime.datetime.strptime(date_text, new_date_format)
                    except ValueError:
                        error_file_number = error_file_number + 1
                        error_filenames.append(
                            IO_csv_util.dressFilenameForCSVHyperlink(os.path.join(folder, filename + ".txt"))
                        )
                        error_flag = True

        if error_flag:
            df = pd.DataFrame(error_filenames, columns=["File with date not in position " + str(date_position_var)])
            error_output = IO_files_util.generate_output_file_name(
                "", inputDir, outputDir, ".csv", "Date_position_errors_file"
            )
            df.to_csv(error_output, encoding="utf-8", index=False)
            mb.showwarning(
                title="Dates in file names",
                message=str(error_file_number)
                + " of the "
                + str(total_file_number)
                + " files in the INPUT folder have a date that does not match the date format ("
                + str(date_format_var)
                + ") or the date position ("
                + str(date_position_var)
                + ").\n\nClick OK to open a csv file that lists them. Fix or remove those files, or choose another date format or position, and try again.",
            )
            filesToOpen.append(error_output)
            if openOutputFiles == True:
                IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)
            return

        if (ngrams_viewer_var == True or CoOcc_Viewer_var == True) and (chartPackage == "No charts"):
            mb.showwarning(
                title="Viewer charts",
                message="The viewers make Excel charts, and the chart package is set to 'No charts', so the run stops.\n\nChoose Excel in the chart menu at the bottom of the window and try again.",
            )
            return

        txtCounter = len(glob.glob1(inputDir, "*.txt"))
        if txtCounter == 0:
            mb.showwarning(
                title="No txt files",
                message="The selected folder has no txt files.\n\nSelect another folder and try again.",
            )
            return

        if txtCounter == 1:
            mb.showwarning(
                title="Only one txt file",
                message="The selected folder has only one txt file, and this needs at least two.\n\nSelect another folder and try again.",
            )
            return

        if search_words != "" and ngrams_viewer_var == False and CoOcc_Viewer_var == False:
            mb.showwarning(
                title="No viewer selected",
                message="You typed '"
                + search_words
                + "' in 'Search word(s)' but selected no viewer.\n\nTick 'N-grams viewer' or 'Co-occurrences viewer' and try again.",
            )
            return

        if search_words == "" and (ngrams_viewer_var == True or CoOcc_Viewer_var == True):
            mb.showwarning(
                title="Nothing to search",
                message="A viewer is selected, but 'Search word(s)' is empty.\n\nType the words to search for and try again.",
            )
            return

        if ngrams_viewer_var == 1 and len(search_words) > 0:
            if date_options == 0:
                mb.showwarning(
                    title="No date options",
                    message="No date option is set. N-grams by date need a date in each file name (e.g., The New York Times_12-18-1899).\n\nTick 'Date options', fill them in and try again.",
                )
                return

        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_NGrams, reminders_util.message_NGrams, True
        )

        # run VIEWER ------------------------------------------------------------------------------------

        # if within_sentence_co_occurrence_search_var:
        # print("OK executing efficient solution for sentence cooccurence...")
        # print("Cannot use old method because too slow and improper")
        # outputFilename = IO_files_util.generate_output_file_name(inputFilename, inputDir, outputDir, '.csv', 'Stanza', 'Co-occurrence_within_sentence')
        # print(outputFilename)
        # outputFiles = NGrams_CoOccurrences_util.search_within_sentence_coOccurences(inputFilename,
        #                                 inputDir,
        #                                 search_words.split(', '),
        #                                 config_filename,
        #                                 outputDir,
        #                                 exact_word_match)
        #
        #
        # if outputFiles != None:
        #     if isinstance(outputFiles, str):
        #         filesToOpen.append(outputFiles)
        #     else:
        #         filesToOpen.extend(outputFiles)
        # else:
        if ngrams_viewer_var:
            # the N-grams VIEWER on its own (#1489): its counting inside NGrams_coOccurrences_VIEWER was switched off
            import NGrams_viewer_util

            filesToOpen.extend(
                NGrams_viewer_util.ngrams_viewer(
                    inputDir=inputDir,
                    outputDir=outputDir,
                    search_words=search_words,
                    aggregation=temporal_aggregation_var,
                    number_of_years=number_of_years,
                    date_format=date_format_var,
                    items_separator=items_separator_var,
                    date_position=date_position_var,
                    case_sensitive=case_sensitive,
                    exact=exact_word_match,
                    lemmatize=useLemma,
                    chartPackage=chartPackage,
                    dataTransformation=dataTransformation,
                )
            )

        outputFiles = None
        if CoOcc_Viewer_var:
            outputFiles = NGrams_CoOccurrences_util.NGrams_coOccurrences_VIEWER(
                inputDir,
                outputDir,
                config_filename,
                chartPackage,
                dataTransformation,
                False,
                CoOcc_Viewer_var,
                search_words,
                minus_K_words_var,
                plus_K_words_var,
                language_list,
                useLemma,
                date_options,
                temporal_aggregation_var,
                number_of_years,
                date_format_var,
                items_separator_var,
                date_position_var,
                viewer_options_list,
                ngrams_size,
                Ngrams_search_var,
                csv_file_var,
                within_sentence_co_occurrence_search_var,
            )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # COLLOCATION STATISTICS ______________________________________________________________________________

    if Ngrams_compute_var and "Collocation" in str(ngrams_options_list):
        import NGrams_collocation_statistics_util

        outputFiles = NGrams_collocation_statistics_util.compute_collocation_statistics(
            inputFilename, inputDir, outputDir, chartPackage, dataTransformation
        )
        if outputFiles is not None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)


def nothing_ticked():
    """Run waits for one of the four analyses (1.6.58): it ran with none, then warned (Cora, 8 Dec)."""
    ticks = ("Ngrams_compute_var", "Ngrams_search_var", "ngrams_viewer_var", "CoOcc_Viewer_var")
    return "" if any(globals()[t].get() for t in ticks) else "Tick an analysis"


GUI_util.run_requirement = nothing_ticked


# GUI section ______________________________________________________________________________________________________________________________________________________

IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=560,  # height at brief display
    GUI_height_full=600,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for N-Grams and Co-Occurrences"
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
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

filesToOpen = []
ngrams_options_list = []
Ngrams_search_var = tk.IntVar()
Ngrams_compute_var = tk.IntVar()
ngrams_menu_var = tk.StringVar()
ngrams_options_menu_var = tk.StringVar()
ngrams_size = tk.StringVar()

viewer_options_list = []

ngrams_var = tk.IntVar()
ngrams_menu_var = tk.StringVar()
ngrams_options_menu_var = tk.StringVar()

ngrams_viewer_var = tk.IntVar()
CoOcc_Viewer_var = tk.IntVar()

search_words_var = tk.StringVar()

# date_format_var=tk.StringVar()
# items_separator_var=tk.StringVar()
# date_position_var=tk.IntVar()

date_options = tk.IntVar()
fileName_embeds_date = tk.IntVar()

temporal_aggregation_var = tk.StringVar()

viewer_options_menu_var = tk.StringVar()

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()
normalize = tk.IntVar()
scaleData = tk.IntVar()
useLemma = tk.IntVar()
fullInfo = tk.IntVar()

extra_GUIs_var.set(0)
OTHER_TOOLS = GUI_IO_util.other_tools(
    "file_search_byWord_main.py",
    "semantic_aggregation_main.py",
    "CoNLL_table_analyzer_main.py",
    "statistics_txt_main.py",
    "style_analysis_main.py",
)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
)


def open_GUI(*args):
    if not (extra_GUIs_var.get()):
        return
    if extra_GUIs_var.get():
        script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
        if script:
            run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)

Ngrams_compute_var.set(0)
Ngrams_compute_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "Compute N-grams",
    Ngrams_compute_var,
    command=lambda: activate_all_options(),  # noqa: PLW0108 (activate_all_options is defined later)
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    Ngrams_compute_checkbox,
    True,
    row_help=GUI_IO_util.help_text("NGrams_CoOccurrences", "Ngrams_compute_checkbox"),
)

ngrams_menu_var.set("Word")
# ngrams_menu_lb = tk.Label(window, text='N-grams type')
# y_multiplier_integer=GUI_IO_util.placeWidget(window,GUI_IO_util.style_ngrams_menu_pos,y_multiplier_integer,ngrams_menu_lb,True)
# "Character" was offered but never computed (word N-grams only); 'DEPREL','POSTAG' not available either
ngrams_menu = theme.menu_button(GUI_IO_util.tool_parent(window), ["Word"], ngrams_menu_var)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.IO_configuration_menu,
    y_multiplier_integer,
    ngrams_menu,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.IO_configuration_menu,
    "Select the N-grams type",
)

ngrams_size.set(3)
ngrams_number_menu_lb = tk.Label(window, text="N-grams")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    ngrams_number_menu_lb,
    True,
    row_help=GUI_IO_util.help_text("NGrams_CoOccurrences", "ngrams_number_menu_lb"),
)
ngrams_number_menu = theme.menu_button(GUI_IO_util.tool_parent(window), [1, 2, 3, 4, 5, 6], ngrams_size)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate + 80,
    y_multiplier_integer,
    ngrams_number_menu,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.labels_x_indented_coordinate + 80,
    "Select the number of N-grams to be computed. 1-grams and hapax legomena (once-occurring words) are always computed; tick Hapax: keep numbers and symbols in Options to keep numbers and symbols among the hapax too. Normalize N-grams adds each n-gram's share of its document. For words repeated across sentences, use the repetition finder of the CoNLL Table Analyzer.",
)

ngrams_options_menu_lb = tk.Label(window, text="Options")
ngrams_options_menu_var.set("Case sensitive (default)")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.open_TIPS_x_coordinate, y_multiplier_integer, ngrams_options_menu_lb, True
)
# a menu of ticks in place of a menu, +, Reset and Show (1.6.58): what is ticked is what run() reads
ngrams_options_menu = theme.tick_menu(
    GUI_IO_util.tool_parent(window),
    [
        "Case insensitive",
        "Hapax: keep numbers and symbols",
        "Lemmatize",
        "Normalize N-grams",
        "Exclude punctuation (word N-grams only)",
        "Exclude articles (word N-grams only)",
        "Exclude determiners (word N-grams only)",
        "Exclude all stopwords (word N-grams only)",
        "By sentence index",
        "Collocation statistics (PMI, log-likelihood, chi-squared, t-score)",
    ],  # repetition across sentences: the repetition finder of the CoNLL Table Analyzer (the two options here did nothing)
    ngrams_options_list,
    switches={"Case insensitive": "Case sensitive (default)"},
    defaults=["Case sensitive (default)", "Search within sentence (default)", "Exact match (default)"],
    empty="Defaults",
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_TIPS_x_coordinate + 70,
    y_multiplier_integer,
    ngrams_options_menu,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "Tick the N-grams options; Reset in the menu goes back to the defaults.\nWithout Case insensitive, the routine will display the sum of all different cases and the individual cases (e.g., It is, it Is, It Is).",
)


def activate_default_ngrams_options(*args):
    ngrams_options_list.clear()
    if "Case sensitive (default)" not in ngrams_options_list:
        ngrams_options_list.append("Case sensitive (default)")
    ngrams_options_list.append("Search within sentence (default)")
    ngrams_options_list.append("Exact match (default)")


activate_default_ngrams_options()
theme.tick_refresh(ngrams_options_menu)


search_words_var.set("")
search_words_lb = tk.Label(window, text="Search word(s)")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    search_words_lb,
    True,
    row_help=GUI_IO_util.help_text("NGrams_CoOccurrences", "search_words_lb"),
)
search_words_entry = theme.text_field(GUI_IO_util.tool_parent(window), search_words_var, GUI_IO_util.widget_width_long)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.NGrams_Co_occurrences_Viewer_search_words_entry_pos,
    y_multiplier_integer,
    search_words_entry,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "Enter the comma-separated words/collocations (multi-word expressions) to be searched by the options 'Search N-grams csv file' or the VIEWER.\nIn output, one record will be produced HORIZONTALLY with different headers in the output csv file for each search word.\nUse the File Search by Word GUI to produce records organized VERTICALLY, different records in the output csv file for each search word.",
)

viewer_menu_lb = tk.Label(window, text="Search options")
viewer_options_menu_var.set("Case sensitive (default)")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    viewer_menu_lb,
    True,
    row_help=GUI_IO_util.help_text("NGrams_CoOccurrences", "viewer_menu_lb"),
)
# a menu of ticks in place of a menu, +, Reset and Show (1.6.58); Normalize and Scale, never available, left out
viewer_options_menu = theme.tick_menu(
    GUI_IO_util.tool_parent(window),
    ["Case insensitive", "Lemmatize", "Partial match", "Search within document"],
    viewer_options_list,
    switches={
        "Case insensitive": "Case sensitive (default)",
        "Partial match": "Exact match (default)",
        "Search within document": "Search within sentence (default)",
    },
    defaults=["Case sensitive (default)", "Search within sentence (default)", "Exact match (default)"],
    empty="Defaults",
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.NGrams_Co_occurrences_Viewer_viewer_options_menu_pos,
    y_multiplier_integer,
    viewer_options_menu,
)


def activate_default_viewer_options(*args):
    viewer_options_list.clear()
    if "Case sensitive (default)" not in viewer_options_list:
        viewer_options_list.append("Case sensitive (default)")
    viewer_options_list.append("Search within sentence (default)")
    viewer_options_list.append("Exact match (default)")
    viewer_options_menu_var.set("Case sensitive (default)")


activate_default_viewer_options()
theme.tick_refresh(viewer_options_menu)

Ngrams_search_var.set(0)
Ngrams_search_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "Search N-grams csv file",
    Ngrams_search_var,
    command=lambda: get_csv_file(window, "Select INPUT csv file", [("dictionary files", "*.csv")], True),
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    Ngrams_search_checkbox,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.labels_x_indented_coordinate,
    "Please, tick the checkbox to search for selected words in any output csv file produced by the 'Compute N-grams' algorithm.\nUpon clicking you will be prompted to select the N-grams csv file to be used.",
    row_help=GUI_IO_util.help_text("NGrams_CoOccurrences", "Ngrams_search_checkbox"),
)

csv_file_var = tk.StringVar()
csv_file_var.set("")


def get_csv_file(window, title, fileType, annotate):
    if Ngrams_search_var.get() == False:
        csv_file_var.set("")
        Ngrams_viewer_checkbox.configure(state="normal")
        CoOcc_viewer_checkbox.configure(state="normal")
        return
    else:
        minus_K_words_entry.configure(state="normal")
        plus_K_words_entry.configure(state="normal")
    Ngrams_compute_checkbox.configure(state="disabled")

    Ngrams_viewer_checkbox.configure(state="disabled")
    CoOcc_viewer_checkbox.configure(state="disabled")

    if csv_file != "":
        initialFolder = os.path.dirname(os.path.abspath(csv_file_var.get()))
    else:
        initialFolder = os.path.dirname(os.path.abspath(__file__))
    filePath = tk.filedialog.askopenfilename(title=title, initialdir=initialFolder, filetypes=fileType)

    if len(filePath) > 0:
        nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(filePath, "utf-8")
        if nRecords == 0:
            mb.showwarning(
                title="Empty csv file",
                message="The selected csv file is empty.\n\nSelect another file and try again.",
            )
            filePath = ""
        else:
            csv_file_var.set(filePath)
            # display_csv_file_options()
    return filePath


# setup a button to open Windows Explorer on the selected input directory
openInputFile_button = theme.open_button(
    GUI_IO_util.tool_parent(window), lambda: IO_files_util.openFile(window, csv_file_var.get())
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_TIPS_x_coordinate,
    y_multiplier_integer,
    openInputFile_button,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "Open INPUT csv N-grams file",
)

csv_file = theme.file_field(GUI_IO_util.tool_parent(window), csv_file_var)
csv_file.configure(state="disabled")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.open_TIPS_x_coordinate + 80, y_multiplier_integer, csv_file, True
)

minus_K_lb = tk.Label(window, text="-K")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, (GUI_IO_util.style_add_ngrams_button_pos) + 130, y_multiplier_integer, minus_K_lb, True
)

minus_K_words_var = tk.IntVar()
plus_K_words_var = tk.IntVar()

minus_K_words_var.set(0)
# a whole number with ▲ ▼ (1.6.58), in place of a 3-character entry
minus_K_words_entry = theme.stepper(GUI_IO_util.tool_parent(window), minus_K_words_var)
minus_K_words_entry.configure(width=3, state="disabled")
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    (GUI_IO_util.style_add_ngrams_button_pos) + 150,
    y_multiplier_integer,
    minus_K_words_entry,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "Enter the integer number of words (do not enter -) preceding the search word to be extracted, for context, together with the search sentences\n"
    "The option does not apply to N-grams VIEWER or Co-Occurrences VIEWER",
)

plus_K_lb = tk.Label(window, text="+K")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, (GUI_IO_util.style_show_ngrams_button_pos) + 90, y_multiplier_integer, plus_K_lb, True
)

plus_K_words_var.set(0)
# its variable, which run() reads: it was given a position constant plus 115, so +K was never read (1.6.58)
plus_K_words_entry = theme.stepper(GUI_IO_util.tool_parent(window), plus_K_words_var)
plus_K_words_entry.configure(width=3, state="disabled")
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    (GUI_IO_util.style_show_ngrams_button_pos) + 115,
    y_multiplier_integer,
    plus_K_words_entry,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "Enter the integer number of words (do not enter +) following the search word to be extracted, for context, together with the search sentences\n"
    "The option does not apply to N-grams VIEWER or Co-Occurrences VIEWER",
)

ngrams_viewer_var.set(0)
Ngrams_viewer_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "N-grams viewer",
    ngrams_viewer_var,
    command=lambda: activate_all_options(),  # noqa: PLW0108 (activate_all_options is defined later)
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    Ngrams_viewer_checkbox,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "The N-grams VIEWER option requires in input file(s) with a date embedded in the filename",
    row_help=GUI_IO_util.help_text("NGrams_CoOccurrences", "Ngrams_viewer_checkbox"),
)
CoOcc_Viewer_var.set(0)
CoOcc_viewer_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "Co-occurrences viewer",
    CoOcc_Viewer_var,
    command=lambda: activate_all_options(),  # noqa: PLW0108 (activate_all_options is defined later)
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_TIPS_x_coordinate,
    y_multiplier_integer,
    CoOcc_viewer_checkbox,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "Depending upon the selected search options, you can search for co-occurrences within sentences or within documents.\nThe Co_Occurrences VIEWER option does NOT require in input file(s) with a date embedded in the filename, contrary to the N-grams VIEWER.",
)

# within_sentence_co_occurrence_search_var = tk.IntVar()
# within_sentence_co_occurrence_search_var.set(0)
# within_sentence_co_occurrence_search_checkbox = tk.Checkbutton(window, text='Co-Occurrence within sentence (Default: within document)', variable=within_sentence_co_occurrence_search_var, onvalue=1, offvalue=0, command=lambda: activate_all_options())  # noqa: PLW0108 (activate_all_options is defined later)
# # # place widget with hover-over info
# y_multiplier_integer = GUI_IO_util.placeWidget(window,GUI_IO_util.open_reminders_x_coordinate, y_multiplier_integer,
#                                    within_sentence_co_occurrence_search_checkbox,
#                                    False, False, True, False, 90, GUI_IO_util.open_TIPS_x_coordinate,
#                                    "Tick the checkbox to search co-occurring words within sentence (default: within document only)\nThe option applies to Co-Occurrences VIEWER only")


def date_processing():
    if CoOcc_Viewer_var.get() and date_options.get():
        mb.showwarning(
            title="Co-occurrences viewer",
            message="The co-occurrences viewer does not use dates yet.",
        )
        date_options.set(0)


date_options.set(0)
date_options_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Date options", date_options, command=date_processing
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_indented_coordinate,
    y_multiplier_integer,
    date_options_checkbox,
    True,
    row_help=GUI_IO_util.help_text("NGrams_CoOccurrences", "date_options_checkbox"),
)

# date_options_checkbox.configure(state='disabled')

date_options_msg = tk.Label(window)
date_options_msg.config(text="Date option OFF")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.open_TIPS_x_coordinate, y_multiplier_integer, date_options_msg, True
)

temporal_aggregation_var.set("year")
temporal_aggregation_lb = tk.Label(window, text="Aggregate by ")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.NGrams_Co_occurrences_Viewer_temporal_aggregation_lb_pos,
    y_multiplier_integer,
    temporal_aggregation_lb,
    True,
)

temporal_aggregation_menu = theme.menu_button(
    GUI_IO_util.tool_parent(window), ["group of years", "year", "quarter", "month"], temporal_aggregation_var
)  # ,'day'
temporal_aggregation_menu.configure(state="disabled")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.NGrams_Co_occurrences_Viewer_temporal_aggregation_menu_pos,
    y_multiplier_integer,
    temporal_aggregation_menu,
)

number_of_years = 0


def get_year_group(*args):
    global number_of_years
    if "group" in temporal_aggregation_var.get():
        # "Enter the FIND & REPLACE strings (CASE SENSITIVE)", 'Find', 2, '', 'Replace', '' , numberOfWidgets=1, defaultValue='', textCaption2='', defaultValue2=''
        result = GUI_IO_util.enter_value_widget(
            "Enter the number of years to aggregate by (e.g., 10, 23)", "Enter value", 1
        )
        try:
            number_of_years = int(result[0])
            # if not isinstance(result[0], int):
        except Exception:
            mb.showwarning(
                title="Not a whole number",
                message="Enter a whole number: " + str(result[0]) + " is not one.",
            )
            get_year_group()
        return number_of_years


temporal_aggregation_var.trace_add("write", get_year_group)


def check_dateFields(*args):
    if date_options.get() == 1:
        date_options_msg.config(text="Date option ON")
        temporal_aggregation_menu.configure(state="normal")
    else:
        date_options_msg.config(text="Date option OFF")
        temporal_aggregation_menu.configure(state="disabled")


date_options.trace_add("write", check_dateFields)


def clear(e):
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")
    ngrams_options_list.clear()
    Ngrams_compute_var.set(0)
    ngrams_options_menu_var.set("Case sensitive (default)")
    ngrams_var.set(0)
    search_words_var.set("")
    viewer_options_list.clear()
    search_words_var.set("")
    (minus_K_words_var.set(0),)
    (plus_K_words_var.set(0),)
    Ngrams_search_var.set(0)
    csv_file_var.set("")
    ngrams_viewer_var.set(0)
    CoOcc_Viewer_var.set(0)
    # within_sentence_co_occurrence_search_var.set(0)
    viewer_options_menu_var.set("Case sensitive (default)")
    temporal_aggregation_var.set("year")
    activate_default_ngrams_options()
    activate_default_viewer_options()
    theme.tick_refresh(ngrams_options_menu)
    theme.tick_refresh(viewer_options_menu)
    activate_all_options()
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def activate_all_options():
    Ngrams_compute_checkbox.configure(state="normal")
    ngrams_menu.configure(state="disabled")
    ngrams_number_menu.configure(state="disabled")
    ngrams_options_menu.configure(state="disabled")
    Ngrams_search_checkbox.configure(state="normal")
    Ngrams_viewer_checkbox.configure(state="normal")
    CoOcc_viewer_checkbox.configure(state="normal")
    minus_K_words_entry.configure(state="disabled")
    plus_K_words_entry.configure(state="disabled")
    # within_sentence_co_occurrence_search_checkbox.configure(state='disabled')
    search_words_entry.configure(state="normal")
    date_options_checkbox.configure(state="normal")
    if "INPUT FILE" in GUI_util.IO_setup_var.get():
        input_label = "INPUT FILE"
    else:
        input_label = "INPUT DIR"
    if ngrams_viewer_var.get() and ("(Date: " not in GUI_util.IO_setup_var.get()):
        mb.showwarning(
            title="N-grams viewer",
            message="The N-grams viewer needs files with a date in their names.\n\nYour "
            + input_label
            + ' configuration has no date option (set it in the I/O setup: click "Setup INPUT/OUTPUT configuration").\n\nSelect another INPUT configuration, or use the co-occurrences viewer, which needs no dates.',
        )
        ngrams_viewer_var.set(0)

    if extra_GUIs_var.get():
        Ngrams_compute_checkbox.configure(state="disabled")
        Ngrams_search_checkbox.configure(state="disabled")
        Ngrams_viewer_checkbox.configure(state="disabled")
        CoOcc_viewer_checkbox.configure(state="disabled")
        search_words_entry.configure(state="disabled")
        minus_K_words_entry.configure(width=3, state="disabled")
        plus_K_words_entry.configure(width=3, state="disabled")

    elif Ngrams_compute_var.get():
        ngrams_menu.configure(state="normal")
        ngrams_number_menu.configure(state="normal")
        ngrams_options_menu.configure(state="normal")
        Ngrams_search_checkbox.configure(state="disabled")
        Ngrams_viewer_checkbox.configure(state="disabled")
        CoOcc_viewer_checkbox.configure(state="disabled")
        # within_sentence_co_occurrence_search_checkbox.configure(state='disabled')
        search_words_entry.configure(state="disabled")
        minus_K_words_entry.configure(width=3, state="disabled")
        plus_K_words_entry.configure(width=3, state="disabled")

    elif ngrams_viewer_var.get() or CoOcc_Viewer_var.get():
        Ngrams_viewer_checkbox.configure(state="normal")
        CoOcc_viewer_checkbox.configure(state="normal")
        # within_sentence_co_occurrence_search_checkbox.configure(state='normal')
        Ngrams_compute_checkbox.configure(state="disabled")
        Ngrams_search_checkbox.configure(state="disabled")
        search_words_entry.configure(state="normal")
        date_options_checkbox.configure(state="normal")
        viewer_options_menu.configure(state="normal")

    elif Ngrams_search_var.get():
        Ngrams_compute_checkbox.configure(state="disabled")
        viewer_options_menu.configure(state="normal")  # the csv search reads them too (run)
        minus_K_words_entry.configure(width=3, state="normal")
        plus_K_words_entry.configure(width=3, state="normal")
        Ngrams_compute_checkbox.configure(state="disabled")
        Ngrams_viewer_checkbox.configure(state="disabled")
        CoOcc_viewer_checkbox.configure(state="disabled")

    else:
        # search_words_entry.configure(state='disabled')
        date_options_checkbox.configure(state="disabled")
        viewer_options_menu.configure(state="disabled")


activate_all_options()

# open_GUI_search_button = tk.Button(window, width=GUI_IO_util.widget_width_short, text='Search words/collocations (multi-word expressions) (Open GUI)',command=lambda: run_script_util.run_script("file_search_byWord_main.py"))
# # place widget with hover-over info
# y_multiplier_integer = GUI_IO_util.placeWidget(window,GUI_IO_util.labels_x_coordinate, y_multiplier_integer,
#                                    open_GUI_search_button,
#                                    False, False, True, False, 90, GUI_IO_util.labels_x_coordinate,
#                                    "Click on the button to open the GUI")

videos_lookup = {"N grams Co Occurrences VIEWER": "https://www.youtube.com/watch?v=67YejULroIo"}
videos_options = "N grams Co Occurrences VIEWER"

TIPS_lookup = {
    "N-Grams (word & character)": "TIPS_NLP_Ngram (word & character).pdf",
    "Google Ngram Viewer": "TIPS_NLP_Ngram Google Ngram Viewer.pdf",
    "NLP Suite Ngram and Word Co-Occurrence Viewer": "TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf",
    "Style analysis": "TIPS_NLP_Style analysis.pdf",
    "English Language Benchmarks": "TIPS_NLP_English Language Benchmarks.pdf",
    "Things to do with words: Overall view": "TIPS_NLP_Things to do with words Overall view.pdf",
    "Excel smoothing data series": "TIPS_NLP_Excel smoothing data series.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Stopwords": "TIPS_NLP_Stopwords.pdf",
}
TIPS_options = (
    "N-Grams (word & character)",
    "Google Ngram Viewer",
    "NLP Suite Ngram and Word Co-Occurrence Viewer",
    "Style analysis",
    "English Language Benchmarks",
    "Things to do with words: Overall view",
    "Excel smoothing data series",
    "csv files - Problems & solutions",
    "Statistical measures",
    "Stopwords",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "NGrams_CoOccurrences")

readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
# +, Reset and Show right after their menu, not in columns spread to line up with other rows (1.6.58)
GUI_IO_util.keep_together(ngrams_options_menu_lb, ngrams_options_menu)
GUI_IO_util.keep_together(
    csv_file, minus_K_lb, minus_K_words_entry, plus_K_lb, plus_K_words_entry, gap=12, column_of=ngrams_menu
)

# only the ticked analysis's options show (1.6.58, the pilot's rule): the four ticks exclude one another
_ticks = (Ngrams_compute_var, Ngrams_search_var, ngrams_viewer_var, CoOcc_Viewer_var)
GUI_IO_util.show_when(
    Ngrams_compute_var.get,
    _ticks,
    ngrams_menu,
    ngrams_number_menu_lb,
    ngrams_number_menu,
    ngrams_options_menu_lb,
    ngrams_options_menu,
)
# the search words and their options serve the csv search and both VIEWERs
GUI_IO_util.show_when(
    lambda: Ngrams_search_var.get() or ngrams_viewer_var.get() or CoOcc_Viewer_var.get(),
    _ticks,
    search_words_lb,
    search_words_entry,
    viewer_menu_lb,
    viewer_options_menu,
)
GUI_IO_util.show_when(
    Ngrams_search_var.get,
    _ticks,
    csv_file,
    minus_K_lb,
    minus_K_words_entry,
    plus_K_lb,
    plus_K_words_entry,
)
GUI_IO_util.show_when(
    lambda: ngrams_viewer_var.get() or CoOcc_Viewer_var.get(),
    _ticks,
    date_options_checkbox,
    date_options_msg,
    temporal_aggregation_lb,
    temporal_aggregation_menu,
)

# the file fields have their own ↗ (1.6.58)
GUI_IO_util.hide(openInputFile_button)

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
