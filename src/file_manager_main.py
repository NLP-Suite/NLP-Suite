# Written by Roberto Franzosi December 2019

import sys

import GUI_util
import IO_libraries_util

if IO_libraries_util.install_all_Python_packages(GUI_util.window, "file_manager.py", ["csv", "tkinter", "os"]) == False:
    sys.exit(0)

import csv
import os
import tkinter as tk
import tkinter.messagebox as mb

import file_filename_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_csv_util
import IO_files_util
import IO_user_interface_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    selectedCsvFile_var = globals()["selectedCsvFile_var"].get()
    selectedCsvFile_colName = select_csv_field_var.get()
    utf8_var = globals()["utf8_var"].get()
    ASCII_var = globals()["ASCII_var"].get()
    list_var = globals()["list_var"].get()
    rename_var = globals()["rename_var"].get()
    copy_var = globals()["copy_var"].get()
    move_var = globals()["move_var"].get()
    delete_var = globals()["delete_var"].get()
    count_file_manager_var = globals()["count_file_manager_var"].get()
    split_var = split_file_manager_var.get()
    rename_new_entry = rename_new_entry_var.get()
    by_file_type_var = globals()["by_file_type_var"].get()
    file_type_menu_var = globals()["file_type_menu_var"].get()
    if file_type_menu_var == "Any":  # "*" for the util (Cora, 10 Dec: show * as Any)
        file_type_menu_var = "*"
    by_creation_date_var = globals()["by_creation_date_var"].get()
    by_author_var = globals()["by_author_var"].get()
    before_date_var = globals()["before_date_var"].get()
    after_date_var = globals()["after_date_var"].get()
    by_prefix_var = globals()["by_prefix_var"].get()
    by_substring_var = globals()["by_substring_var"].get()
    string_entry_var = globals()["string_entry_var"].get()
    by_foldername_var = globals()["by_foldername_var"].get()
    folder_character_separator_var = globals()["folder_character_separator_var"].get()
    by_embedded_items_var = globals()["by_embedded_items_var"].get()
    comparison_var = globals()["comparison_var"].get()
    number_of_items_var = whole_number(globals()["number_of_items_var"], 0)
    embedded_item_character_value_var = globals()["embedded_item_character_value_var"].get()
    include_exclude_var = globals()["include_exclude_var"].get()
    character_count_file_manager_var = globals()["character_count_file_manager_var"].get()
    character_entry_var = globals()["character_entry_var"].get()
    include_subdir_var = globals()["include_subdir_var"].get()
    fileName_embeds_date = globals()["fileName_embeds_date"].get()
    date_format = globals()["date_format"].get()
    date_separator = items_separator_var.get()
    date_position = date_position_var.get()

    if inputDir == outputDir and list_var == 0:
        command = tk.messagebox.askyesno(
            "File manager: Input and Output paths",
            "You have selected the same directory for both input and output.\n\nThis is not A good idea, particularly if you do not have backups of the files in the INPUT directory!\n\nAre you sure you want to do continue?",
        )
        if command == False:
            return

    filesToOpen = []

    outputFilename = ""
    options = 0
    i = 0
    itemCount = 0
    msg = ""
    operation = ""
    fieldnames = []
    currentSubfolder = os.path.basename(os.path.normpath(inputDir))
    hasFullPath = False

    if list_var == 1:
        options = options + 1
        operation = "listed"
        outputFilename = "List_files_" + currentSubfolder + ".csv"
    if rename_var == 1:
        options = options + 1
        operation = "renamed"
        outputFilename = "List_renamed_files_" + currentSubfolder + ".csv"
    if copy_var == 1:
        options = options + 1
        operation = "copied"
        outputFilename = "List_copied_files_" + currentSubfolder + ".csv"
    if move_var == 1:
        options = options + 1
        operation = "moved"
        outputFilename = "List_moved_files_" + currentSubfolder + ".csv"
    if delete_var == 1:
        options = options + 1
        operation = "deleted"
        outputFilename = "List_deleted_files_" + currentSubfolder + ".csv"
        command = tk.messagebox.askyesno(
            "Deleting files",
            "You are about to delete files. Make sure you have a backup! Files deleted via a Python command will not be recoverable from the Recycle Bin\n\nAre you sure you want to do continue?",
        )
        if command == False:
            return
    if count_file_manager_var == 1:
        i = 1
        options = options + 1
        operation = "counted"
        outputFilename = "Count_files_" + currentSubfolder + ".csv"

    if split_var == 1:
        i = 1
        options = options + 1
        operation = "split"
        outputFilename = "split_files_" + currentSubfolder + ".csv"

    if options == 0:
        mb.showwarning(
            title="File manager",
            message="No file manager option has been selected.\n\nPlease, select one option (list, rename, copy, move, delete, count, split) and try again.",
        )
        return

    if options == 1:
        if count_file_manager_var == 0:
            if list_var == 0 and by_file_type_var == "" and by_prefix_var == 0 and by_substring_var == 0:
                mb.showwarning(
                    title="File manager",
                    message="You have selected a file manager option, but no specific criteria for managing the files: By file type, By prefix value, or By substring value.\n\nPlease, select the file criteria to use and try again.",
                )
                return

    if options > 1:
        mb.showwarning(
            title="File manager",
            message="Only one option at a time can be selected. You have selected "
            + str(options)
            + " options.\n\nPlease, deselect some options and try again.",
        )
        return

    if by_embedded_items_var:
        if embedded_item_character_value_var == "":
            mb.showwarning(
                title="File manager",
                message='You have selected the option "By number of embedded items" but you have not entered the "Separator character(s).\n\nPlease, enter the character(s) and try again.',
            )
            return

    # -------------------------------------------------------------------------------------------------
    # setup the field names of the output csv file
    fieldnames = ["File_Name", "Path_To_File", "File_Name_With_Path", "File_Type"]

    if by_creation_date_var == 1:
        if file_type_menu_var != "" and file_type_menu_var != "doc" and by_file_type_var != "docx":
            mb.showwarning(
                title="File manager",
                message='You have selected the options "By file type" as '
                + file_type_menu_var
                + ' and "By creation date".\n\nThe "By creation date" option only works for "doc" and "docx" type of files.\n\nThe "By creation date" option will be ignored.',
            )
        else:
            fieldnames = fieldnames + ["Creation_date", "Modification_date"]

    if by_author_var == 1:
        if file_type_menu_var != "" and file_type_menu_var != "doc" and by_file_type_var != "docx":
            mb.showwarning(
                title="File manager",
                message='You have selected the options "By file type" as '
                + file_type_menu_var
                + ' and "By author".\n\nThe "By author" option only works for "doc" and "docx" type of files.\n\nThe "By author" option will be ignored.',
            )
        else:
            fieldnames = fieldnames + ["Author"]

    if by_embedded_items_var == 1:
        if number_of_items_var > 0:
            fieldnames = fieldnames + ["Embedded items count (" + embedded_item_character_value_var + ")"]
            fieldnames = fieldnames + ["Count by document"]
    if fileName_embeds_date == 1:
        fieldnames = fieldnames + ["Date"]

    if character_count_file_manager_var == 1:
        fieldnames = fieldnames + ["Character count (" + character_entry_var + ")"]

    if split_var == 1:
        # must get the first file in order to compute the number of headers to be displayed in the output csv file
        for inputDir, subdirs, files in os.walk(inputDir):
            ID = 1
            for filename in files:
                if ID == 1:
                    break
        filename_items = filename.split(embedded_item_character_value_var)
        ID = 1
        for item in filename_items:
            fieldnames = fieldnames + ["Split item" + str(ID)]
            ID = ID + 1

    # ------------------------------------------------------------------------------------------------------------------------------------------------

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis start", "Started running File Manager at", True, "", True, "", True
    )

    if list_var == 1:
        # extract the last subfolder of the path to be displayed as part of the output filename
        subDir = os.path.basename(os.path.normpath(inputDir))
        # outputFilename = "List__files" + str(subDir) + ".csv"

    if count_file_manager_var == True:
        # fieldnames = ['Main_Dir', 'Subdir', 'pdf', 'doc', 'docx', 'txt', 'Matching']
        # i=len(os.listdir(inputDir))
        i = file_filename_util.get_count(inputDir, outputDir, outputFilename)
    else:
        with open(outputDir + os.sep + outputFilename, "w", errors="ignore", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames)
            writer.writeheader()

    if rename_var == 1:
        # You can in fact have a blank entry
        # if rename_new_entry=='' and string_entry_var=='':
        # 	mb.showwarning(title='File handling', message='You have selected the option "Rename files" but you have not entered the substring values old and new necessary for renaming the filename.\n\nPlease, enter the values in the fields "New substring for renaming" and "Enter value" and try again.')
        # 	return
        # if rename_new_entry=='':
        # 	mb.showwarning(title='File handling', message='You have selected the option "Rename files" but you have not entered the new substring value necessary for renaming the filename.\n\nPlease, enter the value in the field "New substring for renaming" and try again.')
        # 	return
        if (
            by_prefix_var == False
            and by_substring_var == False
            and by_foldername_var == False
            and by_embedded_items_var == False
        ):
            mb.showwarning(
                title="File manager",
                message="You have selected the option to Rename files but you have not selected any of the available options for renaming the files.\n\nPlease, make a selection and enter the appropriate values and try again.",
            )
            return
        if (by_prefix_var or by_substring_var) and string_entry_var == "":
            mb.showwarning(
                title="File manager",
                message="You have selected the option to Rename files by prefix/sub-string value but you have not entered the values necessary for renaming the filename.\n\nPlease, enter the missing values in the fields 'Enter value' and/or 'New renaming value' and try again.",
            )
            return
        if by_foldername_var and folder_character_separator_var == "":
            mb.showwarning(
                title="File manager",
                message="You have selected the option to Rename files by Folder name but you have not entered the Separator character(s).\n\nPlease, enter appropriate values in the 'Separator character(s)' field and try again.",
            )
            return

    if len(file_type_menu_var) > 0:
        msg = 'of type "' + file_type_menu_var + '" '

    if by_prefix_var == 1 and by_substring_var == 1:
        mb.showwarning(
            title="File manager",
            message='Only one option at a time, "By prefix value" or "By sub-string value," can be selected.\n\nPlease, deselect one option and try again.',
        )
        return

    if by_prefix_var == 1:
        if len(string_entry_var) == 0:
            mb.showwarning(
                title="File manager",
                message='You have selected the option "By prefix value" but no string value has been entered.\n\nPlease, enter the prefix value in the "Enter value" field and try again.',
            )
            return
        if len(msg) > 0:
            msg = msg + ' and with string prefix "' + string_entry_var + '" '
        else:
            msg = 'with string prefix "' + string_entry_var + '" '

    if by_substring_var == 1:
        if len(string_entry_var) == 0:
            mb.showwarning(
                title="File manager",
                message='You have selected the option "By sub-string value" but no string value has been entered.\n\nPlease, enter the sub-string value in the "Enter value" field and try again.',
            )
            return
        if len(msg) > 0:
            msg = msg + ' and containing the substring "' + string_entry_var + '" '
        else:
            msg = 'containing the substring "' + string_entry_var + '" '

    # For cases where matching files beginning with a dot (.); like files in the current directory or hidden files on Unix based system, use the os.walk
    # import glob
    # include_subdir_var
    # for filename in glob.iglob(inputDir + os.sep+ '*.'+by_file_type_var, recursive=True):
    #      print(filename)

    # root: Current path which is "walked through"
    # subdirs: Files in root of type directory
    # files: Files in current root (not in subdirs) of type other than directory

    # must handle the case in which we use a csv file
    # _________________________________________________________________________________________________________________________________________________
    if selectedCsvFile_var != "":
        if noHeaders == False:
            selectedCsvFile_colNum = IO_csv_util.get_columnNumber_from_headerValue(
                headers, selectedCsvFile_colName, selectedCsvFile_var
            )
        else:
            # No headers, we assume the first column
            selectedCsvFile_colNum = 0

        fileList = []
        with open(selectedCsvFile_var, encoding="utf-8", errors="ignore") as read_obj:
            csv_reader = csv.reader(read_obj)
            if noHeaders == False:
                # skip first row since it has headers
                next(csv_reader)
            for row in csv_reader:
                if row[selectedCsvFile_colNum][:10] == "=hyperlink":
                    f = IO_csv_util.undressFilenameForCSVHyperlink(row[selectedCsvFile_colNum])
                    print(f)
                else:
                    f = row[selectedCsvFile_colNum]
                head, tail = os.path.split(f)
                if head != "":
                    hasFullPath = True
                fileList.append(f)

    # _________________________________________________________________________________________________________________________________________________

    # processFile returns: fileFound, characterCount,creation_date,modification_date,author,date, dateStr
    if include_subdir_var == 1:
        for inputDir, subdirs, files in os.walk(inputDir):
            for filename in files:
                print(f"Processing file: {filename}")
                fileFound, characterCount, creation_date, modification_date, author, date, dateStr = (
                    file_filename_util.processFile(
                        inputDir,
                        outputDir,
                        filename,
                        outputFilename,
                        fieldnames,
                        selectedCsvFile_var,
                        hasFullPath,
                        utf8_var,
                        ASCII_var,
                        list_var,
                        rename_var,
                        copy_var,
                        move_var,
                        delete_var,
                        split_var,
                        rename_new_entry,
                        file_type_menu_var,
                        by_creation_date_var,
                        by_author_var,
                        by_prefix_var,
                        by_substring_var,
                        string_entry_var,
                        by_foldername_var,
                        folder_character_separator_var,
                        by_embedded_items_var,
                        comparison_var,
                        number_of_items_var,
                        embedded_item_character_value_var,
                        include_exclude_var,
                        character_count_file_manager_var,
                        character_entry_var,
                        include_subdir_var,
                        fileName_embeds_date,
                        date_format,
                        date_separator,
                        date_position,
                    )
                )
                if fileFound:
                    i = i + 1
    elif hasFullPath:  # This is used when full paths are present in the CSV file, we ignore the input directory
        print("Full path present, processing regardless of existence in input directory")
        for filename in fileList:
            fileFound, characterCount, creation_date, modification_date, author, date, dateStr = (
                file_filename_util.processFile(
                    inputDir,
                    outputDir,
                    filename,
                    outputFilename,
                    fieldnames,
                    selectedCsvFile_var,
                    hasFullPath,
                    utf8_var,
                    ASCII_var,
                    list_var,
                    rename_var,
                    copy_var,
                    move_var,
                    delete_var,
                    split_var,
                    rename_new_entry,
                    file_type_menu_var,
                    by_creation_date_var,
                    by_author_var,
                    by_prefix_var,
                    by_substring_var,
                    string_entry_var,
                    by_foldername_var,
                    folder_character_separator_var,
                    by_embedded_items_var,
                    comparison_var,
                    number_of_items_var,
                    embedded_item_character_value_var,
                    include_exclude_var,
                    character_count_file_manager_var,
                    character_entry_var,
                    include_subdir_var,
                    fileName_embeds_date,
                    date_format,
                    date_separator,
                    date_position,
                )
            )
            if fileFound:
                i = i + 1
    elif count_file_manager_var == False:  # list, copy, move, delete
        for filename in os.listdir(inputDir):
            if not os.path.isdir(os.path.join(inputDir, filename)):
                print(f"Processing file: {filename}")
                if selectedCsvFile_var != "":
                    if filename in fileList:
                        processFile = True
                    else:
                        processFile = False
                else:
                    processFile = True
                if processFile:
                    fileFound, characterCount, creation_date, modification_date, author, date, dateStr = (
                        file_filename_util.processFile(
                            inputDir,
                            outputDir,
                            filename,
                            outputFilename,
                            fieldnames,
                            selectedCsvFile_var,
                            hasFullPath,
                            utf8_var,
                            ASCII_var,
                            list_var,
                            rename_var,
                            copy_var,
                            move_var,
                            delete_var,
                            split_var,
                            rename_new_entry,
                            file_type_menu_var,
                            by_creation_date_var,
                            by_author_var,
                            by_prefix_var,
                            by_substring_var,
                            string_entry_var,
                            by_foldername_var,
                            folder_character_separator_var,
                            by_embedded_items_var,
                            comparison_var,
                            number_of_items_var,
                            embedded_item_character_value_var,
                            include_exclude_var,
                            character_count_file_manager_var,
                            character_entry_var,
                            include_subdir_var,
                            fileName_embeds_date,
                            date_format,
                            date_separator,
                            date_position,
                        )
                    )
                    if fileFound:
                        i = i + 1

    import charts_util

    columns_to_be_plotted_xAxis = []
    columns_to_be_plotted_yAxis = ["File_Type"]
    outputFiles = charts_util.plot(
        outputDir + os.sep + outputFilename,
        outputDir,
        columns=columns_to_be_plotted_yAxis,
        title="Frequency Distribution of File Types",
        x_label="File type",
        file_label="File_Types",
        group_by=None,
        plot_list=["Frequency"],
    )
    if outputFiles:
        filesToOpen.extend(outputFiles if isinstance(outputFiles, list) else [outputFiles])

    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis end", "Finished running File manager at", True, "", True, startTime
    )
    IO_user_interface_util.report_not_produced(
        "Files skipped",
        [(os.path.basename(str(f)), reason) for f, reason in file_filename_util.take_skipped()],
    )

    if i > 0:
        if rename_var == 1:
            mb.showwarning(
                title="File manager",
                message=str(i)
                + " files "
                + msg
                + operation
                + ".\n\n"
                + operation
                + " files have been renamed in the input directory "
                + inputDir
                + ".",
            )
        elif copy_var == 1:
            mb.showwarning(
                title="File manager",
                message=str(i)
                + " files "
                + msg
                + operation
                + ".\n\n"
                + operation
                + " files have been saved in the output directory "
                + outputDir
                + ".",
            )
        else:
            mb.showwarning(title="File manager", message=str(i) + " files " + msg + operation + ".")
            filesToOpen.append(os.path.join(outputDir, outputFilename))
            IO_files_util.OpenOutputFiles(GUI_util.window, True, filesToOpen, outputDir, scriptName)
    else:
        mb.showwarning(
            title="File manager",
            message="No files "
            + msg
            + operation
            + '.\n\nPlease, check the following information:\n 1. INPUT files directory;\n 2. selected file type (if you ticked the By file type option);\n 3. Include subdirectory option;\n 4. the correct "Number of items" when you are using the option "By number of embedded items".',
        )


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=640,  # height at brief display
    GUI_height_full=680,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for File Manager"
head, scriptName = os.path.split(os.path.basename(__file__))
# config_filename = scriptName.replace('_main.py', '_config.csv')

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

GUI_util.set_window(GUI_size, GUI_label, "NLP_default_IO_config.csv", config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename_selected_config.get()
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("file_manager", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


selectedCsvFile_var = tk.StringVar()
select_csv_field_var = tk.StringVar()
selectedCsvFile_colNum = 0
utf8_var = tk.IntVar()
ASCII_var = tk.IntVar()
list_var = tk.IntVar()
rename_var = tk.IntVar()
rename_new_entry_var = tk.StringVar()
copy_var = tk.IntVar()
move_var = tk.IntVar()
delete_var = tk.IntVar()
count_file_manager_var = tk.IntVar()
split_file_manager_var = tk.IntVar()
use_csv_var = tk.IntVar()
by_file_type_var = tk.IntVar()
file_type_menu_var = tk.StringVar()
by_creation_date_var = tk.IntVar()
by_author_var = tk.IntVar()
before_date_var = tk.StringVar()
after_date_var = tk.StringVar()
by_prefix_var = tk.IntVar()
by_substring_var = tk.IntVar()
string_entry_var = tk.StringVar()
by_foldername_var = tk.IntVar()
folder_character_separator_var = tk.StringVar()
comparison_var = tk.StringVar(value="=")
by_embedded_items_var = tk.IntVar()
number_of_items_var = tk.IntVar()
embedded_item_character_value_var = tk.StringVar(value="_")
include_exclude_var = tk.IntVar(value=1)
character_count_file_manager_var = tk.IntVar()
character_entry_var = tk.StringVar()
include_subdir_var = tk.IntVar()
fileName_embeds_date = tk.IntVar()
date_format = tk.StringVar(value="mm-dd-yyyy")  # the following 3 fields are also used by SSR and NGRAMS
items_separator_var = tk.StringVar(value="_")
date_position_var = tk.IntVar(value=2)

headers = []
noHeaders = False


def add_csvFile(window, title, fileType):
    global headers, noHeaders
    import os

    initialFolder = os.path.dirname(os.path.abspath(__file__))
    filePath = tk.filedialog.askopenfilename(title=title, initialdir=initialFolder, filetypes=fileType)
    if len(filePath) == 0:
        return
    selectedCsvFile_var.set(filePath)
    select_csv_field_var.set("")
    if IO_csv_util.get_csvfile_headers(filePath, True) == "":
        noHeaders = True
        nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(filePath)
        menu_values = [str(n) for n in range(1, nColumns + 1)]
    else:
        data, headers = IO_csv_util.get_csv_data(filePath, True)
        menu_values = [str(h) for h in headers]
        noHeaders = False
    select_csv_field_menu.set_values(menu_values)  # pyright: ignore[reportAttributeAccessIssue]


# a csv of filenames limits the operation to those files
csv_row = theme.row_frame(P)
add_file_button = pack(
    theme.button(
        csv_row,
        "Files listed in a csv",
        lambda: add_csvFile(window, "Select INPUT csv file", [("csv files", "*.csv")]),
    ),
    10,
)
openInputFile_button = pack(
    theme.open_button(csv_row, lambda: IO_files_util.openFile(window, selectedCsvFile_var.get())), 10
)
selectedCsvFile = pack(theme.file_field(csv_row, selectedCsvFile_var))
csv_field_label = pack(theme.label(csv_row, "Column"), 6)
select_csv_field_menu = pack(theme.menu_button(csv_row, [], select_csv_field_var, placeholder="column"), 0)
place_row(csv_row, "csv")
GUI_IO_util.show_when(
    lambda: bool(selectedCsvFile_var.get()), [selectedCsvFile_var], csv_field_label, select_csv_field_menu
)

# seven ticks that excluded each other (each greyed the other six), now one menu writing them (1.6.58);
# the tool sweep's recipes set the variables
OPERATIONS = {
    "List": "list_var",
    "Rename": "rename_var",
    "Copy to OUTPUT": "copy_var",
    "Move to OUTPUT": "move_var",
    "Delete": "delete_var",
    "Count": "count_file_manager_var",
    "Split the names into items": "split_file_manager_var",
}
operation_var = tk.StringVar()


def operation_chosen(*args):
    chosen = OPERATIONS.get(operation_var.get(), "")
    for name in OPERATIONS.values():
        globals()[name].set(1 if name == chosen else 0)
    # a filter only one operation takes is unticked with the others, as it was greyed and unticked
    if chosen != "list_var":
        for var in (character_count_file_manager_var, fileName_embeds_date, by_creation_date_var, by_author_var):
            var.set(0)
    if chosen != "rename_var":
        by_foldername_var.set(0)


operation_var.trace_add("write", operation_chosen)


def operation():
    """The ticked operation's variable name, also when a recipe set the variable without the menu."""
    return next((name for name in OPERATIONS.values() if globals()[name].get()), "")


operation_row = theme.row_frame(P)
pack(theme.label(operation_row, "Operation"), 6)
operation_menu = pack(theme.menu_button(operation_row, list(OPERATIONS), operation_var, placeholder="Choose…"))
include_subdir_checkbox = pack(theme.checkbox(operation_row, "Include subdirectories", include_subdir_var), 0)
place_row(operation_row, "operation")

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
type_row = theme.row_frame(P)
by_file_type_checkbox = pack(theme.checkbox(type_row, "By file type", by_file_type_var))
file_type_menu = pack(theme.menu_button(type_row, EXTENSIONS, file_type_menu_var, placeholder="type"), 0)
place_row(type_row, "file_type")
# run() filters by file_type_menu_var whenever it is set: emptied with the tick, as before
by_file_type_var.trace_add("write", lambda *a: file_type_menu_var.set(""))
GUI_IO_util.show_when(lambda: bool(by_file_type_var.get()), [by_file_type_var], file_type_menu)

# By prefix value / By sub-string value excluded each other (1.6.58: a menu writing both)
NAMES = {"Any name": (0, 0), "Starting with": (1, 0), "Containing": (0, 1)}
name_var = tk.StringVar(value="Any name")


def name_chosen(*args):
    prefix, substring = NAMES[name_var.get()]
    by_prefix_var.set(prefix)
    by_substring_var.set(substring)
    string_entry_var.set("")
    rename_new_entry_var.set("")


name_var.trace_add("write", name_chosen)
name_row = theme.row_frame(P)
pack(theme.label(name_row, "By name"), 6)
pack(theme.menu_button(name_row, list(NAMES), name_var))
string_entry = pack(theme.text_field(name_row, string_entry_var, 16))
new_value_label = pack(theme.label(name_row, "New value"), 6)
rename_new_entry = pack(theme.text_field(name_row, rename_new_entry_var, 16), 0)
place_row(name_row, "name")
GUI_IO_util.show_when(lambda: name_var.get() != "Any name", [name_var], string_entry)
GUI_IO_util.show_when(
    lambda: name_var.get() != "Any name" and rename_var.get() == 1,
    [name_var, rename_var],
    new_value_label,
    rename_new_entry,
)

folder_row = theme.row_frame(P)
by_foldername_checkbox = pack(theme.checkbox(folder_row, "Add the subfolder's name", by_foldername_var))
folder_separator_label = pack(theme.label(folder_row, "joined by"), 6)
folder_character_separator = pack(theme.text_field(folder_row, folder_character_separator_var, 3), 0)
place_row(folder_row, "subfolder")
GUI_IO_util.show_when(lambda: rename_var.get() == 1, [rename_var], by_foldername_checkbox)
GUI_IO_util.show_when(
    lambda: rename_var.get() == 1 and by_foldername_var.get() == 1,
    [rename_var, by_foldername_var],
    folder_separator_label,
    folder_character_separator,
)

# Include first # items only / Exclude first # items was one tick that changed its own label
KEEP = {"keep the first items": 1, "drop the first items": 0}
keep_var = tk.StringVar(value="keep the first items")
keep_var.trace_add("write", lambda *a: include_exclude_var.set(KEEP[keep_var.get()]))
items_row = theme.row_frame(P)
by_embedded_items_checkbox = pack(theme.checkbox(items_row, "By number of items in the name", by_embedded_items_var))
place_row(items_row, "items")
items_options_row = theme.row_frame(P)
items_separator_label = pack(theme.label(items_options_row, "Separated by"), 6)
embedded_item_character_value = pack(theme.text_field(items_options_row, embedded_item_character_value_var, 3))
comparison_menu = pack(theme.menu_button(items_options_row, ["=", "<=", ">="], comparison_var), 6)
number_of_items_value = pack(theme.stepper(items_options_row, number_of_items_var, low=0, high=50), 10)
include_exclude_menu = pack(theme.menu_button(items_options_row, list(KEEP), keep_var), 0)
place_row(items_options_row, "items_options", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(
    lambda: by_embedded_items_var.get() == 1,
    [by_embedded_items_var],
    items_separator_label,
    embedded_item_character_value,
)
# splitting needs only the separator
GUI_IO_util.show_when(
    lambda: by_embedded_items_var.get() == 1 and split_file_manager_var.get() == 0,
    [by_embedded_items_var, split_file_manager_var],
    comparison_menu,
    number_of_items_value,
    include_exclude_menu,
)

# four filters for listing only (greyed for the other operations)
characters_row = theme.row_frame(P)
character_count_checkbox = pack(
    theme.checkbox(characters_row, "Count a character in the names", character_count_file_manager_var)
)
characters_entry = pack(theme.text_field(characters_row, character_entry_var, 3), 0)
place_row(characters_row, "characters")
GUI_IO_util.show_when(lambda: list_var.get() == 1, [list_var], character_count_checkbox)
GUI_IO_util.show_when(
    lambda: list_var.get() == 1 and character_count_file_manager_var.get() == 1,
    [list_var, character_count_file_manager_var],
    characters_entry,
)

date_row = theme.row_frame(P)
fileName_embeds_date_checkbox = pack(theme.checkbox(date_row, "The date in the filenames", fileName_embeds_date))
date_format_label = pack(theme.label(date_row, "Format"), 6)
date_format_menu = pack(
    theme.menu_button(
        date_row, ["mm-dd-yyyy", "dd-mm-yyyy", "yyyy-mm-dd", "yyyy-dd-mm", "yyyy-mm", "yyyy"], date_format
    )
)
date_separator_label = pack(theme.label(date_row, "Separator"), 6)
date_separator = pack(theme.text_field(date_row, items_separator_var, 2))
date_position_label = pack(theme.label(date_row, "Position"), 6)
date_position_menu = pack(theme.menu_button(date_row, ["1", "2", "3", "4", "5"], date_position_var), 0)
place_row(date_row, "date")
GUI_IO_util.show_when(lambda: list_var.get() == 1, [list_var], fileName_embeds_date_checkbox)
GUI_IO_util.show_when(
    lambda: list_var.get() == 1 and fileName_embeds_date.get() == 1,
    [list_var, fileName_embeds_date],
    date_format_label,
    date_format_menu,
    date_separator_label,
    date_separator,
    date_position_label,
    date_position_menu,
)

created_row = theme.row_frame(P)
by_creation_date_checkbox = pack(theme.checkbox(created_row, "Creation and modification dates", by_creation_date_var))
by_author_checkbox = pack(theme.checkbox(created_row, "Author (Office files)", by_author_var), 0)
place_row(created_row, "creation_author")
GUI_IO_util.show_when(lambda: list_var.get() == 1, [list_var], by_creation_date_checkbox, by_author_checkbox)


def clear(e):
    selectedCsvFile_var.set("")
    select_csv_field_var.set("")
    operation_var.set("")
    name_var.set("Any name")
    by_file_type_var.set(0)
    by_embedded_items_var.set(0)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the warnings run() gave after starting, before."""
    chosen = operation()
    if not chosen:
        return "Choose an operation"
    if selectedCsvFile_var.get() and not noHeaders and not select_csv_field_var.get():
        return "Choose the csv column of filenames"
    if by_file_type_var.get() and not file_type_menu_var.get():
        return "Choose the file type"
    if (by_prefix_var.get() or by_substring_var.get()) and not string_entry_var.get():
        return "Type the name's value"
    if by_embedded_items_var.get() and not embedded_item_character_value_var.get():
        return "Type the items' separator"
    if chosen == "rename_var":
        if not (
            by_prefix_var.get() or by_substring_var.get() or by_foldername_var.get() or by_embedded_items_var.get()
        ):
            return "Choose how to rename"
        if by_foldername_var.get() and not folder_character_separator_var.get():
            return "Type the subfolder separator"
    if character_count_file_manager_var.get() and not character_entry_var.get():
        return "Type the character to count"
    return ""


GUI_util.run_requirement = run_reason


def whole_number(var, default):
    """An IntVar's value, or default when its field is empty or not a number (Tk raises on .get())."""
    try:
        return int(var.get())
    except (tk.TclError, ValueError):
        return default


videos_lookup = {"File manager": "https://youtu.be/nMtjoIE4-gA"}
videos_options = "File manager"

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
    "File manager",
    "File handling in NLP Suite",
    "Filename checker",
    "Filename matcher",
    "File classifier (By date)",
    "File classifier (By NER)",
    "File content checker & converter",
    "Text encoding (utf-8)",
    "Spelling checker",
    "File merger",
    "File splitter",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "file_manager")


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
