# Text classifier (#946, #737): label some documents, train a classifier on them, check it, label the rest.

import os
import tkinter as tk
import tkinter.filedialog
import tkinter.messagebox as mb

import GUI_IO_util
import GUI_theme_util as theme
import GUI_util
import IO_files_util
import IO_libraries_util

if not IO_libraries_util.install_all_Python_packages(GUI_util.window, "Text classifier", ["os", "tkinter", "sklearn"]):
    import sys

    sys.exit(0)

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    labels_csv = labels_csv_var.get()
    template = template_var.get()
    features = FEATURES[features_var.get()]
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()

    import text_classifier_util

    filesToOpen = []
    if template:
        if not inputDir:
            mb.showwarning("Text classifier", "Select the input folder of the corpus to list its documents.")
            return
        filesToOpen.append(text_classifier_util.write_template(inputDir, outputDir))
    else:
        if not labels_csv:
            mb.showwarning(
                "Text classifier",
                "Select the csv file of labeled documents (a Document column and a Label column).\n\n"
                "Tick 'Write a label template' to get one listing the corpus's documents.",
            )
            return
        import stopwords_util

        try:
            tables = text_classifier_util.run(labels_csv, outputDir, inputDir, stopwords_util.stopword_set(), features)
        except ValueError as e:
            mb.showwarning("Text classifier", "The classifier cannot run:\n\n" + str(e))
            return
        filesToOpen.extend(tables)
        # the charts of the scores and the confusion matrix (#1834); the tables are written whatever happens to them
        try:
            filesToOpen.extend(text_classifier_util.charts(tables, outputDir, chartPackage, dataTransformation))
        except Exception as e:
            mb.showwarning("Text classifier", "The tables are written, but the charts could not be drawn:\n\n" + str(e))

    if openOutputFiles == 1:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=360,
    GUI_height_full=440,
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,
    increment=1,
)

GUI_label = "Graphical User Interface (GUI) for Text Classifier (Logistic Regression)"
head, scriptName = os.path.split(os.path.basename(__file__))
config_filename = "NLP_default_IO_config.csv"
# input file, input dir, secondary dir, output dir: a corpus folder and an output folder
config_input_output_numeric_options = [0, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

labels_csv_var = tk.StringVar()
template_var = tk.IntVar()
# menu label -> text_classifier_util features
FEATURES = {
    "Words (TF-IDF): shows the words behind each label": "tfidf",
    "Meaning (sentence embeddings): better with few labels": "embeddings",
}
features_var = tk.StringVar(value=next(iter(FEATURES)))


def _select_labels():
    path = tk.filedialog.askopenfilename(
        title="Select the csv file of labeled documents",
        initialdir=os.path.dirname(labels_csv_var.get()) or GUI_util.output_dir_path.get() or os.getcwd(),
        filetypes=[("csv files", "*.csv")],
    )
    if path:
        labels_csv_var.set(path)


# writing the template is its own tick, as Coreference's earlier file (batch 3): the labels file and the features
# are not read while it is on, so they hide (1.6.58)
template_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Write a label template (the corpus's documents, Label column empty)", template_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    template_checkbox,
    row_help=GUI_IO_util.help_text("text_classifier", "template_checkbox"),
)

labels_row = theme.row_frame(GUI_IO_util.tool_parent(window))
labels_button = theme.button(labels_row, "Select labels csv file", command=_select_labels)
labels_button.pack(side="left", padx=(0, 10))
labels_csv = theme.file_field(labels_row, labels_csv_var)
labels_csv.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    labels_row,
    row_help=GUI_IO_util.help_text("text_classifier", "labels_row"),
)

features_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(features_row, "Features").pack(side="left", padx=(0, 10))
features_menu = theme.menu_button(features_row, list(FEATURES), features_var)
features_menu.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    features_row,
    row_help=GUI_IO_util.help_text("text_classifier", "features_row"),
)

# only what applies shows (1.6.58)
GUI_IO_util.show_when(lambda: not template_var.get(), [template_var], labels_row, features_row)


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start."""
    if not template_var.get() and not labels_csv_var.get():
        return "Select a labels csv file"
    return ""


GUI_util.run_requirement = run_reason

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"
TIPS_lookup = {
    "Text classifier": "TIPS_NLP_Text classifier.pdf",
    "Stopwords": "TIPS_NLP_Stopwords.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
}
TIPS_options = "Text classifier", "Stopwords", "Statistical measures"

readMe_message = GUI_IO_util.help_text("read_me", "text_classifier")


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
