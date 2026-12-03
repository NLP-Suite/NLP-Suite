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
    minus_K_words_var = globals()["minus_K_words_var"].get()
    plus_K_words_var = globals()["plus_K_words_var"].get()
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
            "Warning",
            "This is a reminder that you are now running the N-grams searches with the csv input file\n\n"
            + csv_file_var
            + "\n\nPress Cancel then Esc to clear the csv file widget if you want to run the N-grams functions using the input file(s) displayed in the I/O configuration and try again.",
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
            title="Warning",
            message="There are no options selected.\n\nPlease, select one of the available options and try again.",
        )
        return
    if inputDir == "" and (ngrams_viewer_var == True or CoOcc_Viewer_var == True):
        mb.showwarning(
            title="Warning",
            message="You have selected to run the Viewer option but... this option requires a directory of txt files in input. Your configuration specifies a single txt file in input.\n\nPlease, select a directory in input or deselect the Viewer option and try again.",
        )
        return

    # COMPUTE Ngrams ______________________________________________________________________________

    if Ngrams_compute_var:
        print("N-grams options:", ngrams_options_list)
        # statistics_txt_util.compute_character_word_ngrams computes word N-grams only (its wordgram flag is unused)
        if ngrams_menu_var != "Word":
            mb.showwarning(
                title="Warning",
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
            mb.showwarning("Warning", "The selected option is not available yet.\n\nSorry!")
            if "Repetition" in str(ngrams_options_list):
                mb.showwarning(
                    "Warning", "Do check out the repetition finder algorithm in the CoNLL Table Analyzer GUI."
                )
            return

        if ngrams_word_var or bySentenceIndex_word_var:
            import statistics_txt_util

            if ngrams_word_var or bySentenceIndex_word_var:
                hapax_words = True  # set it temporarily to True since we default to compute it every time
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
                title="Warning",
                message="There are "
                + str(error_file_number)
                + " files out of "
                + str(total_file_number)
                + " processed in the selected input directory with errors in either the date format or the date position. \n\nThe selected date format is "
                + str(date_format_var)
                + " and the selected date position is "
                + str(date_position_var)
                + ".\n\nClick OK to open a csv file with a list of files with erroneous dates. Check carefully, both date format and date position. Any erroneous file will need to be fixed or removed from the input directory before processing. You may also simply need to select a different date format and/or date position.",
            )
            filesToOpen.append(error_output)
            if openOutputFiles == True:
                IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)
            return

        if (ngrams_viewer_var == True or CoOcc_Viewer_var == True) and (chartPackage == "No charts"):
            mb.showwarning(
                title="Warning",
                message="The checkbox to compute Excel charts is unticked. Since the VIEWER produces Excel charts as output, the script will abort.\n\nPlease, tick the checkbox to produce Excel charts and try again.",
            )
            return

        txtCounter = len(glob.glob1(inputDir, "*.txt"))
        if txtCounter == 0:
            mb.showwarning(
                title="Warning",
                message="There are no files with txt extension in the selected directory.\n\nPlease, select a different directory and try again.",
            )
            return

        if txtCounter == 1:
            mb.showwarning(
                title="Warning",
                message="There is only one file with txt extension in the selected directory. The script requires at least two files.\n\nPlease, select a different directory and try again.",
            )
            return

        if search_words != "" and ngrams_viewer_var == False and CoOcc_Viewer_var == False:
            mb.showwarning(
                title="Warning",
                message="You have entered the string '"
                + search_words
                + "' in the Search widget but you have not selected which Viewer you wish to use, N-gram or Co-Occurrence.\n\nPlease, select an option and try again.",
            )
            return

        if search_words == "" and (ngrams_viewer_var == True or CoOcc_Viewer_var == True):
            mb.showwarning(
                title="Warning",
                message="You have selected to run a VIEWER but you have not entered any search strings in the Search widget.\n\nPlease, enter search values  and try again.",
            )
            return

        if ngrams_viewer_var == 1 and len(search_words) > 0:
            if date_options == 0:
                mb.showwarning(
                    title="Warning",
                    message="No Date options selected. The N-Grams routine requires date metadata (i.e., date information embedded in the document filenames, e.g., The New York Times_12-18-1899).\n\nPlease, tick the Date options checkbox, enter the appropariate date options and try again.",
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

GUI_label = "Graphical User Interface (GUI) for N-Grams and Word Co-Occurrences"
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
extra_GUIs_checkbox = tk.Checkbutton(
    window,
    text="GUIs available for more analyses ",
    variable=extra_GUIs_var,
    onvalue=1,
    offvalue=0,
    command=lambda: activate_all_options(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, extra_GUIs_checkbox, True
)

extra_GUIs_menu_var.set("")
extra_GUIs_menu = tk.OptionMenu(
    window,
    extra_GUIs_menu_var,
    "Word searches",
    "Wordnet searches",
    "CoNLL table analyzer",
    "Corpus statistics",
    "Style analysis",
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
    extra_GUIs_menu.configure(state="disabled")
    if extra_GUIs_var.get():
        extra_GUIs_menu.configure(state="normal")
    else:
        return
    if extra_GUIs_var.get():
        if "CoNLL" in extra_GUIs_menu_var.get():
            run_script_util.run_script("CoNLL_table_analyzer_main.py")
        if "statistics" in extra_GUIs_menu_var.get():
            run_script_util.run_script("statistics_txt_main.py")
        if "Style" in extra_GUIs_menu_var.get():
            run_script_util.run_script("style_analysis_main.py")
        if "WordNet" in extra_GUIs_menu_var.get():
            run_script_util.run_script("semantic_aggregation_main.py")
        if "Word search" in extra_GUIs_menu_var.get():
            run_script_util.run_script("file_search_byWord_main.py")


extra_GUIs_menu_var.trace_add("write", open_GUI)

Ngrams_compute_var.set(0)
Ngrams_compute_checkbox = tk.Checkbutton(
    window,
    text="Compute N-grams",
    variable=Ngrams_compute_var,
    onvalue=1,
    offvalue=0,
    command=lambda: activate_all_options(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, Ngrams_compute_checkbox, True
)

ngrams_menu_var.set("Word")
# ngrams_menu_lb = tk.Label(window, text='N-grams type')
# y_multiplier_integer=GUI_IO_util.placeWidget(window,GUI_IO_util.style_ngrams_menu_pos,y_multiplier_integer,ngrams_menu_lb,True)
# "Character" was offered but never computed (word N-grams only); 'DEPREL','POSTAG' not available either
ngrams_menu = tk.OptionMenu(window, ngrams_menu_var, "Word")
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
    window, GUI_IO_util.labels_x_indented_coordinate, y_multiplier_integer, ngrams_number_menu_lb, True
)
ngrams_number_menu = tk.OptionMenu(window, ngrams_size, 1, 2, 3, 4, 5, 6)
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
    "Select the number of N-grams to be computed. 1-grams and hapax legomena (once-occurring words) are always computed automatically.",
)

ngrams_options_menu_lb = tk.Label(window, text="Options")
ngrams_options_menu_var.set("Case sensitive (default)")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.open_TIPS_x_coordinate, y_multiplier_integer, ngrams_options_menu_lb, True
)
ngrams_options_menu = tk.OptionMenu(
    window,
    ngrams_options_menu_var,
    "Case sensitive (default)",
    "Case insensitive",
    "Hapax legomena (once-occurring words)",
    "Hapax legomena (once-occurring unigrams)",
    "Lemmatize",
    "Normalize N-grams",
    "Exclude punctuation (word N-grams only)",
    "Exclude articles (word N-grams only)",
    "Exclude determiners (word N-grams only)",
    "Exclude ALL stopwords (word N-grams only)",
    "By sentence index",
    "Collocation statistics (PMI, log-likelihood, chi-squared, t-score)",
    "Repetition of words (last K words of a sentence/first N words of next sentence)",
    "Repetition of words across sentences (special ngrams)",
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_TIPS_x_coordinate + 70,
    y_multiplier_integer,
    ngrams_options_menu,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "Select the N-grams option; hit + button to add multiple options; Reset to start fresh; Show to display current selection.\nThe case-sensitive option will display the sum of all different cases and the individual cases (e.g., It is, it Is, It Is).",
)


add_ngrams_button = tk.Button(
    window,
    text="+",
    width=GUI_IO_util.add_button_width,
    height=1,
    state="disabled",
    command=lambda: activate_Ngrams_compute_var(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.style_add_ngrams_button_pos, y_multiplier_integer, add_ngrams_button, True
)

reset_ngrams_button = tk.Button(
    window,
    text="Reset ",
    width=GUI_IO_util.reset_button_width,
    height=1,
    state="disabled",
    command=lambda: reset_ngrams_options_list(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.style_reset_ngrams_button_pos, y_multiplier_integer, reset_ngrams_button, True
)

show_ngrams_button = tk.Button(
    window,
    text="Show",
    width=GUI_IO_util.show_button_width,
    height=1,
    state="disabled",
    command=lambda: show_ngrams_options_list(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.style_show_ngrams_button_pos, y_multiplier_integer, show_ngrams_button
)


def reset_ngrams_options_list():
    Ngrams_compute_var.set(0)
    ngrams_options_menu_var.set("")
    ngrams_options_list.clear()
    ngrams_options_menu_var.set("")
    ngrams_options_menu_var.set("Case sensitive (default)")
    ngrams_options_menu.configure(state="normal")


def show_ngrams_options_list():
    if len(ngrams_options_list) == 0:
        mb.showwarning(title="Warning", message="There are no currently selected N-grams options.")
    else:
        mb.showwarning(
            title="Warning",
            message="The currently selected N-grams options are:\n\n"
            + ",\n".join(ngrams_options_list)
            + "\n\nPlease, press the RESET button (or ESCape) to start fresh.",
        )


def activate_Ngrams_compute_var():
    # Disable the + after clicking on it and enable the class menu
    add_ngrams_button.configure(state="disabled")
    ngrams_options_menu.configure(state="normal")


def activate_ngrams_options(*args):
    if ngrams_options_menu_var.get() != "":
        if (ngrams_options_menu_var.get() == "Case insensitive") and (
            "Case sensitive (default)" in str(ngrams_options_list)
        ):
            ngrams_options_list.remove("Case sensitive (default)")
        elif (ngrams_options_menu_var.get() == "Case sensitive (default)") and (
            "Case insensitive" in str(ngrams_options_list)
        ):
            ngrams_options_list.remove("Case insensitive")
        ngrams_options_list.append(ngrams_options_menu_var.get())
        ngrams_options_menu.configure(state="disabled")
        add_ngrams_button.configure(state="normal")
        reset_ngrams_button.configure(state="normal")
        show_ngrams_button.configure(state="normal")
    else:
        add_ngrams_button.configure(state="disabled")
        reset_ngrams_button.configure(state="disabled")
        show_ngrams_button.configure(state="disabled")
        ngrams_options_menu.configure(state="normal")


ngrams_options_menu_var.trace_add("write", activate_ngrams_options)

activate_ngrams_options()


def activate_default_ngrams_options(*args):
    ngrams_options_list.clear()
    if "Case sensitive (default)" not in ngrams_options_list:
        ngrams_options_list.append("Case sensitive (default)")
    ngrams_options_list.append("Search within sentence (default)")
    ngrams_options_list.append("Exact match (default)")


activate_default_ngrams_options()


search_words_var.set("")
search_words_lb = tk.Label(window, text="Search word(s)")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, search_words_lb, True
)
search_words_entry = tk.Entry(window, textvariable=search_words_var)
search_words_entry.configure(width=GUI_IO_util.widget_width_long)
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
    window, GUI_IO_util.labels_x_indented_coordinate, y_multiplier_integer, viewer_menu_lb, True
)
viewer_options_menu = tk.OptionMenu(
    window,
    viewer_options_menu_var,
    "Case sensitive (default)",
    "Case insensitive",
    "Lemmatize",
    "Exact match (default)",
    "Partial match",
    "Search within sentence (default)",
    "Search within document",
    "Normalize results",
    "Scale results",
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.NGrams_Co_occurrences_Viewer_viewer_options_menu_pos,
    y_multiplier_integer,
    viewer_options_menu,
    True,
)

add_viewer_button = tk.Button(
    window,
    text="+",
    width=GUI_IO_util.add_button_width,
    height=1,
    state="disabled",
    command=lambda: activate_viewer_var(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.style_add_ngrams_button_pos, y_multiplier_integer, add_viewer_button, True
)

reset_viewer_button = tk.Button(
    window,
    text="Reset ",
    width=GUI_IO_util.reset_button_width,
    height=1,
    state="disabled",
    command=lambda: reset_viewer_options_list(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.style_reset_ngrams_button_pos, y_multiplier_integer, reset_viewer_button, True
)

show_viewer_button = tk.Button(
    window,
    text="Show",
    width=GUI_IO_util.show_button_width,
    height=1,
    state="disabled",
    command=lambda: show_viewer_options_list(),
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.style_show_ngrams_button_pos, y_multiplier_integer, show_viewer_button, False
)


def reset_viewer_options_list():
    viewer_options_list.clear()
    activate_default_viewer_options()
    viewer_options_menu.configure(state="normal")


def show_viewer_options_list():
    if len(viewer_options_list) == 0:
        mb.showwarning(title="Warning", message="There are no currently selected VIEWER options.")
    else:
        mb.showwarning(
            title="Warning",
            message="The currently selected VIEWER options are:\n\n  "
            + "\n  ".join(viewer_options_list)
            + "\n\nPlease, press the RESET button (or ESCape) to start fresh.",
        )


def activate_viewer_var():
    # Disable the + after clicking on it and enable the menu
    add_viewer_button.configure(state="disabled")
    viewer_options_menu.configure(state="normal")
    # activate_viewer_options()


def activate_viewer_options(*args):
    if viewer_options_menu_var.get() != "":
        if "Normalize" in viewer_options_menu_var.get() or "Scale" in viewer_options_menu_var.get():
            mb.showwarning(title="Warning", message="The option is not available yet.\n\nSorry!")
            return
        # remove the case option, when a different one is selected
        if "Search within document" in viewer_options_menu_var.get() and "Search within sentence (default)" in str(
            viewer_options_list
        ):
            viewer_options_list.remove("Search within sentence (default)")
        if "Search within sentence (default)" in viewer_options_menu_var.get() and "Search within document" in str(
            viewer_options_list
        ):
            viewer_options_list.remove("Search within document")
        if "insensitive" in viewer_options_menu_var.get() and "sensitive" in str(viewer_options_list):
            viewer_options_list.remove("Case sensitive (default)")
        if "sensitive" in viewer_options_menu_var.get() and "insensitive" in str(viewer_options_list):
            viewer_options_list.remove("Case insensitive")
        if "Partial match" in viewer_options_menu_var.get() and "Exact match" in str(viewer_options_list):
            viewer_options_list.remove("Exact match (default)")
        if "Exact match (default)" in viewer_options_menu_var.get() and "Partial match" in str(viewer_options_list):
            viewer_options_list.remove("Partial match")
        if viewer_options_menu_var.get() not in viewer_options_list:
            viewer_options_list.append(viewer_options_menu_var.get())
        viewer_options_menu.configure(state="disabled")
        add_viewer_button.configure(state="normal")
        reset_viewer_button.configure(state="normal")
        show_viewer_button.configure(state="normal")
    else:
        add_viewer_button.configure(state="disabled")
        reset_viewer_button.configure(state="disabled")
        show_viewer_button.configure(state="disabled")
        viewer_options_menu.configure(state="normal")


viewer_options_menu_var.trace_add("write", activate_viewer_options)

activate_viewer_options()


def activate_default_viewer_options(*args):
    viewer_options_list.clear()
    if "Case sensitive (default)" not in viewer_options_list:
        viewer_options_list.append("Case sensitive (default)")
    viewer_options_list.append("Search within sentence (default)")
    viewer_options_list.append("Exact match (default)")
    viewer_options_menu_var.set("Case sensitive (default)")


activate_default_viewer_options()

Ngrams_search_var.set(0)
Ngrams_search_checkbox = tk.Checkbutton(
    window,
    text="Search N-grams csv file",
    variable=Ngrams_search_var,
    onvalue=1,
    offvalue=0,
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
    extra_GUIs_checkbox.configure(state="disabled")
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
                title="Warning",
                message="The selected input csv file is empty.\n\nPlease, select a different file and try again.",
            )
            filePath = ""
        else:
            csv_file_var.set(filePath)
            # display_csv_file_options()
    return filePath


# setup a button to open Windows Explorer on the selected input directory
openInputFile_button = tk.Button(
    window,
    width=GUI_IO_util.open_file_directory_button_width,
    text="",
    command=lambda: IO_files_util.openFile(window, csv_file_var.get()),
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

csv_file = tk.Entry(window, width=GUI_IO_util.widget_width_long, textvariable=csv_file_var)
csv_file.config(state="disabled")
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
minus_K_words_entry = tk.Entry(window, textvariable=minus_K_words_var)  # extract_sentences_search_words_var)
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
plus_K_words_entry = tk.Entry(
    window, textvariable=(GUI_IO_util.style_show_ngrams_button_pos) + 115
)  # extract_sentences_search_words_var)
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
Ngrams_viewer_checkbox = tk.Checkbutton(
    window,
    text="N-grams VIEWER",
    variable=ngrams_viewer_var,
    onvalue=1,
    offvalue=0,
    command=lambda: activate_all_options(),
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
)
# Hidden until it works again: RUN only answered "temporarily disconnected". It keeps
# its place in the layout, so the widgets around it do not move.
_forget = {"grid": "grid_remove", "place": "place_forget", "pack": "pack_forget"}.get(
    Ngrams_viewer_checkbox.winfo_manager()
)
if _forget:
    getattr(Ngrams_viewer_checkbox, _forget)()

CoOcc_Viewer_var.set(0)
CoOcc_viewer_checkbox = tk.Checkbutton(
    window,
    text="Co-Occurrences VIEWER",
    variable=CoOcc_Viewer_var,
    onvalue=1,
    offvalue=0,
    command=lambda: activate_all_options(),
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
# within_sentence_co_occurrence_search_checkbox = tk.Checkbutton(window, text='Co-Occurrence within sentence (Default: within document)', variable=within_sentence_co_occurrence_search_var, onvalue=1, offvalue=0, command=lambda: activate_all_options())
# # # place widget with hover-over info
# y_multiplier_integer = GUI_IO_util.placeWidget(window,GUI_IO_util.open_reminders_x_coordinate, y_multiplier_integer,
#                                    within_sentence_co_occurrence_search_checkbox,
#                                    False, False, True, False, 90, GUI_IO_util.open_TIPS_x_coordinate,
#                                    "Tick the checkbox to search co-occurring words within sentence (default: within document only)\nThe option applies to Co-Occurrences VIEWER only")


def date_processing():
    if CoOcc_Viewer_var.get() and date_options.get():
        mb.showwarning(
            title="Warning",
            message="The current implementation of the Co-Occurrences Viewer does not process date information",
        )
        date_options.set(0)


date_options.set(0)
date_options_checkbox = tk.Checkbutton(
    window, text="Date options", variable=date_options, onvalue=1, offvalue=0, command=lambda: date_processing()
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.labels_x_indented_indented_coordinate, y_multiplier_integer, date_options_checkbox, True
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

temporal_aggregation_menu = tk.OptionMenu(
    window, temporal_aggregation_var, "group of years", "year", "quarter", "month"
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
                title="Warning",
                message="You must enter an integer value. The value " + str(result[0]) + " is not an integer.",
            )
            get_year_group()
        return number_of_years


temporal_aggregation_var.trace_add("write", get_year_group)


def check_dateFields(*args):
    if date_options.get() == 1:
        date_options_msg.config(text="Date option ON")
        temporal_aggregation_menu.config(state="normal")
    else:
        date_options_msg.config(text="Date option OFF")
        temporal_aggregation_menu.config(state="disabled")


date_options.trace_add("write", check_dateFields)


def clear(e):
    extra_GUIs_checkbox.configure(state="normal")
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
    activate_all_options()
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def activate_all_options():
    extra_GUIs_checkbox.configure(state="normal")
    extra_GUIs_menu.configure(state="disabled")
    Ngrams_compute_checkbox.configure(state="normal")
    ngrams_menu.configure(state="disabled")
    ngrams_number_menu.configure(state="disabled")
    ngrams_options_menu.configure(state="disabled")
    Ngrams_search_checkbox.configure(state="normal")
    Ngrams_viewer_checkbox.configure(state="normal")
    CoOcc_viewer_checkbox.configure(state="normal")
    minus_K_words_entry.configure(state="disabled")
    plus_K_words_entry.configure(state="disabled")
    add_viewer_button.configure(state="disabled")
    reset_viewer_button.configure(state="disabled")
    show_viewer_button.configure(state="disabled")
    # within_sentence_co_occurrence_search_checkbox.configure(state='disabled')
    search_words_entry.configure(state="normal")
    date_options_checkbox.config(state="normal")
    if "INPUT FILE" in GUI_util.IO_setup_var.get():
        input_label = "INPUT FILE"
    else:
        input_label = "INPUT DIR"
    if ngrams_viewer_var.get() and ("(Date: " not in GUI_util.IO_setup_var.get()):
        mb.showwarning(
            title="Warning",
            message="The N-grams VIEWER option requires file(s) with a date embedded in the filename.\n\nYour current "
            + input_label
            + ' selection does not show the Date option (THE DATE OPTION IS SET IN THE I/O SETUP GUI; CLICK THE "Setup INPUT/OUTPUT configuration" BUTTON TO OPEN THE GUI).\n\nPlease, select a different Input configuration or run the Co-Occurrences VIEWER option instead that does not require a date embedded in filenames.',
        )
        ngrams_viewer_var.set(0)

    if extra_GUIs_var.get():
        extra_GUIs_menu.configure(state="normal")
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
        extra_GUIs_checkbox.configure(state="disabled")
        extra_GUIs_menu.configure(state="disabled")
        Ngrams_search_checkbox.configure(state="disabled")
        Ngrams_viewer_checkbox.configure(state="disabled")
        CoOcc_viewer_checkbox.configure(state="disabled")
        # within_sentence_co_occurrence_search_checkbox.configure(state='disabled')
        search_words_entry.configure(state="disabled")
        minus_K_words_entry.configure(width=3, state="disabled")
        plus_K_words_entry.configure(width=3, state="disabled")

    elif ngrams_viewer_var.get() or CoOcc_Viewer_var.get():
        extra_GUIs_checkbox.configure(state="disabled")
        extra_GUIs_menu.configure(state="disabled")
        Ngrams_viewer_checkbox.configure(state="normal")
        CoOcc_viewer_checkbox.configure(state="normal")
        add_viewer_button.configure(state="normal")
        reset_viewer_button.configure(state="normal")
        show_viewer_button.configure(state="normal")
        # within_sentence_co_occurrence_search_checkbox.configure(state='normal')
        Ngrams_compute_checkbox.configure(state="disabled")
        Ngrams_search_checkbox.configure(state="disabled")
        search_words_entry.configure(state="normal")
        date_options_checkbox.config(state="normal")
        viewer_options_menu.config(state="normal")

    elif Ngrams_search_var.get():
        extra_GUIs_checkbox.configure(state="disabled")
        extra_GUIs_menu.configure(state="disabled")
        Ngrams_compute_checkbox.configure(state="disabled")
        minus_K_words_entry.configure(width=3, state="normal")
        plus_K_words_entry.configure(width=3, state="normal")
        Ngrams_compute_checkbox.configure(state="disabled")
        Ngrams_viewer_checkbox.configure(state="disabled")
        CoOcc_viewer_checkbox.configure(state="disabled")

    else:
        # search_words_entry.configure(state='disabled')
        date_options_checkbox.config(state="disabled")
        viewer_options_menu.config(state="disabled")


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


# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.
def help_buttons(window, help_button_x_coordinate, y_multiplier_integer):
    if not IO_setup_display_brief:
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
        "Please, tick the checkbox if you wish to compute N-grams.\n\nN-grams are computed for words (character N-grams are not available).\n\nN-grams frequencies are exported by document and by corpus in all case-sensitive variations (e.g., It is necessary, it Is necessary, It is Necessary,...).\n\nIn INPUT the script expects a single txt file or a directory containing a set of txt files.\n\nIn OUTPUT, the script generates a set of csv files each containing word N-grams between 1 and 3.\n\nWhen N-grams are computed by sentence index, the sentence displayed in output is always the first occurring sentence.",
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        "Please, use the dropdown menu to select different options for N-grams. Clisk the + button to select more options; the Reset button to start fresh; the Show button to visualize the options already selected.\n\nIn INPUT the script expects a single txt file or a directory containing a set of txt files.\n\nIn OUTPUT, the script generates the following three files:\n  1. csv file of frequencies of the twenty most frequent words;\n  2. csv file of the following statistics for each column in the previous csv file and for each document in the corpus: Count, Mean, Mode, Median, Standard deviation, Minimum, Maximum, Skewness, Kurtosis, 25% quantile, 50% quantile; 75% quantile;\n  3. Excel line chart of the number of sentences and words for each document.",
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        "Please, enter the comma-separated list of single words or collocations (multi-word expressions) (i.e., sets of words such as coming out, beautiful sunny day) for which you want to know N-Grams/Co-occurrences statistics (e.g., woman, man, job). Leave blank if you do not want NGrams data. Both NGrams and co-occurrences words can be entered.",
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        'Please, use the dropdown menu to select various options that can be applied to the VIEWER. Multiple criteria can be seleced by clicking on the + button. Currently selected criteria can be displayed by clicking on the Show button.\n\nYou can make your searches CASE SENSITIVE.\n\nYou can NORMALIZE results. Only works for N-Grams. Formula: search word frequency / total number of all words e.g: word "nurse" occurs once in year 1892, and year 1892 has a total of 1000 words. Then the normalized frequency will be 1/1000.\n\nYou can SCALE results. Only works for N-Grams. It applies the min-max normalization to frequency of search words. After the min-max normalization is done, each column of data (i.e., each search word) will fall in the same range.\n\nYou can LEMMATIZE words for your searches (e.g., be instead of being, is, was). The routine relies on Stanza for lemmatizing words. WHEN LEMMATIZING THE INPUT TEXT, SEARCH WORDS WILL ALSO BE LEMMATIZED.\n\nFinally, you can select to display minimal information or full information.',
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        'Please, tick the checkbox if you wish to search the output csv files created by the "Compute N-grams" algorithms.\n\nYou will be prompted to select the type of csv file to be used for the search (bigram, trigram,...)',
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        "Please, tick the Ngram VIEWER checkbox if you wish to run the Ngram Viewer script."
        "\n\nTick the Co-Occurrence VIEWER checkbox if you wish to run the Co-Occurrence Viewer script."
        "\n\nYou can run both Viewers at the same time."
        "\n\nThe NGrams part of the algorithm requires date metadata, i.e., a date embedded in the filename (e.g., The New York Time_2-18-1872). "
        '\n\nYOU CAN SETUP DATES EMBEDDED IN FILENAMES BY CLICKING THE "Setup INPUT/OUTPUT configuration" WIDGET AT THE TOP OF THIS GUI AND THEN TICKING THE CHECKBOXES "Filename embeds multiple items" AND "Filename embeds date" WHEN THE NLP_setup_IO_main GUI OPENS.'
        "\n\nFor both viewers, results will be visualized in Excel line plots."
        "\n\nFor N-grams the routine will display the FREQUENCY OF NGRAMS (WORDS), NOT the frequency of documents where searched word(s) appear."
        "For Word Co-Occurrences the routine will display the FREQUENCY OF SENTENCES or DOCUMENTS where searched word(s) appear, depending upon the selected search option (within sentence or within document).",
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        "Please, tick the checkbox if the filenames embed a date (e.g., The New York Times_12-19-1899). The DATE OPTIONS are required for N-grams; optional for word co-occurrences. "
        'YOU CAN SETUP DATES EMBEDDED IN FILENAMES BY CLICKING THE "Setup INPUT/OUTPUT configuration" WIDGET AT THE TOP OF THIS GUI AND THEN TICKING THE CHECKBOXS "Filename embeds multiple items" AND "Filename embeds date" WHEN THE NLP_setup_IO_main GUI OPENS.'
        "\n\nPlease, using the dropdown menu, select the level of temporal aggregation you want to apply to your documents: group of years, year, quarter, month."
        "\n\nFor both viewers, results will be visualized in Excel line plots."
        "\n\nFor N-grams the routine will display the FREQUENCY OF NGRAMS (WORDS), NOT the frequency of documents where searched word(s) appear. "
        "For Word Co-Occurrences the routine will display the FREQUENCY OF DOCUMENTS where searched word(s) appear.",
    )
    # y_multiplier_integer = GUI_IO_util.place_help_button(window,help_button_x_coordinate,y_multiplier_integer,"NLP Suite Help",
    #     'Please, click on the button to open the GUI where you can compute N-grams.')
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_openOutputFiles
    )
    return y_multiplier_integer - 1


y_multiplier_integer = help_buttons(window, GUI_IO_util.help_button_x_coordinate, 0)

# change the value of the readMe_message
readMe_message = """
The NGrams_CoOccurrences script allows searches for Ngrams or word co-occurrences, i.e., key words (e.g., “nursery school” (a 2-gram or bigram), “kindergarten” (a 1-gram or unigram) and “child care” (another bigram) that occur in a set of documents.
\n\nThe NGrams VIEWER is not available for now (the Co-Occurrences VIEWER is). It requires date metadata, i.e., a date embedded in the filename (e.g., The New York Time_2-18-1872). It computes the number of words that appear in documents within a selected time period (e.g., month, year). It works similarly to Google Ngram Viewer except this routine works on documents supplied by the user rather than on the millions of Google books (see https://books.google.com/ngrams/info).
'\n\nYOU CAN SETUP DATES EMBEDDED IN FILENAMES BY CLICKING THE "Setup INPUT/OUTPUT configuration" WIDGET AT THE TOP OF THIS GUI AND THEN TICKING THE CHECKBOXS "Filename embeds multiple items" AND "Filename embeds date" WHEN THE NLP_setup_IO_main GUI OPENS.'
\n\nThe routine relies on Stanza for lemmatizing words.
\n\n   For NGRAMS, the routine will display the FREQUENCY OF NGRAMS (WORDS), NOT the FREQUENCY OF SENTENCES or DOCUMENTS where searched word(s) appear.
\n\n   For CO-OCCURRING words, the routine will display the FREQUENCY OF SENTENCECS OR DOCUMENTS where searched word(s) appear together in the same sentence or document, depending upon the selected search option (within sentence or within document).'
\n\nNGRAMS and CO-OCCURRING words DO NOT MAKE MUCH SENSE WITH A SINGLE FILE!
"""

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
