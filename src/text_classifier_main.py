# Text classifier (#946, #737): label some documents, train a classifier on them, check it, label the rest.

import os
import tkinter as tk
import tkinter.filedialog
import tkinter.messagebox as mb

import GUI_IO_util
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

    import text_classifier_util

    filesToOpen = []
    if template:
        if not inputDir:
            mb.showwarning("Text classifier", "Select the INPUT folder of the corpus to list its documents.")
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
            filesToOpen.extend(
                text_classifier_util.run(labels_csv, outputDir, inputDir, stopwords_util.stopword_set(), features)
            )
        except ValueError as e:
            mb.showwarning("Text classifier", "The classifier cannot run:\n\n" + str(e))
            return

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

GUI_label = "Graphical User Interface (GUI) for a Text Classifier (logistic regression)"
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
        initialdir=GUI_util.output_dir_path.get() or os.getcwd(),
        filetypes=[("csv files", "*.csv")],
    )
    if path:
        labels_csv_var.set(path)


labels_button = tk.Button(
    window, width=GUI_IO_util.select_file_directory_button_width, text="Select labels csv file", command=_select_labels
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    labels_button,
    True,
    False,
    True,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "A csv file with a Document column (file paths, as the NLP Suite writes them) and a Label column.\n"
    "Rows with a label train the classifier; rows without one are labeled by it.",
)
labels_csv = tk.Entry(window, width=GUI_IO_util.csv_file_width, textvariable=labels_csv_var)
labels_csv.config(state="disabled")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.entry_box_x_coordinate, y_multiplier_integer, labels_csv
)

features_label = tk.Label(window, text="Features")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.labels_x_coordinate, y_multiplier_integer, features_label, True
)
features_menu = tk.OptionMenu(window, features_var, *FEATURES)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.entry_box_x_coordinate,
    y_multiplier_integer,
    features_menu,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "Words: TF-IDF, with a table of the words that weigh most for each label.\n"
    "Meaning: sentence embeddings; usually more accurate with few labeled documents, but no words to show.",
)

template_checkbox = tk.Checkbutton(
    window, text="Write a label template (the corpus's documents, Label column empty)", variable=template_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    template_checkbox,
    False,
    False,
    True,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "Tick to write a csv of the INPUT folder's .txt files with an empty Label column.\n"
    "Fill in labels for some of them, then select it above and RUN without this box ticked.",
)

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"
TIPS_lookup = {
    "Text classifier": "TIPS_NLP_Text classifier.pdf",
    "Stopwords": "TIPS_NLP_Stopwords.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
}
TIPS_options = "Text classifier", "Stopwords", "Statistical measures"


def help_buttons(window, help_button_x_coordinate, y_multiplier_integer):
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_IO_setup
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        "Please, select the csv file of labeled documents: a Document column with the documents' paths (a path "
        "relative to the INPUT folder or to the csv file's folder works too) and a Label column. Give a label to "
        "the documents you have read and classified yourself (at least two labels, at least two documents each; "
        "the more the better) and leave it empty for the documents you want the classifier to label.\n\n"
        "lib/sampleData/classifier_labels_sample.csv is an example: 4 book reviews and 4 stories labeled, one of "
        "each left for the classifier.",
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        "Please, using the dropdown menu, select what the classifier learns from.\n\n"
        "Words (TF-IDF, the default): each document is counted as words and two-word phrases. The top words "
        "table lists, for each label, the words that weigh most for it, so you can check what the classifier "
        "learned against your own reading.\n\n"
        "Meaning (sentence embeddings): each document becomes a vector from a sentence-embedding model (the "
        "Embedding model of the Parser & language setup, else all-MiniLM-L6-v2, about 80 MB, downloaded on first "
        "use). Documents about the same thing get similar vectors even when they use different words, so it "
        "needs fewer labeled documents: on four newsgroup topics with 5 labeled documents each, its F1 was 0.94 "
        "against 0.65 for TF-IDF. But a vector's dimensions are not words, so there is no top words table.",
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window,
        help_button_x_coordinate,
        y_multiplier_integer,
        "NLP Suite Help",
        "Please, tick the checkbox to write a label template: a csv of the INPUT folder's .txt files with an empty "
        "Label column, to fill in.",
    )
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_openOutputFiles
    )
    return y_multiplier_integer - 1


y_multiplier_integer = help_buttons(window, GUI_IO_util.help_button_x_coordinate, 0)

readMe_message = (
    "This Python 3 script trains a text classifier on documents you have labeled and labels the others.\n\n"
    "HOW IT WORKS. Each document becomes a vector of TF-IDF weights of its words and two-word phrases (stopwords of "
    "the corpus language removed). A logistic regression learns from the labeled documents which words point to "
    "which label. How well it does is measured by cross validation: the labeled documents are split in up to 5 "
    "parts, and each part is labeled by a model trained on the others, so every labeled document is predicted by a "
    "model that never saw it. A model trained on all labeled documents then labels the rest.\n\n"
    "IN OUTPUT\n"
    "   1. predictions: every document, its label, the predicted label and, for the unlabeled ones, the probability;\n"
    "   2. report: precision, recall and F1 for each label, and the accuracy;\n"
    "   3. confusion matrix: for each true label, how its documents were labeled;\n"
    "   4. top words: the words that weigh most for each label. Read them: they show what the classifier learned, "
    "and whether it learned the topic or something accidental such as a name that recurs in one group."
)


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
