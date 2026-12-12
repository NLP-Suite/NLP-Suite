# written by Roberto Franzosi November 2019

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(GUI_util.window, "Wordclouds", ["os", "tkinter", "webbrowser"])
    == False
):
    sys.exit(0)

import os
import tkinter as tk
from tkinter import ttk
import tkinter.messagebox as mb

import config_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_csv_util
import IO_files_util
import IO_internet_util
import reminders_util
import run_script_util

os.environ["KMP_DUPLICATE_LIB_OK"] = (
    "True"  # for mac users to solve one error: https://stackoverflow.com/questions/53014306/error-15-initializing-libiomp5-dylib-but-found-libiomp5-dylib-already-initial
)
# RUN section ______________________________________________________________________________________________________________________________________________________


def transform_format(val):
    if val == 0:
        return 255
    else:
        return val


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    visualization_tools = wordclouds_var.get()
    wordcloud_title_var = globals()["wordcloud_title_var"].get()
    prefer_horizontal = prefer_horizontal_var.get()
    font = font_var.get()
    max_words = max_words_var.get()
    lemmatize = lemmatize_var.get()
    exclude_stopwords = exclude_stopwords_var.get()
    exclude_punctuation = exclude_punctuation_var.get()
    lowercase = lowercase_var.get()
    collocation = collocation_var.get()
    differentPOS_differentColor = differentPOS_differentColor_var.get()
    prepare_image_var = globals()["prepare_image_var"].get()
    selectedImage = selectedImage_var.get()
    use_contour_only = use_contour_only_var.get()
    differentColumns_differentColors = differentColumns_differentColor_var.get()
    csvField_color_list = globals()["csvField_color_list"]
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    doNotCreateIntermediateFiles = doNotCreateIntermediateFiles_var.get()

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

    if len(visualization_tools) == 0 and differentColumns_differentColors == False:
        mb.showwarning("Warning", "No options have been selected.\n\nPlease, select an option to run and try again.")
        return

    if (differentColumns_differentColors == True) and ((len(inputFilename) == 0) or (inputFilename[-3:] != "csv")):
        mb.showerror(
            title="Warning",
            message="You have selected the option of using different colors for different columns of a single csv file. But... you have not selected in input a csv file.\n\nPlease, select an appropriate csv file in input and try again.",
        )
        return

    if (differentColumns_differentColors == True) and len(csvField_color_list) == 0:
        mb.showerror(
            title="Warning",
            message="You have selected the option of using different colors for different columns of a single csv file. But... you have not selected in input the csv file field.\n\nPlease, select an appropriate csv file field and try again.",
        )
        return

    if differentColumns_differentColors == True and "|" not in str(csvField_color_list):
        mb.showerror(
            title="Warning",
            message="You have selected the option of using different colors for different columns of a csv file. But... you have not selected the colors to be used.\n\nPlease, select a color by ticking the Color checkbox, select your preferred color and try again.",
        )
        return

    if inputFilename[-4:] == ".csv":
        import CoNLL_util

        if not CoNLL_util.check_CoNLL(inputFilename, True):
            if not differentColumns_differentColors:
                mb.showwarning(
                    "Warning",
                    "You have selected to use wordclouds with a csv file that is not a CoNLL table.\n\nYou must select the fields you want to use for wordclouds visualization by ticking the checkbox 'Use different colors...' and then selecting the csv field(s).\n\nPlease, select those options and try again.",
                )
                return

    if differentColumns_differentColors == True:
        visualization_tools = "Python WordCloud"

    if "Python" in visualization_tools:
        if prepare_image_var:
            # check internet connection
            # if not IO_internet_util.check_internet_availability_warning(visualization_tools):
            #     return
            # webbrowser.open_new_tab('https://www.remove.bg/')
            # https://www.adobe.com/express/feature/image/remove-background
            # https://express.adobe.com/tools/remove-background
            # https://www.slazzer.com/upload
            url = "https://www.remove.bg/"
            if not IO_libraries_util.open_url("remove.bg", url):
                return

    # Wordle (site gone) and Tagxedo (needed Silverlight) were removed; Tagul is now WordArt
    if visualization_tools in ("TagCrowd", "WordArt", "Wordclouds"):
        # check internet connection
        if not IO_internet_util.check_internet_availability_warning(visualization_tools):
            return
        if visualization_tools == "TagCrowd":
            url = "https://tagcrowd.com/"
        if visualization_tools == "WordArt":
            url = "https://wordart.com/"
        if visualization_tools == "Wordclouds":
            url = "https://www.wordclouds.com/"

        if not IO_libraries_util.open_url(
            visualization_tools,
            url,
            message_title="",
            message="",
            config_filename="",
            reminder_title="",
            reminder_message="",
            scriptName=scriptName,
        ):
            return
    elif visualization_tools == "Python WordCloud":
        import wordclouds_util

        if (
            differentPOS_differentColor or differentColumns_differentColors
        ):  # should not process stopwords when useing a csv file in input or POS values
            exclude_stopwords = True
        outputFiles = wordclouds_util.python_wordCloud(
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            selectedImage,
            use_contour_only,
            wordcloud_title_var,
            prefer_horizontal,
            font,
            int(max_words),
            lemmatize,
            exclude_stopwords,
            exclude_punctuation,
            lowercase,
            differentPOS_differentColor,
            differentColumns_differentColors,
            csvField_color_list,
            doNotCreateIntermediateFiles,
            openOutputFiles,
            collocation,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

        if openOutputFiles == True:
            IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)
        return


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated

GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=600,  # height at brief display
    GUI_height_full=680,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Word Clouds"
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
config_input_output_numeric_options = [6, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)
window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

prefer_horizontal_var = tk.IntVar()
lemmatize_var = tk.IntVar()
exclude_punctuation_var = tk.IntVar()
exclude_stopwords_var = tk.IntVar()
lowercase_var = tk.IntVar()
collocation_var = tk.IntVar()

differentPOS_differentColor_var = tk.IntVar()
csv_field_var = tk.StringVar()
differentColumns_differentColor_var = tk.IntVar()
doNotCreateIntermediateFiles_var = (
    tk.IntVar()
)  # when an entire directory is processed; could lead to an enourmus number of output files
wordclouds_var = tk.StringVar()
wordcloud_title_var = tk.StringVar()
font_var = tk.StringVar()
prepare_image_var = tk.IntVar()
selectedImage_var = tk.StringVar()
use_contour_only_var = tk.IntVar()
color_style_var = tk.StringVar()

csvField_color_list = []


def clear(e):
    wordclouds_var.set("Python WordCloud")
    font_var.set("Default")
    differentColumns_differentColor_var.set(0)
    differentColumns_differentColor_checkbox.config(state="normal")
    wordcloud_title_var.set("")
    selectedImage_var.set("")
    use_contour_only_var.set(1)
    prefer_horizontal_var.set(0)
    lemmatize_var.set(1)
    exclude_stopwords_var.set(1)
    exclude_punctuation_var.set(1)
    lowercase_var.set(0)
    collocation_var.set(0)
    differentPOS_differentColor_var.set(0)
    color_style_var.set("")
    csvField_color_list.clear()
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def clear_field_color_list():
    csvField_color_list.clear()
    csv_field_var.set("")
    color_style_var.set("")


# def run_clouds(window,y_multiplier_integer, wordclouds_var,selectedImage_var,
# 	doNotCreateIntermediateFiles_var,input_main_dir_path):


extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()

extra_GUIs_var.set(0)
OTHER_TOOLS = GUI_IO_util.other_tools(
    "statistics_csv_main.py",
    "data_visualization_main.py",
    "parsers_annotators_main.py",
)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info=GUI_IO_util.help_text("wordclouds", "extra_GUIs"),
)


def open_GUI(*args):
    if not (extra_GUIs_var.get()):
        return
    if extra_GUIs_var.get():
        script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
        if script:
            run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)


P = GUI_IO_util.tool_parent(window)


def python_service():
    return "Python" in wordclouds_var.get()


def place_row(row, key, x=GUI_IO_util.labels_x_indented_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("wordclouds", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


wordclouds_var.set("Python WordCloud")
service_row = theme.row_frame(P)
pack(theme.label(service_row, "Word cloud service"), 10)
wordclouds = pack(
    theme.menu_button(service_row, ["Python WordCloud", "TagCrowd", "WordArt", "Wordclouds"], wordclouds_var)
)
place_row(service_row, "service", GUI_IO_util.labels_x_coordinate)

# the Python WordCloud options, shown only with it (the other services are web pages)
title_row = theme.row_frame(P)
pack(theme.label(title_row, "Title"), 10)
wordcloud_title = pack(theme.text_field(title_row, wordcloud_title_var, 36), 24)
pack(theme.label(title_row, "Font"), 10)
font_var.set("Default")
font = pack(theme.combo(title_row, ["Default"], font_var, width=220), 24)
prefer_horizontal_checkbox = pack(theme.checkbox(title_row, "Horizontal", prefer_horizontal_var), 0)
place_row(title_row, "title_row")


def warnUser(*args):
    if prefer_horizontal_var.get() == True:
        reminders_util.checkReminder(
            scriptName,
            reminders_util.title_options_python_wordclouds_horizontal,
            reminders_util.message_python_wordclouds_horizontal,
            True,
        )


prefer_horizontal_var.trace_add("write", warnUser)

max_words_var = tk.StringVar(value="100")
lemmatize_var.set(1)
exclude_stopwords_var.set(1)
exclude_punctuation_var.set(1)
lowercase_var.set(1)
collocation_var.set(0)
words_row = theme.row_frame(P)
pack(theme.label(words_row, "Max no. of words"), 10)
max_words = pack(theme.stepper(words_row, max_words_var, low=1), 24)
stopwords_checkbox = pack(theme.checkbox(words_row, "Stopwords", exclude_stopwords_var))
lemmatize_checkbox = pack(theme.checkbox(words_row, "Lemmas", lemmatize_var))
punctuation_checkbox = pack(theme.checkbox(words_row, "Punctuation", exclude_punctuation_var))
lowercase_checkbox = pack(theme.checkbox(words_row, "Lowercase", lowercase_var), 0)
place_row(words_row, "words_row")

differentPOS_differentColor_var.set(0)
together_row = theme.row_frame(P)
collocation_checkbox = pack(theme.checkbox(together_row, "Collocations", collocation_var))
differentPOS_differentColor_checkbox = pack(
    theme.checkbox(together_row, "Different colors by POS tags", differentPOS_differentColor_var)
)
place_row(together_row, "together_row")


# a note on the row in place of a popup on every tick while both were on (batch 5 review, question 2)
together_note = pack(theme.label(together_row, "", muted=True), 0)


def displayWarning(*args):
    both = collocation_var.get() and differentPOS_differentColor_var.get()
    together_note.configure(text="collocations are not colored by POS" if both else "")


collocation_var.trace_add("write", displayWarning)
differentPOS_differentColor_var.trace_add("write", displayWarning)


def get_image(window, title, fileType):
    selectedImage_var.set("")
    initialFolder = os.path.dirname(os.path.abspath(__file__))
    filePath = tk.filedialog.askopenfilename(title=title, initialdir=initialFolder, filetypes=fileType)
    if len(filePath) > 0:
        selectedImage_var.set(filePath)
        prepare_image_var.set(0)


selectedImage_var.set("")
use_contour_only_var.set(1)
image_row = theme.row_frame(P)
prepare_image_checkbox = pack(theme.checkbox(image_row, "Prepare image (remove.bg)", prepare_image_var))
select_image_file_button = pack(
    theme.button(
        image_row, "Select png image", lambda: get_image(window, "Select INPUT png file", [("png files", "*.png")])
    ),
    10,
)
selectedImage = pack(theme.file_field(image_row, selectedImage_var, empty="No image"))
use_contour_only_checkbox = pack(theme.checkbox(image_row, "Image contour only", use_contour_only_var), 0)
place_row(image_row, "image_row")

differentColumns_differentColor_var.set(0)
differentColumns_differentColor_checkbox = theme.checkbox(
    P, "Different colors for different columns (csv file as INPUT)", differentColumns_differentColor_var
)
place_row(differentColumns_differentColor_checkbox, "differentColumns_differentColor", GUI_IO_util.labels_x_coordinate)

# a field and its color in one step (batch 5 review, question 5): pick the field, then "Pick color…" adds the pair,
# listed beside it; in place of a Color tick, a + to pick another field, and a Show button whose popup listed them.
# csvField_color_list keeps the form wordclouds_util reads: field, color, "|" for each pair
colors_row = theme.row_frame(P)
pack(theme.label(colors_row, "csv field"), 10)
csv_field_menu = pack(theme.menu_button(colors_row, [], csv_field_var), 10)


def field_colors():
    """The pairs chosen, as "field (r, g, b)", for the line beside the buttons."""
    pairs, group = [], []
    for item in csvField_color_list:
        if item == "|":
            pairs += [f"{field} {group[-1]}" for field in group[:-1]]
            group = []
        else:
            group.append(item)
    return "; ".join(pairs)


def pick_color():
    from tkcolorpicker import askcolor

    field = csv_field_var.get()
    if not field:
        return
    style = ttk.Style(window)
    style.theme_use("clam")
    rgb = askcolor((255, 255, 0), window)[0]
    if rgb is None:  # cancelled
        return
    csvField_color_list.extend([field, str(rgb), "|"])
    color_style_var.set(field_colors())
    csv_field_var.set("")


color_button = pack(theme.button(colors_row, "Pick color…", pick_color), 10)
reset_button = pack(theme.button(colors_row, "Reset", lambda: clear_field_color_list()), 16)
color_entry = pack(theme.label(colors_row, "", muted=True), 0)
color_entry.configure(textvariable=color_style_var)
place_row(colors_row, "colors_row")


def activateCsvField(*args):
    taken = csv_field_var.get() in csvField_color_list
    color_button.configure(state="normal" if csv_field_var.get() and not taken else "disabled")
    reset_button.configure(state="normal" if csvField_color_list else "disabled")


csv_field_var.trace_add("write", activateCsvField)
color_style_var.trace_add("write", activateCsvField)
activateCsvField()

GUI_IO_util.show_when(python_service, [wordclouds_var], title_row, words_row, together_row, image_row)
GUI_IO_util.show_when(
    lambda: python_service() and differentColumns_differentColor_var.get() == 1,
    [wordclouds_var, differentColumns_differentColor_var],
    colors_row,
)
GUI_IO_util.show_when(python_service, [wordclouds_var], differentColumns_differentColor_checkbox)


def activate_Python_options(*args):
    if not python_service():  # the web services take no image
        selectedImage_var.set("")
        prepare_image_var.set(0)
        use_contour_only_var.set(1)
        differentColumns_differentColor_var.set(0)


wordclouds_var.trace_add("write", activate_Python_options)


def changed_filename(*args):
    clear_field_color_list()
    if os.path.isfile(inputFilename.get()) and inputFilename.get().endswith("csv"):
        differentColumns_differentColor_checkbox.configure(state="normal")
        csv_field_menu.configure(state="normal")
        csv_field_menu.set_values(IO_csv_util.get_csvfile_headers(inputFilename.get()))  # pyright: ignore[reportAttributeAccessIssue]
    else:
        differentColumns_differentColor_var.set(0)
        differentColumns_differentColor_checkbox.configure(state="disabled")
        csv_field_menu.configure(state="disabled")


inputFilename.trace_add("write", changed_filename)
input_main_dir_path.trace_add("write", changed_filename)

changed_filename()

doNotCreateIntermediateFiles_var.set(1)
doNotCreateIntermediateFiles_checkbox = theme.checkbox(
    P,
    "Do not produce intermediate word cloud files when processing all txt files in a directory",
    doNotCreateIntermediateFiles_var,
)
place_row(doNotCreateIntermediateFiles_checkbox, "doNotCreateIntermediateFiles", GUI_IO_util.labels_x_coordinate)


def changeLabel_nomin(*args):
    if doNotCreateIntermediateFiles_var.get() == 1:
        doNotCreateIntermediateFiles_checkbox.configure(
            text="Do not produce intermediate word cloud files when processing all txt files in a directory"
        )
    else:
        doNotCreateIntermediateFiles_checkbox.configure(
            text="Produce intermediate word cloud files when processing all txt files in a directory"
        )


doNotCreateIntermediateFiles_var.trace_add("write", changeLabel_nomin)


def turnOff_doNotCreateIntermediateFiles_checkbox(*args):
    state = "normal" if len(input_main_dir_path.get()) > 0 else "disabled"
    doNotCreateIntermediateFiles_checkbox.configure(state=state)


input_main_dir_path.trace_add("write", turnOff_doNotCreateIntermediateFiles_checkbox)


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start: the popups run() showed."""
    if python_service() and differentColumns_differentColor_var.get():
        if not inputFilename.get().endswith(".csv"):
            return "Select a csv file as INPUT"
        if not csvField_color_list:
            return "Pick a field's color"
    return ""


GUI_util.run_requirement = run_reason

videos_lookup = {"Wordcloud 1": "https://youtu.be/CfRV9V7-OCM", "Wordcloud 2": "https://youtu.be/5Q-AvG45rHY"}
videos_options = "Wordcloud 1", "Wordcloud 2"

TIPS_lookup = {
    "Lemmas & stopwords": "TIPS_NLP_NLP Basic language.pdf",
    "Word clouds": "TIPS_NLP_Wordclouds Visualizing word clouds.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Stopwords": "TIPS_NLP_Stopwords.pdf",
}
TIPS_options = (
    "Lemmas & stopwords",
    "Word clouds",
    "csv files - Problems & solutions",
    "Statistical measures",
    "Stopwords",
)


# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.

# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "wordclouds")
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


def activate_NLP_options(*args):
    global error, package_basics, package, language, language_var, language_list
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value_new,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()
    language_var = language
    language_list = [language]


GUI_util.setup_menu.trace_add("write", activate_NLP_options)
activate_NLP_options()

if error:
    # the config could not be read (it is copied from lib/config_defaults when missing): open the setup window,
    # no warning dialog first (future-work, UI overhaul #9)
    print("The parser & language config could not be read: opening the Parser & language setup window.")
    run_script_util.run_script("NLP_setup_package_language_main.py")
    # this will display the correct hover-over info after the python call, in case options were changed
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value_new,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()

title = ["NLP setup options"]
message = (
    "Some of the algorithms behind this GUI rely on a specific NLP package to carry out basic NLP functions (e.g., sentence splitting, tokenizing, lemmatizing) for a specific language your corpus is written in.\n\nYour selected corpus language is "
    + str(language)
    + ".\nYour selected NLP package for basic functions (e.g., sentence splitting, tokenizing, lemmatizing) is "
    + str(package_basics)
    + ".\n\nYou can always view your default selection saved in the config file NLP_default_package_language_config.csv by hovering over the Setup widget at the bottom of this GUI and change your default options by selecting Setup NLP package (parsers & annotators) and corpus language."
)
reminders_util.checkReminder(scriptName, title, message)

import wordclouds_fonts_util  # not wordclouds_util: its matplotlib, wordcloud and pandas are needed only at RUN

font_list = wordclouds_fonts_util.get_font_list()
font.configure(values=font_list)

GUI_util.window.mainloop()
