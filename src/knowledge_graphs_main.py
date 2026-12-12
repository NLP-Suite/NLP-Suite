# Created on Thu Nov 21 09:45:47 2019
# @author: jack hester
# rewritten by Roberto Franzosi April 2020, Fall 2022

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "knowledge_graphs_main.py", ["os", "tkinter", "subprocess"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import constants_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import reminders_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    knowledge_graphs_var = globals()["knowledge_graphs_var"].get()
    confidence_level = confidence_level_entry.get()
    sub_class_entry = sub_class_entry_var.get()
    ontology_list = globals()["ontology_list"]
    create_HTML_files_var = globals()["create_HTML_files_var"].get()
    ontology_color_list = globals()["ontology_color_list"]
    bold_DBpedia_YAGO_var = globals()["bold_DBpedia_YAGO_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()

    # Only DBpedia and YAGO annotate BY ontology class. Wikipedia has no ontology -- an article either
    # exists for a name or it does not -- so its class widget is deliberately disabled, and demanding a
    # class here made the option impossible to run: the guard returned before ever reaching the dispatch.
    # classes added with their colors count: the class field is emptied by Add (1.6.58)
    no_class = ontology_class_var.get().strip() == "" and not sub_class_entry_var.get().strip() and not ontology_list
    if no_class and ("DBpedia" in knowledge_graphs_var or "YAGO" in knowledge_graphs_var):
        msg = 'The "Ontology class" widget is empty.\n\nPlease, use the dropdown menu to select an Ontology class and try again.'
        if "DBpedia" in knowledge_graphs_var:
            msg = msg + '\n\nFor DBpedia, select the "Thing" class to tag all classes.'
        mb.showwarning(title="Warning", message=msg)
        return

    # check file number, if too many file pop the warning.
    inputDocs = IO_files_util.getFileList(
        inputFilename, inputDir, fileType=".txt", silent=False, configFileName=config_filename
    )
    fileNum = len(inputDocs)
    if fileNum > 10:
        res = mb.askokcancel(
            "File Number Warning",
            "Your input directory contains more than 10 files. The annotation will take a significantly longer time (especially for YAGO), and the output will contain "
            + str(fileNum)
            + " HTML files.\n\n Do you want to proceed? ",
        )
        # stop the process if user click cancel
        if not res:
            return

    if knowledge_graphs_var != "":
        import IO_internet_util

        if not IO_internet_util.check_internet_availability_warning(knowledge_graphs_var):
            return

    if knowledge_graphs_var != "":
        if inputFilename != "" and inputFilename[-4:] != ".txt":
            mb.showwarning(
                title="Warning",
                message="You have selected to annotate your corpus, but the input file is not of type .txt as required by the selected annotator.\n\nPlease, select a .txt file (or a directory) and try again.",
            )
            return

    # create a subdirectory of the output directory
    outputDir = IO_files_util.make_output_subdirectory(
        inputFilename, inputDir, outputDir, label=knowledge_graphs_var, silent=False
    )
    if outputDir == "":
        return

    # accept_DBpedia_YAGO_list performs a final check to make sure that any selected ontology classes/sub-classes have not been left dangling
    #   the same check is carried out when clicking on the button SHOW

    accept_DBpedia_YAGO_list()
    colorlist = list(color_map.values())

    if "DBpedia" in knowledge_graphs_var:
        import knowledge_graphs_DBpedia_util

        # for a complete list of annotator types:
        # http://mappings.DBpedia.org/server/ontology/classes/
        filesToOpen = knowledge_graphs_DBpedia_util.DBpedia_annotate(
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            0,
            ontology_list,
            colorlist,
            confidence_level,
            chartPackage,
            dataTransformation,
        )

    elif "YAGO" in knowledge_graphs_var:
        import knowledge_graphs_YAGO_util

        # for a complete list of annotator types:
        # http://mappings.DBpedia.org/server/ontology/classes/
        color1 = "black"
        filesToOpen = knowledge_graphs_YAGO_util.YAGO_annotate(
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            ontology_list,
            color1,
            colorlist,
            chartPackage,
            dataTransformation,
        )

    elif "Wiki" in knowledge_graphs_var:
        import knowledge_graphs_Wikipedia_util

        # Wikipedia has no ontology, so no class list is passed: the annotator links every PROPER NOUN
        # that has an article. See the module header for why it does not annotate common nouns as well.
        #
        # The colour comes STRAIGHT from the palette widget, not from colorlist. colorlist is built by
        # pairing each selected ontology CLASS with a colour, and Wikipedia selects no classes -- so it
        # would arrive empty and the annotation would fall back to black, the same colour as the
        # surrounding text, leaving the links invisible.
        color1 = "black"
        wikipedia_color = color_palette_var.get() or "blue"
        proper_nouns_only = ontology_class_var.get() != WIKIPEDIA_SCOPE_ALL_CONTENT
        filesToOpen = knowledge_graphs_Wikipedia_util.Wikipedia_annotate(
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            color1,
            [wikipedia_color],
            chartPackage,
            dataTransformation,
            proper_nouns_only,
        )

    elif knowledge_graphs_var:
        # a knowledge base was selected that no annotator implements. Saying 'no options selected' here
        # would send the user back to a dropdown they had already used.
        mb.showwarning(
            title="Knowledge base not yet available",
            message="Annotation against " + knowledge_graphs_var + " is not yet implemented in "
            "the NLP Suite.\n\nPlease, select DBpedia, YAGO or Wikipedia instead, and try again.",
        )
        return
    else:
        mb.showwarning(
            title="Warning",
            message="There are no options selected.\n\nPlease, select one of the available options and try again.",
        )
        return

    if openOutputFiles == True:
        if filesToOpen == None:
            if knowledge_graphs_var:
                print("\n" + knowledge_graphs_var + " exited with error")
            return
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
    GUI_height_brief=480,  # height at brief display
    GUI_height_full=560,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Knowledge Graphs: DBpedia, YAGO and Wikipedia"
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

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)


P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("knowledge_graphs", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


ontology_list = []
ontology_color_list = []
color_map = {}
confidence_level_var = tk.StringVar()
ontology_class_var = tk.StringVar()
sub_class_entry_var = tk.StringVar()
create_HTML_files_var = tk.IntVar()  # its tick was always greyed, and nothing used it
color_palette_var = tk.StringVar()  # the color selected for DBpedia/YAGO annotation
bold_DBpedia_YAGO_var = tk.IntVar(value=1)  # its tick was always greyed, and nothing used it
knowledge_graphs_var = tk.StringVar()

WIKIPEDIA_SCOPE_PROPER_NOUNS = "Proper nouns only (people, places, organizations)"
WIKIPEDIA_SCOPE_ALL_CONTENT = "All content words (also common nouns)"
WIKIPEDIA_SCOPES = [WIKIPEDIA_SCOPE_PROPER_NOUNS, WIKIPEDIA_SCOPE_ALL_CONTENT]
COLORS = ["black", "blue", "green", "pink", "red", "yellow"]

graph_row = theme.row_frame(P)
pack(theme.label(graph_row, "Knowledge graph"), 6)
knowledge_graphs_menu = pack(theme.menu_button(graph_row, ["DBpedia", "YAGO", "Wikipedia"], knowledge_graphs_var))
confidence_level_lb = pack(theme.label(graph_row, "Confidence"), 6)
confidence_level_entry = pack(GUI_IO_util.Slider(graph_row, 0.0, 1.0, step=0.1), 0)
confidence_level_entry.set(0.5)
place_row(graph_row, "graph")
GUI_IO_util.show_when(
    lambda: knowledge_graphs_var.get() == "DBpedia", [knowledge_graphs_var], confidence_level_lb, confidence_level_entry
)


def class_names():
    if knowledge_graphs_var.get() == "DBpedia":
        return list(constants_util.DBpedia_ontology_class_menu)
    return list(constants_util.YAGO_ontology_class_menu)


def filter_classes(*args):
    """The class menu lists the classes containing what is typed (it was a Search field and button)."""
    typed = ontology_class_var.get().strip().lower()
    names = class_names()
    shown = (
        [n for n in names if typed in n.lower()] if typed and typed not in [n.strip().lower() for n in names] else names
    )
    ontology_class.configure(values=shown)


# a class (typed or picked) or sub-classes, a color, then Add: the pairs show beside Reset, where a + greyed the
# menus and Show listed them in a popup
class_row = theme.row_frame(P)
class_label = pack(theme.label(class_row, "Class"), 6)
ontology_class = pack(theme.combo(class_row, [], ontology_class_var, width=260))
sub_class_label = pack(theme.label(class_row, "or sub-classes"), 6)
sub_class_entry = pack(theme.text_field(class_row, sub_class_entry_var, 16), 0)
place_row(class_row, "classes", GUI_IO_util.labels_x_indented_coordinate)
ontology_class_var.trace_add(
    "write", lambda *a: filter_classes() if knowledge_graphs_var.get() != "Wikipedia" else None
)

pairs_shown = tk.StringVar()


def show_pairs():
    pairs_shown.set(", ".join(f"{name.strip()} {color}" for name, color in color_map.items()))


def accept_DBpedia_YAGO_list():
    """The class or sub-classes typed, with their color (blue if none), into ontology_list and color_map."""
    color = color_palette_var.get() or "blue"
    if sub_class_entry_var.get() != "":
        for token in sub_class_entry_var.get().replace(",", " ").split():
            if token not in ontology_list:
                ontology_list.append(token)
                color_map[token] = color
        ontology_color_list.append(color)
    elif ontology_class_var.get().strip() != "":
        name = ontology_class_var.get().strip()
        color_map[name] = color
        if name not in ontology_list:
            ontology_list.append(name)
            ontology_color_list.append(color)


def add_class():
    if not (ontology_class_var.get().strip() or sub_class_entry_var.get().strip()):
        return
    accept_DBpedia_YAGO_list()
    ontology_class_var.set("")
    sub_class_entry_var.set("")
    color_palette_var.set("")
    show_pairs()


def clear_ontology_list():
    ontology_class_var.set("")
    sub_class_entry_var.set("")
    ontology_list.clear()
    ontology_color_list.clear()
    color_map.clear()
    color_palette_var.set("")
    show_pairs()


color_row = theme.row_frame(P)
color_label = pack(theme.label(color_row, "Color"), 6)
color_palette_DBpedia_YAGO_menu = pack(theme.menu_button(color_row, COLORS, color_palette_var, placeholder="blue"))
add_class_button = pack(theme.button(color_row, "Add", add_class), 10)
pairs_label = pack(theme.label(color_row, "", muted=True), 10)
pairs_shown.trace_add("write", lambda *a: pairs_label.configure(text=pairs_shown.get()))
reset_class_button = pack(theme.button(color_row, "Reset", clear_ontology_list), 0)
place_row(color_row, "colors", GUI_IO_util.labels_x_indented_coordinate)

wiki_row = theme.row_frame(P)
pack(theme.label(wiki_row, "Annotate"), 6)
wiki_scope_menu = pack(theme.menu_button(wiki_row, WIKIPEDIA_SCOPES, ontology_class_var))
pack(theme.label(wiki_row, "Color"), 6)
wiki_color_menu = pack(theme.menu_button(wiki_row, COLORS, color_palette_var, placeholder="blue"), 0)
place_row(wiki_row, "wikipedia", GUI_IO_util.labels_x_indented_coordinate)

ontology_graph = lambda: knowledge_graphs_var.get() in ("DBpedia", "YAGO")  # noqa: E731
GUI_IO_util.show_when(ontology_graph, [knowledge_graphs_var], *class_row.winfo_children())
GUI_IO_util.show_when(
    ontology_graph, [knowledge_graphs_var], color_label, color_palette_DBpedia_YAGO_menu, add_class_button
)
GUI_IO_util.show_when(
    lambda: ontology_graph() and bool(color_map), [knowledge_graphs_var, pairs_shown], pairs_label, reset_class_button
)
GUI_IO_util.show_when(
    lambda: knowledge_graphs_var.get() == "Wikipedia", [knowledge_graphs_var], *wiki_row.winfo_children()
)

firstTime = False


def knowledge_graph_chosen(*args):
    global firstTime
    clear_ontology_list()
    graph = knowledge_graphs_var.get()
    if graph == "Wikipedia":
        ontology_class_var.set(WIKIPEDIA_SCOPE_PROPER_NOUNS)
    elif graph in ("DBpedia", "YAGO"):
        ontology_class.configure(values=class_names())
        if not firstTime:
            reminders_util.checkReminder(
                scriptName, reminders_util.title_options_DBpedia_YAGO, reminders_util.message_DBpedia_YAGO, True
            )
        firstTime = True


knowledge_graphs_var.trace_add("write", knowledge_graph_chosen)


def clear(e):
    knowledge_graphs_var.set("")
    clear_ontology_list()
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the warnings run() gave, before it starts."""
    if not knowledge_graphs_var.get():
        return "Choose a knowledge graph"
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
    "The world of emotions and sentiments": "TIPS_NLP_The world of emotions and sentiments.pdf",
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
    "Annotator YAGO",
    "Annotator Wikipedia",
    "YAGO (schema.org) ontology classes",
    "The world of emotions and sentiments",
    "W3C, OWL, RDF, SPARQL",
    "Annotator dictionary",
    "Annotator extractor",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "knowledge_graphs")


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
