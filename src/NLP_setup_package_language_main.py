import os
import tkinter as tk
import tkinter.messagebox as mb

import customtkinter as ctk

import config_util
import embedding_model_util
import GUI_IO_util
import GUI_theme_util as theme
import GUI_util
import reminders_util
import stopwords_util
import wordnet_version_util

# RUN section ______________________________________________________________________________________________________________________________________________________

# There are no commands to run in the NLP_setup_package_language_main GUI

# GUI section ______________________________________________________________________________________________________________________________________________________

IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(1),
    GUI_height_brief=600,  # height at brief display
    GUI_height_full=640,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for NLP Package and Language Setup"
head, scriptName = os.path.split(os.path.basename(__file__))

config_filename = GUI_util.config_filename_selected_config.get()

config_input_output_numeric_options = [0, 0, 0, 0]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)
GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)
window = GUI_util.window
# the rows go in the options card (1.6.58): built in it, so their light surfaces sit on the card's white
parent = GUI_IO_util.grid_container if GUI_IO_util.grid_container is not None else window

package_var = tk.StringVar()
package_basics_var = tk.StringVar()
language_var = tk.StringVar()
language_list = []

memory_var = tk.IntVar()
document_length_var = tk.IntVar()
limit_sentence_length_var = tk.IntVar()

encoding_var = tk.StringVar()
export_json_var = tk.IntVar()
y_multiplier_integer = 0

current_package_lb = theme.label(parent, "Currently available default NLP package and language")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    current_package_lb,
    True,
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "current_package_lb")),
)

error = False

y_multiplier_integer_SV1 = y_multiplier_integer
package_display_var = tk.StringVar()
package_display_area = theme.value_field(parent, package_display_var, width=0)
GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.all_widget_pos,
    y_multiplier_integer_SV1,
    package_display_area,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "The text area displays the currently selected options. To change this selection, use the NLP package and/or language dropdown menu,",
)


def clear(e):
    reset_language_list()
    export_json_var.set(0)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def display_available_options():
    global \
        y_multiplier_integer, \
        y_multiplier_integer_SV1, \
        error, \
        parsers, \
        memory_var, \
        document_length_var, \
        limit_sentence_length_var, \
        package_display_area_value
    global package_display_area_value_upon_entry
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        encoding_var,
        export_json_var,
        memory,
        document_length,
        limit_sentence_length,
    ) = config_util.read_NLP_package_language_config()
    package_display_area_value_upon_entry = (
        package
        + package_basics
        + language
        + encoding_var
        + str(export_json_var)
        + str(memory)
        + str(document_length)
        + str(limit_sentence_length)
    )
    if package not in ["spaCy", "spaCy (transformer)", "Stanford CoreNLP", "Stanza"]:
        mb.showwarning(
            title="Warning",
            message='"'
            + package
            + '" is not a package available in the NLP Suite. The config file NLP_default_package_language_config.csv may be corrupted.\n\nThe package option has been temporarily set to Stanza.\n\nYou can change this NLP package option by using the NLP package dropdown menu, scroll through the list, and select the preferred package.',
        )
        package = "Stanza"
    package_var.set(package)

    # parsers has an extra blank after each item
    parsers_in_config = " ".join([item.lstrip() for item in parsers])
    parsers_available = " ".join([item.lstrip() for item in available_parsers])

    if parsers_in_config != parsers_available:
        if len(parsers) == 1:
            msg = "is not a parser option"
        else:
            msg = "are not parser options"
        mb.showwarning(
            title="Warning",
            message='"'
            + str(parsers_in_config)
            + '"'
            + msg
            + " available for the NLP package "
            + package
            + ". The config file NLP_default_package_language_config.csv may be corrupted.\n\nThe parsers option has been reset.",
        )
        parsers = available_parsers

    if package_basics == "":
        package_basics = "Stanza"
    package_basics_var.set(package_basics)
    if language == "":
        language = "English"
    if language_var.get() != language:
        if language not in get_available_languages():
            mb.showwarning(
                title="Warning",
                message='"'
                + language
                + '" is not a language available for '
                + package_var.get()
                + ". The config file NLP_default_package_language_config.csv may be corrupted.\n\nThe language option has been temporarily set to English.\n\nYou can change this language option by using the Language dropdown menu, scroll through the list, and select the preferred language.",
            )
            language = "English"
        language_var.set(language)
    if package_var.get() == "Stanza":
        # download the language's model only when it is not on disk (#1704): stanza.download() fetched Stanza's
        # resource list from GitHub and re-checked the model every time this window opened (about 10 s)
        import IO_internet_util
        import NLP_package_languages_util

        lang_dict, _ = IO_internet_util.stanza_languages()
        # the menu lists display names (Chinese_Simplified for Stanza's Simplified_Chinese)
        code_of = {NLP_package_languages_util.stanza_display_name(name): code for code, name in lang_dict.items()}
        if language not in code_of:
            mb.showwarning(
                title="Warning",
                message="The list of Stanza languages could not be read (its file, resources.json, is downloaded "
                "from the internet the first time).\n\nPlease, make sure you are connected to the internet and "
                "try again.",
            )
            return
        if not IO_internet_util.ensure_stanza_model(
            "NLP_setup_package_language_main.py", lang=code_of[language], window=window, language_name=language
        ):
            return  # the download failure has been shown
    # 0 in the config: not set (the CoreNLP options are saved only with CoreNLP), so the defaults stay
    for slider, value in (
        (memory_var, memory),
        (document_length_var, document_length),
        (limit_sentence_length_var, limit_sentence_length),
    ):
        if int(value or 0):
            slider.set(int(value))
    # print("display",parsers_display_area)
    package_display_var.set(str(package_display_area_value))


def get_str_package_display_area_value():
    if package_var.get() == "":
        display_area_value = ""
    else:
        if package_var.get() == "Stanford CoreNLP":
            CoreNLP_options = (
                str(export_json_var.get())
                + str(memory_var.get())
                + str(document_length_var.get())
                + str(limit_sentence_length_var.get())
            )
        else:
            CoreNLP_options = "0000"
        display_area_value = (
            str(package_var.get())
            + str(package_basics_var.get())
            + str(language_var.get())
            + str(encoding_var.get())
            + CoreNLP_options
        )
        # str(export_json_var.get()) + \
        # str(memory_var.get()) + \
        # str(document_length_var.get()) + \
        # str(limit_sentence_length_var.get())
    return display_area_value


def openConfigFile():
    import IO_files_util

    IO_files_util.openFile(window, GUI_IO_util.configPath + os.sep + config_filename)
    # display_IO_setup(window, IO_setup_display_brief, temp_config_filename,
    #                  config_input_output_numeric_options, scriptName, silent)


openInputConfigFile_button = theme.open_button(parent, command=openConfigFile)
# place widget with hover-over info
x_coordinate_hover_over = 1100  # Mac 1150
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    x_coordinate_hover_over,
    y_multiplier_integer,
    openInputConfigFile_button,
    False,
    False,
    True,
    False,
    90,
    x_coordinate_hover_over - 50,
    "Open csv config file",
)

package_lb = theme.label(parent, "NLP package (parser & annotators)")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    package_lb,
    True,
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "package_lb")),
)
package_var.set("")  # Stanza
package_menu = theme.menu_button(parent, ["spaCy", "spaCy (transformer)", "Stanford CoreNLP", "Stanza"], package_var)
y_multiplier_integer = GUI_IO_util.placeWidget(window, GUI_IO_util.all_widget_pos, y_multiplier_integer, package_menu)

y_multiplier_integer_SV2 = y_multiplier_integer

# display_available_options()

available_parsers = []
parsers_label_var = tk.StringVar()
parsers_display_var = tk.StringVar()
parsers_lb = ctk.CTkLabel(
    parent, textvariable=parsers_label_var, font=theme.font(13), text_color=theme.TEXT, anchor="w"
)
GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer_SV2,
    parsers_lb,
    True,
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "parsers_lb", package=package_var.get())),
)
parsers_display_area = theme.value_field(parent, parsers_display_var, width=0)
GUI_IO_util.placeWidget(window, GUI_IO_util.all_widget_pos, y_multiplier_integer_SV2, parsers_display_area)


def changed_NLP_package_set_parsers(*args):
    global y_multiplier_integer_SV2
    global available_parsers
    if package_var.get() == "spaCy":
        available_parsers = ["Dependency parser"]
    elif package_var.get() == "spaCy (transformer)":
        available_parsers = ["Dependency parser"]
    elif package_var.get() == "Stanford CoreNLP":
        available_parsers = ["Neural Network", "Probabilistic Context Free Grammar (PCFG)"]
    elif package_var.get() == "Stanza":
        available_parsers = ["Dependency parser", "Constituency parser"]
    else:
        available_parsers = []

    parsers_label_var.set("Available parsers for " + package_var.get())

    # mac 70
    parsers_display_var.set(", ".join(available_parsers))
    return y_multiplier_integer_SV2 + 1


y_multiplier_integer = changed_NLP_package_set_parsers()

package_basics_lb = theme.label(parent, "NLP package for basic functions")
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    package_basics_lb,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "Use the dropdown menu to select the package (spaCy, Stanza) to be used for basic NLP operations: sentence splitting, tokenizing, lemmatizing, POS tagging.\nOption saved in /config/NLP_default_package_language_config.csv",
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "package_basics_lb")),
)
# y_multiplier_integer = GUI_IO_util.placeWidget(window,GUI_IO_util.labels_x_coordinate,
#                                                y_multiplier_integer, package_basics_lb, True)
package_basics_var.set("Stanza")
# TODO 'spaCy' will be added as an option for basic tokenizer and lemmatizer
package_basics_menu = theme.menu_button(parent, ["Stanza", "spaCy"], package_basics_var)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.all_widget_pos,
    y_multiplier_integer,
    package_basics_menu,
    False,
    False,
    False,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "Use the dropdown menu to select the package (spaCy, Stanza) to be used for basic NLP operations: sentence splitting, tokenizing, lemmatizing, POS tagging.\nOption saved in /config/NLP_default_package_language_config.csv",
)

language_lb = theme.label(parent, "Language")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    language_lb,
    True,
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "language_lb")),
)

menu_values = []
global language_menu


def get_available_languages():
    # the language names only: spaCy_util and Stanza_util would load spaCy, Stanza and pandas (about 15 s)
    import IO_internet_util
    import NLP_package_languages_util

    languages_available = []
    if package_var.get() == "Stanford CoreNLP":
        languages_available = ["Arabic", "Chinese", "English", "German", "Hungarian", "Italian", "Spanish"]
    if package_var.get() in ("spaCy", "spaCy (transformer)"):
        languages_available = NLP_package_languages_util.spacy_language_names()
    if package_var.get() == "Stanza":
        lang_dict, _ = IO_internet_util.stanza_languages()
        languages_available = NLP_package_languages_util.stanza_display_names(lang_dict.values())
    # languages_available is a list []
    return languages_available


language_var.set("")
language_menu = theme.combo(parent, get_available_languages(), language_var)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.all_widget_pos,
    y_multiplier_integer,
    language_menu,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "Use the dropdown menu to select the language your corpus is written in.\nDifferent packages (CoreNLP, spaCy, Stanza) can handle different sets of languages. Only Stanza allows multi-language selection.",
)

add_language_button = theme.button(parent, "+", command=lambda: activate_language_var(), width=36)  # noqa: PLW0108 (defined further down)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.plus_column,
    y_multiplier_integer,
    add_language_button,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.open_reminders_x_coordinate,
    "Click on the + button to activate the language dropdown menu where you can select another language to add to the list.\nOnly Stanza allows multi-language selection.",
)

reset_language_button = theme.button(parent, "Reset", command=lambda: reset_language_list(), width=70)  # noqa: PLW0108 (defined further down)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.reset_column,
    y_multiplier_integer,
    reset_language_button,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.open_reminders_x_coordinate,
    "Click on the Reset button to clear the list of any previously selected language(s).",
)

show_language_button = theme.button(parent, "Show", command=lambda: show_language_list(), width=70)  # noqa: PLW0108 (defined further down)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.show_column,
    y_multiplier_integer,
    show_language_button,
    False,
    False,
    False,
    False,
    90,
    GUI_IO_util.open_reminders_x_coordinate,
    "Click on the Show button to display the list of selected language(s).",
)

encoding_lb = theme.label(parent, "Select encoding type (utf-8 default)")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    encoding_lb,
    True,
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "encoding_lb")),
)

encoding_var.set("utf-8")
encodingValue = theme.menu_button(parent, ["utf-8", "utf-16-le", "utf-32-le", "latin-1", "ISO-8859-1"], encoding_var)
y_multiplier_integer = GUI_IO_util.placeWidget(window, GUI_IO_util.all_widget_pos, y_multiplier_integer, encodingValue)

export_json_var.set(0)
export_json_label = theme.checkbox(
    parent,
    "Do not export json files",
    export_json_var,
    command=lambda: export_json_label.configure(
        text="Export json files" if export_json_var.get() else "Do not export json files"
    ),
)
export_json_label.configure(text="Do not export json files")
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    export_json_label,
    False,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "Tick the checkbox to export json files for every input file processed\nDepending upon the number of input files processed, the option may considerably affect disk space and processing speed",
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "export_json_label")),
)
# memory options
memory_var_lb = theme.label(parent, "Memory")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    memory_var_lb,
    True,
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "memory_var_lb")),
)

memory_var = GUI_IO_util.Slider(parent, 1, 16)
memory_var.set(4)
# place widget with hover-over info # memory_pos
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate + 70,
    y_multiplier_integer,
    memory_var,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_indented_coordinate,
    "Use the slider widget to adjust the memory (NOT DISK SPACE!) you make available to Stanford CoreNLP\n4 OK for most CoreNLP annotators; coreference may need more memory\nThe memory widget is only available for the Stanford CoreNLP package for parser & annotators",
)

document_length_var_lb = theme.label(parent, "Document length")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.open_TIPS_x_coordinate, y_multiplier_integer, document_length_var_lb, True
)

document_length_var = GUI_IO_util.Slider(parent, 40000, 90000, step=1000)
document_length_var.set(90000)
# place widget with hover-over info # document_length_pos
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.open_TIPS_x_coordinate + 130,
    y_multiplier_integer,
    document_length_var,
    True,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_indented_coordinate,
    "Stanford CoreNLP has a limit of 99999 characters for processing input files; the NLP Suite CoreNLP algorithms automatically split and merge larger input files (see TIPS file)\nLowering the document size does not seem to significantly improve the performance of CoreNLP annotators\nThe document length widget is only available for the Stanford CoreNLP package for parser & annotators",
)

limit_sentence_length_var_lb = theme.label(parent, "Sentence length")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window, GUI_IO_util.sentence_length_lb, y_multiplier_integer, limit_sentence_length_var_lb, True
)

limit_sentence_length_var = GUI_IO_util.Slider(parent, 70, 400)
limit_sentence_length_var.set(100)
# place widget with hover-over info # sentence_length_pos
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.sentence_length_pos,
    y_multiplier_integer,
    limit_sentence_length_var,
    False,
    False,
    False,
    False,
    90,
    GUI_IO_util.open_TIPS_x_coordinate,
    "The performance of Stanford CoreNLP annotators is affected by the sentence length in number of words of input documents (see TIPS file)\nStanford CoreNLP recommends a maximum sentence length in the range of 70-100 words\nThe sentence length widget is only available for the Stanford CoreNLP package for parser & annotators",
)


embedding_model_lb = theme.label(parent, "Embedding model")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    embedding_model_lb,
    True,
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "embedding_model_lb")),
)

embedding_model_var = tk.StringVar()
embedding_model_var.set(embedding_model_util.label_for(embedding_model_util.read_choice(GUI_IO_util.configPath)))
embedding_model_menu = theme.combo(
    parent, embedding_model_util.labels(), embedding_model_var, command=lambda _v: save_embedding_model()
)


def save_embedding_model(*args):
    # saved at once, in its own file (config/NLP_embedding_model_config.csv), not with CLOSE
    embedding_model_util.save_choice(GUI_IO_util.configPath, embedding_model_var.get())


embedding_model_menu.bind("<Return>", save_embedding_model)
embedding_model_menu.bind("<FocusOut>", save_embedding_model)
# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.all_widget_pos,
    y_multiplier_integer,
    embedding_model_menu,
    False,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "The sentence-embedding model used by BERTopic topic modeling, semantic similarity, BERT word embeddings and the text classifier's Meaning features\n"
    "Each tool's own model (the default) keeps the model each tool always used; pick another, or type any Hugging Face sentence-transformers model ID\n"
    "A model is downloaded the first time a tool uses it",
)

wordnet_lb = theme.label(parent, "WordNet")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    wordnet_lb,
    True,
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "wordnet_lb")),
)

wordnet_var = tk.StringVar()
wordnet_var.set(wordnet_version_util.label_for(wordnet_version_util.read_choice(GUI_IO_util.configPath)))
wordnet_menu = theme.menu_button(
    parent, list(wordnet_version_util.labels()), wordnet_var, command=lambda _v: save_wordnet_version()
)


def save_wordnet_version(*args):
    # saved at once, in its own file (config/NLP_wordnet_config.csv), not with CLOSE
    wordnet_version_util.save_choice(GUI_IO_util.configPath, wordnet_var.get())


# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.all_widget_pos,
    y_multiplier_integer,
    wordnet_menu,
    False,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "The WordNet used by the WordNet aggregation tools (zoom in, zoom out), also from SVO and the corpus profiler\n"
    "Open English WordNet continues WordNet 3.0 (2006) with newer words and revised hierarchies (see HELP); SentiWordNet always uses 3.0",
)

stopwords_lb = theme.label(parent, "Stopwords")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    stopwords_lb,
    True,
    row_help=(GUI_IO_util.help_text("NLP_setup_package_language", "stopwords_lb")),
)

stopwords_var = tk.StringVar()
stopwords_var.set(stopwords_util.label_for(stopwords_util.read_choice(GUI_IO_util.configPath)))
stopwords_menu = theme.menu_button(
    parent,
    [stopwords_util.DEFAULT_LABEL, stopwords_util.OWN_FILE_LABEL],
    stopwords_var,
    command=lambda _v: save_stopwords_choice(),
)


def save_stopwords_choice(*args):
    # saved at once, in its own file (config/NLP_stopwords_config.csv), not with CLOSE
    if stopwords_var.get() == stopwords_util.OWN_FILE_LABEL:
        from tkinter import filedialog

        path = filedialog.askopenfilename(
            title="Select your stopword file (a txt file: one word per line or separated by spaces)",
            filetypes=[("txt files", "*.txt"), ("All files", "*.*")],
        )
        if not path:  # cancelled: keep the current choice
            stopwords_var.set(stopwords_util.label_for(stopwords_util.read_choice(GUI_IO_util.configPath)))
            return
    else:
        path = ""
    stopwords_util.save_choice(GUI_IO_util.configPath, path)
    stopwords_var.set(stopwords_util.label_for(path))


# place widget with hover-over info
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.all_widget_pos,
    y_multiplier_integer,
    stopwords_menu,
    False,
    False,
    False,
    False,
    90,
    GUI_IO_util.labels_x_coordinate,
    "The stopwords the tools remove when you ask them to: your own file, or the corpus language's list (English: the NLP Suite's own list)",
)


def save_NLP_config(parsers):
    encoding = encoding_var.get()
    export_json = export_json_var.get()
    memory = memory_var.get()
    document_length = document_length_var.get()
    limit_sentence_length = limit_sentence_length_var.get()
    if "CoreNLP" not in package_var.get():
        timeout = 0
        memory = 0
        document_length = 0
        limit_sentence_length = 0

    # TODO any change in the labels MAIN NLP PACKAGE, LEMMATIZER PACKAGE, and LANGUAGE(S) must be carried out
    #   several times in config_util.py
    # currently_selected_package_language= {'MAIN NLP PACKAGE': package_var.get(), 'LEMMATIZER PACKAGE': package_basics_var.get(), "LANGUAGE(S)": language_var.get()}
    currently_selected_package_language = {
        "MAIN NLP PACKAGE": package_var.get(),
        "LEMMATIZER PACKAGE": package_basics_var.get(),
        "LANGUAGE(S)": language_var.get(),
    }
    config_util.save_NLP_package_language_config(
        window,
        currently_selected_package_language,
        package_var.get(),
        package_basics_var.get(),
        language_var.get(),
        parsers_display_var.get(),
        encoding,
        export_json,
        memory,
        document_length,
        limit_sentence_length,
    )
    display_available_options()


def activate_language_var():
    # Disable the + after clicking on it and enable the class menu
    if language_menu.get() == "English" and package_var.get() == "Stanza":
        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_Stanza_languages, reminders_util.message_Stanza_languages, True
        )
    add_language_button.configure(state="disabled")
    language_menu.configure(state="normal")


def check_language(*args):
    # language_list=get_available_languages()
    if language_var.get() in language_list:
        mb.showwarning(
            title="Warning",
            message='The selected language "'
            + language_var.get()
            + '" is already in your selection list: '
            + str(language_list)
            + ".\n\nPlease, select another language.",
        )
        window.focus_force()
        reset_language_button.configure(state="normal")
        show_language_button.configure(state="normal")
        return
    else:
        if language_var.get() == "":
            language_menu.configure(state="normal")
            add_language_button.configure(state="disabled")
            reset_language_button.configure(state="disabled")
            show_language_button.configure(state="disabled")
        else:
            language_list.append(language_var.get())
            language_menu.configure(state="disabled")
            reset_language_button.configure(state="normal")
            show_language_button.configure(state="normal")
        if package_var.get() == "Stanza":
            add_language_button.configure(state="normal")
        else:
            add_language_button.configure(state="disabled")


language_var.trace_add("write", check_language)

check_language()


def _corenlp_and_java_installed():
    """Quiet check (no dialogs): is the Stanford CoreNLP engine installed (and Java runnable)? The
    CoreNLP-engine presence is the RELIABLE gate; Java is only vetoed if it is DEFINITELY absent (a
    clean non-zero `java -version`), never on a subprocess error -- so a flaky Java probe can't wrongly
    revert a valid CoreNLP setup. (The profiler keeps its own stricter seatbelt at run time.)"""
    try:
        import os

        import IO_libraries_util

        corenlp_ok = False
        for row in IO_libraries_util.get_existing_software_config()[1:]:  # skip header
            if len(row) >= 2 and "corenlp" in str(row[0]).lower().replace(" ", ""):
                d = str(row[1]).strip()
                corenlp_ok = bool(d) and os.path.isdir(d)
                break
        if not corenlp_ok:
            return False
        try:
            import subprocess

            jr = subprocess.run([IO_libraries_util.get_java_executable(), "-version"], capture_output=True)
            if jr.returncode != 0:
                return False
        except Exception:
            pass  # can't run the java probe -> don't veto (CoreNLP being installed implies Java was)
        return True
    except Exception:
        return False


def changed_NLP_package(*args):
    global y_multiplier_integer
    global y_multiplier_integer_SV2
    # GATE THE CHOICE AT THE POINT OF SELECTION: Stanford CoreNLP is an EXTERNAL engine the Suite does
    # NOT bundle (like Google Earth / Gephi). Don't allow selecting it unless Java + CoreNLP are actually
    # installed -- otherwise every downstream tool would have to cope with a "CoreNLP configured but
    # missing" config. Revert to Stanza (no Java) and tell the user how to install. Setting the var back
    # re-fires this trace with 'Stanza', which skips this block, so there is no recursion.
    if package_var.get() == "Stanford CoreNLP" and not _corenlp_and_java_installed():
        mb.showwarning(
            title="Stanford CoreNLP not installed",
            message="Stanford CoreNLP is not installed on this machine. Like Google Earth or Gephi, it is "
            "installed once, from Setup ▸ Setup external software . The downloaded NLP Suite already "
            "includes Java; if you run it from source, install Java 17 as well.\n\nOnce CoreNLP is "
            "installed, select Stanford CoreNLP here again.\n\nThe package "
            "has been reset to Stanza, which needs no Java and runs the parser, POS, lemmas, NER "
            "and SVO. (Gender, dialogue/quotes and normalized dates are the only CoreNLP-only "
            "features.)",
        )
        package_var.set("Stanza")
        return
    if "CoreNLP" in package_var.get():
        memory_var.configure(state="normal")
        document_length_var.configure(state="normal")
        limit_sentence_length_var.configure(state="normal")
    else:
        memory_var.configure(state="disabled")
        document_length_var.configure(state="disabled")
        limit_sentence_length_var.configure(state="disabled")
    language_list.clear()
    language_menu.configure(values=get_available_languages())
    language_var.set("")
    check_language()
    changed_NLP_package_set_parsers()


package_var.trace_add("write", changed_NLP_package)

changed_NLP_package()


def reset_language_list():
    language_var.set("")
    language_list.clear()
    language_menu.configure(state="normal")
    language_menu.set("")


def show_language_list():
    if len(language_list) == 0:
        mb.showwarning(title="Warning", message="There are no currently selected language options.")
    else:
        mb.showwarning(
            title="Warning",
            message="The currently selected language options are:\n\n  "
            + "\n  ".join(language_list)
            + "\n\nPlease, press the reset button (or ESCape) to start fresh.",
        )


# y_multiplier_integer = y_multiplier_integer +.5


def save_and_mark_saved():
    global package_display_area_value_upon_entry
    if language_var.get() == "":
        mb.showwarning(title="Warning", message="You must select the language your corpus is written in before saving.")
        return
    if package_basics_var.get() != "Stanza":
        mb.showwarning(
            title="Warning",
            message="Stanza is the only option currently available as the package for the basic functions of tokenizing, lemmatizing, sentence splitting, and POS tagging.\n\nPlease, use the dropdown menu to select Stanza for basic functions.",
        )
        return
    save_NLP_config(parsers)
    package_display_area_value_upon_entry = get_str_package_display_area_value()


def NLP_options_changed():
    return package_display_area_value_upon_entry != get_str_package_display_area_value()


def close_GUI():
    import NLP_setup_update_util

    NLP_setup_update_util.exit_window()


# Save and Close are the footer's (1.6.58): Save, red while there are changes, saves and closes; Close asks only then
GUI_util.setup_save = (save_and_mark_saved, NLP_options_changed)
GUI_util.setup_close_command = close_GUI

videos_lookup = {
    "Setup NLP package & language options 1": "https://www.youtube.com/watch?v=-F8C22F_T_E&list=PL95lLs07jOtqArcIYzO-FX14T7lkauuab&index=1",
    "Setup NLP package & language options 2": "https://www.youtube.com/watch?v=-F8C22F_T_E&list=PL95lLs07jOtqArcIYzO-FX14T7lkauuab&index=1",
}
videos_options = "Setup NLP package & language options 1", "Setup NLP package & language options 2"

TIPS_lookup = {
    "Text encoding (utf-8)": "TIPS_NLP_Text encoding (utf-8).pdf",
    "Stanford CoreNLP (parser, languages, speed and accuracy, memory)": "TIPS_NLP_Stanford CoreNLP.pdf",
}
TIPS_options = "Text encoding (utf-8)", "Stanford CoreNLP (parser, languages, speed and accuracy, memory)"


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "NLP_setup_package_language")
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
    True,
    scriptName,
    False,
)

display_available_options()

if error:
    mb.showwarning(
        title="Warning",
        message="The config file "
        + config_filename
        + " could not be found in the sub-directory 'config' of your main NLP Suite folder.\n\nPlease, setup the default NLP package and language options then click on the close button to save your options.",
    )
    answer = tk.messagebox.askyesno(
        "Warning", "Do you want to watch the video on how to setup NLP package and language options?"
    )
    if answer:
        GUI_util.videos_dropdown_field.set("Setup NLP package & language options 1")
        # GUI_util.watch_video(videos_lookup, scriptName)

# package_display_area_value_upon_entry = get_str_package_display_area_value()

# to make sure the release version is updated even when users do not click on the CLOSE button
#   but on the Mac top-left red button or Windows top-right X button
GUI_util.window.protocol("WM_DELETE_WINDOW", close_GUI)
GUI_util.window.mainloop()
