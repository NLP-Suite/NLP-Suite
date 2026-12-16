# Written by Roberto Franzosi, May 2021

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(GUI_util.window, "IO_setup_main", ["os", "tkinter", "argparse"])
    == False
):
    sys.exit(0)

# IO config are saved in config_util.save_IO_config after checking values in NLP_setup_update.exit_window

import argparse
import os
import tkinter as tk
import tkinter.messagebox as mb

import customtkinter as ctk

import config_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import reminders_util

if __name__ == "__main__":
    # get arguments from command line
    parser = argparse.ArgumentParser(description="Setup Input/Output Options")
    # print('in setup parser',str(parser))
    # blanks in the config_filename will break the argparse algorithm
    parser.add_argument(
        "--config_option",
        type=str,
        dest="config_option",
        default="",
        help="a string to hold the I/O configuration for the GUI, e.g., 1,0,0,1",
    )
    parser.add_argument(
        "--config_filename",
        type=str,
        dest="config_filename",
        default="",
        help="a string to hold the config filename containing the selected I/O options, e.g., NLP_default_IO_config.csv",
    )
    args = parser.parse_args()
    config_input_output_numeric_options = args.config_option
    config_filename = args.config_filename
    # print('in setup config_input_output_numeric_options',str(config_input_output_numeric_options))
    # print('in setup config_filename',config_filename)
    if len(config_input_output_numeric_options) == 0:
        mb.showwarning(
            title="Warning",
            message="You are running the IO_setup_main as a standalone. Although all _main scripts can be run independently as standalone GUIs, this particularly script cannot. It can only be opened via another GUI script. Sorry!\n\nThe GUI will close after clicking OK.",
        )
        sys.exit(0)
    # convert config_option string to list
    # config_option is the I/O configuration for the specific GUI, e.g. [0,1,0,1]
    config_input_output_numeric_options = config_input_output_numeric_options.split(", ")
    config_input_output_numeric_options = list(map(int, config_input_output_numeric_options))

# RUN section ______________________________________________________________________________________________________________________________________________________

# There are no commands in the IO_setup GUI

# GUI section ______________________________________________________________________________________________________________________________________________________

if config_filename == "NLP_menu_config.csv":
    config_filename = "NLP_default_IO_config.csv"
config_file_label = config_filename
if "default" in config_file_label:
    config_file_label = "Default I/O configuration, to be saved to: " + config_file_label
else:
    config_file_label = "GUI-specific I/O configuration, to be saved to: " + config_file_label

head, scriptName = os.path.split(os.path.basename(__file__))

GUI_label = "Graphical User Interface (GUI) for Setting Up Input/Output, I/O, Options (" + config_file_label + ")"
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

# each GUI comes with the config_option specified  for the script,
# 	e.g., [2,1,0,1] when both an input file of type txt or an input dir are valid options
# 		  [0,1,0,1] in this case ONLY an inout Dir is a valid option

# define variables
y_multiplier_integer = 0
IO_configuration_upon_entry = ""
# GUI_size is reset many times in the script
GUI_width = str(GUI_IO_util.get_GUI_width(2))
GUI_size = GUI_width + "x250"

filename_embeds_multiple_items_var = tk.IntVar()

filename_embeds_date_var = tk.IntVar()
date_format_var = tk.StringVar()
items_separator_var = tk.StringVar()
date_position_var = tk.IntVar()
sort_order_var = tk.StringVar()

# either input file or dir (for corpus) and no secondary dir
if (
    (config_input_output_numeric_options[0] == 0 and config_input_output_numeric_options[1] != 0)
    or (config_input_output_numeric_options[0] != 0 and config_input_output_numeric_options[1] == 0)
) and config_input_output_numeric_options[2] == 0:
    GUI_size = GUI_width + "x320"

# either input file or dir (for corpus) and secondary dir
if (
    (config_input_output_numeric_options[0] == 0 and config_input_output_numeric_options[1] != 0)
    or (config_input_output_numeric_options[0] != 0 and config_input_output_numeric_options[1] == 0)
) and config_input_output_numeric_options[2] != 0:
    GUI_size = GUI_width + "x360"

# both input file and dir (for corpus) and no secondary dir
if (
    config_input_output_numeric_options[0] != 0
    and config_input_output_numeric_options[1] != 0
    and config_input_output_numeric_options[2] == 0
):
    GUI_size = GUI_width + "x360"

# both input file and dir (for corpus) and secondary dir
if (
    config_input_output_numeric_options[0] != 0
    and config_input_output_numeric_options[1] != 0
    and config_input_output_numeric_options[2] != 0
):
    GUI_size = GUI_width + "x380"

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, False, "")
# the rows go in the options card (1.6.58): built in it, so their light surfaces sit on the card's white
parent = GUI_IO_util.grid_container if GUI_IO_util.grid_container is not None else window

# check the GUI specific IO options against the default options in NLP_default_IO_config.csv
# warning the user for any discrepancy

# the selection of files and directories is done in GUI_util, which in turn calls
#   selectFile or selectDirectory in IO_files_util
# initial folders are setup in IO_files_util


config_input_output_alphabetic_options, missing_IO, config_file_exists = config_util.read_config_file(
    config_filename, config_input_output_numeric_options
)
# set existing GUI options

# TODO Must relay the widget here to display hover-over information, although the widget has been laid in GUI_util
# the index for config_input_output_numeric_options starts at 0 with I/O configuration label

# each row's ⓘ help (row_help), 1.6.58; the input file's depends on the file type the calling GUI reads:
# 1 CoNLL, 2 txt, 3 csv, 4 any, 5 txt or html, 6 txt or csv
FILE_HELP = {
    1: GUI_IO_util.msg_CoNLL,
    2: GUI_IO_util.msg_txtFile,
    3: GUI_IO_util.msg_csvFile,
    4: GUI_IO_util.msg_anyFile,
    5: GUI_IO_util.msg_txt_htmlFile,
    6: GUI_IO_util.msg_csv_txtFile,
}
INPUT_DIR_HELP = GUI_IO_util.help_text("NLP_setup_IO", "INPUT_DIR_HELP")
SECONDARY_DIR_HELP = GUI_IO_util.help_text("NLP_setup_IO", "SECONDARY_DIR_HELP")
OUTPUT_DIR_HELP = GUI_IO_util.help_text("NLP_setup_IO", "OUTPUT_DIR_HELP")
MULTIPLE_ITEMS_HELP = GUI_IO_util.help_text("NLP_setup_IO", "MULTIPLE_ITEMS_HELP")
DATE_HELP = GUI_IO_util.help_text("NLP_setup_IO", "DATE_HELP")

Error = False
# FILE INPUT
file_type = config_input_output_numeric_options[0]
if file_type != 0:
    # config_input_output_alphabetic_options[0][1] != '':  # input filename
    label = ""
    list_item = 0
    if (
        config_input_output_alphabetic_options[0][4] != ""
        and "Date: " not in config_input_output_alphabetic_options[0][1]
    ):
        # the index for config_input_output_numeric_options starts at 0 with I/O configuration label
        # [0][4] [0][3] and [0][5] contain date format, item character separator, and date position
        try:
            label = (
                "  (Date: "
                + str(config_input_output_alphabetic_options[0][4])
                + ", "
                + str(config_input_output_alphabetic_options[0][3])
                + ", "
                + str(config_input_output_alphabetic_options[0][5])
                + ")"
            )
        except Exception:
            Error = True

    # head, tail = os.path.split(config_input_output_alphabetic_options[0][1])

    GUI_util.inputFilename.set(config_input_output_alphabetic_options[0][1] + label)

    inputFile_lb = theme.value_field(parent, GUI_util.inputFilename, width=0, display=theme.short_IO_path)

    date_hover_over_label = ""
    date_hover_over_label = ""
    if "  (Date: " in label:
        filename_embeds_multiple_items_var.set(1)
        filename_embeds_date_var.set(1)
        date_hover_over_label = (
            "The input file has a date embedded in the filename with the following values:\n"
            "for date format, date character(s) separator, and date position in filename.\n"
            "Date format: "
            + str(config_input_output_alphabetic_options[0][4])
            + " Date character(s) separator: "
            + str(config_input_output_alphabetic_options[0][3])
            + " Date position: "
            + str(config_input_output_alphabetic_options[0][5])
        )
    else:
        filename_embeds_date_var.set(0)
        date_hover_over_label = "The input file has no date embedded in the filename"
    # place widget with hover-over info
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.entry_box_x_coordinate,
        y_multiplier_integer,
        inputFile_lb,
        False,
        False,
        False,
        False,
        90,
        GUI_IO_util.IO_configuration_menu,
        row_help=FILE_HELP[file_type] + GUI_IO_util.msg_save_uponClose if file_type in FILE_HELP else None,
    )
    theme.add_field_hover(inputFile_lb, date_hover_over_label)  # on the field's own hover, under the whole path

# TODO Must relay the widget here to display hover-over information, although the widget has been laid in GUI_util
# DIR INPUT
if config_input_output_numeric_options[1] != 0:  # input dir
    # example ['Input files directory', 'C:/Users/rfranzo/Desktop/NLP-Suite/lib/sampleData/newspaperArticles (Date: mm-dd-yyyy _ 4)', '3', '_', 'mm-dd-yyyy', '4']
    list_item = 1
    label = ""
    date_hover_over_label = ""
    # config_input_output_alphabetic_options[1][1] is the dir path;
    # if it contains a date it will be displayed as follows:
    #   C:/Users/rfranzo/Desktop/NLP-Suite/lib/sampleData/newspaperArticles (Date: mm-dd-yyyy _ 4)

    if (
        config_input_output_alphabetic_options[1][4] != ""
    ):  # and not 'Date: ' in config_input_output_alphabetic_options[1][1]: # there is date format
        GUI_util.inputFilename.set("")
        # the index for config_input_output_numeric_options starts at 0 with I/O configuration label
        # [1][4] [1][3] and [1][5] contain date format, item character separator, and date position
        try:
            label = (
                "  (Date: "
                + str(config_input_output_alphabetic_options[1][4])
                + ", "
                + str(config_input_output_alphabetic_options[1][3])
                + ", "
                + str(config_input_output_alphabetic_options[1][5])
                + ")"
            )
        except Exception:
            Error = True
    if "Date:" not in config_input_output_alphabetic_options[1][1]:
        GUI_util.input_main_dir_path.set(config_input_output_alphabetic_options[1][1] + label)
    else:
        GUI_util.input_main_dir_path.set(config_input_output_alphabetic_options[1][1])

    inputMainDir_lb = theme.value_field(parent, GUI_util.input_main_dir_path, width=0, display=theme.short_IO_path)
    date_hover_over_label = ""
    if "  (Date: " in label:
        filename_embeds_multiple_items_var.set(1)
        filename_embeds_date_var.set(1)
        # the index for config_input_output_numeric_options starts at 0 with I/O configuration label
        # [1][4] [1][3] and [1][5] contain date format, item character separator, and date position
        date_hover_over_label = (
            "The txt files in the input directory contain a date embedded in the filename with the following values:\n"
            + "Date format: "
            + str(config_input_output_alphabetic_options[1][4])
            + " Date character(s) separator: "
            + str(config_input_output_alphabetic_options[1][3])
            + " Date position: "
            + str(config_input_output_alphabetic_options[1][5])
        )
    else:
        filename_embeds_date_var.set(0)
        date_hover_over_label = "The txt files in the selected input directory have no date embedded in the filename"

    # place widget with hover-over info
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.entry_box_x_coordinate,
        y_multiplier_integer,
        inputMainDir_lb,
        False,
        False,
        False,
        False,
        90,
        GUI_IO_util.IO_configuration_menu,
        row_help=INPUT_DIR_HELP,
    )
    theme.add_field_hover(inputMainDir_lb, date_hover_over_label)  # on the field's own hover, under the whole path

# the secondary and output directory rows are GUI_util's: their ⓘ goes on the row here
if config_input_output_numeric_options[2] != 0:  # input secondary dir
    GUI_util.input_secondary_dir_path.set(config_input_output_alphabetic_options[2][1])
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window, GUI_IO_util.help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", SECONDARY_DIR_HELP
    )

# output dir
if config_input_output_numeric_options[3] != 0:  # output dir
    GUI_util.output_dir_path.set(config_input_output_alphabetic_options[3][1])
    y_multiplier_integer = GUI_IO_util.place_help_button(
        window, GUI_IO_util.help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", OUTPUT_DIR_HELP
    )


def activate_fields(*args):
    # print("filename_embeds_multiple_items_var.get()",filename_embeds_multiple_items_var.get())
    if filename_embeds_multiple_items_var.get():
        item_separator.configure(state="normal")
        sort_order_menu.configure(state="normal")
        date_checkbox.configure(state="normal")
    else:
        # date_checkbox.configure(state='disabled')
        item_separator.configure(state="disabled")
        items_separator_var.set("_")
        sort_order_menu.configure(state="disabled")
        sort_order_var.set("0")
        # filename_embeds_date_var.set(0)

    if filename_embeds_date_var.get():
        if not filename_embeds_multiple_items_var.get():
            mb.showwarning(
                title="Warning",
                message='You have selected the option of a date embedded in filename(s) but you have not ticked the checkbox "Filename embeds multiple itmes" and the "Separator" character(s).\n\nUnless your filenames are in the format 1981.txt, 1982.txt,... or 12-21-1995.txt, 12-22-1995.txt, ... with the date field as the only item in the filenames, you should tick the checkbox "Filename embeds multiple itmes" and the select the "Separator" character(s), otherwse the default "_" character separator will be used.',
            )
        date_format_menu.configure(state="normal")
        date_position_menu.configure(state="normal")
    else:
        date_format_var.set("")
        date_position_var.set(0)
        date_format_menu.configure(state="disabled")
        date_position_menu.configure(state="disabled")


filename_embeds_multiple_items_var.set(0)
filename_embeds_multiple_items_checkbox = theme.checkbox(
    parent, "Filename embeds multiple items", filename_embeds_multiple_items_var, command=activate_fields
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    filename_embeds_multiple_items_checkbox,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "Tick the checkbox if the filename(s) used as your corpus embed multiple items.\nThe filename New York Time_01-15-1999_4_3 contains "
    "the newspaper name, the date of publication, the page number, and the column number."
    "\nPoint at or click the ⓘ for more information.",
    row_help=MULTIPLE_ITEMS_HELP,
)

items_separator_lb = theme.label(parent, "Separator")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.entry_box_x_coordinate, y_multiplier_integer, items_separator_lb, True
)


def get_list_item():
    list_item = None
    # check path value in config file
    if str(config_input_output_alphabetic_options[0][1]) != "":  # input file
        list_item = 0
    if str(config_input_output_alphabetic_options[1][1]) != "":  # input dir
        list_item = 1
    if str(config_input_output_alphabetic_options[2][1]) != "":  # input secondary dir
        list_item = 2
    return list_item


def set_default_options():
    list_item = get_list_item()
    # print('list_item',str(list_item))
    if list_item == None:
        return
    # the index for config_input_output_alphabetic_options starts at 0 with I/O configuration label

    # set sort order
    # print("config_input_output_alphabetic_options",str(config_input_output_alphabetic_options))
    # print("config_input_output_alphabetic_options [list_item][1])",str(config_input_output_alphabetic_options[list_item][1]))
    # print("config_input_output_alphabetic_options [list_item][2])",str(config_input_output_alphabetic_options[list_item][2]))
    if config_input_output_alphabetic_options[list_item][2] != "":
        sort_order_var.set(config_input_output_alphabetic_options[list_item][2])
    else:
        sort_order_var.set("0")  # default value

    # set item separator
    if config_input_output_alphabetic_options[list_item][3] != "":
        filename_embeds_multiple_items_var.set(1)
        items_separator_var.set(config_input_output_alphabetic_options[list_item][3])
    else:
        items_separator_var.set("_")  # default value

    # set date format
    if (
        config_input_output_alphabetic_options[list_item][4] != ""
        and config_input_output_alphabetic_options[list_item][4] != "0"
    ):
        filename_embeds_date_var.set(1)
        date_format_var.set(config_input_output_alphabetic_options[list_item][4])
    else:
        date_format_var.set("")  # default value mm-dd-yyyy

    # set date position
    if (
        config_input_output_alphabetic_options[list_item][5] != ""
        and config_input_output_alphabetic_options[list_item][5] != "0"
    ):
        date_position_var.set(config_input_output_alphabetic_options[list_item][5])
    else:
        date_position_var.set(0)


set_default_options()

item_separator = ctk.CTkEntry(
    parent,
    textvariable=items_separator_var,
    width=40,
    height=28,
    font=theme.font(13),
    fg_color=theme.CARD,
    border_color=theme.BUTTON_BORDER,
    border_width=1,
    corner_radius=theme.CORNER,
    text_color=theme.TEXT,
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_reminders_x_coordinate,  # date_format_coordinate
    y_multiplier_integer,
    item_separator,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_indented_coordinate,
    "Enter the character(s) that separates different items embedded in filenames (default _)."
    "\nIn New York Time_01-15-1999_4_3, _ is the character separating the 3 items embedded in filename: newspaper name, date, page number, column number."
    "\nPoint at or click the ⓘ for more information.",
)

sort_order_lb = theme.label(parent, "Sort order")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_setup_x_coordinate,  # date_position_lb_coordinate
    y_multiplier_integer,
    sort_order_lb,
    True,
)

sort_order_menu = theme.menu_button(parent, [str(i) for i in range(1, 10)], sort_order_var)

# sort_order = tk.Entry(window, textvariable=sort_order_var, width=10)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.date_position_coordinate,
    y_multiplier_integer,
    sort_order_menu,
    False,
    False,
    False,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "Select the position in the filename for sorting filenames, with multiple embedded items, when read into any NLP Suite algorithms."
    "\nDefault order is alphabetical. When sorting by one item (e.g., a date in item position 3), enter 3 and the rest will be added automatically."
    "\nPoint at or click the ⓘ for more information.",
)

set_default_options()

# date_checkbox = tk.Checkbutton(window, text='Filename embeds date', state='disabled', variable=filename_embeds_date_var, onvalue=1, offvalue=0)
date_checkbox = theme.checkbox(parent, "Filename embeds date", filename_embeds_date_var, command=activate_fields)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    date_checkbox,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "Tick the checkbox if the filename(s) used as your corpus embed a date (e.g, New York Time_01-15-1999_4_3)."
    "\nThe NLP Suite will use the date information in various algorithms (e.g., Ngrams VIEWER, dynamic Gephi network graphs, dynamic GIS maps, interactive timeline charts)."
    "\nPoint at or click the ⓘ for more information.",
    row_help=DATE_HELP,
)


date_format_lb = theme.label(parent, "Date format")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.entry_box_x_coordinate, y_multiplier_integer, date_format_lb, True
)


date_format_menu = theme.menu_button(
    parent, ["mm-dd-yyyy", "dd-mm-yyyy", "yyyy-mm-dd", "yyyy-dd-mm", "yyyy-mm", "yyyy"], date_format_var
)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_reminders_x_coordinate,  # date_format_coordinate
    y_multiplier_integer,
    date_format_menu,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.date_format_coordinate,
    "Select the date type embedded in your filename",
)

# set_default_options()

date_position_menu_lb = theme.label(parent, "Date item position")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_setup_x_coordinate,  # date_position_lb_coordinate
    y_multiplier_integer,
    date_position_menu_lb,
    True,
)


# the index for config_input_output_alphabetic_options starts at 0 with I/O configuration label
try:
    old_config = config_input_output_alphabetic_options[list_item][5]
    if (
        config_input_output_alphabetic_options[list_item][5] != ""
        and config_input_output_alphabetic_options[list_item][5] != "0"
    ):
        date_position_var.set(config_input_output_alphabetic_options[list_item][5])
except Exception:
    current_IO_configuration_str = ["", "", "", ""]
    # config_input_output_alphabetic_options[list_item].append(config_input_output_alphabetic_options[list_item][4])
# if config_input_output_alphabetic_options[list_item][5]!='':
#     date_position_var.set(config_input_output_alphabetic_options[list_item][5])
# else:
#     date_position_var.set(2) # default value

date_position_menu = theme.menu_button(parent, [str(i) for i in range(1, 10)], date_position_var)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.date_position_coordinate,
    y_multiplier_integer,
    date_position_menu,
    False,
    False,
    False,
    False,
    90,
    GUI_IO_util.open_reminders_x_coordinate,
    "Select the position in the filename of the date item, starting with 1 if the date is the first item in the filename."
    "\nIn New York Time_01-15-1999_4_3, 2 is the date position as the second embedded item."
    "\nPoint at or click the ⓘ for more information.",
)

# activate_fields()

err_msg = ""
if config_filename == "NLP_default_IO_config.csv":
    # the index for config_input_output_alphabetic_options starta at 0
    if (
        config_input_output_alphabetic_options[0][0] == "" and config_input_output_alphabetic_options[1][0] == ""
    ) or config_input_output_alphabetic_options[3][0] == "":
        err_msg = "Please, enter the missing Input/Output information.\n\n"
    if (config_input_output_alphabetic_options[0][0] != "") or config_input_output_alphabetic_options[1][0] != "":
        # check the input filename
        if (config_input_output_alphabetic_options[0][0] != "") and config_input_output_numeric_options[0] == 0:
            err_msg = (
                "The Default I/O configuration used by all scripts in the NLP Suite is currently set up with a FILE in input.\n\n"
                "But the current script expects a DIRECTORY in input.\n\n"
            )
        # check the input directory
        if (config_input_output_alphabetic_options[1][0] != "") and config_input_output_numeric_options[1] == 0:
            # 1 for CoNLL file
            # 2 for TXT file
            # 3 for csv file
            # 4 for any type of file
            # 5 for txt or html
            # 6 for txt or csv
            if config_input_output_numeric_options[0] == 1:
                file_type = "CoNLL"
            elif config_input_output_numeric_options[0] == 2:
                file_type = "txt"
            elif config_input_output_numeric_options[0] == 3:
                file_type = "csv"
            elif config_input_output_numeric_options[0] == 4:
                file_type = "any type"
            elif config_input_output_numeric_options[0] == 5:
                file_type = "txt or HTML"
            elif config_input_output_numeric_options[0] == 6:
                file_type = "txt or csv"
            err_msg = (
                "The Default I/O configuration used by all scripts in the NLP Suite is currently set up with a DIRECTORY in input.\n\n"
                "But the current script expects a " + file_type + " FILE in input.\n\n"
            )
            err_msg = (
                err_msg
                + "If you change the Default I/O configuration, the new I/O configuration will be used by all scripts in the NLP Suite.\n\n"
                "If this is not what you wish to do, you should CLOSE the I/O Setup GUI w/o saving any changes and use the GUI-specific I/O configuration for this specific script."
            )

videos_lookup = {"Setup Input/Output (I/O) options": ""}
videos_options = "Setup Input/Output (I/O) options"

TIPS_lookup = {
    "Setup input-output options": "TIPS_NLP_Setup INPUT-OUTPUT options.pdf",
    "Date embedded in filename": "TIPS_NLP_Date embedded in filename.pdf",
}
TIPS_options = "Setup input-output options", "Date embedded in filename"


def changed_filename(tracedInputFile, tracedInputDir):
    if tracedInputDir != "":
        if tracedInputDir != config_input_output_alphabetic_options[1][1]:
            filename_embeds_multiple_items_var.set(0)
            filename_embeds_date_var.set(0)

    if tracedInputFile != "":
        if tracedInputFile != config_input_output_alphabetic_options[0][1]:
            filename_embeds_multiple_items_var.set(0)
            filename_embeds_date_var.set(0)

    activate_fields()


GUI_util.input_main_dir_path.trace_add(
    "write", lambda x, y, z: changed_filename(GUI_util.inputFilename.get(), GUI_util.input_main_dir_path.get())
)
# must trace on input_main_dir_path, rather than inputFilename,
#   because inputFilename is set BEFORE input_main_dir_path in GUI_util and it is not up-to-date
GUI_util.inputFilename.trace_add(
    "write", lambda x, y, z: changed_filename(GUI_util.inputFilename.get(), GUI_util.input_main_dir_path.get())
)


# the string is built when entering the GUI and when hitting CLOSE to check whether any changes have been made
#   warning the user
def get_IO_options_str():
    if not filename_embeds_multiple_items_var.get() and not filename_embeds_date_var.get():
        # sort order, character separator, date format, date item position
        IO_options_str = "''" + ", " + "''" + ", " + "''" + ", " + "0"
    else:
        IO_options_str = items_separator_var.get() + ", " + str(sort_order_var.get())
        if filename_embeds_date_var.get():
            IO_options_str = IO_options_str + ", " + date_format_var.get() + ", " + str(date_position_var.get())

    input_output_options = (
        GUI_util.inputFilename.get()
        + ", "
        + GUI_util.input_main_dir_path.get()
        + ", "
        + GUI_util.input_secondary_dir_path.get()
        + ", "
        + GUI_util.output_dir_path.get()
    )
    IO_options_str = IO_options_str + ", " + input_output_options
    return IO_options_str


def get_IO_options_list(saving=False):

    # config_input_output_alphabetic_options is a double list, each sublist of 6 items:
    #   label, path, sort order, + 3 date items [[],[],...]
    # e.g., [['', '', '', ''], ['C:/Users/rfranzo/Desktop/NLP-Suite/lib/sampleData/newspaperArticles', 'mm/dd/yyyy', '_', '4'], ['', '', '', ''], ['C:/Program Files (x86)/NLP_backup/Output', '', '', '']]

    # build current options config_input_output_alphabetic_options, a list of 6 items:
    #   label, path, sort order, + 3 date items [[],[],...]

    # config_util.get_template_config_csv_file(config_input_output_numeric_options, config_input_output_alphabetic_options)

    # different types of input files
    # the index for config_input_output_alphabetic_options starts at 0 with I/O configuration label
    #   e.g., fileType='Input csv CoNLL filename with path'
    fileType = config_util.getFiletype(config_input_output_numeric_options)

    inputFilename_list = []
    input_item_date = []

    # filename_embeds_date_var, date_format_var, items_separator_var, date_position_var
    #   are all local to this GUI rather than on GUI_util
    # @@@
    # if filename_embeds_multiple_items_var.get():
    #     input_item_date.append(items_separator_var.get())
    #     input_item_date.append(sort_order_var.get())
    #     inputFilename_list.append(items_separator_var.get())
    #     if not '...' in sort_order_var.get():
    #         inputFilename_list.append(sort_order_var.get())

    if filename_embeds_date_var.get():
        input_item_date.append(date_format_var.get())
        input_item_date.append(date_position_var.get())
        date_label = (
            " (Date: "
            + str(date_format_var.get())
            + " "
            + str(items_separator_var.get())
            + " "
            + str(int(date_position_var.get()))
            + ")"
        )
    else:
        date_label = ""
        # character separator, date format, date position
        input_item_date = ["", "", ""]
    # @@@
    # print("date_label",date_label)

    # input file -------------------------------------------------------------------------

    inputFilename_list.append(fileType)
    if not filename_embeds_date_var.get():
        fileName_no_date = IO_files_util.open_file_removing_date_from_filename(
            window, GUI_util.inputFilename.get(), False
        )
        GUI_util.inputFilename.set(fileName_no_date)

    # enter date in path field of config file
    if GUI_util.inputFilename.get() != "":
        strValue = GUI_util.inputFilename.get().split(" (Date", 6)[0]
        # will trigger trace
        if not saving:
            GUI_util.inputFilename.set(strValue + date_label)
        inputFilename_list.append(strValue + date_label)
    else:
        inputFilename_list.append("")

    # append sort order and separator
    # unfortunately, the sort order is saved as first column in the config file and separator second,
    #   contrary to the display in the IO setup GUI)
    if filename_embeds_multiple_items_var.get():
        if "..." not in sort_order_var.get():
            if GUI_util.inputFilename.get() != "":
                # @@@
                inputFilename_list.append(sort_order_var.get())
                inputFilename_list.append(items_separator_var.get())  # append items separator
            else:
                inputFilename_list.append("")  # append sort order
                inputFilename_list.append("")  # append items separator
        else:
            inputFilename_list.append("")  # append sort order
    else:
        inputFilename_list.append("")  # append sort order
        inputFilename_list.append("")  # append items separator

    # append date items
    if GUI_util.inputFilename.get() != "":
        inputFilename_list.extend(input_item_date)
    else:
        # character separator, date format, date position
        inputFilename_list.extend(["", "", ""])

    # input main dir -------------------------------------------------------------------------

    inputDir_list = []
    inputDir_list.append("Input files directory")
    if not filename_embeds_date_var.get():
        directory_no_date = IO_files_util.open_directory_removing_date_from_directory(
            window, GUI_util.input_main_dir_path.get(), False
        )
        GUI_util.input_main_dir_path.set(directory_no_date)

    # enter date in path field of config file
    if GUI_util.input_main_dir_path.get() != "":
        strValue = GUI_util.input_main_dir_path.get().split(" (Date", 6)[0]
        # will trigger trace
        if not saving:
            GUI_util.input_main_dir_path.set(strValue + date_label)
        inputDir_list.append(strValue + date_label)
    else:
        inputDir_list.append("")

    # append sort order and separator
    # unfortunately, the sort order is saved as first column in the config file and separator second,
    #   contrary to the display in the IO setup GUI)
    if "..." not in sort_order_var.get():
        if GUI_util.input_main_dir_path.get() != "":
            inputDir_list.append(sort_order_var.get())
            inputDir_list.append(items_separator_var.get())  # append items separator
        else:
            inputDir_list.append("")  # append sort order
            inputDir_list.append("")  # append items separator
    else:
        inputDir_list.append("")  # append sort order
        inputDir_list.append("")  # append items separator

    # append date items
    if GUI_util.input_main_dir_path.get() != "":
        inputDir_list.extend(input_item_date)
    else:
        # character separator, date format, date position
        inputDir_list.extend(["", "", ""])

    # input secondary dir

    # sort order, character separator, date format, date position
    input_item_date = ["", "", ""]  # secondary dir and output dir do not have dates

    inputDir2_list = []
    # inputDir2_list.extend([GUI_util.input_secondary_dir_path.get(), '','',''])
    # if GUI_util.input_secondary_dir_path.get()!='':
    inputDir2_list.append("Input files secondary directory")
    if GUI_util.input_secondary_dir_path.get() != "":
        inputDir2_list.append(GUI_util.input_secondary_dir_path.get())
    else:
        inputDir2_list.append("")

    if "..." not in sort_order_var.get():
        if GUI_util.input_secondary_dir_path.get() != "":
            inputDir2_list.append(sort_order_var.get())
            inputDir2_list.append(items_separator_var.get())
        else:
            inputDir2_list.append("")
            inputDir2_list.append("")
    else:
        inputDir2_list.append("")
        inputDir2_list.append("")

    inputDir2_list.extend(input_item_date)

    # output dir

    # the output does not have separator, sort and date fields
    outputDir_list = []
    # outputDir_list.extend([GUI_util.output_dir_path.get(), '','',''])
    # if GUI_util.output_dir_path.get()!='':
    outputDir_list.append("Output files directory")
    if GUI_util.output_dir_path.get() != "":
        outputDir_list.append(GUI_util.output_dir_path.get())
    else:
        outputDir_list.append("")
    outputDir_list.append("")  # sort order
    outputDir_list.append("")  # separator character
    outputDir_list.extend(input_item_date)

    # @@@
    # print("inputFilename_list", inputFilename_list)
    # print("inputDir_list",inputDir_list)

    # combine all four Input/output options in a list
    current_config_input_output_alphabetic_options = []
    current_config_input_output_alphabetic_options.append(inputFilename_list)
    current_config_input_output_alphabetic_options.append(inputDir_list)
    current_config_input_output_alphabetic_options.append(inputDir2_list)
    current_config_input_output_alphabetic_options.append(outputDir_list)

    return current_config_input_output_alphabetic_options


def create_new_config_filename(config_input_output_alphabetic_options):
    # filename input
    temp_str = ""
    if config_input_output_alphabetic_options[0][1] != "":
        IO_setup_display_string = "INPUT FILE: " + str(
            os.path.basename(os.path.normpath(config_input_output_alphabetic_options[0][1]))
        )
        temp_str = IO_setup_display_string.replace("INPUT FILE: ", "")
        # the selected file could be either a txt file or csv file
        temp_str = temp_str.replace(".txt", "")
        temp_str = temp_str.replace(".csv", "")
    # directory input
    elif config_input_output_alphabetic_options[1][1] != "":
        IO_setup_display_string = "INPUT DIR: " + str(
            os.path.basename(os.path.normpath(config_input_output_alphabetic_options[1][1]))
        )
        temp_str = IO_setup_display_string.replace("INPUT DIR: ", "")
    temp_str = temp_str.replace("Date: ", "Date ")
    temp_str = temp_str.replace("(Date: ", "_")
    temp_str = temp_str.replace(")", "")
    # temp_str=temp_str.replace(" _ "," ")
    temp_str = temp_str.replace(" _ ", "_")
    # replace blanks in the filename or inputdir with - or it will break the argparse code in NLP_setup_IO_main
    temp_str = temp_str.replace(" ", "-")
    config_filename = temp_str
    return config_filename


def save_config(config_input_output_alphabetic_options):
    global config_filename
    current_config_input_output_alphabetic_options = get_IO_options_list(True)
    new_config_filename = create_new_config_filename(current_config_input_output_alphabetic_options) + ".csv"
    head, tail = os.path.split(config_filename)

    answer = tk.messagebox.askyesnocancel(
        "Warning",
        "Where would you like to save your changes?\n\n\n"
        + "Yes to save changes to the currently selected config file\n\n   "
        + tail
        + "\n\n"
        + "No to save changes to a new config file with the name\n\n"
        + "   "
        + new_config_filename
        + "\n\n\n"
        + "Cancel to make no changes",
    )
    if answer == None:  # Cancel
        return
    if not answer:  # not answer = NO to save on current config
        new_config_filename = os.path.join(GUI_IO_util.configPath, new_config_filename)
        # GUI_util.set_IO_brief_values(new_config_filename, 0)
        # the next command does not see to actually change the value of config_filename_selected_config in GUI_util
        #   so... in GUI_util, I take a different approach based on the time of the config file just saved
        GUI_util.config_filename_selected_config.set(new_config_filename)
        config_filename = new_config_filename
    config_util.write_IO_config_file(
        window,
        config_filename,
        config_input_output_numeric_options,
        current_config_input_output_alphabetic_options,
        silent=False,
    )


def close_GUI(IO_configuration_upon_entry):
    missing_input = False
    missing_output = False
    global Error
    msg = ""

    if GUI_util.inputFilename.get() == "" and GUI_util.input_main_dir_path.get() == "":
        missing_input = True
    if GUI_util.output_dir_path.get() == "":
        missing_output = True
    if "default_IO_config" in config_filename:
        msg = (
            '\n\nYou are setting up the default IO options for the NLP Suite. All GUIs rely on these options as saved in the config file "NLP_default_IO_config.cs."'
            "\n\nYOU WILL NOT BE ABLE TO RUN ANY ALGORITHMS IN THE NLP SUITE WITHOUT SETTING UP THE INPUT/OUTPUT OPTIONS."
        )
    if missing_input and missing_output:
        msg = (
            msg
            + "\n\nYou MUST select either an input txt file or an input files directory.\n\nYou MUST also select an output files directory where all output files from the NLP Suite algorithms will be saved."
        )
    if missing_input and not missing_output:
        msg = msg + "You MUST select either an input txt file or an input files directory."
    if not missing_input and missing_output:
        msg = (
            msg
            + "You MUST select an output files directory where all output files from the NLP Suite algorithms will be saved."
        )
    if msg != "" and missing_IO != "":
        msg = msg + "\n\nAre you sure you want to EXIT the NLP_setup IO_main script anyway?"
        answer = tk.messagebox.askyesno("Warning", msg)

        if not answer:
            return

    import NLP_setup_update_util

    if Error:  # old config file without sort order; save automatically
        save_config(config_input_output_alphabetic_options)
    # a change is saved with the footer's Save (1.6.58), not by a question here
    NLP_setup_update_util.exit_window()


def IO_options_changed():
    return IO_configuration_upon_entry != get_IO_options_str()


def save_and_mark_saved():
    global IO_configuration_upon_entry
    save_config(config_input_output_alphabetic_options)
    IO_configuration_upon_entry = get_IO_options_str()


# Save and Close are the footer's (1.6.58): Save, red while there are changes, saves and closes; Close asks only then
GUI_util.setup_save = (save_and_mark_saved, IO_options_changed)
GUI_util.setup_close_command = lambda: close_GUI(IO_configuration_upon_entry)

readMe_message = GUI_IO_util.help_text("read_me", "NLP_setup_IO")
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
    False,
    scriptName,
)

if err_msg != "":
    mb.showwarning(title="Warning", message=err_msg)
    mb.showwarning(
        title="Warning",
        message="The config file "
        + config_filename
        + " could not be found in the sub-directory 'config' of your main NLP Suite folder.\n\nPlease, setup the default Input/Output (I/O) options then click on the close button to save your options.",
    )


# reminders are based on the script name
reminders_util.checkReminder(scriptName, reminders_util.title_options_IO_setup, reminders_util.message_IO_setup, True)
result = reminders_util.checkReminder(
    scriptName, reminders_util.title_options_IO_setup_date_options, reminders_util.message_IO_setup_date_options, True
)
# routine_options = reminders_util.getReminders_list(scriptName)

IO_configuration_upon_entry = get_IO_options_str()


if os.path.isfile(os.path.join(GUI_IO_util.configPath, config_filename)):
    try:
        # print("config_input_output_alphabetic_options",config_input_output_alphabetic_options)
        # print("config_input_output_alphabetic_options[0][5]",config_input_output_alphabetic_options[0][5])
        # print("config_input_output_alphabetic_options[1][5]",config_input_output_alphabetic_options[1][5])
        # check that any of the input options - file and dir, have the nex 5 fields that include the sort order
        config_input_output_alphabetic_options[0][5]  # test last field of input file, date position
        config_input_output_alphabetic_options[1][5]  # test last field of input dir, date position
    except Exception:
        mb.showwarning(
            title="Warning",
            message='The config file is an old file without the new "Sort order" field.\n\nPlease, select the appropriate values for the "Filename embeds multiple items" and "Filename embeds date" and save any changes when clicking on close.',
        )
        Error = True

# to make sure the release version is updated even when users do not click on the CLOSE button
#   but on the Mac top-left red button or Windows top-right X button
GUI_util.window.protocol("WM_DELETE_WINDOW", lambda: close_GUI(IO_configuration_upon_entry))
GUI_util.window.mainloop()
