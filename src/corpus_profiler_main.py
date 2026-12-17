# corpus_profiler_main.py
#
# Corpus Profiler — run a battery of analyses with sensible DEFAULTS and produce a single
# navigable HTML report (NLP_corpus_profile.html), the only file auto-opened. Successor to
# the earlier corpus-overview tool. See docs/corpus_profiler_spec.md.
#
# Phase 0: three wired category rows (Counts, Vocabulary, Entities), each a checkbox + dropdown
# ('*' = run all in that group). The heavy lifting + the HTML report live in corpus_profiler_util.
# GUI placement is deliberately rough — refine the x/y coordinates to taste.

import sys

import GUI_util
import IO_libraries_util

if IO_libraries_util.install_all_Python_packages(GUI_util.window, "corpus profiler", ["os", "tkinter"]) == False:
    sys.exit(1)

import os
import time
import tkinter as tk
import tkinter.messagebox as mb
import traceback

import config_util
import corpus_profiler_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import IO_user_interface_util
import progress_window_util


# what each group's menu shows to run all its analyses; it showed "*" (UI review, 7 Dec)
ALL_ANALYSES = "All"


def run():
    # widgets read at RUN time
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    config_filename = GUI_util.config_filename_selected_config.get()

    if not (inputDir or inputFilename):
        mb.showwarning(
            "No input",
            "Select an input corpus: a folder of txt files (better) or one txt file.",
        )
        return

    # configured NLP package / language / memory options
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

    # everything goes under a single corpus_profile subdirectory. If a prior folder exists AND holds results
    # the profiler can REUSE (a completed CoreNLP pass and/or a Stanza POS table -- HOURS to recompute), the
    # user is first offered to KEEP & reuse them in place rather than the blanket wipe (so they needn't hunt
    # for the folder to preserve); otherwise the standard 'will be replaced?' confirm. NLP_SILENT auto-proceeds.
    outputDir = corpus_profiler_util.setup_profile_output_dir(GUI_util.window, inputFilename, inputDir, outputDir)
    if outputDir == "":  # user declined to replace the existing profile folder
        return

    # expand a ticked group's dropdown value into concrete analysis ids. Merged dropdowns (e.g. the
    # combined Counts+Vocabulary row) decorate their entries with '--- ' group headers and '     '
    # indents for readability, so strip those before matching REGISTRY labels. A bare group header
    # (e.g. '--- Vocabulary') normalizes to a word that matches no analysis label -> nothing selected.
    def expand(category, menu_value):
        ids = corpus_profiler_util.analyses_in_category(category)
        norm = str(menu_value).lstrip("- ").strip()
        if norm in ("*", "", ALL_ANALYSES):
            return ids
        return [aid for aid in ids if corpus_profiler_util.REGISTRY[aid]["label"] == norm]

    # GENERIC over the taxonomy: a category participates if its <cat>_var checkbox exists and is ticked.
    # Adding a new category = add its widgets + registry entries; run() needs no change.
    selected = []
    any_on = False
    for cat in corpus_profiler_util.CATEGORY_ORDER:
        var = globals().get(cat + "_var")
        if var is None or not var.get():
            continue
        any_on = True
        menu_var = globals().get(cat + "_menu_var")
        selected += expand(cat, menu_var.get() if menu_var is not None else "*")

    if not any_on:
        mb.showwarning("Nothing selected", "Tick at least one analysis group.")
        return
    if not selected:
        mb.showwarning("Nothing to run", "The option selected in the menu matches no analysis.")
        return

    # NOTE: CoreNLP availability is handled inside the runners (corpus_profiler_util), NOT here. The
    # profiler auto-USES CoreNLP for the CoreNLP-only features (gender/dialogue/dates, semantics POS)
    # when CoreNLP + Java are installed -- even under a Stanza/spaCy config -- and otherwise degrades
    # gracefully (Stanza NER; those features skipped) with the summary telling the user how to install
    # CoreNLP. So there is no config-based pre-flight that drops analyses or blocks the run.

    # up-front runtime heads-up: the CoreNLP-backed work runs Java over the whole corpus and can take a very
    # long time. The Gender/Dialogue/Dates row (entities category) is the CoreNLP-only one; Narrative SVO is
    # CoreNLP only under a CoreNLP config. Counts (incl. NER via the configured parser), Vocabulary, Syntax
    # and Semantics are fast (Stanza/BERT, no Java). Let the user opt into the long run knowingly.
    heavy = [
        aid
        for aid in selected
        if corpus_profiler_util.REGISTRY[aid]["category"] in ("entities", "narrative")
        and corpus_profiler_util.REGISTRY[aid]["kind"] == "batch"
    ]
    # ...unless that Java pass is going to be REUSED: the user kept a completed CoreNLP pass in the profile
    # folder, so it is skipped entirely and the run is quick. Warning about hours that will not be spent
    # only teaches the user to ignore the warning.
    if heavy and corpus_profiler_util.corenlp_pass_reusable(outputDir):
        print('>>> Corpus Profiler: CoreNLP pass will be reused -- skipping the "may take a while" warning')
        heavy = []
    if heavy:
        if not mb.askyesno(
            "This may take a while",
            "The Gender / Dialogue / Dates analysis runs Stanford CoreNLP (Java) over your entire corpus: on a large corpus that can take hours.\n\nCounts (with entities/NER), Vocabulary, Syntax and Semantics are fast by comparison.\n\nRun it all? Yes runs everything; No stops the run.",
            default="yes",
        ):  # silent/unattended mode proceeds
            return

    # shared context passed to every runner. openOutputFiles is FORCED off in the runners --
    # only the profile report opens at the end.
    ctx = dict(
        window=GUI_util.window,
        inputFilename=inputFilename,
        inputDir=inputDir,
        outputDir=outputDir,
        config_filename=config_filename,
        chartPackage=chartPackage,
        dataTransformation=dataTransformation,
        language=language,
        export_json_var=export_json_var,
        memory_var=memory_var,
        document_length_var=document_length_var,
        limit_sentence_length_var=limit_sentence_length_var,
        package=package,
    )  # so runners honor the CONFIGURED parser (e.g. SVO via Stanza, not forced CoreNLP)

    # Top-level bracket around the WHOLE sweep: "Started ... with N of M analyses checked at TIME" now,
    # and a matching "Finished ... taking ..." at the very end (profiler_startTime feeds the elapsed).
    _total_analyses = len(corpus_profiler_util.REGISTRY)
    profiler_startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        4000,
        "Corpus Profiler",
        "Started running the Corpus Profiler with "
        + str(len(selected))
        + " of "
        + str(_total_analyses)
        + " analyses checked at",
        True,
        "At the end a paper-style summary opens (with an HTML report beside it); "
        "every individual output file is linked from them.",
    )

    # DIAGNOSTIC INSTRUMENTATION (temporary): the whole tail is wrapped so that ANYTHING that ends
    # the process at the end of a run -- a raised exception, or a late SystemExit from a lazily
    # imported util's install_all_Python_packages()==False: sys.exit(0) (SystemExit is NOT an
    # Exception, so run_profile's per-analysis `except Exception` would let it through) -- prints its
    # full origin traceback instead of a silent "Process finished with exit code 0". The >>> markers
    # localize exactly how far run() got; if the LAST marker prints and the window still closes, the
    # teardown is a .quit()/.destroy() somewhere (no exception), not a crash.
    try:
        # SILENT MODE: for the duration of the unattended batch, suppress the OK-button dialogs
        # (showwarning / showerror / showinfo) so a stray warning from any analysis can't FREEZE the run
        # waiting for a click -- they print to the console instead. Restored in the finally below.
        # (askyesno/askokcancel are left alone -- they branch on the answer; timed_alert already
        # auto-dismisses.) Modules call these as `mb.showwarning`, i.e. tkinter.messagebox.showwarning,
        # so patching the module attributes covers them all.
        import tkinter.messagebox as _mbmod

        _orig_dialogs = (_mbmod.showwarning, _mbmod.showerror, _mbmod.showinfo, _mbmod.askyesno, _mbmod.askokcancel)

        def _silent_dialog(title=None, message=None, **_kw):
            print("[Corpus Profiler: dialog suppressed] %s -- %s" % (title, str(message).replace("\n", " ")[:300]))

        def _silent_ask(title=None, message=None, **_kw):
            # Never block the unattended batch on a Yes/No prompt. Honor the dialog's own declared
            # `default` (e.g. the "Directory already exists ... replace?" prompts pass default='yes');
            # fall back to proceed=True when no default is given ("continue?" dialogs mean yes).
            ans = str(_kw.get("default", "yes")).lower() != "no"
            print(
                "[Corpus Profiler: auto-%s] %s -- %s"
                % ("yes" if ans else "no", title, str(message).replace("\n", " ")[:300])
            )
            return ans

        _mbmod.showwarning = _silent_dialog
        _mbmod.showerror = _silent_dialog
        _mbmod.showinfo = _silent_dialog
        _mbmod.askyesno = _silent_ask
        _mbmod.askokcancel = _silent_ask
        # Loud, unmistakable marker: if you DON'T see this line at the top of a run, the process is
        # running STALE code (Python does not reload edited modules into a live process) -- fully stop
        # and restart before trusting the dialog-suppression / speed fixes.
        print(">>> Corpus Profiler: SILENT MODE ACTIVE -- OK/Yes-No dialogs auto-handled for this run.")

        # REBUILD ONLY: redraw the report and the summary from a previous run's outputs, running no
        # analysis at all. The reports are DERIVED - from which analysis produced which files - so
        # improving a chart, an interpretation or a sentence of the summary used to mean re-running
        # hours of parsing to see it. The manifest a run leaves behind makes that a few seconds.
        if rebuild_only_var.get():
            results = corpus_profiler_util.load_manifest(outputDir)
            if not results:
                mb.showwarning(
                    title="Nothing to rebuild from",
                    message="No profile manifest was found in\n\n"
                    + str(outputDir)
                    + "\n\nA rebuild reads the record a previous run leaves behind ("
                    + corpus_profiler_util.MANIFEST_NAME
                    + "). Run the profiler once as usual; every later run can then be rebuilt from its outputs without running any analysis again.",
                )
                return
            print(
                ">>> Corpus Profiler: REBUILD ONLY -- %d analyses read from the manifest, "
                "nothing re-run." % len(results)
            )
        else:
            results = corpus_profiler_util.run_profile(ctx, selected)
            print(">>> Corpus Profiler: %d analyses done; building index report..." % len(results))
        # outputDir so the sentence count comes from the parse this run just produced rather than from
        # counting full stops (which reads every 'Mr.' as a sentence end), and the package so it comes
        # from the CONFIGURED parser: CoreNLP and Stanza split sentences differently and do not agree
        header = corpus_profiler_util.corpus_header_stats(inputFilename, inputDir, outputDir, str(package))

        if inputDir:
            corpus_name = os.path.basename(inputDir.rstrip("/\\")) or "corpus"
        else:
            corpus_name = os.path.splitext(os.path.basename(inputFilename))[0]

        # Record WHICH RELEASE produced this profile: the summary is a paper-style artifact that outlives
        # the run and gets shared, so the reader must be able to tell which version of the Suite made it
        # (findings change as analyses are fixed or added). Read from lib/release_version.txt via the same
        # getter the GUI's version display uses; degrade to no release stamp rather than fail the summary.
        try:
            _release = str(GUI_util.get_local_release_version() or "").strip()
        except Exception:
            _release = ""
        run_config = dict(
            subtitle="package: "
            + str(package)
            + "  ·  language: "
            + str(language)
            + ("  ·  NLP Suite " + _release if _release else "")
            + "  ·  "
            + time.strftime("%Y-%m-%d"),
            footer="NLP Suite Corpus Profiler.  "
            + str(len(results))
            + " analyses run.  Per-file detail lives in the category subfolders.",
            inputDir=inputDir,
            inputFilename=inputFilename,
        )  # so the summary can draw a corpus wordcloud

        # build both: the navigable index (companion) and the paper-style summary (opened below)
        corpus_profiler_util.build_report(outputDir, corpus_name, results, header, run_config)
        print(">>> Corpus Profiler: index report built; building paper-style summary...")
        summary = corpus_profiler_util.build_paper_summary(outputDir, corpus_name, results, header, run_config)
        print(">>> Corpus Profiler: summary built: %s" % summary)

        # Open the paper-style SUMMARY (the headline read; it links to the full navigable report and
        # the report links back). IO_files_util.open_in_desktop launches it from a CHILD process and
        # works without a console (pythonw / the frozen build).
        #
        # This used to call os.startfile directly, which runs ShellExecute inside THIS process and
        # loads the .html handler's shell extensions into the interpreter. On this machine that
        # killed the suite outright -- "Fatal Python error: PyEval_RestoreThread: NULL tstate" --
        # after a seven-hour profile had finished writing every file. Nothing was lost but the
        # window, and there was no way to tell that from a crash dump. The path is ALWAYS printed
        # first, so a crash here still leaves the location on screen.
        summary_abs = os.path.abspath(summary)
        print(">>> Corpus Profiler: summary is at: %s" % summary_abs)
        print(">>> Corpus Profiler: opening it...")
        if not IO_files_util.open_in_desktop(summary_abs):
            print("Corpus Profiler: could not auto-open the summary. Open it manually:\n  " + summary_abs)
        # the progress window's last screen: the profile folder (made new for each run) and its count (1.6.62)
        progress_window_util.report_folder(outputDir, opened=1)

        IO_user_interface_util.timed_alert(
            GUI_util.window,
            4000,
            "Corpus Profiler",
            "Finished running the Corpus Profiler with "
            + str(len(selected))
            + " of "
            + str(_total_analyses)
            + " analyses checked at",
            True,
            "",
            True,
            profiler_startTime,
        )
        print(">>> Corpus Profiler: run() complete; the GUI window should remain open.")
    except BaseException:
        # BaseException (not Exception) so a late SystemExit is captured with its origin too.
        print(">>> Corpus Profiler: run() tail terminated abnormally -- traceback follows:")
        traceback.print_exc()
        raise
    finally:
        # restore the real dialogs no matter how the run ended
        try:
            (_mbmod.showwarning, _mbmod.showerror, _mbmod.showinfo, _mbmod.askyesno, _mbmod.askokcancel) = _orig_dialogs
        except Exception:
            pass


GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________

IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=640,
    GUI_height_full=680,
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,
    increment=1,
)

# the line under the title says the rest
GUI_label = "Graphical User Interface (GUI) for Corpus Profiler: What's in Your Corpus?"
config_filename = "NLP_default_IO_config.csv"
# ...but honour an I/O config handed over by a launching GUI (--config). The config -- NOT the live vars --
# is what the INPUT/OUTPUT box is rendered from, so without this we would DISPLAY the default config while
# working on the handed-over corpus. The seed is required: GUI_bottom() forces the default whenever
# config_filename_selected_config is still empty, which it ALWAYS is in a fresh process.
if "--config" in sys.argv:
    try:
        _handover_config = sys.argv[sys.argv.index("--config") + 1]
        if _handover_config:
            config_filename = _handover_config
            GUI_util.config_filename_selected_config.set(config_filename)
    except (IndexError, ValueError):
        pass
head, scriptName = os.path.split(os.path.basename(__file__))

# input file = 2 (txt), input dir, no secondary dir, output dir
config_input_output_numeric_options = [2, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

# --- category rows: checkbox + dropdown ------------------------------------------------------
counts_var = tk.IntVar()
counts_menu_var = tk.StringVar()
vocabulary_var = tk.IntVar()
vocabulary_menu_var = tk.StringVar()
entities_var = tk.IntVar()
entities_menu_var = tk.StringVar()
spatial_var = tk.IntVar()
spatial_menu_var = tk.StringVar()
syntax_var = tk.IntVar()
syntax_menu_var = tk.StringVar()
semantics_var = tk.IntVar()
semantics_menu_var = tk.StringVar()
topics_var = tk.IntVar()
topics_menu_var = tk.StringVar()
narrative_var = tk.IntVar()
narrative_menu_var = tk.StringVar()
sentiment_var = tk.IntVar()
sentiment_menu_var = tk.StringVar()
characters_var = tk.IntVar()
rebuild_only_var = tk.IntVar()
characters_menu_var = tk.StringVar()

_dropdown_x = GUI_IO_util.open_setup_x_coordinate  # rough; nudge to taste

# 1. Counts & measures
counts_var.set(1)
counts_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "How big / how varied? (Counts, measures, vocabulary, and entities - people, organizations, locations)",
    counts_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    counts_checkbox,
    True,
    row_help=GUI_IO_util.help_text("corpus_profiler", "counts_checkbox"),
)
counts_menu_var.set(ALL_ANALYSES)
counts_menu = theme.menu_button(
    GUI_IO_util.tool_parent(window),
    [
        ALL_ANALYSES,
        "--- Statistics (sentences, words, syllables)",
        "     N-grams",
        "     Sentence length",
        "--- Vocabulary",
        "     Vocabulary richness (word type/token ratio or Yule's K)",
        "     Lexical diversity (TTR, MTLD, vocd-D)",
        "     Word frequency distribution (Zipf's law)",
        "     TF-IDF (most distinctive words per document)",
        "     Unusual words (NLTK)",
        "     Abstract / concrete vocabulary",
        "     Iconic vocabulary",
        "     Capital-initial words",
        "--- Entities",
        "     People, organizations, locations (NER)",
    ],
    counts_menu_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(window, _dropdown_x, y_multiplier_integer, counts_menu, False)

# # 2. Vocabulary
# vocabulary_var.set(1)
# vocabulary_checkbox = tk.Checkbutton(window, text="What's the vocabulary like?  (Vocabulary)",
#                                      variable=vocabulary_var, onvalue=1, offvalue=0)
# y_multiplier_integer = GUI_IO_util.placeWidget(window, GUI_IO_util.labels_x_coordinate,
#                                                y_multiplier_integer, vocabulary_checkbox, True)
# vocabulary_menu_var.set('*')
# vocabulary_menu = tk.OptionMenu(window, vocabulary_menu_var, '*',
#                                 "Vocabulary richness (word type/token ratio or Yule's K)",
#                                 'Lexical diversity (TTR, MTLD, vocd-D)',
#                                 "Word frequency distribution (Zipf's law)",
#                                 'TF-IDF (most distinctive words per document)',
#                                 'Hapax legomena (once-occurring words)',
#                                 'Unusual words (NLTK)',
#                                 'Abstract / concrete vocabulary',
#                                 'Iconic vocabulary',
#                                 'Words with capital initial (proper nouns)',
#                                 'Language detection')
# y_multiplier_integer = GUI_IO_util.placeWidget(window, _dropdown_x, y_multiplier_integer, vocabulary_menu, False)

# 3. Entities (English + Stanford CoreNLP)
entities_var.set(1)
entities_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Who said what, and when? (gender, dialogue, dates, with CoreNLP)", entities_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    entities_checkbox,
    True,
    row_help=GUI_IO_util.help_text("corpus_profiler", "entities_checkbox"),
)
entities_menu_var.set(ALL_ANALYSES)
entities_menu = theme.menu_button(
    GUI_IO_util.tool_parent(window), [ALL_ANALYSES, "Gender, dates, dialogue (CoreNLP)"], entities_menu_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(window, _dropdown_x, y_multiplier_integer, entities_menu, False)

# 3b. Spatial — geocodable & symbolic space (network-heavy: pointers to the GIS / Symbolic Space GUIs)
spatial_var.set(1)
spatial_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Where does it all happen? (geocodable and symbolic space)", spatial_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    spatial_checkbox,
    True,
    row_help=GUI_IO_util.help_text("corpus_profiler", "spatial_checkbox"),
)
spatial_menu_var.set(ALL_ANALYSES)
spatial_menu = theme.menu_button(
    GUI_IO_util.tool_parent(window),
    [
        ALL_ANALYSES,
        "Geocodable space: proportional-symbol map of corpus locations (Nominatim/Google)",
        "Full geocoding & mapping: geocoder choice, API key, Google Earth / folium / distances (opens Maps from texts)",
        "Symbolic space: actors in non-geocodable space (house, field, forest, threshold)",
        "Symbolic space: distribution & movement, which needs an actor attribute you choose (opens Symbolic space)",
    ],
    spatial_menu_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(window, _dropdown_x, y_multiplier_integer, spatial_menu, False)

# 4. Grammar & structure (Syntax) — batch parse + CoNLL analyses live in the analyzer GUI
syntax_var.set(1)
syntax_checkbox = theme.checkbox(GUI_IO_util.tool_parent(window), "Grammar & structure (syntax)", syntax_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    syntax_checkbox,
    True,
    row_help=GUI_IO_util.help_text("corpus_profiler", "syntax_checkbox"),
)
syntax_menu_var.set(ALL_ANALYSES)
syntax_menu = theme.menu_button(
    GUI_IO_util.tool_parent(window),
    [
        ALL_ANALYSES,
        "Parts of speech: nouns, verbs, adjectives, adverbs, pronouns (Stanza POS)",
        "Dependency · clause · function words · complexity · readability (opens CoNLL table analyzer)",
    ],
    syntax_menu_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(window, _dropdown_x, y_multiplier_integer, syntax_menu, False)

# 5. What do the words mean? (Semantics)
semantics_var.set(1)
semantics_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "What do the words mean? (semantics)", semantics_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    semantics_checkbox,
    True,
    row_help=GUI_IO_util.help_text("corpus_profiler", "semantics_checkbox"),
)
semantics_menu_var.set(ALL_ANALYSES)
semantics_menu = theme.menu_button(
    GUI_IO_util.tool_parent(window),
    [
        ALL_ANALYSES,
        "Noun & verb classes (WordNet top synsets)",
        "Word embeddings (BERT): interactive 2-D t-SNE semantic map",
        "WSD · semantic similarity · nominalization (opens Semantic analysis)",
    ],
    semantics_menu_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(window, _dropdown_x, y_multiplier_integer, semantics_menu, False)

# 6. What is it about? (Topics)
topics_var.set(1)
topics_checkbox = theme.checkbox(GUI_IO_util.tool_parent(window), "What is it about? (topics)", topics_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    topics_checkbox,
    True,
    row_help=GUI_IO_util.help_text("corpus_profiler", "topics_checkbox"),
)
topics_menu_var.set(ALL_ANALYSES)
topics_menu = theme.menu_button(
    GUI_IO_util.tool_parent(window),
    [ALL_ANALYSES, "Topic modeling (Gensim LDA)", "BERTopic · MALLET · coherence tuning (opens Topic modeling)"],
    topics_menu_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(window, _dropdown_x, y_multiplier_integer, topics_menu, False)

# 7. Who did what to whom? (Narrative)
narrative_var.set(1)
narrative_checkbox = theme.checkbox(GUI_IO_util.tool_parent(window), "Who did what to whom? (narrative)", narrative_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    narrative_checkbox,
    True,
    row_help=GUI_IO_util.help_text("corpus_profiler", "narrative_checkbox"),
)
narrative_menu_var.set(ALL_ANALYSES)
narrative_menu = theme.menu_button(
    GUI_IO_util.tool_parent(window),
    [
        ALL_ANALYSES,
        "Subject-verb-object (SVO)",
        "Semantic role labeling (SRL)",
        "Coreference · 5 Ws (opens Subject-verb-object)",
    ],
    narrative_menu_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(window, _dropdown_x, y_multiplier_integer, narrative_menu, False)

# 8. How does it feel? (Sentiment)
sentiment_var.set(1)
sentiment_checkbox = theme.checkbox(GUI_IO_util.tool_parent(window), "How does it feel? (sentiment)", sentiment_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    sentiment_checkbox,
    True,
    row_help=GUI_IO_util.help_text("corpus_profiler", "sentiment_checkbox"),
)
sentiment_menu_var.set(ALL_ANALYSES)
sentiment_menu = theme.menu_button(
    GUI_IO_util.tool_parent(window),
    [ALL_ANALYSES, "Sentiment (Stanza)", "BERT · spaCy · VADER · NRC · SentiWordNet (opens Sentiment analysis)"],
    sentiment_menu_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(window, _dropdown_x, y_multiplier_integer, sentiment_menu, False)

# 9. Zooming in on characters (emotional arcs + movement in space)
characters_var.set(1)
characters_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "Zooming in on characters: Characters' emotional arcs and movements in time and space",
    characters_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    characters_checkbox,
    True,
    row_help=GUI_IO_util.help_text("corpus_profiler", "characters_checkbox"),
)
characters_menu_var.set(ALL_ANALYSES)
characters_menu = theme.menu_button(
    GUI_IO_util.tool_parent(window),
    [
        ALL_ANALYSES,
        "Emotion arcs (NRC 8 emotions, per character across the story)",
        "Movement in time & space (each character’s places over the story, mapped)",
    ],
    characters_menu_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(window, _dropdown_x, y_multiplier_integer, characters_menu, False)

# Rebuild only. The report and the summary are DERIVED from a run's outputs, so a change to a chart,
# an interpretation or the wording of the summary needed hours of re-parsing to be seen. With the
# manifest a run leaves behind, that is now seconds - and nothing is re-analysed, so the numbers
# cannot change underneath you.
rebuild_only_var.set(0)
rebuild_only_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "Rebuild the report & summary from an existing profile in the output directory (runs no analysis)",
    rebuild_only_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    rebuild_only_checkbox,
    row_help=GUI_IO_util.help_text("corpus_profiler", "rebuild_only_checkbox"),
)

# --- help buttons (one per row, in order) ----------------------------------------------------
videos_lookup = {"No videos available": ""}
videos_options = "No videos available"
TIPS_lookup = {
    "Corpus profiler": "TIPS_NLP_Corpus profiler.pdf",
    "Text encoding (utf-8)": "TIPS_NLP_Text encoding (utf-8).pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Style analysis": "TIPS_NLP_Style analysis.pdf",
    "CoreNLP NER (Named Entity Recognition)": "TIPS_NLP_NER tags across packages.pdf",
    # the Profiler runs both of these itself, off the NER table it has already built
    "Character emotion arcs": "TIPS_NLP_Character emotion arcs.pdf",
    "Characters moving in time and space": "TIPS_NLP_Characters moving in time and space.pdf",
}
TIPS_options = (
    "Text encoding (utf-8)",
    "Statistical measures",
    "Style analysis",
    "CoreNLP NER (Named Entity Recognition)",
    "Character emotion arcs",
    "Characters moving in time and space",
)


readMe_message = GUI_IO_util.help_text("read_me", "corpus_profiler")
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)

# each tick's options show only while it is ticked (1.6.58, the pilot's rule)
for _var, _menu in (
    (counts_var, counts_menu),
    (entities_var, entities_menu),
    (spatial_var, spatial_menu),
    (syntax_var, syntax_menu),
    (semantics_var, semantics_menu),
    (topics_var, topics_menu),
    (narrative_var, narrative_menu),
    (sentiment_var, sentiment_menu),
    (characters_var, characters_menu),
):
    GUI_IO_util.show_when(_var.get, [_var], _menu)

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
