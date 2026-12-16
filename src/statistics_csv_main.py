import sys

import GUI_util
import IO_libraries_util

if IO_libraries_util.install_all_Python_packages(GUI_util.window, "Statistics_csv", ["tkinter"]) == False:
    sys.exit(0)

import os
import tkinter as tk
import tkinter.filedialog
import tkinter.messagebox as mb

import GUI_IO_util
import GUI_theme_util as theme
import IO_csv_util
import IO_files_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import statistics_statistical_tests_util
    import statistics_csv_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    all_csv_stats = all_csv_stats_var.get()
    csv_field_freq = csv_field_freq_var.get()
    csv_list = globals()["csv_list"]
    hover_over_list = globals()["hover_over_list"]
    groupBy_list = globals()["groupBy_list"]
    script_to_run = globals()["script_to_run"]
    stat_test = stat_test_var.get()
    stat_test_option = stat_test_menu_var.get()
    stat_value_col = stat_value_col_var.get()
    stat_group_col = stat_group_col_var.get()
    stat_word_col = stat_word_col_var.get()
    stat_freq_col1 = stat_freq_col1_var.get()
    stat_freq_col2 = stat_freq_col2_var.get()
    stat_corpus_col = stat_corpus_col_var.get()

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []

    window = GUI_util.window

    # if inputDir=='' and corpus_stats:
    #     mb.showwarning(title='Input error', message='The selected option - ' + script_to_run + ' - requires a directory in input.\n\nPlease, select a directory and try again.')
    #     return

    if inputFilename != "" and (all_csv_stats or csv_field_freq):
        if inputFilename[-4:] != ".csv":
            mb.showwarning(
                title="Input error",
                message="The selected option - "
                + script_to_run
                + " - requires an input file of type csv.\n\nPlease, select a csv input file and try again.",
            )
            return

    if all_csv_stats or csv_field_freq:
        if IO_libraries_util.check_inputPythonJavaProgramFile("statistics_csv_util.py") == False:
            return
        if csv_field_freq and len(csv_list) == 0:
            mb.showwarning(
                title="Warning",
                message="You have selected to compute the frequency of a csv file field but no field has been selected.\n\nPlease, select a csv file field and try again.",
            )
            return

    if all_csv_stats:
        # tempOutputFiles=statistics_csv_util.compute_csv_column_statistics(window,inputFilename,outputDir,
        #                         groupBy_list, [], '', chartPackage, dataTransformation)

        outputFiles = statistics_csv_util.compute_csv_column_statistics_NoGroupBy(
            window, inputFilename, outputDir, openOutputFiles, chartPackage, dataTransformation
        )
        if outputFiles:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    if csv_field_freq:
        if len(csv_list) == 0:
            mb.showwarning(
                title="Warning",
                message="You have selected to compute the frequency of a csv file field but no field has been selected.\n\nPlease, select a csv file field and try again.",
            )
            return
        chart_title = ""
        # csv_list=['Document','Date']
        outputFiles = statistics_csv_util.compute_csv_column_frequencies(
            window,
            inputFilename,
            None,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            csv_list,
            hover_over_list,
            groupBy_list,
            False,
            chart_title=chart_title,
            fileNameType="csv",
            chartType="line",
            pivot=False,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # --- Statistical hypothesis tests ---
    if stat_test:
        csv_file = input_csv_file_var.get() if input_csv_file_var.get() else inputFilename
        if csv_file == "" or not csv_file.endswith(".csv"):
            mb.showwarning(
                title="Input error",
                message="Statistical hypothesis tests require a csv file in input.\n\nPlease, select a csv input file and try again.",
            )
        else:
            run_mw_kw = stat_test_option in ("*", "Mann-Whitney U / Kruskal-Wallis")
            run_ll = stat_test_option in ("*", "Log-likelihood (corpus comparison)")
            run_chi = stat_test_option == "Chi-square (independence)"
            run_crosstab = stat_test_option == "Cross-tabulation (contingency table)"
            run_corr = stat_test_option == "Correlation (Spearman / Kendall)"
            run_mk = stat_test_option == "Mann-Kendall (temporal trend)"
            run_cp = stat_test_option == "Change-point detection (temporal)"
            run_perm = stat_test_option == "Permutation test (two groups)"
            run_bf = stat_test_option == "Bayes factor (two groups)"
            run_ari = stat_test_option == "Adjusted Rand index (clustering agreement)"
            run_sil = stat_test_option == "Silhouette (cluster cohesion)"
            run_kappa = stat_test_option == "Inter-annotator agreement (Cohen's / Fleiss' kappa)"

            if run_mw_kw:
                if stat_value_col == "" or stat_group_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="Mann-Whitney / Kruskal-Wallis requires a numeric value column and a group column.\n\nPlease, select both fields and try again.",
                    )
                else:
                    import pandas as _pd

                    _df = _pd.read_csv(csv_file, encoding="utf-8", on_bad_lines="skip")
                    n_groups = _df[stat_group_col].nunique() if stat_group_col in _df.columns else 0
                    if n_groups >= 3:
                        outputFiles = statistics_statistical_tests_util.run_kruskal_wallis_test(
                            csv_file, outputDir, stat_value_col, stat_group_col, chartPackage, dataTransformation
                        )
                    else:
                        outputFiles = statistics_statistical_tests_util.run_mann_whitney_test(
                            csv_file, outputDir, stat_value_col, stat_group_col, chartPackage, dataTransformation
                        )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_ll:
                if stat_word_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="Log-likelihood requires at least a word column and either two frequency columns or a corpus identifier column.\n\nPlease, select the required fields and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_log_likelihood_test(
                        csv_file,
                        outputDir,
                        stat_word_col,
                        stat_freq_col1 if stat_freq_col1 != "" else None,
                        stat_freq_col2 if stat_freq_col2 != "" else None,
                        stat_corpus_col if stat_corpus_col != "" else None,
                        chartPackage,
                        dataTransformation,
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_chi:
                if stat_value_col == "" or stat_group_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="The Chi-square test of independence requires two categorical columns.\n\nPlease, select the Value column (variable A) and the Group column (variable B) and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_chi_square_test(
                        csv_file, outputDir, stat_value_col, stat_group_col, chartPackage, dataTransformation
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_crosstab:
                if stat_value_col == "" or stat_group_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="Cross-tabulation requires two categorical columns.\n\nPlease, select the Value column (variable A = rows) and the Group column (variable B = columns) and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_crosstab(
                        csv_file, outputDir, stat_value_col, stat_group_col, chartPackage, dataTransformation
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_corr:
                if stat_value_col == "" or stat_group_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="The correlation test requires two numeric columns.\n\nPlease, select the Value column (Y) and the Group column (X) and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_correlation_test(
                        csv_file,
                        outputDir,
                        stat_group_col,
                        stat_value_col,
                        "spearman",
                        chartPackage,
                        dataTransformation,
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_mk:
                if stat_value_col == "" or stat_group_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="The Mann-Kendall trend test requires a numeric Value column and a date/time Group column.\n\nPlease, select the Value column (numeric series) and the Group column (date/time) and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_mann_kendall_trend_test(
                        csv_file, outputDir, stat_group_col, stat_value_col, chartPackage, dataTransformation
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_cp:
                if stat_value_col == "" or stat_group_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="Change-point detection requires a numeric Value column and a date/time (or ordered) Group column.\n\nPlease, select the Value column (numeric series) and the Group column (date/time) and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_change_point_test(
                        csv_file, outputDir, stat_group_col, stat_value_col, chartPackage, dataTransformation
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_perm:
                if stat_value_col == "" or stat_group_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="The permutation test requires a numeric Value column and a 2-group Group column.\n\nPlease, select the Value column (numeric) and the Group column (category) and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_permutation_test(
                        csv_file, outputDir, stat_value_col, stat_group_col, 10000, chartPackage, dataTransformation
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_kappa:
                # every selected column is treated as one annotator's/tool's labels;
                # 2 columns -> Cohen's kappa, 3+ -> Fleiss' kappa
                rater_cols = [
                    c
                    for c in [
                        stat_value_col,
                        stat_group_col,
                        stat_word_col,
                        stat_freq_col1,
                        stat_freq_col2,
                        stat_corpus_col,
                    ]
                    if c != ""
                ]
                if len(rater_cols) < 2:
                    mb.showwarning(
                        title="Missing fields",
                        message="Inter-annotator agreement requires at least 2 annotator/tool columns.\n\n"
                        "Select one column per annotator, e.g., Value column = Stanza tags, Group column = spaCy tags. "
                        "Add more columns (Word / Freq / Corpus selectors) for 3+ annotators (Fleiss' kappa).\n\n"
                        "Please, select the columns and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_kappa_test(
                        csv_file, outputDir, rater_cols, chartPackage, dataTransformation
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_bf:
                if stat_value_col == "" or stat_group_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="The Bayes factor requires a numeric Value column and a 2-group Group column.\n\nPlease, select the Value column (numeric) and the Group column (category) and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_bayes_factor_test(
                        csv_file, outputDir, stat_value_col, stat_group_col, chartPackage, dataTransformation
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_ari:
                if stat_value_col == "" or stat_group_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="The Adjusted Rand index requires two label/cluster columns.\n\nPlease, select the Value column (labeling A) and the Group column (labeling B) and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_adjusted_rand_test(
                        csv_file, outputDir, stat_value_col, stat_group_col, chartPackage, dataTransformation
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

            if run_sil:
                if stat_group_col == "":
                    mb.showwarning(
                        title="Missing fields",
                        message="Silhouette requires the Group column as the cluster labels.\n\nAll numeric columns are used as features. Please, select the Group column (cluster labels) and try again.",
                    )
                else:
                    outputFiles = statistics_statistical_tests_util.run_silhouette_test(
                        csv_file, outputDir, stat_group_col, None, chartPackage, dataTransformation
                    )
                    if outputFiles:
                        filesToOpen.extend(outputFiles)

    if openOutputFiles:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
# def run(inputFilename,inputDir,outputDir, dictionary_var, annotator_dictionary, DBpedia_var, annotator_extractor, openOutputFiles):
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=560,  # height at brief display
    GUI_height_full=640,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Statistics for csv Files"
config_filename = "NLP_default_IO_config.csv"
# ...but honour an I/O config handed over by a launching GUI (--config), e.g. DB_SQL passing on the config
# its query result was produced under. The config -- NOT the live vars -- is what the INPUT/OUTPUT box is
# rendered from, so without this we would DISPLAY the default config while working on the handed-over file.
# The seed is required: GUI_bottom() forces the default whenever config_filename_selected_config is still
# empty, which it ALWAYS is in a fresh process, silently discarding whatever we were passed.
if "--config" in sys.argv:
    try:
        _handover_config = sys.argv[sys.argv.index("--config") + 1]
        if _handover_config:
            config_filename = _handover_config
            GUI_util.config_filename_selected_config.set(config_filename)
    except (IndexError, ValueError):
        pass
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
config_input_output_numeric_options = [3, 0, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
# config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
# config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
inputDir = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

n_grams_list = []
csv_list = []
hover_over_list = []
groupBy_list = []

all_csv_stats_var = tk.IntVar()
csv_field_freq_var = tk.IntVar()
csv_field_var = tk.StringVar()

# CSV file display row ─────────────────────────────────────────────────────────
input_csv_file_var = tk.StringVar()


def get_input_csv_file(window_ref, title, fileType):
    # Offer the csv files discovered for the current corpus (newest first) with a Browse fallback,
    # instead of dumping the user in the src folder (IO_files_util.pick_corpus_csv).
    filePath = IO_files_util.pick_corpus_csv(window_ref, input_csv_file_var.get(), title, fileType)
    if len(filePath) > 0:
        nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(filePath, "utf-8")
        if nRecords == 0:
            mb.showwarning(
                title="Warning",
                message="The selected input csv file is empty.\n\nPlease, select a different file and try again.",
            )
            filePath = ""
        else:
            input_csv_file_var.set(filePath)
            # Mirror the selection into the standard GUI input file. The RUN button is gated on
            # GUI_util.inputFilename (config option [3,0,0,1] expects a csv FILE); the custom button
            # alone left it empty, so RUN stayed disabled. Clearing input_main_dir_path is required
            # too: activateRunButton disables RUN when an input dir is set but none is expected.
            GUI_util.inputFilename.set(filePath)
            GUI_util.input_main_dir_path.set("")
            changed_filename()
            refresh_run_button()
    return filePath


def refresh_run_button():
    # Re-evaluate the RUN button after selecting the input csv via the custom button.
    # The input file is validated live by GUI_util.check_fileName; the output directory is still
    # required, so flag it as missing when unset (keeps RUN disabled instead of failing at run time).
    out_dir = GUI_util.output_dir_path.get()
    missing = "" if out_dir != "" else "Output files directory\n"
    cfg = GUI_util.config_filename_selected_config.get() or config_filename
    try:
        GUI_util.activateRunButton(cfg, IO_setup_display_brief, scriptName, missing, True)
    except Exception as e:
        print("refresh_run_button: could not re-evaluate RUN button:", e)


P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_indented_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("statistics_csv", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


input_row = theme.row_frame(P)
input_csv_file_button = pack(
    theme.button(
        input_row,
        "Select input csv file",
        lambda: get_input_csv_file(window, "Select input csv file", [("csv files", "*.csv")]),
    ),
    10,
)
input_csv_file_entry = pack(theme.file_field(input_row, input_csv_file_var), 0)
input_csv_file_entry.config(state="disabled")
place_row(input_row, "input_csv", GUI_IO_util.labels_x_coordinate)

script_to_run = ""


def get_script_to_run(text):
    global script_to_run
    script_to_run = text


def clear(e):
    # corpus_statistics_var.set(0)
    # corpus_statistics_options_menu_var.set('*')
    # corpus_text_options_menu_var.set('')
    input_csv_file_var.set("")
    all_csv_stats_var.set(0)
    csv_field_freq_var.set(0)
    stat_test_var.set(0)
    stat_test_menu_var.set("*")
    stat_value_col_var.set("")
    stat_group_col_var.set("")
    stat_word_col_var.set("")
    stat_freq_col1_var.set("")
    stat_freq_col2_var.set("")
    stat_corpus_col_var.set("")
    # n_grams_menu_var.set('Word')
    # reset_n_grams_list()
    reset_csv_list()
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


all_csv_stats_var.set(0)
all_csv_field_checkbox = theme.checkbox(
    P,
    "Compute statistics on all csv-file fields (numeric fields only)",
    all_csv_stats_var,
    command=lambda: get_script_to_run("Compute statistics on all csv-file fields (numeric fields only)"),
)
place_row(all_csv_field_checkbox, "all_csv_stats", GUI_IO_util.labels_x_coordinate)

csv_field_freq_var.set(0)
csv_field_checkbox = theme.checkbox(
    P,
    "Compute frequencies of a csv-file field",
    csv_field_freq_var,
    command=lambda: get_script_to_run("Compute frequencies of selected csv-file field"),
)
place_row(csv_field_checkbox, "csv_field_freq", GUI_IO_util.labels_x_coordinate)

menu_values = [""]
freq_row = theme.row_frame(P)
pack(theme.label(freq_row, "csv field"), 10)
csv_field_menu = pack(theme.menu_button(freq_row, [], csv_field_var), 24)
place_row(freq_row, "freq_row")

# group-by and hover-over take several fields: a menu of ticks each, in place of a menu that greyed after each pick
# with a + to open it again, and Reset and Show buttons (batch 5 review, question 5)
by_row = theme.row_frame(P)
pack(theme.label(by_row, "Group by"), 10)
csv_groupBy_field_menu = pack(theme.tick_menu(by_row, [], groupBy_list, defaults=[], empty="None"), 24)
pack(theme.label(by_row, "Hover-over"), 10)
csv_hover_over_field_menu = pack(theme.tick_menu(by_row, [], hover_over_list, defaults=[], empty="None"), 0)
place_row(by_row, "by_row")
GUI_IO_util.show_when(lambda: csv_field_freq_var.get() == 1, [csv_field_freq_var], freq_row, by_row)


def reset_csv_list():
    csv_list.clear()
    hover_over_list.clear()
    groupBy_list.clear()
    csv_field_var.set("")
    for menu in (csv_groupBy_field_menu, csv_hover_over_field_menu):
        menu.refresh()  # pyright: ignore[reportAttributeAccessIssue]


def activate_plus1(*args):
    csv_list.clear()  # only 1 value is allowed
    if csv_field_var.get() != "":
        csv_list.append(csv_field_var.get())


csv_field_var.trace_add("write", activate_plus1)


def activate_all_options(menu_values, from_csv_field_freq_var=False):
    if inputFilename.get()[-4:] == ".txt":
        # corpus_statistics_checkbox.configure(state='normal')
        all_csv_field_checkbox.configure(state="disabled")
        csv_field_checkbox.configure(state="disabled")
        # n_grams_checkbox.configure(state='normal')
        # n_grams_menu.configure(state='normal')
        # n_grams_options_menu.configure(state='normal')
    elif inputFilename.get()[-4:] == ".csv":
        all_csv_field_checkbox.configure(state="normal")
        csv_field_checkbox.configure(state="normal")
        # corpus_statistics_checkbox.configure(state='disabled')
        # n_grams_checkbox.configure(state='disabled')
        # n_grams_menu.configure(state='disabled')
        # n_grams_options_menu .configure(state='disabled')
    else:
        # corpus_statistics_checkbox.configure(state='normal')
        all_csv_field_checkbox.configure(state="normal")
        csv_field_checkbox.configure(state="normal")
        # n_grams_checkbox.configure(state='normal')
        # n_grams_menu.configure(state='disabled')
        # n_grams_options_menu.configure(state='disabled')

    # if corpus_statistics_var.get() == 1:
    #     all_csv_field_checkbox.configure(state='disabled')
    #     csv_field_checkbox.configure(state='disabled')
    #     # n_grams_checkbox.configure(state='disabled')
    #     # n_grams_menu.configure(state='disabled')
    #     # n_grams_options_menu .configure(state='disabled')

    if all_csv_stats_var.get() == 1:
        # corpus_statistics_checkbox.configure(state='disabled')
        csv_field_checkbox.configure(state="disabled")
        # n_grams_checkbox.configure(state='disabled')
        # n_grams_menu.configure(state='disabled')
        # n_grams_options_menu.configure(state='disabled')

    if csv_field_freq_var.get() == 1:
        if from_csv_field_freq_var == True:
            if menu_values == [""]:  # first time through
                changed_filename()
        # corpus_statistics_checkbox.configure(state='disabled')
        all_csv_field_checkbox.configure(state="disabled")
        # n_grams_checkbox.configure(state='disabled')
        # n_grams_menu.configure(state='disabled')
        # n_grams_options_menu .configure(state='disabled')
    else:
        reset_csv_list()

    # if n_grams_var.get() == 1:
    #     # corpus_statistics_checkbox.configure(state='disabled')
    #     all_csv_field_checkbox.configure(state='disabled')
    #     csv_field_checkbox.configure(state='disabled')
    #     # n_grams_menu.configure(state='normal')
    # n_grams_options_menu.configure(state='normal')
    # else:
    #     n_grams_menu.configure(state='disabled')
    #     n_grams_options_menu.configure(state='disabled')


# corpus_statistics_var.trace_add('write', lambda x, y, z: activate_all_options(menu_values))
all_csv_stats_var.trace_add("write", lambda x, y, z: activate_all_options(menu_values))
csv_field_freq_var.trace_add("write", lambda x, y, z: activate_all_options(menu_values, True))
# n_grams_var.trace_add('write', lambda x, y, z: activate_all_options(menu_values))

activate_all_options(menu_values)


# the first call is placed at the buttom of this script so that all widgets would have been dispayed
def changed_filename(*args):
    chosen = input_csv_file_var.get()
    clear("Escape")
    input_csv_file_var.set(chosen)  # clear() emptied the csv file just chosen: the field showed none (1.6.58)
    global menu_values
    csv_file = input_csv_file_var.get() if input_csv_file_var.get() else inputFilename.get()
    if csv_file != "" and csv_file[-4:] == ".csv":
        menu_values = IO_csv_util.get_csvfile_headers(csv_file)
        for menu in (csv_hover_over_field_menu, csv_groupBy_field_menu):
            menu.set_options(menu_values)  # pyright: ignore[reportAttributeAccessIssue]
        for menu in (
            csv_field_menu,
            stat_value_col_menu,
            stat_group_col_menu,
            stat_word_col_menu,
            stat_freq_col1_menu,
            stat_freq_col2_menu,
            stat_corpus_col_menu,
        ):
            menu.set_values(menu_values)  # pyright: ignore[reportAttributeAccessIssue]
    activate_all_options(menu_values)


# at the bottom of the script after laying out the GUI
# inputFilename.trace_add('write',changed_filename)
# changed_filename()

# Statistical hypothesis tests row ─────────────────────────────────────────────
stat_test_var = tk.IntVar()
stat_test_menu_var = tk.StringVar()
stat_test_menu_var.set("*")

stat_value_col_var = tk.StringVar()
stat_group_col_var = tk.StringVar()
stat_word_col_var = tk.StringVar()
stat_freq_col1_var = tk.StringVar()
stat_freq_col2_var = tk.StringVar()
stat_corpus_col_var = tk.StringVar()

test_row = theme.row_frame(P)
stat_test_checkbox = pack(theme.checkbox(test_row, "Hypothesis tests", stat_test_var), 16)
stat_test_options = [
    "*",
    "Mann-Whitney U / Kruskal-Wallis",
    "Chi-square (independence)",
    "Cross-tabulation (contingency table)",
    "Correlation (Spearman / Kendall)",
    "Mann-Kendall (temporal trend)",
    "Change-point detection (temporal)",
    "Permutation test (two groups)",
    "Bayes factor (two groups)",
    "Adjusted Rand index (clustering agreement)",
    "Silhouette (cluster cohesion)",
    "Log-likelihood (corpus comparison)",
    "Inter-annotator agreement (Cohen's / Fleiss' kappa)",
]
stat_test_menu = pack(theme.menu_button(test_row, stat_test_options, stat_test_menu_var), 0)
place_row(test_row, "stat_test", GUI_IO_util.labels_x_coordinate)


def column_row(key, *labelled):
    """An indented row of column menus, each after its label; returns the row and its menus."""
    row = theme.row_frame(P)
    menus = []
    for text, var in labelled:
        pack(theme.label(row, text), 10)
        menus.append(pack(theme.menu_button(row, [], var), 24))
    place_row(row, key)
    return row, menus


value_group_row, (stat_value_col_menu, stat_group_col_menu) = column_row(
    "value_group_row", ("Value column", stat_value_col_var), ("Group column", stat_group_col_var)
)
word_row, (stat_word_col_menu, stat_freq_col1_menu) = column_row(
    "word_row", ("Word column", stat_word_col_var), ("Freq column 1", stat_freq_col1_var)
)
corpus_row, (stat_freq_col2_menu, stat_corpus_col_menu) = column_row(
    "corpus_row", ("Freq column 2", stat_freq_col2_var), ("Corpus ID column", stat_corpus_col_var)
)

KAPPA = "Inter-annotator agreement (Cohen's / Fleiss' kappa)"
LOG_LIKELIHOOD = ("*", "Log-likelihood (corpus comparison)")


def uses_value_group():
    return stat_test_var.get() == 1 and stat_test_menu_var.get() != LOG_LIKELIHOOD[1]


def uses_log_likelihood():
    return stat_test_var.get() == 1 and stat_test_menu_var.get() in (*LOG_LIKELIHOOD, KAPPA)


GUI_IO_util.show_when(uses_value_group, [stat_test_var, stat_test_menu_var], value_group_row)
GUI_IO_util.show_when(uses_log_likelihood, [stat_test_var, stat_test_menu_var], word_row, corpus_row)


def activate_stat_test_options(*args):
    if stat_test_var.get() == 1:
        stat_test_menu.configure(state="normal")
        option = stat_test_menu_var.get()
        run_kappa = option == "Inter-annotator agreement (Cohen's / Fleiss' kappa)"
        # tests that use the Value column (var A) + Group column (var B)
        run_value_group = option in (
            "*",
            "Mann-Whitney U / Kruskal-Wallis",
            "Chi-square (independence)",
            "Cross-tabulation (contingency table)",
            "Correlation (Spearman / Kendall)",
            "Mann-Kendall (temporal trend)",
            "Change-point detection (temporal)",
            "Permutation test (two groups)",
            "Bayes factor (two groups)",
            "Adjusted Rand index (clustering agreement)",
            "Silhouette (cluster cohesion)",
        )
        run_ll = option in ("*", "Log-likelihood (corpus comparison)")
        # kappa can use every column selector (each column = one annotator)
        state_vg = "normal" if (run_value_group or run_kappa) else "disabled"
        state_ll = "normal" if (run_ll or run_kappa) else "disabled"
        stat_value_col_menu.configure(state=state_vg)
        stat_group_col_menu.configure(state=state_vg)
        stat_word_col_menu.configure(state=state_ll)
        stat_freq_col1_menu.configure(state=state_ll)
        stat_freq_col2_menu.configure(state=state_ll)
        stat_corpus_col_menu.configure(state=state_ll)
    else:
        stat_test_menu.configure(state="disabled")
        stat_value_col_menu.configure(state="disabled")
        stat_group_col_menu.configure(state="disabled")
        stat_word_col_menu.configure(state="disabled")
        stat_freq_col1_menu.configure(state="disabled")
        stat_freq_col2_menu.configure(state="disabled")
        stat_corpus_col_menu.configure(state="disabled")


stat_test_var.trace_add("write", activate_stat_test_options)
stat_test_menu_var.trace_add("write", activate_stat_test_options)
activate_stat_test_options()


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start: the popups run() showed."""
    if not (all_csv_stats_var.get() or csv_field_freq_var.get() or stat_test_var.get()):
        return "Tick an option"
    if csv_field_freq_var.get() and not csv_field_var.get():
        return "Choose a csv field"
    if stat_test_var.get():
        option = stat_test_menu_var.get()
        value, group = stat_value_col_var.get(), stat_group_col_var.get()
        columns = (value, group, stat_word_col_var.get(), stat_freq_col1_var.get(), stat_freq_col2_var.get())
        if option == KAPPA:
            return "" if len([c for c in (*columns, stat_corpus_col_var.get()) if c]) >= 2 else "Choose 2 columns"
        if option == "Silhouette (cluster cohesion)":
            return "" if group else "Choose the Group column"
        if option != LOG_LIKELIHOOD[1] and not (value and group):
            return "Choose the Value and Group columns"
        if option in LOG_LIKELIHOOD:
            two_corpora = (stat_freq_col1_var.get() and stat_freq_col2_var.get()) or stat_corpus_col_var.get()
            if not (stat_word_col_var.get() and two_corpora):
                return "Choose the Word and Freq columns"
    return ""


GUI_util.run_requirement = run_reason

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical tools in the NLP Suite": "TIPS_NLP_Statistical tools.pdf",
    "Statistical descriptive measures": "TIPS_NLP_Statistical measures.pdf",
    "Lemmas & stopwords": "TIPS_NLP_NLP Basic language.pdf",
    "Style measures": "TIPS_NLP_Style analysis.pdf",
    # 'N-Grams (word & character)': "TIPS_NLP_Ngram (word & character).pdf",
    # 'NLP Ngram and Word Co-Occurrence Viewer': "TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf",
    # 'Google Ngram Viewer': 'TIPS_NLP_Ngram Google Ngram Viewer.pdf',
    "Excel smoothing data series": "TIPS_NLP_Excel smoothing data series.pdf",
}
TIPS_options = (
    "Statistical tools in the NLP Suite",
    "Statistical descriptive measures",
    "csv files - Problems & solutions",
    "Lemmas & stopwords",
    "Excel smoothing data series",
)


# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.

# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "statistics_csv")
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

changed_filename()
inputFilename.trace_add("write", changed_filename)

# Handover from a launching GUI (e.g. DB_SQL passing the csv its query just produced): land the file
# pre-selected in the INPUT CSV widget so the user does not have to hunt for it. Done AFTER GUI_bottom so
# every widget exists. Silently ignored when launched standalone.
if "--csvfile" in sys.argv:
    try:
        _csv = sys.argv[sys.argv.index("--csvfile") + 1]
        if os.path.isfile(_csv):
            input_csv_file_var.set(_csv)
    except (IndexError, ValueError):
        pass
if "--outputdir" in sys.argv:
    try:
        _out = sys.argv[sys.argv.index("--outputdir") + 1]
        if os.path.isdir(_out):
            GUI_util.output_dir_path.set(_out)
    except (IndexError, ValueError):
        pass

GUI_util.window.mainloop()
