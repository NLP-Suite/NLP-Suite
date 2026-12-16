# written by Roberto Franzosi (Spring/summer 2020)

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "semantic_analysis_main.py", ["os", "csv", "tkinter", "ntpath", "collections", "subprocess"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import config_util
import embedding_model_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import reminders_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import statistics_txt_util
    import style_analysis_abstract_concreteness_analysis_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    extra_GUIs_var = globals()["extra_GUIs_var"].get()
    extra_GUIs_menu_var = globals()["extra_GUIs_menu_var"].get()
    WSI_var = globals()["WSI_var"].get()
    WSI_keywords_var = globals()["WSI_keywords_var"].get()
    WSIdictionary_file_var = globals()["WSIdictionary_file_var"].get()
    WSD_var = globals()["WSD_var"].get()
    SRL_var = globals()["SRL_var"].get()
    SSC_var = globals()["SSC_var"].get()
    vocabulary_analysis_var = globals()["vocabulary_analysis_var"].get()
    vocabulary_analysis_menu_var = globals()["vocabulary_analysis_menu_var"].get()
    if vocabulary_analysis_menu_var == "All":  # the menu says "All" (1.6.58); the analyses below test for "*"
        vocabulary_analysis_menu_var = "*"

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []  # Store all files that are to be opened once finished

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

    # get the date options from filename
    # filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = config_util.get_date_options(
    #     config_filename, config_input_output_numeric_options)
    # extract_date_from_text_var = 0

    if package_display_area_value == "":
        mb.showwarning(
            title="Parser and language not set up",
            message="The NLP package and the corpus language are not set up.\n\nIn the Setup menu at the bottom of this window, choose 'Setup NLP package (parsers & annotators) and corpus language', then try again.",
        )
        return

    openOutputFilesSV = openOutputFiles
    outputDir_style = outputDir

    if (
        extra_GUIs_var == False
        and WSI_var == False
        and WSD_var == False
        and SRL_var == False
        and SSC_var == False
        and vocabulary_analysis_var == False
    ):
        mb.showwarning("Warning", "No options have been selected.\n\nPlease, select an option and try again.")
        return

    if WSI_var == 1:
        # the dictionary file when one is chosen, else the words typed (batch 2 review question 3);
        # WSI_util.parse_keywords reads a path as a csv of words
        WSI_keywords_var = WSIdictionary_file_var or WSI_keywords_var.strip()
        if WSI_keywords_var == "":
            mb.showwarning(
                title="Missing keywords",
                message='The "Word Sense Induction" algorithm requires a comma-separated list of keywords taken from the corpus (or a csv dictionary file) in order to run.\n\nPlease, enter the keywords and try again.',
            )
            return
        k_range = (k_means_min_var.get(), k_means_max_var.get())
        if k_range[0] > k_range[1]:
            mb.showwarning(
                title="K-means range",
                message="The K-means minimum ("
                + str(k_range[0])
                + ") is larger than the maximum ("
                + str(k_range[1])
                + ").\n\nPlease, adjust the two sliders and try again.",
            )
            return

        import WSI_keyterms
        import WSI_util
        import WSI_viz

        Word2Vec_Dir = IO_files_util.make_output_subdirectory(
            inputFilename, inputDir, outputDir, label="WSI", silent=True
        )
        if Word2Vec_Dir == "":
            return
        all_sent, all_vocab, Word2Vec_Dir, docs, paths = WSI_util.get_data(
            inputFilename,
            inputDir,
            Word2Vec_Dir,
            u_vocab=WSI_keywords_var,
            fileType=".txt",
            configFileName=config_filename,
        )
        # the keywords that actually occur in the corpus (the rest are reported and skipped)
        all_vocab = WSI_util.get_centroids(all_sent, all_vocab, Word2Vec_Dir, k_range)
        if not all_vocab:
            return
        WSI_util.match_embeddings(all_sent, all_vocab, Word2Vec_Dir)
        s_paths = WSI_util.get_cluster_sentences(Word2Vec_Dir, doc_paths=list(docs))
        v_paths = WSI_viz.sense_bar_chart(Word2Vec_Dir)
        n = int(ngrams_menu_var.get().split("-")[0])
        k_paths = WSI_keyterms.get_keyterms(Word2Vec_Dir, topn=top_keywords_var.get(), ngram_range=(1, n))
        WSI_util.remove_working_files(Word2Vec_Dir)
        filesToOpen = s_paths + v_paths + k_paths

    if WSD_var:
        if "CoNLL" not in inputFilename and "CoNLL" not in csv_file.get():
            mb.showwarning(
                title="Warning",
                message="The script Word Sense Disambiguation (WSD) algorithm requires a CoNLL file in input.\n\n"
                "Please, select a csv CoNLL file in I/O comfiguration or select a CoNLL file using the 'Select input csv file' button and try again.",
            )
            return
        import semantic_aggregation_util

        # WSD writes into a dedicated subdirectory (keeps the outputs out of the cluttered main output dir)
        wsd_outputDir = (
            IO_files_util.make_output_subdirectory(inputFilename, inputDir, outputDir, label="WSD", silent=True)
            or outputDir
        )
        noun_verb_list = ["NOUN", "VERB"]
        for noun_verb in noun_verb_list:
            outFiles = semantic_aggregation_util.wsd_aggregate_WordNet(
                inputFilename, wsd_outputDir, noun_verb, chartPackage, dataTransformation
            )
            if outFiles:
                filesToOpen.extend(outFiles)

    if SRL_var == 1:
        # SRL now has its own dedicated GUI (SRL_main.py); open it rather than running inline,
        # so the hub inherits future SRL options (engine choice, nominal SRL). The engine itself
        # still lives in SRL_util.run_SRL, called from that GUI.
        run_script_util.run_script("SRL_main.py")

    # DOCUMENT embeddings: semantic similarity & clustering (SBERT). Promoted from the old
    # 'More semantic analyses' dropdown to its own checkbox; runs inline like WSD.
    if SSC_var == 1:
        import semantic_similarity_util

        # write the similarity matrix/heatmap/clusters into a dedicated subdirectory
        # (keeps them out of the cluttered main output dir)
        simDir = (
            IO_files_util.make_output_subdirectory(
                inputFilename, inputDir, outputDir, label="semantic_similarity", silent=True
            )
            or outputDir
        )
        outFiles = semantic_similarity_util.document_similarity_clustering(
            window, inputFilename, inputDir, simDir, openOutputFiles, chartPackage, dataTransformation
        )
        if outFiles:
            filesToOpen.extend(outFiles)

    # more semantic analyses    ------------------------------------------------------------------
    # "All" runs the analyses the menu lists, and nothing else (batch 2 review question 2, Cora, 9 Dec): it ran Style
    # analysis's whole battery, copied here, and opened Coreference with a popup. The tools that open in their own
    # window are in "Open another tool" (question 1).

    if vocabulary_analysis_var == True:
        openOutputFilesSV = openOutputFiles
        openOutputFiles = False  # to make sure files are only opened at the end of this multi-tool script
        every = vocabulary_analysis_menu_var == "*"
        if every:
            outputDir_style = IO_files_util.make_output_subdirectory(
                inputFilename, inputDir, outputDir, label="semantic", silent=True
            )
            if outputDir_style == "":
                return
        else:
            outputDir_style = outputDir

        if every or "Abstract" in vocabulary_analysis_menu_var:
            if language == "English":
                outputFiles = style_analysis_abstract_concreteness_analysis_util.main(
                    GUI_util.window,
                    inputFilename,
                    inputDir,
                    outputDir_style,
                    config_filename,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    processType="",
                )
                if outputFiles != None:
                    if isinstance(outputFiles, str):
                        filesToOpen.append(outputFiles)
                    else:
                        filesToOpen.extend(outputFiles)
            elif not every:
                mb.showwarning(
                    title="Warning",
                    message="The Abstract/concrete vocabulary analysis algorithm is only available for the English language.",
                )

        if every or "Objectivity/subjectivity (spaCy)" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "Objectivity/subjectivity (spaCy)",
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

    openOutputFiles = openOutputFilesSV
    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir_style, scriptName)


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
    GUI_height_full=600,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Semantic Analysis"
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
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

csv_file_var = tk.StringVar()
extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()
WSI_var = tk.IntVar()
WSD_var = tk.IntVar()
SRL_var = tk.IntVar()  # no tick since 1.6.58: SRL is in "Open another tool"; kept 0 for run()
SSC_var = tk.IntVar()  # semantic similarity & clustering
vocabulary_analysis_var = tk.IntVar()
vocabulary_analysis_menu_var = tk.StringVar()
WSI_keywords_var = tk.StringVar()
WSIdictionary_file_var = tk.StringVar()  # the csv dictionary of WSI keywords


def clear(e):
    csv_file_var.set("")
    GUI_util.inputFilename.set("")  # get_csv_file stores the CoNLL here too; clear it so RUN doesn't keep it as input
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")
    WSI_var.set(0)
    WSD_var.set(0)
    SSC_var.set(0)
    WSI_keywords_var.set("")
    WSIdictionary_file_var.set("")
    vocabulary_analysis_var.set(0)
    vocabulary_analysis_menu_var.set("All")
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

csv_file_row = theme.row_frame(GUI_IO_util.tool_parent(window))
csv_file_button = theme.button(
    csv_file_row,
    "Select input csv file",
    command=lambda: IO_files_util.get_corpus_CoNLL_csv(
        window, csv_file_var, "Select input csv CoNLL table file", [("csv files", "*.csv")], True
    ),
)
csv_file_button.pack(side="left", padx=(0, 10))
csv_file = theme.file_field(csv_file_row, csv_file_var)
csv_file.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    csv_file_row,
    row_help=GUI_IO_util.help_text("semantic_analysis", "csv_file_row"),
)

# every tool this window opens in its own window, in one menu (batch 2 review question 1, Cora, 9 Dec): it had the
# SRL tick (opened on Run), two (Open GUI) buttons, entries of More semantic analyses and this menu
OTHER_TOOLS = GUI_IO_util.other_tools(
    "word2vec_main.py",
    "semantic_aggregation_main.py",
    "SRL_main.py",
    "coreference_main.py",
    "nominalization_main.py",
    "topic_modeling_main.py",
    "file_spell_checker_main.py",
    "statistics_txt_main.py",
    "NGrams_CoOccurrences_main.py",
    "CoNLL_table_analyzer_main.py",
    "corpus_profiler_main.py",
)
# the downloaded NLP Suite cannot set up SRL (it needs its own conda Python 3.8 environment)
if IO_libraries_util.downloaded_build():
    del OTHER_TOOLS[GUI_IO_util.TOOL_NAMES["SRL_main.py"]]

extra_GUIs_var.set(0)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window, y_multiplier_integer, list(OTHER_TOOLS), extra_GUIs_menu_var, extra_GUIs_var
)


def open_GUI(*args):
    script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
    if script:
        run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)

## option for WSI via BERT
# Word sense induction (WSI) is the problem of automatically identifying the different senses expressed by a word used in a collection of documents.
WSI_var.set(0)
WSI_row = theme.row_frame(GUI_IO_util.tool_parent(window))
WSI_checkbox = theme.checkbox(WSI_row, "Word sense induction (WSI), with BERT (English only)", WSI_var)
WSI_checkbox.pack(side="left", padx=(0, 12))
# "English only" when the corpus language is not English (batch 2 review question 7)
WSI_note = theme.label(WSI_row, "", muted=True, size=12)
WSI_note.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    WSI_row,
    row_help=GUI_IO_util.help_text("semantic_analysis", "WSI_row"),
)

# WSI's settings on their own row, each with its name
WSI_settings_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(WSI_settings_row, "K-means from").pack(side="left", padx=(0, 6))
k_means_min_var = GUI_IO_util.Slider(WSI_settings_row, 2, 9, length=90)
k_means_min_var.set(4)
k_means_min_var.pack(side="left", padx=(0, 12))
theme.label(WSI_settings_row, "to").pack(side="left", padx=(0, 6))
k_means_max_var = GUI_IO_util.Slider(WSI_settings_row, 3, 15, length=90)
k_means_max_var.set(6)
k_means_max_var.pack(side="left", padx=(0, 24))
ngrams_lb = theme.label(WSI_settings_row, "Key terms")
ngrams_lb.pack(side="left", padx=(0, 6))
ngrams_menu_var = tk.StringVar()
ngrams_menu_var.set("1-grams (unigrams)")  # was "1-grams", not one of the menu's entries
ngrams_menu = theme.menu_button(
    WSI_settings_row,
    ["1-grams (unigrams)", "2-grams (bigrams)", "3-grams (trigrams)", "4-grams (quadgrams)"],
    ngrams_menu_var,
)
ngrams_menu.pack(side="left", padx=(0, 24))
theme.label(WSI_settings_row, "Top key terms").pack(side="left", padx=(0, 6))
top_keywords_var = GUI_IO_util.Slider(WSI_settings_row, 5, 20, length=90)
top_keywords_var.set(10)
top_keywords_var.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    WSI_settings_row,
    row_help=GUI_IO_util.help_text("semantic_analysis", "WSI_settings_row"),
)

# the keywords typed, and on its own row the csv dictionary of keywords (batch 2 review question 3): the file's
# path used to be written into the keywords box
WSI_keywords_row = theme.row_frame(GUI_IO_util.tool_parent(window))
WSI_keywords_lb = theme.label(WSI_keywords_row, "Keywords (WSI)")
WSI_keywords_lb.pack(side="left", padx=(0, 10))
WSI_keywords_entry = theme.text_field(WSI_keywords_row, WSI_keywords_var, GUI_IO_util.widget_width_short)
WSI_keywords_entry.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    WSI_keywords_row,
    row_help=GUI_IO_util.help_text("semantic_analysis", "WSI_keywords_row"),
)


def get_dictionary_file(window, title, fileType):
    filePath = tk.filedialog.askopenfilename(title=title, initialdir=GUI_util.output_dir_path.get(), filetypes=fileType)
    if len(filePath) > 0:
        WSIdictionary_file_var.set(filePath)


WSIdictionary_row = theme.row_frame(GUI_IO_util.tool_parent(window))
WSIdictionary_button = theme.button(
    WSIdictionary_row,
    "Select dictionary file",
    command=lambda: get_dictionary_file(window, "Select input dictionary file", [("dictionary files", "*.csv")]),
)
WSIdictionary_button.pack(side="left", padx=(0, 10))
WSIdictionary_file = theme.file_field(WSIdictionary_row, WSIdictionary_file_var)
WSIdictionary_file.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    WSIdictionary_row,
    row_help=GUI_IO_util.help_text("semantic_analysis", "WSIdictionary_row"),
)

WSD_var.set(0)
WSD_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Word sense disambiguation (WSD), from a CoNLL table", WSD_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    WSD_checkbox,
    row_help=GUI_IO_util.help_text("semantic_analysis", "WSD_checkbox"),
)

SSC_var.set(0)
SSC_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Document embeddings: semantic similarity & clustering (SBERT)", SSC_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    SSC_checkbox,
    row_help=GUI_IO_util.help_text("semantic_analysis", "SSC_checkbox"),
)

vocabulary_analysis_var.set(0)
vocabulary_row = theme.row_frame(GUI_IO_util.tool_parent(window))
vocabulary_analysis_checkbox = theme.checkbox(vocabulary_row, "More semantic analyses", vocabulary_analysis_var)
vocabulary_analysis_checkbox.pack(side="left", padx=(0, 12))
vocabulary_analysis_menu_var.set("All")
# the analyses this window runs; the ones with their own window are in "Open another tool" (question 1)
vocabulary_analysis_menu = theme.menu_button(
    vocabulary_row,
    ["All", "Abstract/concrete vocabulary", "Objectivity/subjectivity (spaCy)"],
    vocabulary_analysis_menu_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    vocabulary_row,
    row_help=GUI_IO_util.help_text("semantic_analysis", "vocabulary_row"),
)


def show_vocabulary_menu(*_):
    if vocabulary_analysis_var.get() and not vocabulary_analysis_menu.winfo_manager():
        vocabulary_analysis_menu.pack(side="left")
    elif not vocabulary_analysis_var.get():
        vocabulary_analysis_menu.pack_forget()


vocabulary_analysis_var.trace_add("write", show_vocabulary_menu)


def WSI_blocked():
    """WSI's model is English: greyed for a corpus in another language (batch 2 review question 7)."""
    try:
        language = config_util.read_NLP_package_language_config()[4]
    except Exception:  # noqa: BLE001 (an unreadable setting: Run says so)
        return False
    return embedding_model_util.blocked_for_language(language, "bert-base-uncased")


def language_fit(_event=None):
    """Grey WSI, and say why, for a corpus not in English; asked again when the window gets the focus back, as after
    the Parser and language setup closes."""
    blocked = WSI_blocked()
    try:
        WSI_checkbox.configure(state="disabled" if blocked else "normal")
        WSI_note.configure(text="English only" if blocked else "")
    except tk.TclError:
        return  # the window was closed
    if blocked:
        WSI_var.set(0)


window.bind("<FocusIn>", language_fit, add="+")


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Word Sense Induction (WSI) (BERT & K-means)": "TIPS_NLP_Word Sense Induction (WSI).pdf",
    "Word Sense Disambiguation (WSD) (CoNLL & WordNet)": "TIPS_NLP_Word Sense Disambiguation (WSD).pdf",
    "Lexical databases (WordNet, VerbNet, FrameNet)": "TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf",
    "Word embeddings with BERT": "TIPS_NLP_BERT word embeddings.pdf",
    "Word2Vec with Gensim": "TIPS_NLP_Word2Vec.pdf",
    "Semantic similarity & clustering (document embeddings)": "TIPS_NLP_Semantic similarity (document embeddings).pdf",
    "Coreference resolution": "TIPS_NLP_Coreference resolution.pdf",
    "CoNLL Table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
    "Style analysis": "TIPS_NLP_Style analysis.pdf",
    "English Language Benchmarks": "TIPS_NLP_English Language Benchmarks.pdf",
    "Things to do with words: Overall view": "TIPS_NLP_Things to do with words Overall view.pdf",
    "Abstract/concrete language": "TIPS_NLP_Language concreteness analysis.pdf",
    "Iconic language": "TIPS_NLP_Iconic language.pdf",
    "Objective/subjective language": "TIPS_NLP_Objectivity_subjectivity (via spaCy and TextBlob).pdf",
    "Nominalization": "TIPS_NLP_Nominalization.pdf",
    "N-Grams (word & character)": "TIPS_NLP_Ngram (word & character).pdf",
    "NLP Ngram and Word Co-Occurrence VIEWER": "TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf",
    "Google Ngram Viewer": "TIPS_NLP_Ngram Google Ngram Viewer.pdf",
    "Excel smoothing data series": "TIPS_NLP_Excel smoothing data series.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
}

TIPS_options = (
    "Word Sense Induction (WSI) (BERT & K-means)",
    "Word Sense Disambiguation (WSD) (CoNLL & WordNet)",
    "Word embeddings with BERT",
    "Word2Vec with Gensim",
    "Semantic similarity & clustering (document embeddings)",
    "Lexical databases (WordNet, VerbNet, FrameNet)",
    "Coreference resolution",
    "Style analysis",
    "CoNLL Table",
    "English Language Benchmarks",
    "Things to do with words: Overall view",
    "Abstract/concrete language",
    "Iconic language",
    "Objective/subjective language",
    "Nominalization",
    "N-Grams (word & character)",
    "NLP Ngram and Word Co-Occurrence VIEWER",
    "Google Ngram Viewer",
    "csv files - Problems & solutions",
    "Statistical measures",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "semantic_analysis")
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
# each analysis's settings show only while it is ticked (1.6.58, the pilot's rule)
GUI_IO_util.show_when(WSI_var.get, [WSI_var], WSI_settings_row, WSI_keywords_row, WSIdictionary_row)


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start."""
    if not (WSI_var.get() or WSD_var.get() or SSC_var.get() or vocabulary_analysis_var.get()):
        return "Tick an analysis"
    if WSI_var.get() and not (WSI_keywords_var.get().strip() or WSIdictionary_file_var.get()):
        return "Enter the WSI keywords"
    return ""


GUI_util.run_requirement = run_reason
language_fit()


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

GUI_util.window.mainloop()
