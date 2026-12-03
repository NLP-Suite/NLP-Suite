# Written by Roberto Franzosi November 2019, updated December 2021

# input_output_options[0] 0 No input file 1 CoNLL file 2 TXT file 3 csv file 4 any single txt, pdf, docx, csv, conll file
# input_output_options[1] 0 NO input dir
# input_output_options[2] 0 NO input secondary dir
# input_output_options[3] 0 NO output dir

# every IO widget, files or directories, has a line in the config file
# config lines can be blank if NOT required by the specific NLP script

# import sys
# import GUI_util
# import IO_libraries_util
#
# if not IO_libraries_util .install_all_Python_packages(GUI_util.window,"config_util",['os','tkinter']):
#     sys.exit(0)

import csv
import os
import sys
import tkinter.messagebox as mb

import GUI_IO_util
import IO_user_interface_util
import run_script_util

defaultConfigFilename = "NLP_default_IO_config.csv"


# fileName with path, the value saved in config_filename
def checkConfigFileExists(config_filename, fileName, IO):
    error = False
    # check that the config file exists first, after adding path to file
    if not os.path.isfile(os.path.join(GUI_IO_util.configPath, config_filename)):
        error = True
        mb.showwarning(
            title="File error",
            message='The "'
            + config_filename
            + '" config file does not exist. It must have been never created, deleted, or moved.\n\nYou must re-create the file by selecting the appropriate I/O options, save them, and try again!',
        )
        fileName = ""
    elif fileName != "":
        if not os.path.isfile(fileName):
            # must pass the right config filename in case there is only the default config
            if not os.path.isfile(config_filename) and os.path.isfile(
                os.path.join(GUI_IO_util.configPath, defaultConfigFilename)
            ):
                config_filename = defaultConfigFilename
            mb.showwarning(
                title="File error",
                message="The "
                + IO
                + " file saved in "
                + config_filename
                + "\n\n"
                + fileName
                + "\n\nno longer exists. It must have been deleted or moved.\n\nPlease, select a new "
                + IO
                + " file and try again!",
            )
            fileName = ""
    return error, fileName


# dirName, the value saved in config_filename
def checkConfigDirExists(config_filename, dirName, IO):
    # the error variable is used to avoid checking repeatedly, with repeated error messages, when checking the config file
    error = False
    # check that the config file exists first, after adding path to file
    if not os.path.isfile(os.path.join(GUI_IO_util.configPath, config_filename)):
        error = True
        mb.showwarning(
            title="File error",
            message='The "'
            + config_filename
            + '" config file does not exist. It must have been never created, deleted, or moved.\n\nYou must re-create the file by selecting the appropriate I/O options, save them, and try again!',
        )

        dirName = ""
    elif dirName != "":
        if not os.path.isdir(dirName):
            # must pass the right config filename in case there is only the default config
            if not os.path.isfile(config_filename) and os.path.isfile(
                os.path.join(GUI_IO_util.configPath, defaultConfigFilename)
            ):
                config_filename = defaultConfigFilename
            mb.showwarning(
                title="Directory error",
                message="The "
                + IO
                + " directory saved in "
                + config_filename
                + "\n\n"
                + dirName
                + "\n\nno longer exists. It must have been deleted or moved.\n\nPlease, select a new "
                + IO
                + " directory and try again!",
            )
            dirName = ""
    return error, dirName


# config_input_output_numeric_options is a list
def getFiletype(config_input_output_numeric_options):
    if config_input_output_numeric_options[0] == 1:
        fileType = "Input csv CoNLL filename with path"
    elif config_input_output_numeric_options[0] == 2:
        fileType = "Input txt filename with path"
    elif config_input_output_numeric_options[0] == 3:
        fileType = "Input csv filename with path"
    elif config_input_output_numeric_options[0] == 4:
        fileType = "Input txt/pdf/docx/csv filename with path"
    else:
        fileType = "Input filename with path"
    return fileType


def write_external_software_config_file(
    window, config_filename, currently_selected_options, currently_selected_parsers
):
    # check that the config directory exists inside the NLP main directory
    import pandas as pd

    if os.path.isdir(GUI_IO_util.configPath) is False:
        try:
            os.mkdir(GUI_IO_util.configPath)
        except Exception:
            mb.showwarning(
                title="Permission error?",
                message="The command failed to create the Config directory.\n\nIf you look at your command line and you see a 'Permission error', it means that the folder where you installed your NLP Suite is Read only.\n\nOn Windows, you can check whether that's the case by right clicking on the folder name, clicking on 'Properties'. Make sure that the 'Attributes' setting, the last one on the display window, is NOT set to 'Read only'. If so, click on the checkbox until the Read only is cleared, click on 'Apply' and then 'OK', exit the NLP Suite and try again.\n\nOn a Mac, select the folder in Finder, choose File > Get Info, and make sure that under 'Sharing & Permissions' you have 'Read & Write' access; then exit the NLP Suite and try again.",
            )
            return

    config_filename_path = os.path.join(GUI_IO_util.configPath, config_filename)
    try:
        # TODO any change in the labels MAIN NLP PACKAGE, LEMMATIZER PACKAGE, and LANGUAGE(S) must be carried out
        #   several times in this scripts (search for instance for MAIN NLP PACKAGE and change
        #   they also need to be changed in one line in NLP_setup_package_language_main.py
        csv_file = pd.DataFrame()
        csv_file.at[0, "Software"] = currently_selected_options["MAIN NLP PACKAGE"]
        csv_file.at[0, "Path"] = {currently_selected_parsers}
        csv_file.at[0, "Download_link)"] = currently_selected_options["LEMMATIZER PACKAGE"]

        csv_file.to_csv(config_filename_path, encoding="utf-8", index=False)
        csv_file.to_csv(config_filename_path, encoding="utf-8", index=False)

        IO_user_interface_util.timed_alert(
            window,
            2000,
            "Warning",
            "NLP external software options have been saved to\n\n   " + config_filename_path,
            False,
        )
    except Exception:
        mb.showwarning(
            title="Permission error?",
            message="The command failed to save the config file\n\n"
            + config_filename
            + "\n\nIf you look at your command line and you see a 'Permission error', it means that the folder where you installed your NLP Suite is Read only.\n\nOn Windows, you can check whether that's the case by right clicking on the folder name, clicking on 'Properties'. Make sure that the 'Attributes' setting, the last one on the display window, is NOT set to 'Read only'. If so, click on the checkbox until the Read only is cleared, click on 'Apply' and then 'OK', exit the NLP Suite and try again.\n\nOn a Mac, select the folder in Finder, choose File > Get Info, and make sure that under 'Sharing & Permissions' you have 'Read & Write' access; then exit the NLP Suite and try again.",
        )


def _first_csv_row(filename):
    """The first data row of a csv file, as pandas read it (on_bad_lines="skip"): a row with more fields
    than the header is skipped, a short one padded. Read with the csv module so that opening a GUI does
    not import pandas. Raises ValueError when there is no data row."""
    with open(filename, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if not header:
            raise ValueError("No columns to parse from file")
        for row in reader:
            if row and len(row) <= len(header):
                return row + [""] * (len(header) - len(row))
    raise ValueError("No data row")


def _config_value(row, i):
    # pandas read an empty field as NaN, and using it raised, so the caller fell back to its defaults
    if row[i] == "":
        raise ValueError(f"empty field {i + 1}")
    return row[i]


# A tool reads the parser config many times while its window is built (52 calls in 28 files); with no config
# file each read warned again, 3 to 5 times per window. Warn once per process, and not
# in the Parser & language setup GUI itself, which shows its own message.
_missing_package_config_warned = False
_SETUP_PACKAGE_GUI = "NLP_setup_package_language_main.py"


def _should_warn_missing_package_config():
    global _missing_package_config_warned
    if _missing_package_config_warned or os.path.basename(sys.argv[0] if sys.argv else "") == _SETUP_PACKAGE_GUI:
        return False
    _missing_package_config_warned = True
    return True


def read_NLP_package_language_config():
    package = ""
    parsers = []
    basics_package = ""
    language = ""
    encoding_var = "utf-8"
    export_json_var = 0
    memory_var = 4
    limit_document_length_var = 90000
    limit_sentence_length_var = 100
    config_filename = GUI_IO_util.configPath + os.sep + "NLP_default_package_language_config.csv"
    error = False
    if not os.path.exists(config_filename):
        if _should_warn_missing_package_config():
            mb.showwarning(
                title="Warning",
                message="The config file 'NLP_default_package_language_config.csv' could not be found in the sub-directory 'config' of your main NLP Suite folder.\n\nPlease, setup the default NLP package and language options: click on 'Set up' next to 'Parser & language' in the NLP Suite menu, or use the Setup dropdown menu at the bottom of any GUI.",
            )
        error = True
    else:
        try:
            row = _first_csv_row(config_filename)
            package = _config_value(row, 0)
            parsers = _config_value(row, 1).split(",")
            basics_package = _config_value(row, 2)
            language = _config_value(row, 3)
            encoding_var = _config_value(row, 4)
            # pandas read 0.0 as a number; the csv module gives the text "0.0"
            export_json_var = int(float(_config_value(row, 5)))
            memory_var = int(float(_config_value(row, 6)))
            limit_document_length_var = int(float(_config_value(row, 7)))
            limit_sentence_length_var = int(float(_config_value(row, 8)))
            # TODO any change in the labels MAIN NLP PACKAGE, LEMMATIZER PACKAGE, and LANGUAGE(S) must be carried out
            #   several times in this scripts (search for instance for MAIN NLP PACKAGE and change
            #   they also need to be changed in one line in NLP_setup_package_language_main.py
            # package_display_area_value = f"MAIN NLP PACKAGE: {package}, LEMMATIZER PACKAGE: {basics_package}, LANGUAGE(S): {language}"
        except Exception:
            # setup default values if config is not available for first tme users
            # Stanza needs no Java, so it works on every machine
            package = "Stanza"
            parsers = ["Dependency parser", "Constituency parser"]
            basics_package = "Stanza"
            language = ""
            encoding_var = "utf-8"
            export_json_var = 0
            memory_var = 4
            limit_document_length_var = 90000
            limit_sentence_length_var = 100
            error = True
            # error must be set to true to display the next message after the entire GUI has been displayed
            # mb.showwarning(title='Warning',
            #                message="The config file 'NLP_default_package_language_config.csv' could not be found in the sub-directory 'config' of your main NLP Suite folder.\n\nPlease, setup the default NLP package and language options using the Setup button.")
            # package_display_area_value = ''
    package_display_area_value = (
        f"MAIN NLP PACKAGE: {package}, LEMMATIZER PACKAGE: {basics_package}, LANGUAGE(S): {language}"
    )
    return (
        error,
        package,
        parsers,
        basics_package,
        language,
        package_display_area_value,
        encoding_var,
        export_json_var,
        memory_var,
        limit_document_length_var,
        limit_sentence_length_var,
    )


def default_coref_package(language):
    """The coreference package a GUI preselects: Stanza (no Java) except for Chinese, which only
    Stanford CoreNLP resolves. For languages no package covers, the GUI's RUN says so."""
    return "Stanford CoreNLP" if language == "Chinese" else "Stanza"


def write_NLP_package_language_config_file(
    window,
    config_filename,
    currently_selected_options,
    currently_selected_parsers,
    encoding_var,
    export_json_var,
    memory,
    limit_document_length,
    limit_sentence_length,
):
    # check that the config directory exists inside the NLP main directory
    import pandas as pd

    if os.path.isdir(GUI_IO_util.configPath) is False:
        try:
            os.mkdir(GUI_IO_util.configPath)
        except Exception:
            mb.showwarning(
                title="Permission error?",
                message="The command failed to create the Config directory.\n\nIf you look at your command line and you see a 'Permission error', it means that the folder where you installed your NLP Suite is Read only.\n\nOn Windows, you can check whether that's the case by right clicking on the folder name, clicking on 'Properties'. Make sure that the 'Attributes' setting, the last one on the display window, is NOT set to 'Read only'. If so, click on the checkbox until the Read only is cleared, click on 'Apply' and then 'OK', exit the NLP Suite and try again.\n\nOn a Mac, select the folder in Finder, choose File > Get Info, and make sure that under 'Sharing & Permissions' you have 'Read & Write' access; then exit the NLP Suite and try again.",
            )
            return

    config_filename_path = os.path.join(GUI_IO_util.configPath, config_filename)
    try:
        # TODO any change in the labels MAIN NLP PACKAGE, LEMMATIZER PACKAGE, and LANGUAGE(S) must be carried out
        #   several times in this scripts (search for instance for MAIN NLP PACKAGE and change
        #   they also need to be changed in one line in NLP_setup_package_language_main.py
        csv_file = pd.DataFrame()
        csv_file.at[0, "Parser & annotators"] = currently_selected_options["MAIN NLP PACKAGE"]
        csv_file.at[0, "Parsers"] = {currently_selected_parsers}
        csv_file.at[0, "Basic functions (tokenizer/lemmatizer)"] = currently_selected_options["LEMMATIZER PACKAGE"]
        csv_file.at[0, "Corpus language"] = currently_selected_options["LANGUAGE(S)"]
        csv_file.at[0, "Language encoding"] = encoding_var
        csv_file.at[0, "Export Json"] = export_json_var
        csv_file.at[0, "CoreNLP memory"] = int(memory)
        csv_file.at[0, "CoreNLP document length"] = int(limit_document_length)
        csv_file.at[0, "CoreNLP sentence-length limit"] = int(limit_sentence_length)

        csv_file.to_csv(config_filename_path, encoding="utf-8", index=False)

        IO_user_interface_util.timed_alert(
            window,
            2000,
            "Warning",
            "NLP package and language options have been saved to\n\n  " + config_filename_path,
            False,
        )
    except Exception:
        mb.showwarning(
            title="Permission error?",
            message="The command failed to save the config file\n\n"
            + config_filename
            + "\n\nIf you look at your command line and you see a 'Permission error', it means that the folder where you installed your NLP Suite is Read only.\n\nOn Windows, you can check whether that's the case by right clicking on the folder name, clicking on 'Properties'. Make sure that the 'Attributes' setting, the last one on the display window, is NOT set to 'Read only'. If so, click on the checkbox until the Read only is cleared, click on 'Apply' and then 'OK', exit the NLP Suite and try again.\n\nOn a Mac, select the folder in Finder, choose File > Get Info, and make sure that under 'Sharing & Permissions' you have 'Read & Write' access; then exit the NLP Suite and try again.",
        )


def save_NLP_package_language_config(
    window,
    currently_selected_options,
    package,
    basics_package,
    language,
    parsers,
    encoding,
    export_json,
    memory,
    limit_document_length,
    limit_sentence_length,
):
    config_filename = GUI_IO_util.configPath + os.sep + "NLP_default_package_language_config.csv"
    # TODO any change in the labels MAIN NLP PACKAGE, LEMMATIZER PACKAGE, and LANGUAGE(S) must be carried out
    #   several times in this scripts (search for instance for MAIN NLP PACKAGE and change
    #   they also need to be changed in one line in NLP_setup_package_language_main.py
    package_display_area_value = (
        f"MAIN NLP PACKAGE: {package}, LEMMATIZER PACKAGE: {basics_package}, LANGUAGE(S): {language}"
    )
    write_NLP_package_language_config_file(
        window,
        config_filename,
        currently_selected_options,
        parsers,
        encoding,
        export_json,
        memory,
        limit_document_length,
        limit_sentence_length,
    )


# config_input_output_alphabetic_options is a double list with no headers,
#   with one sublist for each of the four types of IO confiigurations: filename, input main dir, input secondary dir, output dir
# each sublist has four items: path, date format, date separator, date position
# e.g., [['C:/Users/rfranzo/Desktop/NLP-Suite/lib/sampleData/The Three Little Pigs.txt', '', '', ''], ['', '', '', ''], ['', '', '', ''], ['C:\\Program Files (x86)\\NLP_backup\\Output', '', '', '']]
# 5 fields: label/path + sort order + 3 date items (Item separator character(s), Date format, Date position)


# function not used
def get_config_filenameget_config_filename_from_alphabetic_options(config_input_output_alphabetic_options):
    if config_input_output_alphabetic_options[0][1] != "":
        # head is path, tail is filename
        head, tail = os.path.split(config_input_output_alphabetic_options[0][1])
        config_filename = str(tail)
    # else:
    # check input directory config_input_output_numeric_options[1]!=0:
    if config_input_output_alphabetic_options[1][1] != "":
        config_filename = str(os.path.basename(os.path.normpath(config_input_output_alphabetic_options[1][1])))

    # both filename [1] and input Dir [2] are empty
    if (config_input_output_alphabetic_options[0][1] == "") and (config_input_output_alphabetic_options[1][1] == ""):
        config_filename = ""

    return config_filename


def get_template_config_csv_file(config_input_output_numeric_options, config_input_output_alphabetic_options):
    IO_configuration = []
    fileType = getFiletype(config_input_output_numeric_options)  # different types of input files
    IO_configuration_label = [
        fileType,
        "Input files directory",
        "Input files secondary directory",
        "Output files directory",
    ]

    # loop through the 4 rows of input file, input primary dir, input secondary dir, output dir
    # configuration_column_label is the set of values in IO_configuration_label defined above
    date_options = ""
    for index, configuration_column_label in enumerate(IO_configuration_label):  # row is the sublist
        if len(config_input_output_alphabetic_options) > 0:
            if len(config_input_output_alphabetic_options[index]) > 0:
                sublist = config_input_output_alphabetic_options[index]
                # 5 fields: label/path + sort order + 3 date items
                # date options saved: date format, date characters separator, date position in filename
                # =5 when date options are available (path + sort order + 3 date options), otherwise =1
                # [configuration_column_label, sublist[0], sublist[1], sublist[2], sublist[3]])
                IO_configuration.append(
                    [configuration_column_label, sublist[0], sublist[1], sublist[4], sublist[3], sublist[4]]
                )
                if len(sublist) == 5:
                    IO_configuration.append(
                        [configuration_column_label, sublist[0], sublist[1], sublist[2], sublist[3], sublist[4]]
                    )
                else:
                    IO_configuration.append([configuration_column_label, sublist[0]])
                config_input_output_alphabetic_options = IO_configuration
        else:
            # 5 fields: label/path + sort order + 3 date items (Item separator character(s), Date format, Date position)
            IO_configuration.append([configuration_column_label, "", "", "", 0])
    return IO_configuration


# called by get_missing_IO_values in GUI_util and readConfig below
# returns config_input_output_alphabetic_options, a double list of csv IO labels and values
#   each sublist containing 5 items
# [['Input txt filename with path', '', '', '', '0'], ['Input files directory', 'C:/Users/rfranzo/Desktop/NLP-Suite/lib/sampleData/newspaperArticles (Date: mm-dd-yyyy _ 2)', 'mm-dd-yyyy', '_', '4'], ['Input files secondary directory', '', '', '', '0'], ['Output files directory', 'C:\\Program Files (x86)\\NLP_backup\\Output', '', '', '0']]
# config_option_csv contains 5 columns for each of four rows of input filename, directory, secondary directory, output directory
#   Oct 2022 added 3 more columns for date options of either fileName or Input Dir: date format, character separator, date position
#   Jan 2023 added sort order
# 5 fields: label/path + sort order + 3 date items


def get_input_file_directory(config_filename):
    config_input_output_alphabetic_options = []
    configFilePath = os.path.join(GUI_IO_util.configPath, config_filename)
    # check that the config file exists
    if os.path.isfile(configFilePath) == True:
        config_file_exists = True
        csv_file = open(configFilePath, newline="")
        # config_input_output_alphabetic_options a double list [[]]
        config_input_output_alphabetic_options = list(csv.reader(csv_file, delimiter=","))
        input_filename = config_input_output_alphabetic_options[1][1]
        input_filename = os.path.basename(input_filename)
        input_dir = config_input_output_alphabetic_options[2][1]
        # print('INPUT DIR            ',input_dir)
        # remove the last item from dir path
        # first_part_dir_path = input_dir.rsplit("/", 1)[0]
        # print('first_part_dir_path',first_part_dir_path)
        # import pathlib
        # path = pathlib.Path(rdir_path)
        # print(path.parent)

        # get last item of dir path
        input_dir_last_item = os.path.basename(input_dir)

        # if date present remove the date part containing _ which would break the filename saving
        #   but do signal that the dir contains a date
        if "(Date:" in input_dir_last_item:
            input_dir_last_item = input_dir_last_item.rsplit("(Date")[0] + "_date"
        new_config_filename = os.path.join(GUI_IO_util.configPath, input_dir_last_item + ".csv")
        # print('new_config_filename',new_config_filename)
        csv_file.close()
    else:
        config_file_exists = False
        input_filename = ""
        input_dir = ""
        input_dir_last_item = ""
    return config_file_exists, input_filename, input_dir, input_dir_last_item, new_config_filename


def resolve_relative_config_paths(config_input_output_alphabetic_options, base_dir):
    """Make the relative paths in I/O config rows (header already removed) absolute, under base_dir.

    The default config shipped in lib/config_defaults stores relative paths. Importing IO_files_util
    changes the current folder to src/, so a relative path must not be left to the current folder.
    """
    for row in config_input_output_alphabetic_options:
        if len(row) > 1 and row[1] and not os.path.isabs(row[1]):
            row[1] = os.path.normpath(os.path.join(base_dir, row[1]))
    return config_input_output_alphabetic_options


def read_config_file(config_filename, config_input_output_numeric_options):
    config_input_output_alphabetic_options = []
    configFilePath = os.path.join(GUI_IO_util.configPath, config_filename)
    # check that the config file exists
    if os.path.isfile(configFilePath) == True:
        config_file_exists = True
        csv_file = open(configFilePath, newline="")
        # config_input_output_alphabetic_options a double list [[]]
        config_input_output_alphabetic_options = list(csv.reader(csv_file, delimiter=","))
        config_input_output_alphabetic_options.pop(0)  # skip header
        try:
            list_lenght = len(config_input_output_alphabetic_options[0])
        except Exception:
            mb.showwarning(
                title="Ill formatted config filename",
                message="The config filename\n\n"
                + configFilePath
                + "\n\nis ill formatted. Something must have gone wrong in saving the file. Please, let the NLP Suite developers know.",
            )
            config_input_output_alphabetic_options = [[]]
            # missing_IO, config_file_exists
            csv_file.close()
            os.remove(configFilePath)
        # if not 'Date format' in config_input_output_alphabetic_options[0]: # len(config_input_output_alphabetic_options[0])==2:
        if len(config_input_output_alphabetic_options[0]) == 2:
            mb.showwarning(
                title="Obsolete csv config file structure",
                message="The config filename\n\n"
                + configFilePath
                + "\n\nhas an obsolete config file structure.\n\nIt will be automatically deleted.\n\nPlease, enter next the Input/output configuration options that will be saved with the new file structure.",
            )
            csv_file.close()
            os.remove(configFilePath)
            # repeat until the user has entered the appropriate information in NLP_setup_IO_main.py
            while os.path.isfile(configFilePath) == False:
                # blanks in the config_filename will break the argparse algorithm
                run_script_util.run_script(
                    "NLP_setup_IO_main.py",
                    "--config_option",
                    str(config_input_output_numeric_options).replace("[", '"').replace("]", '"'),
                    "--config_filename",
                    config_filename,
                )
                if os.path.isfile(configFilePath) == False:
                    mb.showwarning(
                        title="Missing IO configuration data ",
                        message="You must enter the appropriate Input/output configuration options in NLP_setup_IO_main.py and SAVE them to exit this loop.",
                    )
            # read the newly saved options
            csv_file = open(configFilePath, newline="")
            config_input_output_alphabetic_options = list(csv.reader(csv_file, delimiter=","))
            config_input_output_alphabetic_options.pop(0)  # skip header
            # cannot use read_config_file again or it returns the old config_input_output_numeric_options
            #   and the program bombs in GUI_util
            # read_config_file(config_filename, config_input_output_numeric_options)
        csv_file.close()
        resolve_relative_config_paths(config_input_output_alphabetic_options, GUI_IO_util.NLPPath)
    else:
        config_file_exists = False
        config_input_output_alphabetic_options = list()
        # setup an empty double list config_input_output_alphabetic_options, WITHOUT header
        # @@@RF also added sort order
        config_input_output_alphabetic_options = get_template_config_csv_file(
            config_input_output_numeric_options, config_input_output_alphabetic_options
        )
    missing_IO = get_missing_IO_values(config_input_output_numeric_options, config_input_output_alphabetic_options)
    return config_input_output_alphabetic_options, missing_IO, config_file_exists


# called by read_config_file above
# returns the IO labels that are missing: Filename, Dir, output Dir
def get_missing_IO_values(config_input_output_numeric_options, config_input_output_alphabetic_options):
    missing_IO = ""
    if len(config_input_output_alphabetic_options[0]) == 0:  # the csv file is a wrong file
        return missing_IO
    # loop through the 4 input/output options: input filename, input man dir, input secondary dir, output dir
    index = 0
    # index ranges 0-3: Input filename, input main dir, input secondary dir, output dir
    while index <= len(config_input_output_alphabetic_options):
        if index == 0:  # filename;
            # if the filename is an option (config_input_output_numeric_options[index-1])
            #   and its path value is config_option_csv[index-1][1] is blank check directory
            if (
                config_input_output_numeric_options[index] > 0
                and config_input_output_alphabetic_options[index][1] == ""
            ):
                # in [1][1] the first [1] refers to row number (input dir) the second to column number (the path)
                if config_input_output_alphabetic_options[1][1] == "":  # check input dir
                    # add filename as missing if dir not there either; dir will be added in next check
                    config_label = str(config_input_output_alphabetic_options[index][0])
                    missing_IO = missing_IO + config_label + "\n"
        elif index == 1:  # Input files dir
            if config_input_output_numeric_options[index] > 0 and config_input_output_alphabetic_options[1][1] == "":
                # in [0][1] the first [0] refers to row number (input filename) the second to column number (the path)
                if config_input_output_alphabetic_options[0][1] == "":  # check input filename
                    config_label = str(config_input_output_alphabetic_options[index][0])
                    missing_IO = missing_IO + config_label + "\n"
        elif index == 2:  # Input files secondary dir
            if (
                config_input_output_numeric_options[index] > 0
                and config_input_output_alphabetic_options[index][1] == ""
            ):
                config_label = str(config_input_output_alphabetic_options[index][0])
                missing_IO = missing_IO + config_label + "\n"
        elif index == 3:  # outputDir
            if (
                config_input_output_numeric_options[index] > 0
                and config_input_output_alphabetic_options[index][1] == ""
            ):
                config_label = str(config_input_output_alphabetic_options[index][0])
                missing_IO = missing_IO + config_label + "\n"
        index = index + 1

    return missing_IO


# called from GUI_util when the user supplies a missing I/O value directly on a GUI, with one of the
# "Select INPUT/OUTPUT ..." buttons, instead of in the config csv file.
# missing_IO is the newline-separated list of I/O labels built by get_missing_IO_values above; this
# returns that list with the line(s) naming item_label dropped, so the caller can tell whether ANYTHING
# is still missing before re-enabling the RUN button. item_label is matched case-insensitively as a
# substring, e.g. 'secondary' matches the 'Input files secondary directory' label.
def remove_missing_IO_line(missing_IO, item_label):
    if missing_IO == "" or item_label == "":
        return missing_IO
    remaining = [
        line for line in missing_IO.split("\n") if line.strip() != "" and item_label.lower() not in line.lower()
    ]
    if len(remaining) == 0:
        return ""
    return "\n".join(remaining) + "\n"


# check_missing_IO is called from GUI_util
# the function checks for missing IO values, displays messages and sets the RUN button to normal or disabled
def check_missing_IO(window, config_filename, scriptName, IO_setup_display_brief, missing_IO, silent=False):
    # missing_IO=''
    if config_filename == "NLP_config.csv" or "NLP_menu_main" in scriptName:
        config_filename = "NLP_default_IO_config.csv"
    # the IO_button_name error message changes depending upon the call
    button = "button"
    # there is no RUN button when setting up IO information so the call to check_missing_IO should be silent
    # setup all potential error messages

    # similar messages for run_button_disabled_msg are displayed in GUIO_util.activateRunButton
    if "NLP_menu_main" in scriptName:
        run_button_disabled_msg = "The RUN button in ALL GUIs will be disabled, and you will not be able to run any algorithm, until the expected I/O options are entered.\n\n"
    else:
        run_button_disabled_msg = "The RUN button is disabled until the required information for the selected Input/Output fields is entered.\n\n"
    if "setup_IO_main" in scriptName:
        run_button_disabled_msg = ""
        enter_required_IO = "Press OK to enter the required I/O information using the 'Select INPUT and Select OUTPUT' buttons at the top of the GUI.\nPress CANCEL to exit without entering I/O information then press CLOSE."
    elif "NLP_menu_main" in scriptName:
        enter_required_IO = "The 'NLP_setup_IO_main' GUI will now open where you can enter missing required IO information.\n\nYou can also click on 'Set up' next to 'Input & output' in the Setup panel to enter the required I/O information."
    elif not IO_setup_display_brief:
        enter_required_IO = ""  #'Press OK to enter the required I/O information using the \'Select INPUT and Select OUTPUT\' buttons at the top of the GUI.\nPress CANCEL to exit without entering I/O information.'
    else:
        enter_required_IO = "Press OK to enter the required I/O information when the I/O setup GUI opens next.\nPress CANCEL to exit without entering I/O information."
    if IO_setup_display_brief == True:
        IO_button_name = "Setup INPUT/OUTPUT configuration"  # when displaying brief
    if IO_setup_display_brief == False:
        if "NLP_menu_main" in scriptName:
            IO_button_name = "Setup default I/O options"  # when displaying from NLP_menu_main
        else:
            IO_button_name = "Select INPUT & Select OUTPUT"  # when displaying full
            button = "buttons"
    Run_Button_Off = False
    # do not check IO requirements for NLP.py; too many IO options available depending upon the script run
    # if config_filename=="NLP_config.csv" or config_filename=="social-science-research_config.csv":
    if config_filename == "social-science-research_config.csv":
        # RUN button always active since several options are available and IO gets checked in the respective scripts
        Run_Button_Off = False
        missing_IO = ""
    mutually_exclusive_msg = ""
    # test for "filename with path" since the actual label could be "Input txt filename with path" or "Input csv filename with path"
    if "filename with path" in missing_IO and "Input files directory" in missing_IO:
        mutually_exclusive_msg = 'The two I/O options - "Input filename with path" and "Input files directory" - are MUTUALLY EXCLUSIVE. YOU CAN ONLY HAVE ONE OR THE OTHER BUT NOT BOTH. In other words, you can choose to work with a sigle file in input or with many files stored in a directory.\n\n'
    open_setup_IO_GUI = False  # = cancel in mb.askokcancel
    if missing_IO != "":
        Run_Button_Off = True
        if not silent:
            if (not IO_setup_display_brief) and ("setup_IO_main" not in scriptName):
                mb.showwarning(
                    title="Warning",
                    message="The following required INPUT/OUTPUT information is missing in config file "
                    + config_filename
                    + ":\n\n"
                    + missing_IO
                    + "\n"
                    + mutually_exclusive_msg
                    + run_button_disabled_msg
                    + enter_required_IO,
                )
                # open_setup_IO_GUI=False
            else:
                open_setup_IO_GUI = mb.askokcancel(
                    title="Warning",
                    message="The following required INPUT/OUTPUT information is missing in config file "
                    + config_filename
                    + ":\n\n"
                    + missing_IO
                    + "\n"
                    + mutually_exclusive_msg
                    + run_button_disabled_msg
                    + enter_required_IO,
                )
    if Run_Button_Off == True:
        run_button_state = "disabled"
    else:
        run_button_state = "normal"
    try:
        window.focus_force()
    except Exception:
        pass
    return run_button_state, open_setup_IO_GUI


# every IO widget, files or directories, have a line in the config file
# config lines are blank, if NOT required by the specific NLP script


# config_input_output_alphabetic_options is a double list with no headers,
#   with one sublist for each of the four types of IO configurations: filename, input main dir, input secondary dir, output dir
# each sublist has four items: path, date format, date separator, date position
# e.g., [['C:/Users/rfranzo/Desktop/NLP-Suite/lib/sampleData/The Three Little Pigs.txt', '', '', ''], ['', '', '', ''], ['', '', '', ''], ['C:\\Program Files (x86)\\NLP_backup\\Output', '', '', '']]
def write_IO_config_file(
    window, config_filename, config_input_output_numeric_options, config_input_output_alphabetic_options, silent=False
):
    # check that the config directory exists inside the NLP main directory
    if os.path.isdir(GUI_IO_util.configPath) == False:
        try:
            os.mkdir(GUI_IO_util.configPath)
        except Exception:
            mb.showwarning(
                title="Permission error?",
                message="The command failed to create the Config directory.\n\nIf you look at your command line and you see a 'Permission error', it means that the folder where you installed your NLP Suite is Read only.\n\nOn Windows, you can check whether that's the case by right clicking on the folder name, clicking on 'Properties'. Make sure that the 'Attributes' setting, the last one on the display window, is NOT set to 'Read only'. If so, click on the checkbox until the Read only is cleared, click on 'Apply' and then 'OK', exit the NLP Suite and try again.\n\nOn a Mac, select the folder in Finder, choose File > Get Info, and make sure that under 'Sharing & Permissions' you have 'Read & Write' access; then exit the NLP Suite and try again.",
            )
            return

    head, tail = os.path.split(config_filename)
    if head == "":
        config_filename = os.path.join(GUI_IO_util.configPath, config_filename)
    try:
        with open(config_filename, "w+", newline="") as csv_file:
            writer = csv.writer(csv_file)
            # writer.writerows(temp)
            # in the NLP_setup_IO_config there are 6 columns and 4 rows (each row for input file, input dir1, input dir2, output dir)
            header = [
                "I/O configuration label",
                "Path",
                "Sort order",
                "Item separator character(s)",
                "Date format",
                "Date position",
            ]
            config_input_output_alphabetic_options.insert(0, header)
            writer.writerows(config_input_output_alphabetic_options)
        csv_file.close()
        # @@@
        config_file_exists, input_filename, input_dir, input_dir_last_item, new_config_filename = (
            get_input_file_directory(config_filename)
        )
        # os.rename(config_filename_path,input_dir)
    except Exception:
        mb.showwarning(
            title="Permission error?",
            message="The command failed to save the config file\n\n"
            + config_filename
            + "\n\nIf you look at your command line and you see a 'Permission error', it means that the folder where you installed your NLP Suite is Read only.\n\nOn Windows, you can check whether that's the case by right clicking on the folder name, clicking on 'Properties'. Make sure that the 'Attributes' setting, the last one on the display window, is NOT set to 'Read only'. If so, click on the checkbox until the Read only is cleared, click on 'Apply' and then 'OK', exit the NLP Suite and try again.\n\nOn a Mac, select the folder in Finder, choose File > Get Info, and make sure that under 'Sharing & Permissions' you have 'Read & Write' access; then exit the NLP Suite and try again.",
        )

    if config_filename != "license_config.csv":
        IO_user_interface_util.timed_alert(
            window,
            2000,
            "Warning",
            "INPUT and OUTPUT paths configuration have been saved to config file   " + config_filename,
            False,
        )


def get_date_options(config_filename, config_input_output_numeric_options):

    # in the NLP_setup_IO_config there are 6 columns and 4 rows (each row for input file, input dir1, input dir2, output dir):
    # 5 fields: label/path + sort order + 3 date items (Item separator character(s), Date format, Date position)
    config_input_output_alphabetic_options, missing_IO, config_file_exists = read_config_file(
        config_filename, config_input_output_numeric_options
    )
    # define variable with default values
    filename_embeds_date_var = 0
    date_format_var = "mm/dd/yyyy"  # default
    items_separator_var = "_"  # default
    date_position_var = 2  # default
    if len(config_input_output_alphabetic_options) > 0:
        index = 0
        while index < 2:  # check date options for input file and input dir
            # date options saved: date format, date characters separator, date position in filename
            # a saved row has 6 fields (label, path, sort order, separator, date format, date position);
            #   the template rows built when there is no config file have 5, the last an int 0, and no date
            row = config_input_output_alphabetic_options[index]
            if len(row) > 5 and row[4] != "":  # check date format field
                filename_embeds_date_var = 1
                date_format_var = config_input_output_alphabetic_options[index][4]
                items_separator_var = config_input_output_alphabetic_options[index][3]
                date_position_var = int(config_input_output_alphabetic_options[index][5])
            index = index + 1
    return filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists


# used in GIS_GUI and GIS_geocode_GUI
# Google_config: 'Google-geocode-API_config.csv' or 'Google-Maps-API_config.csv'
def Google_API_Config_Save(window, Google_config, Google_API_key):
    # save the API key is not blank and not already there
    if Google_API_key != "":
        GoogleConfigFilename = os.path.join(GUI_IO_util.configPath, Google_config)
        # if not os.path.isfile(GoogleConfigFilename):
        with open(GoogleConfigFilename, "w+", newline="", encoding="utf-8", errors="ignore") as file1:
            file1.write(Google_API_key)
            if "Maps" in Google_config:
                msg = "Maps"
            else:
                msg = "geocoder"
            IO_user_interface_util.timed_alert(
                window,
                2000,
                "Warning",
                "The Google API key\n\n"
                + Google_API_key
                + "\n\nhas been saved to "
                + GoogleConfigFilename
                + '."\n\nIt will read in automatically every time you select the Google '
                + msg,
            )
        file1.close()
