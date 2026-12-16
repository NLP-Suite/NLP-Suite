# written by Roberto Franzosi April 2022

import os
import tkinter as tk
import tkinter.messagebox as mb

import config_util
import GUI_IO_util
import GUI_theme_util as theme
import GUI_util
import IO_files_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    window = globals()["window"]
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    selectedFile = globals()["selectedFile"].get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    sample_by_documentID = sample_by_documentID_var.get()
    sample_by_date = sample_by_date_var.get()
    date_menu = date_menu_var.get()
    comparator = comparator_var.get()
    date_distance_value = date_distance_value_var.get()
    date_type = date_type_var.get()
    sample_by_keywords_inFilename = sample_by_keywords_inFilename_var.get()
    keywords_inFilename = keywords_inFilename_var.get()
    sample_by_keywords_inDocument = sample_by_keywords_inDocument_var.get()
    keywords_inDocument = keywords_inDocument_var.get()

    config_filename = GUI_util.config_filename_selected_config.get()
    outputDir = os.path.join(inputDir, "subcorpus_search")

    # # get the date options from filename
    # filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = config_util.get_date_options(
    #     config_filename, config_input_output_numeric_options)

    filesToOpen = []
    if sample_by_documentID:
        if selectedFile == "":
            mb.showwarning(
                title="Warning",
                message="Select the csv file whose Document field lists the files of the subcorpus, and try again.",
            )
            return
        import sample_corpus_util

        sample_corpus_util.sample_corpus_by_document_id(window, selectedFile, inputDir)
        return
    if sample_by_date:
        if date_menu == "" or comparator == "" or date_value_var.get().strip() == "":
            mb.showwarning(
                title="Warning",
                message="Complete the WHERE clause: the date part (entire date, year, month or day), the comparator "
                "and the value, and try again.",
            )
            return
        import sample_corpus_util

        sample_corpus_util.sample_corpus_by_date(
            window,
            inputDir,
            config_filename,
            config_input_output_numeric_options,
            date_menu,
            comparator,
            date_value_var.get(),
            date_distance_value,
            date_type or "day",
        )
        return
    if sample_by_keywords_inFilename:
        if keywords_inFilename == "":
            mb.showwarning(
                title="Warning",
                message="You have selected the option of creating a subcorpus of the input files based on search words found in the filenames, but no search words have been entered.\n\nPlease, enter the search words that a filename must contain and try again.",
            )
            return
        import sample_corpus_util

        sample_corpus_util.sample_corpus_by_search_words_inFileName(
            window, inputDir, config_filename, keywords_inFilename
        )
    elif sample_by_keywords_inDocument:
        if keywords_inDocument == "":
            mb.showwarning(
                title="Warning",
                message="You have selected the option of creating a subcorpus of the input files based on search words foound in the input documents, but no search words have been entered.\n\nPlease, enter the search words that documents must contain and try again.",
            )
            return

        import file_search_byWord_util

        outputDir = os.path.join(inputDir, "subcorpus_search")

        filesToOpen = file_search_byWord_util.search_sentences_documents(
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            search_by_dictionary=False,
            selectedCsvFile="",
            search_by_search_keywords=True,
            search_keywords_list=keywords_inDocument,
            minus_K_var=0,
            plus_K_var=0,
            extract_sentences=False,
            create_subcorpus_var=True,
            search_options_list=[],
            lang="English",
            chartPackage=chartPackage,
            dataTransformation=dataTransformation,
        )
        if filesToOpen is None:  # no txt files in input, or the user cancelled
            filesToOpen = []
    else:
        mb.showwarning(
            title="Warning", message="The selected option is not available yet. Please, check back soon.\n\nSorry!"
        )
        return

    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
GUI_label = "Graphical User Interface (GUI) for Sampling a Corpus"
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

IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=460,  # height at brief display
    GUI_height_full=540,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

selectedFile_var = tk.StringVar()


def clear(e):
    selectedFile_var.set("")
    date_menu_var.set("")
    comparator_var.set("")
    date_value_var.set("")
    keywords_inFilename_var.set("")
    keywords_inDocument_var.set("")

    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


# setup GUI widgets


def get_file(window, title, fileType):
    selectedFile_var.set("")
    initialFolder = os.path.dirname(os.path.abspath(__file__))
    filePath = tk.filedialog.askopenfilename(title=title, initialdir=initialFolder, filetypes=fileType)
    if len(filePath) > 0:
        selectedFile_var.set(filePath)


P = GUI_IO_util.tool_parent(window)


def option_row(key, text, var, *fields):
    """One sampling option: its tick, then the fields it uses, packed in one row (1.6.58)."""
    row = theme.row_frame(P)
    box = theme.checkbox(row, text, var, command=lambda: activate_all_options())
    box.pack(side="left", padx=(0, 16))
    for make in fields:
        make(row).pack(side="left", padx=(0, 10))
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_coordinate,
        y_multiplier_integer,
        row,
        row_help=GUI_IO_util.help_text("sample_corpus", key),
    )
    return box


widgets = {}


def keep(name, widget):
    widgets[name] = widget
    return widget


sample_by_documentID_var = tk.IntVar()
selectedFile_var.set("")
sample_by_documentID_checkbox = option_row(
    "sample_by_documentID",
    "Sample files by Document ID",
    sample_by_documentID_var,
    lambda row: keep(
        "select_csv",
        theme.button(
            row, "Select csv file", lambda: get_file(window, "Select input csv file", [("csv files", "*.csv")])
        ),
    ),
    lambda row: keep("selectedFile", theme.file_field(row, selectedFile_var)),
)
selectedFile = widgets["selectedFile"]

sample_by_date_var = tk.IntVar()
sample_by_date_checkbox = option_row("sample_by_date", "Sample files by date in filename", sample_by_date_var)

date_menu_var = tk.StringVar()
comparator_var = tk.StringVar()
date_value_var = tk.StringVar()
date_distance_value_var = tk.StringVar()
date_type_var = tk.StringVar(value="day")
where_row = theme.row_frame(P)
theme.label(where_row, "WHERE").pack(side="left", padx=(0, 10))
date_menu = theme.menu_button(
    where_row, ["Entire date", "month", "day", "year"], date_menu_var, placeholder="Date part"
)
date_menu.pack(side="left", padx=(0, 10))
comparator_menu = theme.menu_button(where_row, ["<>", "=", ">", ">=", "<", "<="], comparator_var, placeholder="Compare")
comparator_menu.pack(side="left", padx=(0, 10))
date_value = theme.text_field(where_row, date_value_var, 14)
date_value.pack(side="left", padx=(0, 24))
theme.label(where_row, "Within").pack(side="left", padx=(0, 10))
date_distance_value = theme.text_field(where_row, date_distance_value_var, 4)
date_distance_value.pack(side="left", padx=(0, 10))
date_type = theme.menu_button(where_row, ["day", "month", "year"], date_type_var)
date_type.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    where_row,
    row_help=GUI_IO_util.help_text("sample_corpus", "where_row"),
)

keywords_inFilename_var = tk.StringVar()
sample_by_keywords_inFilename_var = tk.IntVar()
sample_by_keywords_inFilename_checkbox = option_row(
    "sample_by_keywords_inFilename",
    "Sample files by string in filename",
    sample_by_keywords_inFilename_var,
    lambda row: keep("inFilename", theme.text_field(row, keywords_inFilename_var, 50)),
)
keywords_inFilename_value = widgets["inFilename"]

keywords_inDocument_var = tk.StringVar()
sample_by_keywords_inDocument_var = tk.IntVar()
sample_by_keywords_inDocument_checkbox = option_row(
    "sample_by_keywords_inDocument",
    "Sample corpus by search word(s)",
    sample_by_keywords_inDocument_var,
    lambda row: keep("inDocument", theme.text_field(row, keywords_inDocument_var, 50)),
)
keywords_inDocument_value = widgets["inDocument"]

# each option, its tick and the fields it uses; the options exclude one another
OPTIONS = (
    (
        sample_by_documentID_var,
        sample_by_documentID_checkbox,
        (widgets["select_csv"], selectedFile),
        (selectedFile_var,),
    ),
    (
        sample_by_date_var,
        sample_by_date_checkbox,
        (date_menu, comparator_menu, date_value, date_distance_value, date_type),
        (date_value_var, date_distance_value_var),
    ),
    (
        sample_by_keywords_inFilename_var,
        sample_by_keywords_inFilename_checkbox,
        (keywords_inFilename_value,),
        (keywords_inFilename_var,),
    ),
    (
        sample_by_keywords_inDocument_var,
        sample_by_keywords_inDocument_checkbox,
        (keywords_inDocument_value,),
        (keywords_inDocument_var,),
    ),
)


def activate_all_options():
    chosen = next((o for o in OPTIONS if o[0].get()), None)
    for option in OPTIONS:
        var, box, fields, values = option
        box.configure(state="normal" if chosen in (None, option) else "disabled")
        for field in fields:
            field.configure(state="normal" if option is chosen else "disabled")
        if chosen is not None and option is not chosen:
            for value in values:
                value.set("")


activate_all_options()


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start: the popups run() showed."""
    if sample_by_documentID_var.get():
        return "" if selectedFile_var.get() else "Select the csv file of Document IDs"
    if sample_by_date_var.get():
        if not (date_menu_var.get() and comparator_var.get() and date_value_var.get().strip()):
            return "Complete the WHERE clause"
        return ""
    if sample_by_keywords_inFilename_var.get():
        return "" if keywords_inFilename_var.get().strip() else "Enter the words the filenames must contain"
    if sample_by_keywords_inDocument_var.get():
        return "" if keywords_inDocument_var.get().strip() else "Enter the words the documents must contain"
    return "Tick a sampling option"


GUI_util.run_requirement = run_reason

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {"No TIPS available": ""}
TIPS_options = "No TIPS available"


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "sample_corpus")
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

# get the date options from filename
filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = (
    config_util.get_date_options(config_filename, config_input_output_numeric_options)
)

GUI_util.window.mainloop()
