# written by Roberto Franzosi and Claude July 2026
# Narrative / Symbolic Space Analyzer (non-geocodable space) — sibling of GIS_main.
# See docs/Narrative_Symbolic_Space_design.md and GIS_symbolic_util.py.

import sys
import tkinter.messagebox as mb

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "GIS_symbolic_main", ["os", "tkinter", "pandas", "numpy", "scipy", "matplotlib", "nltk"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
from tkinter import filedialog

import csv_words_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def _symbolic_output_dir(outputDir, inputFilename, inputDir):
    """A folder of this tool's own inside *outputDir*, named for the corpus. outputDir if it fails.

    NOT IO_files_util.make_output_subdirectory: that DELETES an existing folder (shutil.rmtree, and
    without asking when silent=True). The three steps here - BUILD, the distribution, the movement
    map - are meant to be run separately, one after another, into the same place, so a step that
    wiped the folder would throw away what the previous one just produced. Created when absent and
    used as it stands otherwise.
    """
    import os as _os

    stem = ""
    if inputDir:
        stem = _os.path.basename(_os.path.normpath(str(inputDir)))
    elif inputFilename:
        stem = _os.path.splitext(_os.path.basename(str(inputFilename)))[0]
        # a CoNLL table is usually named after the corpus it came from; keep that, not the whole
        # NLP_CoNLL_Stanza_Dir_ prefix chain
        for marker in ("_Dir_", "Dir_"):
            if marker in stem:
                stem = stem.split(marker, 1)[1]
                break
    name = ("symbolic_space_" + stem) if stem else "symbolic_space"
    sub = _os.path.join(outputDir, name)
    try:
        _os.makedirs(sub, exist_ok=True)
    except OSError as e:
        print("Symbolic space: could not create %s (%s); writing to the output directory instead" % (sub, e))
        return outputDir
    return sub


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    do_extract = extract_var.get()
    do_movement = map_var.get()
    do_distribution = distribution_var.get()
    location_col = location_col_var.get()
    attribute_col = attribute_col_var.get()
    sequence_col = sequence_col_var.get()

    filesToOpen = []

    if not do_extract and not do_movement and not do_distribution:
        mb.showwarning(
            title="No analysis selected",
            message="Please tick at least one option:\n\n"
            "  • Extract characters in non-geocodable space… (build)\n"
            "  • map characters moving… (dynamic)\n"
            "  • Distribution of characters… (static)",
        )
        return

    if not inputFilename or not os.path.isfile(inputFilename):
        grabbed = ""
        if do_extract:
            # BUILD reads a CoNLL table. Try to auto-grab the newest CoNLL found for this corpus (e.g. one
            # just produced by the parser), drop it into the input box, and continue this run.
            import CoNLL_util

            conlls = CoNLL_util.find_corpus_CoNLL(
                outputDir, GUI_util.inputFilename.get(), GUI_util.input_main_dir_path.get()
            )
            if conlls and mb.askyesno(
                title="Use this CoNLL for build?",
                message="Found a CoNLL table for your corpus:\n\n"
                + os.path.basename(conlls[0])
                + "\n\nUse it as the build input?",
            ):
                _apply_selected_csv(conlls[0])  # populate the input textbox + enable RUN
                grabbed = conlls[0]
        if grabbed:
            inputFilename = grabbed  # continue this run with the grabbed CoNLL
        elif do_extract:
            import run_script_util

            if mb.askyesno(
                title="No CoNLL input",
                message="The build step needs a CoNLL table of your corpus, and none was found.\n\n"
                "Open the Parsers & annotators GUI now to parse your corpus into a CoNLL table?\n\n"
                "(Then come back and click Run again: this tool will pick up the CoNLL table for you.)",
            ):
                run_script_util.run_script("parsers_annotators_main.py")
            return
        else:
            mb.showwarning(
                title="No input file",
                message="The dynamic / static analyses need a Social-actors csv.\n\nClick Select input "
                "csv. The picker lists the tables the build step produces, or you can Browse to one.",
            )
            return

    if not outputDir:
        mb.showwarning(
            title="No output directory", message="Please select an output files directory (the top I/O row, or Setup)."
        )
        return

    # Everything this tool writes goes in ONE folder of its own. Its seven outputs - the
    # actor-space events table, the cross-tab with its residuals and heatmap, the transitions,
    # the movement chart and the interactive timeline - were written straight into the output
    # directory, where they dissolved among whatever else lives there and could not be found.
    outputDir = _symbolic_output_dir(outputDir, inputFilename, inputDir)

    import pandas as pd

    import GIS_symbolic_util as ss

    # ---- BUILD: extract the actor-in-space table from a CoNLL corpus ---------
    if do_extract:
        events_csv, dropped_pronouns = ss.extract_actor_space_events(inputFilename, outputDir)
        if events_csv:
            filesToOpen.append(events_csv)
            # Pronoun subjects are not characters and are dropped - but never silently: a corpus that
            # tells its story with "he" and "they" can lose most of its events here, and the result
            # would read as a corpus in which very little happens.
            if dropped_pronouns:
                import pandas as _pd

                try:
                    _kept = len(_pd.read_csv(events_csv, encoding="utf-8-sig"))
                except Exception:
                    _kept = 0
                _total = _kept + dropped_pronouns
                mb.showinfo(
                    title="Pronoun actors dropped",
                    message=f"{dropped_pronouns:,} of {_total:,} actor-in-space events ({100.0 * dropped_pronouns / _total if _total else 0:.0f}%) had a pronoun as their "
                    'actor ("he", "they", "which") and were left out. A pronoun is a '
                    "reference to a character, not a character: kept in, they become the "
                    'largest "actors" in every table while naming nobody.\n\n'
                    f"{_kept:,} events were kept.\n\n"
                    "To recover the dropped ones, run coreference resolution on your corpus "
                    "first (Parsers & annotators), then parse the coref-resolved text and "
                    "build from that CoNLL table: the pronouns are replaced by the people "
                    "they stand for, and those events come back with a name on them.",
                )
            # push the BUILD output into the input box (replacing the CoNLL) so the DYNAMIC / STATIC
            # analyses run on the Social-actors table and its columns (space_type, Sentence ID…) populate
            # the Location / Sequence / Attribute dropdowns
            _apply_selected_csv(events_csv)
            inputFilename = events_csv
            # BUILD is a one-shot: untick it so a follow-up RUN does not try to re-BUILD from this
            # (non-CoNLL) Social-actors table
            extract_var.set(0)
        else:
            if dropped_pronouns:
                # the events existed; every one of them was a pronoun
                mb.showwarning(
                    title="Only pronoun actors found",
                    message=f"{dropped_pronouns:,} actor-in-space events were found, and every one of them had a "
                    'pronoun as its actor ("he", "they", "which"), so nothing was '
                    "written.\n\n"
                    "Run coreference resolution on your corpus first (Parsers & "
                    "annotators), parse the resolved text, and build from that CoNLL "
                    "table: the pronouns become the people they stand for.",
                )
            else:
                mb.showwarning(
                    title="No events extracted",
                    message="No social-actor-in-non-geocodable-space events were found.\n\n"
                    "The build step expects a CoNLL table (parse your corpus first via the "
                    "Parsers & annotators or SVO GUI).",
                )
            return

    # the movement / distribution analyses read the assembled actor-location csv;
    # if only BUILD was requested, we are done
    if not do_movement and not do_distribution:
        if filesToOpen and openOutputFiles == 1:
            IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)
        return

    if not location_col:
        # name the column to pick: "needs a Location column" left the reader looking at a dropdown of
        # eight header names with nothing to say which one was meant
        mb.showwarning(
            title="No location column",
            message="The movement / distribution analyses need a Location column, the column "
            "holding the place words.\n\n"
            'Pick it in the "Location column" dropdown.\n\n'
            "In a table produced by the build step above, that column is called "
            "space_noun, and it is selected for you as soon as you choose the file. "
            "In a csv of your own, pick whichever column holds the place names.",
        )
        return

    try:
        try:
            df = csv_words_util.read_csv(inputFilename, encoding="utf-8", engine="python")
        except UnicodeDecodeError:
            df = csv_words_util.read_csv(inputFilename, encoding="ISO-8859-1", engine="python")
    except Exception as e:
        mb.showerror(title="Could not read csv", message=f"Failed to read the input csv:\n{e}")
        return

    if location_col not in df.columns:
        mb.showwarning(title="Column not found", message=f"The location column '{location_col}' is not in the csv.")
        return

    # ---- STATIC: distribution of the attribute across space-types ----------
    if do_distribution:
        if not attribute_col:
            # the one column BUILD cannot supply, so say what to do about it rather than only
            # naming what is missing
            mb.showwarning(
                title="No attribute column",
                message="The Distribution analysis crosses a social attribute against the kind "
                "of space, so it needs a column holding that attribute (gender, race, "
                "class).\n\n"
                "The build step cannot give you this one: it records the actor, not what "
                "the actor is. Add a column to the Social-actors table with the attribute "
                'for each actor, then pick it in the "Attribute column" dropdown.\n\n'
                "For gender, the gender annotator can tag it for you. For race and class "
                "there is no annotator, so code the list of actors once and join it on the "
                "actor column.",
            )
            return
        obs = list(zip(df[attribute_col].astype(str), df[location_col].astype(str)))
        table = ss.attribute_space_crosstab(obs)
        if table.empty:
            mb.showwarning(
                title="No data",
                message="No (attribute, classifiable-location) pairs were found.\n\n"
                "Check the columns, and consider editing "
                "lib/symbolic_space_typology.csv to add your domain’s place words.",
            )
        else:
            stats = ss.crosstab_stats(table)
            base = attribute_col.strip().replace(" ", "_")
            csv_out = os.path.join(outputDir, f"symbolic_space_{base}_x_space.csv")
            ss.save_crosstab_csv(table, csv_out, stats)
            filesToOpen.append(csv_out)
            png = os.path.join(outputDir, f"symbolic_space_{base}_x_space_heatmap.png")
            ss.plot_attribute_space_heatmap(
                table, png, values="residuals", stats=stats, title=f"{attribute_col} × non-geocodable space"
            )
            filesToOpen.append(png)

    # ---- DYNAMIC: movement through space-types (narrative transitions) ------
    if do_movement:
        d = df
        # Order by DOCUMENT first, then by the sequence column. Sentence IDs restart at 1 in every
        # document, so sorting by the sequence alone interleaves a 199-document corpus: sentence 1 of
        # book 1, sentence 1 of book 2, ... which is a chronology of nothing.
        doc_col = next((c for c in ("Document ID", "Document") if c in df.columns), "")
        sort_by = [c for c in (doc_col, sequence_col) if c and c in df.columns]
        if sort_by:
            try:
                d = df.sort_values(sort_by)
            except Exception:
                d = df

        if doc_col and d[doc_col].nunique() > 1:
            # and count transitions WITHIN each document only: the last space of one document
            # followed by the first space of the next is not a movement anybody made
            from collections import Counter

            totals = Counter()
            path = []
            for _, group in d.groupby(doc_col, sort=False):
                p, e = ss.narrative_transitions([str(x) for x in group[location_col].tolist()])
                path.extend(p)
                for a, b, n in e:
                    totals[(a, b)] += n
            edges = [(a, b, n) for (a, b), n in totals.items()]
        else:
            sequence = [str(x) for x in d[location_col].tolist()]
            path, edges = ss.narrative_transitions(sequence)
        if not edges:
            mb.showwarning(
                title="No movement",
                message="No transitions between classifiable spaces were found.\n\n"
                "The dynamic view needs the rows in narrative order (pick a "
                "Sequence column) and place words the typology recognizes.",
            )
        else:
            trans_csv = os.path.join(outputDir, "symbolic_space_transitions.csv")
            pd.DataFrame(edges, columns=["from_space", "to_space", "count"]).to_csv(
                trans_csv, index=False, encoding="utf-8-sig"
            )
            filesToOpen.append(trans_csv)
            png = os.path.join(outputDir, "symbolic_space_movement.png")
            ss.plot_transition_graph(edges, png)
            filesToOpen.append(png)

            # ...and the INTERACTIVE view. The graph above says which kinds of space lead to which,
            # summed over the whole corpus; it cannot say WHEN, or WHO, or that two characters were
            # in the same kind of space at the same point in the story. The timeline can, and it is
            # a timeline rather than a map because a kitchen has no coordinates.
            try:
                timeline = ss.symbolic_movement_timeline(
                    inputFilename, outputDir, location_col=location_col, title=os.path.basename(inputFilename)
                )
                if timeline:
                    filesToOpen.append(timeline)
            except Exception as e:
                print("GIS symbolic: interactive timeline skipped (%s)" % e)

    if not filesToOpen:
        return
    if openOutputFiles == 1:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


# the values of the GUI widgets MUST be read here so they are current at RUN time
GUI_util.run_button.configure(command=run)


# GUI section ______________________________________________________________________________________________________________________________________________________

IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=560,
    GUI_height_full=640,
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,
    increment=2,
)

GUI_label = "Graphical User Interface (GUI) for Symbolic Space: From Text to Narrative-Space Map"
head, scriptName = os.path.split(os.path.basename(__file__))
config_filename = "NLP_default_IO_config.csv"

# input file 3 = csv file; no input dir / secondary dir; output dir on
config_input_output_numeric_options = [3, 0, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

csv_file_var = tk.StringVar()
extract_var = tk.IntVar()
map_var = tk.IntVar()
distribution_var = tk.IntVar()
location_col_var = tk.StringVar()
attribute_col_var = tk.StringVar()
sequence_col_var = tk.StringVar()
extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()


def _enable_run_button(*args):
    # RUN becomes available as soon as an analysis is ticked (BUILD / DYNAMIC / STATIC);
    # run() validates the input file + output dir at click time.
    if extract_var.get() or map_var.get() or distribution_var.get():
        GUI_util.run_button.configure(state="normal")


extract_var.trace_add("write", _enable_run_button)
map_var.trace_add("write", _enable_run_button)
distribution_var.trace_add("write", _enable_run_button)


# ---- INPUT CSV file — smart picker (lists csv files found for the corpus) ---
def _builder_output(path):
    """The picker lists ONLY the tables produced by the Social-actors BUILD step
    (NLP_GIS_symbolic_actor_space_events_*.csv) — the ready actor-in-space input the
    DYNAMIC / STATIC analyses read. Anything else (a CoNLL to BUILD from, or a hand-coded
    csv) is reached with 'Browse for another file'."""
    return "actor_space_events" in os.path.basename(path).lower()


def refresh_run_button():
    # Re-evaluate the RUN button after selecting the csv via the custom button. Config
    # [3,0,0,1] expects a csv FILE and RUN is gated on GUI_util.inputFilename, which the
    # custom button (not the standard IO widget) must populate. Pass missing='' when the
    # output dir is set so activateRunButton validates the live inputFilename and enables RUN.
    out_dir = GUI_util.output_dir_path.get()
    missing = "" if out_dir != "" else "Output files directory\n"
    cfg = GUI_util.config_filename_selected_config.get() or config_filename
    try:
        GUI_util.activateRunButton(cfg, IO_setup_display_brief, scriptName, missing, True)
    except Exception as e:
        print("refresh_run_button: could not re-evaluate RUN button:", e)


def _apply_selected_csv(f):
    """Store the chosen csv and refresh dependent widgets + the RUN button.
    Clearing input_main_dir_path is required — activateRunButton disables RUN when an
    input dir is set but none is expected. csv_file_var's trace refreshes the columns."""
    csv_file_var.set(f)
    GUI_util.inputFilename.set(f)
    GUI_util.input_main_dir_path.set("")
    refresh_columns()
    refresh_run_button()


def select_csv_file():
    import CoNLL_util

    # list ONLY the Social-actors BUILD output tables found for this corpus, newest-first
    matches = CoNLL_util.find_corpus_csv(
        GUI_util.output_dir_path.get(),
        GUI_util.inputFilename.get(),
        GUI_util.input_main_dir_path.get(),
        path_filter=_builder_output,
    )
    if not matches:
        mb.showinfo(
            title="No Social-actors table yet",
            message="No Social-actors table (NLP_GIS_symbolic_actor_space_events_*.csv) was found for "
            "this corpus.\n\nProduce one with the build step: tick 'Extract characters in "
            "non-geocodable space (build)', select a CoNLL table of your corpus, and Run. Then this "
            "picker will list it.\n\nOr browse now for a table you already have.",
        )
        f = filedialog.askopenfilename(
            title="Select input csv file", filetypes=[("csv files", "*.csv"), ("All files", "*.*")]
        )
        if f:
            _apply_selected_csv(f)
        return
    chosen = IO_files_util.select_path_from_list(
        window,
        matches,
        "Select a Social-actors table produced by the BUILD step, or browse for another file:",
        title="Available Social-actors tables",
    )
    if chosen is None:
        return
    if chosen == "__BROWSE__":
        f = filedialog.askopenfilename(
            title="Select input csv file", filetypes=[("csv files", "*.csv"), ("All files", "*.*")]
        )
    else:
        f = chosen
    if f:
        _apply_selected_csv(f)


P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("GIS_symbolic", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


input_row = theme.row_frame(P)
csv_file_button = pack(theme.button(input_row, "Select input csv file", select_csv_file), 10)
csv_file = pack(theme.file_field(input_row, csv_file_var), 0)
csv_file.config(state="disabled")
place_row(input_row, "input_csv")

OTHER_TOOLS = GUI_IO_util.other_tools(
    "GIS_main.py",
    "SVO_main.py",
    "NER_main.py",
    "semantic_analysis_main.py",
    "narrative_analysis_ALL_main.py",
)


def open_GUI(*args):
    import run_script_util

    script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
    if script:
        run_script_util.run_script(script)


extra_GUIs_var.set(0)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info=GUI_IO_util.help_text("GIS_symbolic", "other_tools"),
)
extra_GUIs_menu_var.trace_add("write", open_GUI)

TICKS = (
    ("build", "Extract characters in non-geocodable space from a corpus (build)", extract_var),
    ("dynamic", "Map characters moving in time and non-geocodable space (dynamic)", map_var),
    ("static", "Distribution of characters across non-geocodable space (static)", distribution_var),
)
for _key, _text, _var in TICKS:
    _var.set(0)
    place_row(theme.checkbox(P, _text, _var), _key)


# ---- Column pickers (filled from the selected csv's headers), each shown with the views that read it
def column_row(key, text, col_var, optional=False):
    row = theme.row_frame(P)
    pack(theme.label(row, text), 10)

    def pick(value):
        if value == "None":
            col_var.set("")

    menu = pack(theme.menu_button(row, [], col_var, command=pick, placeholder="None" if optional else "Choose"), 0)
    setattr(menu, "optional", optional)  # noqa: B010
    place_row(row, key, GUI_IO_util.labels_x_indented_coordinate)
    return row, menu


location_row, location_col_menu = column_row("location", "Location column", location_col_var)
sequence_row, sequence_col_menu = column_row("sequence", "Sequence column", sequence_col_var, optional=True)
attribute_row, attribute_col_menu = column_row("attribute", "Attribute column", attribute_col_var)
GUI_IO_util.show_when(lambda: map_var.get() or distribution_var.get(), [map_var, distribution_var], location_row)
GUI_IO_util.show_when(map_var.get, [map_var], sequence_row)
GUI_IO_util.show_when(distribution_var.get, [distribution_var], attribute_row)


def refresh_columns(*args):
    """Repopulate the three column dropdowns from the selected CSV's headers."""
    cols = []
    path = csv_file_var.get()
    if path and os.path.isfile(path):
        try:
            try:
                cols = list(csv_words_util.read_csv(path, nrows=0, encoding="utf-8", engine="python").columns)
            except UnicodeDecodeError:
                cols = list(csv_words_util.read_csv(path, nrows=0, encoding="ISO-8859-1", engine="python").columns)
        except Exception:
            cols = []
    # Pre-select the columns the BUILD step writes. Its output is the ordinary input here, and its
    # column names never vary, so making the user pick 'space_noun' out of a list of eight - and
    # warning them when they do not - was a question with one answer.
    lower = {str(c).strip().lower(): c for c in cols}
    preselect = {
        id(location_col_var): lower.get("space_noun") or lower.get("location"),
        id(sequence_col_var): lower.get("sentence id") or lower.get("sentence_id"),
        # BUILD now derives WHAT KIND of person each actor is (actor_type), so STATIC has an
        # attribute to cross against space without anybody coding a corpus by hand. A gender /
        # race / class column of your own, if you add one, is picked here instead.
        id(attribute_col_var): lower.get("actor_type"),
    }
    for col_var, menu in (
        (location_col_var, location_col_menu),
        (attribute_col_var, attribute_col_menu),
        (sequence_col_var, sequence_col_menu),
    ):
        menu.set_values((["None", None] if getattr(menu, "optional", False) else []) + [str(c) for c in cols])
        col_var.set(preselect.get(id(col_var)) or "")
        menu.configure(state="normal" if cols else "disabled")


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start: the popups run() gave after RUN."""
    if not (extract_var.get() or map_var.get() or distribution_var.get()):
        return "Tick an option"
    if extract_var.get():  # the columns come from the table BUILD writes, and RUN finds a CoNLL table itself
        return ""
    if not csv_file_var.get():
        return "Choose a Social-actors csv"
    if not location_col_var.get():
        return "Choose the location column"
    if distribution_var.get() and not attribute_col_var.get():
        return "Choose the attribute column"
    return ""


GUI_util.run_requirement = run_reason

csv_file_var.trace_add("write", refresh_columns)

# Receive a csv pushed from a producer GUI (e.g. the SVO extractor), like the CoNLL analyzer.
if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]) and sys.argv[1].lower().endswith(".csv"):
    _apply_selected_csv(sys.argv[1])


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Narrative / non-geocodable symbolic space": "TIPS_NLP_GIS Narrative non-geocodable symbolic space.pdf",
    "GIS (Geographic Information System): Mapping Locations": "TIPS_NLP_GIS (Geographic Information System).pdf",
    "Extracting locations: NER (Named Entity Recognition)": "TIPS_NLP_NER tags across packages.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Geocoding": "TIPS_NLP_GIS_Geocoding.pdf",
    "utf-8 encoding": "TIPS_NLP_Text encoding (utf-8).pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
}
TIPS_options = (
    "Narrative / non-geocodable symbolic space",
    "GIS (Geographic Information System): Mapping Locations",
    "Extracting locations: NER (Named Entity Recognition)",
    "Statistical measures",
    "Geocoding",
    "utf-8 encoding",
    "csv files - Problems & solutions",
)


readMe_message = GUI_IO_util.help_text("read_me", "GIS_symbolic")
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
# the file fields have their own ↗ (1.6.58)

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


def clear_selections():
    """Reset this GUI to a fresh state: clear the input csv, the analysis checkboxes,
    the column dropdowns, and disable RUN. The shared bottom dropdowns are reset by
    GUI_util.clear(), which bind_escape_reset chains after this."""
    csv_file_var.set("")  # trace -> refresh_columns() empties the column menus
    GUI_util.inputFilename.set("")
    extra_GUIs_menu_var.set("")
    extra_GUIs_var.set(0)
    map_var.set(0)
    distribution_var.set(0)
    location_col_var.set("")
    attribute_col_var.set("")
    sequence_col_var.set("")
    GUI_util.run_button.configure(state="disabled")


GUI_util.bind_escape_reset(GUI_util.window, clear_selections)

GUI_util.window.mainloop()
