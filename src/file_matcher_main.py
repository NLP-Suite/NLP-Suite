# Written by Roberto Franzosi December 2019

import sys

import GUI_util
import IO_libraries_util

if IO_libraries_util.install_all_Python_packages(GUI_util.window, "file_matcher.py", ["csv", "tkinter", "os"]) == False:
    sys.exit(0)

import os
import tkinter as tk

import file_matcher_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_user_interface_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputPath = GUI_util.input_main_dir_path.get()
    outputPath = GUI_util.output_dir_path.get()
    selectedCsvFile_var = globals()["selectedCsvFile_var"].get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    # "Any" in the menus, "*" for the util (Cora, 10 Dec: show * as Any)
    source_extension_var = "*" if source_file_type_menu_var.get() in ("Any", "") else source_file_type_menu_var.get()
    target_extension_var = "*" if target_file_type_menu_var.get() in ("Any", "") else target_file_type_menu_var.get()
    matching_var = globals()["matching_var"].get()
    copy_var = globals()["copy_var"].get()
    move_var = globals()["move_var"].get()
    character_value = character_value_var.get()
    number_of_items = whole_number(number_of_items_var, 1)

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis start", "Started running File Matcher at", True, "", True, "", False
    )

    file_matcher_util.run_default(
        GUI_util.window,
        [inputPath],
        outputPath,
        selectedCsvFile_var,
        openOutputFiles,
        matching_var,
        source_extension_var,
        target_extension_var,
        copy_var,
        move_var,
        character_value,
        number_of_items,
    )

    # outputFilename=''
    # i=0
    # fieldnames = []
    # currentSubfolder=os.path.basename(os.path.normpath(inputPath))

    # For cases where matching files beginning with a dot (.); like files in the current directory or hidden files on Unix based system, use the os.walk
    # import glob
    # include_subdir_var
    # for filename in glob.iglob(inputPath + os.sep+ '*.'+by_file_type_var, recursive=True):
    #      print(filename)

    # root: Current path which is "walked through"
    # subdirs: Files in root of type directory
    # files: Files in current root (not in subdirs) of type other than directory

    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis end", "Finished running File matcher at", True, "", True, startTime, False
    )

    # if i > 0:
    # 	mb.showwarning(title='File matcher', message=str(i) + ' files have been matched.')
    # 	filesToOpen=[]
    # 	filesToOpen.append(os.path.join(outputPath,outputFilename))
    # 	IO_util.OpenOutputFiles(GUI_util.window,True,filesToOpen)
    # else:
    # 	mb.showwarning(title='File matcher', message='No files have been matched.')


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
# noi = file_filename_matcher_GUI.number_of_items_value.get()
# print("Number of items: ", noi)
# print("Type: ", type(file_filename_matcher_GUI.number_of_items_var.get()))
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=400,  # height at brief display
    GUI_height_full=440,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for File Matcher"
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
config_input_output_numeric_options = [0, 1, 0, 1]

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
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("file_matcher", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


selectedCsvFile_var = tk.StringVar()  # no longer asked for: run_default never read the csv (1.6.58)
find_var = tk.IntVar()
source_file_type_menu_var = tk.StringVar()
target_file_type_menu_var = tk.StringVar()
matching_var = tk.IntVar()
character_value_var = tk.StringVar()
number_of_items_var = tk.IntVar()
include_exclude_var = tk.IntVar()
copy_var = tk.IntVar()
move_var = tk.IntVar()

find_var.set(1)
source_file_type_menu_var.set("Any")
target_file_type_menu_var.set("Any")
matching_var.set(1)
character_value_var.set("_")
number_of_items_var.set(2)
include_exclude_var.set(1)
copy_var.set(0)
move_var.set(0)

EXTENSIONS = [
    "Any",
    "bmp",
    "csv",
    "doc",
    "docx",
    "gexf",
    "html",
    "jpg",
    "kml",
    "pdf",
    "png",
    "tif",
    "txt",
    "xls",
    "xlsm",
    "xlsx",
]

types_row = theme.row_frame(P)
pack(theme.label(types_row, "Match files of type"), 6)
source_file_type_menu = pack(theme.menu_button(types_row, EXTENSIONS, source_file_type_menu_var), 10)
pack(theme.label(types_row, "with files of type"), 6)
target_file_type_menu = pack(theme.menu_button(types_row, EXTENSIONS, target_file_type_menu_var), 0)
place_row(types_row, "types")

# Exact match / Partial match was one tick that changed its own label (1.6.58: a menu writing matching_var)
MATCHING = {"The whole filename": 1, "Its first items": 0}
matching_choice_var = tk.StringVar(value="The whole filename")
matching_row = theme.row_frame(P)
pack(theme.label(matching_row, "Match on"), 6)
matching_menu = pack(theme.menu_button(matching_row, list(MATCHING), matching_choice_var))
separator_label = pack(theme.label(matching_row, "Separator"), 6)
character_value = pack(theme.text_field(matching_row, character_value_var, 3))
items_label = pack(theme.label(matching_row, "Items"), 6)
number_of_items_value = pack(theme.stepper(matching_row, number_of_items_var, low=1, high=20), 0)
place_row(matching_row, "matching")
matching_choice_var.trace_add("write", lambda *a: matching_var.set(MATCHING[matching_choice_var.get()]))
GUI_IO_util.show_when(
    lambda: matching_var.get() == 0,
    [matching_var],
    separator_label,
    character_value,
    items_label,
    number_of_items_value,
)

# COPY and MOVE were two ticks that excluded each other (1.6.58: a menu writing copy_var and move_var)
THEN = {"List them only": (0, 0), "Copy them to output": (1, 0), "Move them to output": (0, 1)}
then_var = tk.StringVar(value="List them only")


def then_chosen(*args):
    copy, move = THEN[then_var.get()]
    copy_var.set(copy)
    move_var.set(move)


then_var.trace_add("write", then_chosen)
then_row = theme.row_frame(P)
pack(theme.label(then_row, "Matched files"), 6)
pack(theme.menu_button(then_row, list(THEN), then_var), 0)
place_row(then_row, "copy_move")


def clear(e):
    source_file_type_menu_var.set("Any")
    target_file_type_menu_var.set("Any")
    matching_choice_var.set("The whole filename")
    then_var.set("List them only")
    GUI_util.tips_dropdown_field.set("Open TIPS files")


window.bind("<Escape>", clear)


def whole_number(var, default):
    """An IntVar's value, or default when its field is empty or not a number (Tk raises on .get())."""
    try:
        return int(var.get())
    except (tk.TclError, ValueError):
        return default


def run_reason():
    """Why Run waits (GUI_util.run_requirement)."""
    if matching_var.get() == 0:
        if not character_value_var.get():
            return "Type the separator"
        if whole_number(number_of_items_var, 0) < 1:
            return "Set the number of items"
    return ""


GUI_util.run_requirement = run_reason


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "File manager": "TIPS_NLP_File manager.pdf",
    "File handling in NLP Suite": "TIPS_NLP_File handling in NLP Suite.pdf",
    "Filename checker": "TIPS_NLP_Filename checker.pdf",
    "Filename matcher": "TIPS_NLP_Filename matcher.pdf",
    "File classifier (By date)": "TIPS_NLP_File classifier (By date).pdf",
    "File classifier (By NER)": "TIPS_NLP_File classifier (By NER).pdf",
    "File content checker & converter": "TIPS_NLP_File checker & converter & cleaner.pdf",
    "Text encoding (utf-8)": "TIPS_NLP_Text encoding (utf-8).pdf",
    "Spelling checker": "TIPS_NLP_Spelling checker.pdf",
    "File merger": "TIPS_NLP_File merger.pdf",
    "File splitter": "TIPS_NLP_File splitter.pdf",
}
TIPS_options = (
    "Filename matcher",
    "File handling in NLP Suite",
    "File manager",
    "Filename checker",
    "File classifier (By date)",
    "File classifier (By NER)",
    "File content checker & converter",
    "Text encoding (utf-8)",
    "Spelling checker",
    "File merger",
    "File splitter",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "file_matcher")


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
