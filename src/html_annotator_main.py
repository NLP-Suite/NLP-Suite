import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "html_annotator_main.py", ["os", "tkinter", "subprocess"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import GUI_IO_util
import GUI_theme_util as theme
import html_annotator_dictionary_util
import IO_csv_util
import IO_files_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputFilename = GUI_util.inputFilename.get()
    input_main_dir_path = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    knowledge_graphs_DBpedia_YAGO_var = globals()["knowledge_graphs_DBpedia_YAGO_var"].get()
    semantic_aggregation_WordNet_var = globals()["semantic_aggregation_WordNet_var"].get()
    html_gender_annotator_var = globals()["html_gender_annotator_var"].get()
    html_annotator_dictionary_var = globals()["html_annotator_dictionary_var"].get()
    html_annotator_add_dictionary_var = globals()["html_annotator_add_dictionary_var"].get()
    html_dictionary_file = html_annotator_dictionary_file_var.get()
    csv_field1_var = globals()["csv_field1_var"].get()
    csv_field2_var = globals()["csv_field2_var"].get()
    color_palette_dict_var = globals()["color_palette_dict_var"].get()
    bold_var = bold_dict_var.get()
    csvValue_color_list = globals()["csvValue_color_list"]
    html_annotator_extractor = html_annotator_extractor_var.get()

    config_filename = GUI_util.config_filename_selected_config.get()
    filesToOpen = []

    if knowledge_graphs_DBpedia_YAGO_var == True:
        if IO_libraries_util.check_inputPythonJavaProgramFile("knowledge_graphs_main.py") == False:
            return
        run_script_util.run_script("knowledge_graphs_main.py")

    if semantic_aggregation_WordNet_var == True:
        if IO_libraries_util.check_inputPythonJavaProgramFile("semantic_aggregation_main.py") == False:
            return
        run_script_util.run_script("semantic_aggregation_main.py")

    if html_annotator_add_dictionary_var == True or html_annotator_extractor == True:
        if inputFilename != "" and inputFilename[-5:] != ".html":
            mb.showwarning(
                title="Warning",
                message="You have selected to run an option that requires an input file of type .html.\n\nPlease, select an HTML file (or a directory) and try again.",
            )
            return

    if (
        html_annotator_dictionary_var == True
        or html_annotator_add_dictionary_var == True
        and html_dictionary_file == ""
    ):
        if html_dictionary_file == "":
            mb.showwarning(
                title="Warning",
                message="You have selected to annotate your corpus using dictionary entries, but you have not provided the required .csv dictionary file.\n\nPlease, select a .csv dictionary file and try again.",
            )
            return

    if color_palette_dict_var == "":
        color_palette_dict_var = "red"  # default color, if forgotten

    if bold_var == True:
        tagAnnotations = ['<span style="color: ' + color_palette_dict_var + '; font-weight: bold">', "</span>"]
    else:
        tagAnnotations = ['<span style="color: ' + color_palette_dict_var + '">', "</span>"]

    if html_annotator_dictionary_var == True:
        if IO_libraries_util.check_inputPythonJavaProgramFile("html_annotator_dictionary_util.py") == False:
            return
        if csv_field2_var == "":
            csvValue_color_list = []
        filesToOpen = html_annotator_dictionary_util.dictionary_annotate(
            inputFilename,
            input_main_dir_path,
            outputDir,
            config_filename,
            html_dictionary_file,
            csv_field1_var,
            csvValue_color_list,
            bold_var,
            tagAnnotations,
            ".txt",
            "",
        )
    elif html_annotator_add_dictionary_var == True:
        if IO_libraries_util.check_inputPythonJavaProgramFile("html_annotator_dictionary_util.py") == False:
            return
        filesToOpen = html_annotator_dictionary_util.dictionary_annotate(
            inputFilename,
            input_main_dir_path,
            outputDir,
            config_filename,
            html_dictionary_file,
            csv_field1_var,
            csvValue_color_list,
            bold_var,
            tagAnnotations,
            ".html",
            "",
        )
    elif html_annotator_extractor == True:
        if IO_libraries_util.check_inputPythonJavaProgramFile("html_annotator_extractor_util.py") == False:
            return
        import html_annotator_extractor_util

        html_annotator_extractor_util.buildcsv(
            inputFilename,
            input_main_dir_path,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            config_filename,
        )
    elif html_gender_annotator_var == True:
        if IO_libraries_util.check_inputPythonJavaProgramFile("html_annotator_gender_main.py") == False:
            return
        run_script_util.run_script("html_annotator_gender_main.py")
    else:
        mb.showwarning(
            title="Warning",
            message="There are no options selected.\n\nPlease, select one of the available options and try again.",
        )
        return

    if openOutputFiles == True:
        if filesToOpen != None:
            nFile = len(filesToOpen)
            if nFile > 5:
                mb.showwarning(
                    title="Warning",
                    message="There are too many output files ("
                    + str(nFile)
                    + ") to be opened automatically.\n\nPlease, do not forget to check the HTML files in your selected output directory.",
                )
                return
            else:
                IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
# def run(inputFilename,input_main_dir_path,outputDir, dictionary_var, annotator_dictionary, DBpedia_var, annotator_extractor, openOutputFiles):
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

GUI_label = "Graphical User Interface (GUI) for HTML Annotator"
head, scriptName = os.path.split(os.path.basename(__file__))
# hardcode the default config at module init: config_filename_selected_config is empty this early,
# which would make the startup I/O check falsely report the INPUT/OUTPUT fields as missing
config_filename = "NLP_default_IO_config.csv"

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
config_input_output_numeric_options = [5, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)


def clear(e):
    clear_dictionary_list()
    action_var.set("")
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("html_annotator", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


csvValue_color_list = []  # [category field, "|", value, color, "|", value, color, "|"], as the util reads it
knowledge_graphs_DBpedia_YAGO_var = tk.IntVar()  # to annotate a document using DBpedia
semantic_aggregation_WordNet_var = tk.IntVar()  # to annotate a document using DBpedia
html_gender_annotator_var = tk.IntVar()
html_annotator_dictionary_var = tk.IntVar()  # to annotate a document using a dictionary
csv_field1_var = tk.StringVar()
csv_field2_var = tk.StringVar()
csv_field_value_var = tk.StringVar()
color_palette_DBpedia_YAGO_var = tk.StringVar()  # the color selected for DBpedia/YAGO annotation
bold_DBpedia_YAGO_var = tk.IntVar()  # display in bod the selected color selected for DBpedia/YAGO annotation
color_palette_dict_var = tk.StringVar()  # the color selected for dictionary annotation
bold_dict_var = tk.IntVar(value=1)  # display in bod the selected color selected for dictionary annotation
html_annotator_add_dictionary_var = tk.IntVar()  # to add new annotations via dictionary to an annotated document
html_annotator_dictionary_file_var = tk.StringVar()  # dictionary file used to annotate
html_annotator_extractor_var = tk.IntVar()  # to extract annotations in csv format from an annotated file

# three Open GUI buttons, one row each (1.6.58: the Open another tool menu)
other_tools_var = tk.StringVar()
other_tools_flag_var = tk.IntVar()
OTHER_TOOLS = GUI_IO_util.other_tools(
    "knowledge_graphs_main.py",
    "semantic_aggregation_main.py",
    "html_annotator_gender_main.py",
)
other_tools_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    other_tools_var,
    other_tools_flag_var,
    text_info=GUI_IO_util.help_text("html_annotator", "other_tools"),
)


def open_other_tool(*args):
    if other_tools_flag_var.get() and other_tools_var.get() in OTHER_TOOLS:
        run_script_util.run_script(OTHER_TOOLS[other_tools_var.get()])


other_tools_var.trace_add("write", open_other_tool)

# three ticks of which run() took the first ticked (1.6.58: one menu writing them)
ACTIONS = {
    "Annotate with a csv dictionary": "html_annotator_dictionary_var",
    "Add to an annotated HTML file, with a csv dictionary": "html_annotator_add_dictionary_var",
    "Extract the annotations of HTML files to csv": "html_annotator_extractor_var",
}
action_var = tk.StringVar()


def action_chosen(*args):
    chosen = ACTIONS.get(action_var.get(), "")
    for name in ACTIONS.values():
        globals()[name].set(1 if name == chosen else 0)


action_var.trace_add("write", action_chosen)
action_row = theme.row_frame(P)
pack(theme.label(action_row, "Action"), 6)
pack(theme.menu_button(action_row, list(ACTIONS), action_var, placeholder="Choose…"), 0)
place_row(action_row, "action")


def uses_dictionary():
    return html_annotator_dictionary_var.get() == 1 or html_annotator_add_dictionary_var.get() == 1


def get_dictionary_file(window, title, fileType):
    initialFolder = os.path.dirname(os.path.abspath(__file__))
    filePath = tk.filedialog.askopenfilename(title=title, initialdir=initialFolder, filetypes=fileType)
    if len(filePath) > 0:
        html_annotator_dictionary_file_var.set(filePath)


dictionary_row = theme.row_frame(P)
annotator_dictionary_button = pack(
    theme.button(
        dictionary_row,
        "Select csv dictionary file",
        lambda: get_dictionary_file(window, "Select INPUT csv dictionary file", [("dictionary files", "*.csv")]),
    ),
    10,
)
openInputFile_button = pack(
    theme.open_button(dictionary_row, lambda: IO_files_util.openFile(window, html_annotator_dictionary_file_var.get())),
    10,
)
html_annotator_dictionary_file = pack(theme.file_field(dictionary_row, html_annotator_dictionary_file_var), 0)
place_row(dictionary_row, "dictionary", GUI_IO_util.labels_x_indented_coordinate)

fields_row = theme.row_frame(P)
pack(theme.label(fields_row, "Words in"), 6)
csv_field1_menu = pack(theme.menu_button(fields_row, [], csv_field1_var, placeholder="column"))
pack(theme.label(fields_row, "Categories in"), 6)
csv_field2_menu = pack(theme.menu_button(fields_row, [], csv_field2_var, placeholder="none"), 10)
pack(theme.button(fields_row, "×", lambda: csv_field2_var.set(""), width=30), 16)
bold_checkbox = pack(theme.checkbox(fields_row, "Bold", bold_dict_var), 0)
place_row(fields_row, "fields", GUI_IO_util.labels_x_indented_coordinate)

COLORS = ["black", "blue", "green", "pink", "red", "yellow"]
# without categories, every word in one color
color_row = theme.row_frame(P)
single_color_label = pack(theme.label(color_row, "Color"), 6)
color_palette_dict_menu = pack(theme.menu_button(color_row, COLORS, color_palette_dict_var, placeholder="red"))
# with categories, a color per category value, added one pair at a time (the value then the color greyed the
# menus and grew a list only Show displayed)
pair_value_label = pack(theme.label(color_row, "Category"), 6)
csv_field_value_menu = pack(theme.menu_button(color_row, [], csv_field_value_var, placeholder="value"), 6)
pair_color_var = tk.StringVar()
pair_color_menu = pack(theme.menu_button(color_row, COLORS, pair_color_var, placeholder="color"), 10)
pairs_shown = tk.StringVar()


def add_pair():
    value, color = csv_field_value_var.get(), pair_color_var.get()
    if not value or not color:
        return
    if value in csvValue_color_list[2::3]:
        mb.showwarning(title="Warning", message="The category value " + value + " already has a color.")
        return
    if not csvValue_color_list:
        csvValue_color_list.extend([csv_field2_var.get(), "|"])
    csvValue_color_list.extend([value, color, "|"])
    csv_field_value_var.set("")
    pair_color_var.set("")
    show_pairs()


def show_pairs():
    pairs = [f"{v} {c}" for v, c in zip(csvValue_color_list[2::3], csvValue_color_list[3::3], strict=False)]
    pairs_shown.set(", ".join(pairs))


def clear_dictionary_list():
    csv_field_value_var.set("")
    pair_color_var.set("")
    csvValue_color_list.clear()
    show_pairs()


add_pair_button = pack(theme.button(color_row, "Add", add_pair), 10)
pairs_label = pack(theme.label(color_row, "", muted=True), 10)
pairs_shown.trace_add("write", lambda *a: pairs_label.configure(text=pairs_shown.get()))
reset_pairs_button = pack(theme.button(color_row, "Reset", clear_dictionary_list), 0)
place_row(color_row, "colors", GUI_IO_util.labels_x_indented_coordinate)

GUI_IO_util.show_when(
    uses_dictionary,
    [html_annotator_dictionary_var, html_annotator_add_dictionary_var],
    *dictionary_row.winfo_children(),
    *fields_row.winfo_children(),
)
GUI_IO_util.show_when(
    lambda: uses_dictionary() and not csv_field2_var.get(),
    [html_annotator_dictionary_var, html_annotator_add_dictionary_var, csv_field2_var],
    single_color_label,
    color_palette_dict_menu,
)
GUI_IO_util.show_when(
    lambda: uses_dictionary() and bool(csv_field2_var.get()),
    [html_annotator_dictionary_var, html_annotator_add_dictionary_var, csv_field2_var],
    pair_value_label,
    csv_field_value_menu,
    pair_color_menu,
    add_pair_button,
    reset_pairs_button,
)
GUI_IO_util.show_when(
    lambda: uses_dictionary() and bool(csv_field2_var.get()) and bool(csvValue_color_list),
    [html_annotator_dictionary_var, html_annotator_add_dictionary_var, csv_field2_var, pairs_shown],
    pairs_label,
)


def changed_dictionary_filename(*args):
    clear_dictionary_list()
    csv_field1_var.set("")
    csv_field2_var.set("")
    headers = []
    path = html_annotator_dictionary_file_var.get()
    if os.path.isfile(path) and path.endswith("csv"):
        headers = [str(h) for h in IO_csv_util.get_csvfile_headers(path)]
    csv_field1_menu.set_values(headers)  # pyright: ignore[reportAttributeAccessIssue]
    csv_field2_menu.set_values(headers)  # pyright: ignore[reportAttributeAccessIssue]
    if headers:
        csv_field1_var.set(headers[0])


html_annotator_dictionary_file_var.trace_add("write", changed_dictionary_filename)


def changed_category_field(*args):
    """The category column's values, for the value menu; a new column starts a new list of colors."""
    clear_dictionary_list()
    values = []
    path = html_annotator_dictionary_file_var.get()
    if csv_field2_var.get() and os.path.isfile(path):
        values = [str(v) for v in IO_csv_util.get_csv_field_values(path, csv_field2_var.get())]
    csv_field_value_menu.set_values(values)  # pyright: ignore[reportAttributeAccessIssue]


csv_field2_var.trace_add("write", changed_category_field)


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the warnings run() gave, before it starts."""
    if not any(globals()[name].get() for name in ACTIONS.values()):
        return "Choose an action"
    if uses_dictionary():
        if not html_annotator_dictionary_file_var.get():
            return "Select the csv dictionary file"
        if not csv_field1_var.get():
            return "Choose the column of words"
    return ""


GUI_util.run_requirement = run_reason


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Annotator": "TIPS_NLP_Annotator.pdf",
    "Annotator DBpedia": "TIPS_NLP_Annotator DBpedia.pdf",
    "DBpedia ontology classes": "TIPS_NLP_Annotator DBpedia ontology classes.pdf",
    "Annotator YAGO": "TIPS_NLP_YAGO.pdf",
    "Annotator Wikipedia": "TIPS_NLP_Wikipedia.pdf",
    "YAGO (schema.org) ontology classes": "TIPS_NLP_Annotator YAGO (schema.org) ontology classes.pdf",
    "W3C, OWL, RDF, SPARQL": "TIPS_NLP_W3C OWL RDF SPARQL.pdf",
    "Annotator dictionary": "TIPS_NLP_Annotator dictionary.pdf",
    "Annotator extractor": "TIPS_NLP_Annotator extractor.pdf",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)": "TIPS_NLP_Stanford CoreNLP annotators.pdf",
}
TIPS_options = (
    "csv files - Problems & solutions",
    "Statistical measures",
    "Annotator",
    "Annotator DBpedia",
    "DBpedia ontology classes",
    "YAGO (schema.org) ontology classes",
    "W3C, OWL, RDF, SPARQL",
    "Annotator dictionary",
    "Annotator extractor",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "html_annotator")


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
