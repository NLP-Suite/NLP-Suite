# Created on Thu Nov 21 09:45:47 2019
# rewritten by Roberto Franzosi April 2020, May 2022

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "html_annotator_gender_main.py", ["os", "tkinter", "datetime"]
    )
    == False
):
    sys.exit(0)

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
    import Stanford_CoreNLP_util
    import html_annotator_gender_dictionary_util

    inputFilename = GUI_util.inputFilename.get()
    input_main_dir_path = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    CoreNLP_gender_annotator_var = globals()["CoreNLP_gender_annotator_var"].get()
    CoreNLP_download_gender_file_var = globals()["CoreNLP_download_gender_file_var"].get()
    CoreNLP_upload_gender_file_var = globals()["CoreNLP_upload_gender_file_var"].get()
    annotator_dictionary_var = globals()["annotator_dictionary_var"].get()
    annotator_dictionary_file_var = globals()["annotator_dictionary_file_var"].get()
    personal_pronouns_var = globals()["personal_pronouns_var"].get()
    plot_var = globals()["plot_var"].get()
    year_state_var = globals()["year_state_var"].get()
    firstName_entry_var = globals()["firstName_entry_var"].get()
    new_SS_folders = globals()["new_SS_folders"]

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []

    # get the NLP package and language options
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()
    language_var = language
    language_list = [language]
    if package_display_area_value == "":
        mb.showwarning(
            title="No setup for NLP package and language",
            message="The default NLP package and language has not been setup.\n\nPlease, use the Setup dropdown menu at the bottom of this GUI, select 'Setup NLP package (parsers & annotators) and corpus language' and try again.",
        )
        return

    # select dict_var with no file_var
    if annotator_dictionary_var == True and annotator_dictionary_file_var == "":
        if annotator_dictionary_file_var == "":
            mb.showwarning(
                title="Warning",
                message="You have selected to annotate your corpus using dictionary entries, but you have not provided the required .csv dictionary file.\n\nPlease, select a .csv dictionary file and try again.",
            )
            return
    # missing required select option
    if CoreNLP_gender_annotator_var == False and annotator_dictionary_var == False and plot_var == False:
        mb.showwarning(
            title="Warning",
            message="There are no options selected.\n\nPlease, select one of the available options and try again.",
        )
        return

    # if plot_var and year_state_var!= 'Year of birth':
    #     mb.showwarning('Warning',
    #                    message='The selected option "' + year_state_var + '" is not available yet.\n\nThe only currently available option is "Year of birth".\n\nSorry!')
    #     return

    # CoreNLP annotate
    if CoreNLP_gender_annotator_var == True:
        output = Stanford_CoreNLP_util.CoreNLP_annotate(
            config_filename,
            inputFilename,
            input_main_dir_path,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            "gender",
            False,
            language,
            export_json_var,
            memory_var,
        )

        # annotator returns a list and not a string
        # the gender annotator returns 2 Excel charts in addition to the csv file
        if len(output) > 0:
            filesToOpen.append(output)

    # dict annotate
    elif annotator_dictionary_var == True:
        if IO_libraries_util.check_inputPythonJavaProgramFile("html_annotator_gender_dictionary_util.py") == False:
            return

        if "CMU" in annotator_dictionary_file_var:  # CMU column name for Name is Names
            csv_field1_var = ["Names"]
        else:
            csv_field1_var = ["Name"]
        # colour only the first names that the configured parser's NER tags PERSON, where they occur:
        #   the name lists contain 'In', 'My', 'May', 'Will', which colour every such word of the text
        import config_aware_parser_util

        CoreNLPDir = ""
        if config_aware_parser_util.requires_CoreNLP():
            CoreNLPDir, _, errorFound = IO_libraries_util.external_software_install(
                "html_annotator_gender_main", "Stanford CoreNLP", "", silent=False, errorFound=False
            )
            if errorFound or not CoreNLPDir:
                return
        try:
            parser = config_aware_parser_util.get_parser(CoreNLPDir)
        except Exception as e:
            mb.showerror(
                title="NLP package error",
                message="The NLP package selected in the setup could not be started:\n\n" + str(e),
            )
            return
        try:
            output = html_annotator_gender_dictionary_util.NER_gender_annotate(
                inputFilename,
                input_main_dir_path,
                outputDir,
                config_filename,
                annotator_dictionary_file_var,
                name_column=csv_field1_var[0],
                colors={"Female": "red", "Male": "blue"},
                parser=parser,
            )
        finally:
            parser.close()
        filesToOpen.extend(output)
        # charts of the names found: how many of each gender, and how often each first name occurs (#995)
        csv_files = [f for f in output if f.endswith(".csv")]
        if csv_files:
            import charts_util

            for column, title in (("gender", "Gender of the first names found"), ("first_name", "First names found")):
                charts = charts_util.plot(
                    csv_files[0],
                    outputDir,
                    columns=[column],
                    title=title,
                    x_label=column.replace("_", " ").capitalize(),
                    group_by=None,
                    file_label=column,
                    package=chartPackage,
                    transform=dataTransformation,
                )
                if charts:
                    filesToOpen.extend([charts] if isinstance(charts, str) else charts)

    # plot annotate
    elif plot_var == True:
        if len(new_SS_folders) > 0:  # national and/or state data, in either order
            html_annotator_gender_dictionary_util.build_SS_dictionaries(new_SS_folders)
        if year_state_var == "" or firstName_entry_var == "":
            mb.showwarning(
                title="Warning",
                message="The plot option requires both 'By year/state' value and first name(s) in the 'Enter first name(s)' widget.\n\nPlease, enter the required information and try again.",
            )
            return
        else:
            outputFiles = html_annotator_gender_dictionary_util.SSA_annotate(
                year_state_var, firstName_entry_var, outputDir, chartPackage, dataTransformation
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

    if openOutputFiles == True:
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
    GUI_height_brief=480,  # height at brief display
    GUI_height_full=560,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display


GUI_label = "Graphical User Interface (GUI) for Gender Annotator: First Names and Pronouns"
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
config_input_output_numeric_options = [5, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)


def clear(e):
    GUI_util.clear("Escape")
    CoreNLP_gender_annotator_var.set(0)
    annotator_dictionary_var.set(0)
    annotator_dictionary_file_var.set("")
    plot_var.set(0)
    method_var.set("")
    year_state_var.set("")
    firstName_entry_var.set("")


window.bind("<Escape>", clear)

P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("html_annotator_gender", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


CoreNLP_gender_annotator_var = tk.IntVar()
CoreNLP_download_gender_file_var = tk.IntVar()  # their ticks were always greyed; run() still reads them
CoreNLP_upload_gender_file_var = tk.IntVar()
annotator_dictionary_var = tk.IntVar()  # to annotate a document using a dictionary
annotator_dictionary_file_var = tk.StringVar()  # dictionary file used to annotate
personal_pronouns_var = tk.IntVar()
plot_var = tk.IntVar()
year_state_var = tk.StringVar()
firstName_entry_var = tk.StringVar()
new_SS_folders_var = tk.IntVar()
new_SS_folder_var = tk.StringVar()
last_SS_year_var = tk.IntVar()
new_SS_folders = []

# three ticks that greyed each other, and run() took the first ticked (1.6.58: one menu writing them)
METHODS = {
    "the CoreNLP gender annotator (names and pronouns)": "CoreNLP_gender_annotator_var",
    "a dictionary of first names": "annotator_dictionary_var",
    "US Social Security first names (by state or year)": "plot_var",
}
method_var = tk.StringVar()


def method_chosen(*args):
    chosen = METHODS.get(method_var.get(), "")
    for name in METHODS.values():
        globals()[name].set(1 if name == chosen else 0)
    if chosen != "plot_var":
        year_state_var.set("")
        firstName_entry_var.set("")


method_var.trace_add("write", method_chosen)
method_row = theme.row_frame(P)
pack(theme.label(method_row, "Annotate gender with"), 6)
pack(theme.menu_button(method_row, list(METHODS), method_var, placeholder="Choose…"), 0)
place_row(method_row, "method")


def get_dictionary_file(window, title, fileType):
    filePath = tk.filedialog.askopenfilename(
        title=title, initialdir=GUI_IO_util.namesGender_libPath, filetypes=fileType
    )
    if len(filePath) > 0:
        annotator_dictionary_file_var.set(filePath)


dictionary_row = theme.row_frame(P)
annotator_dictionary_button = pack(
    theme.button(
        dictionary_row,
        "Select dictionary file",
        lambda: get_dictionary_file(window, "Select INPUT dictionary file", [("dictionary files", "*.csv")]),
    ),
    10,
)
openInputFile_button = pack(
    theme.open_button(dictionary_row, lambda: IO_files_util.openFile(window, annotator_dictionary_file_var.get())), 10
)
annotator_dictionary_file = pack(theme.file_field(dictionary_row, annotator_dictionary_file_var), 0)
place_row(dictionary_row, "dictionary", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(
    lambda: annotator_dictionary_var.get() == 1,
    [annotator_dictionary_var],
    annotator_dictionary_button,
    openInputFile_button,
    annotator_dictionary_file,
)

names_row = theme.row_frame(P)
year_state_menu = pack(
    theme.menu_button(
        names_row, ["State", "Year of birth", "State & Year of birth"], year_state_var, placeholder="By state or year"
    )
)
pack(theme.label(names_row, "First names"), 6)
firstName_entry = pack(theme.text_field(names_row, firstName_entry_var, 24), 0)
place_row(names_row, "names", GUI_IO_util.labels_x_indented_coordinate)


def open_SS_website():
    url = "https://www.ssa.gov/oact/babynames/limits.html"
    IO_libraries_util.open_url("US Social Security", url, ask_to_open=False, message_title="", message="")


ss_row = theme.row_frame(P)
open_SS_website_button = pack(theme.button(ss_row, "US Social Security website", open_SS_website), 10)
new_SS_folders_button = pack(
    theme.button(ss_row, "Make new Social Security files…", lambda: get_new_SS_folders(window)), 0
)
place_row(ss_row, "ss_files", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(
    lambda: plot_var.get() == 1,
    [plot_var],
    year_state_menu,
    *names_row.winfo_children()[1:],
    open_SS_website_button,
    new_SS_folders_button,
)


def get_new_SS_folders(window):
    new_SS_folders.clear()
    new_SS_folder_var.set("")
    mb.showwarning(
        title="Warning",
        message="You are about to select the two folders where you downloaded and unzipped the most up-to-date gender names databases 'National data' and 'State-specific data' from the US Social Security website\n\nhttps://www.ssa.gov/oact/babynames/limits.html\n\nYou will loop twice to SELECT both folders.",
    )
    for i in range(2):
        if len(new_SS_folders) == 0:
            title = "Select INPUT new SS folder for the 'National data' database (downloaded folder 'names')"
        else:
            title = (
                "Select INPUT new SS folder for the 'State-specific data' database (downloaded folder 'namesbystate')"
            )
        folderPath = tk.filedialog.askdirectory(initialdir=GUI_IO_util.namesGender_libPath, title=title)
        if len(folderPath) > 0:
            if folderPath in new_SS_folders:
                mb.showwarning(
                    title="Warning",
                    message="You have selected the same SS folder twice. The two folders are expected to be different.\n\nPlease, try again.",
                )
                return
            new_SS_folders.append(folderPath)
    new_SS_folder_var.set(new_SS_folders)
    if len(new_SS_folders) != 2:
        mb.showwarning(
            title="Warning",
            message="You were expected to select two folders (downloaded names & namesbystate).\n\nPlease, try again if you wish to update your SS gender names databases.",
        )
        new_SS_folder_var.set("")
        new_SS_folders.clear()
        return  # it went on to read the two folders it did not have

    a1 = new_SS_folders[0]
    a2 = new_SS_folders[1]
    process_names_folder(a1, GUI_IO_util.namesGender_libPath + os.sep + "SS_yearOfBirth.csv")
    process_namesbystate_folder(a2, GUI_IO_util.namesGender_libPath + os.sep + "SS_state_yearOfBirth.csv")
    if os.path.isfile(GUI_IO_util.namesGender_libPath + os.sep + "SS_yearOfBirth.csv") and os.path.isfile(
        GUI_IO_util.namesGender_libPath + os.sep + "SS_state_yearOfBirth.csv"
    ):
        mb.showwarning(
            title="Warning",
            message="The new Social Security files by year of birth and state were successfully created in the directory "
            + GUI_IO_util.namesGender_libPath,
        )
    else:
        mb.showwarning(
            title="Warning",
            message="The new Social Security files by year of birth and state files failed to be created.\n\nPlease, check your input 'names' and 'namesbystate' directories and your output directory "
            + GUI_IO_util.namesGender_libPath
            + " and try again.",
        )


def process_names_folder(input_folder, output_file):
    file_list = os.listdir(input_folder)
    output_data = []
    for file in file_list:
        if file.upper().endswith(".TXT"):
            year = file[3:7]  # Extract the year from the file name, e.g., yob1918.txt -> 1918
            with open(os.path.join(input_folder, file), encoding="utf-8") as f:
                content = f.readlines()
            for line in content:
                name, gender, frequency = line.strip().split(",")
                output_data.append(f"{name},{gender},{frequency},{year}")
    output_data = "\n".join(output_data)
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("Name,Gender,Frequency,Year of birth\n" + output_data)


def process_namesbystate_folder(input_folder, output_file):
    file_list = os.listdir(input_folder)
    output_data = []
    for file in file_list:
        if file.upper().endswith(".TXT"):
            with open(os.path.join(input_folder, file), encoding="utf-8") as f:
                content = f.readlines()
            output_data.extend(content)
    output_data = "".join(output_data)
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("State,Gender,Year of birth,Name,Frequency\n" + output_data)


# new_SS_select_button=tk.Button(window, width=20, text='Select new SS folders',command=lambda: get_new_SS_folders(window))
# new_SS_select_button.config(state='disabled')
# y_multiplier_integer=GUI_IO_util.placeWidget(window,GUI_IO_util.labels_x_indented_coordinate, y_multiplier_integer,new_SS_select_button,True)
#
# #setup a button to open Windows Explorer on the selected input directory
# open_new_SS_folder_button = tk.Button(window, width=3, text='', command=lambda: IO_files_util.openExplorer(window, new_SS_folder_var.get()))
# # the button widget has hover-over effects (no_hover_over_widget=False) and the info displayed is in text_info
# # the two x-coordinate and x-coordinate_hover_over must have the same values
# y_multiplier_integer = GUI_IO_util.placeWidget(window,
#     GUI_IO_util.html_annotator_gender_select_dictionary_file_button,
#     y_multiplier_integer,
#     open_new_SS_folder_button, True, False, True, False, 90, GUI_IO_util.html_annotator_gender_select_dictionary_file_button, "Open SS file directory")
#
# new_SS_folder=tk.Entry(window, width=GUI_IO_util.html_annotator_gender_SS_folder_width,textvariable=new_SS_folder_var)
# new_SS_folder.config(state='disabled')
# # html_annotator_gender_select_dictionary_file_annotator
# y_multiplier_integer=GUI_IO_util.placeWidget(window,GUI_IO_util.open_TIPS_x_coordinate, y_multiplier_integer,new_SS_folder,True)

# last_SS_year_var.set(2021)
# last_SS_year=tk.Entry(window, width=6,textvariable=last_SS_year_var)
# last_SS_year.config(state='disabled')
# y_multiplier_integer=GUI_IO_util.placeWidget(window,GUI_IO_util.html_annotator_gender_select_SS_folder, y_multiplier_integer,last_SS_year)

# def checkUSSSUpdate():
#     if annotator_dictionary_var.get()==True or plot_var.get() == True:
#         currentYear = datetime.now().year
#         yearDiff = currentYear - last_SS_year_var.get()
#         if yearDiff >= 2:
#             reminders_util.checkReminder(
#                     config_filename,
#                     reminders_util.title_options_SSdata,
#                     reminders_util.message_SSdata,
#                     True)


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the warnings run() gave, before it starts."""
    if not (CoreNLP_gender_annotator_var.get() or annotator_dictionary_var.get() or plot_var.get()):
        return "Choose how to annotate"
    if annotator_dictionary_var.get() and not annotator_dictionary_file_var.get():
        return "Select the dictionary file"
    if plot_var.get():
        if not year_state_var.get():
            return "Choose state or year"
        if not firstName_entry_var.get().strip():
            return "Type the first names"
    return ""


GUI_util.run_requirement = run_reason

videos_lookup = {"Gender annotator": "https://youtu.be/w7yIGy19VvA"}
videos_options = "Gender annotator"

TIPS_lookup = {
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)": "TIPS_NLP_Stanford CoreNLP annotators.pdf",
    "NER (Named Entity Recognition)": "TIPS_NLP_NER (Named Entity Recognition).pdf",
    "CoreNLP Coref": "TIPS_NLP_Coreference resolution.pdf",
}
TIPS_options = (
    "csv files - Problems & solutions",
    "Statistical measures",
    "Stanford CoreNLP annotators (dates, gender, OpenIE)",
    "NER (Named Entity Recognition)",
    "CoreNLP Coref",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "html_annotator_gender")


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
