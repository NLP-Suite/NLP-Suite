# Roberto Franzosi September 2020

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "Stanford_CoreNLP_NER_extractor", ["os", "pandas", "tkinter"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import config_util
import csv_words_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import NER_packages_util
import run_script_util

# location NER tags across all schemes (CoreNLP, OntoNotes, CoNLL); BIOES prefixes are stripped before testing
_LOCATION_TAGS = ("GPE", "LOC", "LOCATION", "CITY", "STATE_OR_PROVINCE", "COUNTRY")


def _find_main_NER_csv(files):
    # pick the main NER data csv from the produced files (skip charts/freq/timeline/geocoded files)
    import os as _os

    for f in files:
        if not isinstance(f, str) or not f.lower().endswith(".csv"):
            continue
        b = _os.path.basename(f).lower()
        if "ner" in b and not any(
            x in b for x in ("freq", "chart", "hyperlink", "timeline", "summary", "tracking", "not-found", "geo-")
        ):
            return f
    return ""


def _count_location_entities(ner_csv):
    # count location entities in an NER output csv (entity heads when a Multi-Word Expression column exists)

    try:
        df = csv_words_util.read_csv(ner_csv, encoding="utf-8", on_bad_lines="skip")
    except Exception:
        return 0
    if "NER" not in df.columns:
        return 0
    loc_mask = df["NER"].astype(str).apply(lambda t: str(t).split("-")[-1] in _LOCATION_TAGS)
    sub = df[loc_mask]
    if "Multi-Word Expression" in df.columns and len(sub) > 0:
        mwe = sub["Multi-Word Expression"].astype(str)
        heads = sub[(mwe.str.strip() != "") & (mwe.str.lower() != "nan") & (mwe != "O")]
        if len(heads) > 0:
            return len(heads)
    return len(sub)


# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import NER_entity_timeline_util
    import spaCy_util
    import Stanford_CoreNLP_util
    import Stanza_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    config_filename = globals()["config_filename"]
    # "All packages" in the menu is "*" here, as the menu showed it until 1.6.58
    NER_package = "*" if NER_packages_var.get() == NER_packages_util.ALL_LABEL else NER_packages_var.get()
    timeline_only = NER_package == TIMELINE_ONLY
    NER_entity_timeline = NER_entity_timeline_var.get() or timeline_only
    # GLiNER chosen on its own: the user's own entity types ("*" asks for the tags only)
    own_types = NER_own_types_var.get().strip() if "GLiNER" in NER_package else ""
    # the tags ticked (all the package's with none ticked); none with GLiNER's "Only these"
    tags = "" if own_types and NER_own_only_var.get() else NER_entry_var.get()
    tags_ticked = bool(ticked_tags[scheme()])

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
    language_var = language
    language_list = [language]

    # get the date options from filename
    filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = (
        config_util.get_date_options(config_filename, config_input_output_numeric_options)
    )
    extract_date_from_text_var = 0

    if package_display_area_value == "":
        mb.showwarning(
            title="No setup for NLP package and language",
            message="The default NLP package and language has not been setup.\n\nPlease, use the Setup dropdown menu at the bottom of this GUI, select 'Setup NLP package (parsers & annotators) and corpus language' and try again.",
        )
        return

    if tags.strip() == "" and not NER_entity_timeline and not own_types:
        mb.showwarning(
            title="No options selected",
            message="No options have been selected.\n\nPlease, select an option and try again.",
        )
        return

    skip_NER_extraction = timeline_only

    # "*" runs every package, GLiNER included; for another language it skips the English-only ones (1.6.57)
    run_packages, skipped_packages = NER_packages_util.packages_to_run(NER_package, language)
    if not skip_NER_extraction and skipped_packages:
        mb.showinfo(
            title="English-only packages skipped",
            message=" and ".join(skipped_packages)
            + " work on English texts only, and your corpus language is "
            + language
            + ": running all packages, the NLP Suite runs the others ("
            + ", ".join(run_packages)
            + ").",
        )

    # BERT -------------------------------------------------------------------------

    if not skip_NER_extraction and "BERT" in run_packages:
        if language != "English":
            mb.showwarning(
                title="Warning",
                message="NER in BERT is only available for the English language. Your currently selected language is "
                + language
                + "."
                "\n\nYou can change the selected language using the Setup dropdown menu at the bottom of this GUI, select 'Setup NLP package (parsers & annotators) and corpus language' to open the GUI where you can change the language option.",
            )
            return
        import BERT_util

        # '*' (run all) extracts every tag; an explicit BERT run honors the user's tag selection
        if "*" in NER_package:
            NER_selection = ", ".join(BERT_util.NER_dict["NERs"])
        else:
            NER_selection = tags
        outputFiles = BERT_util.NER_tags_BERT(
            window,
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            "",
            chartPackage,
            dataTransformation,
            NERs=NER_selection,
        )
        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # GLiNER (zero-shot) -------------------------------------------------------------------------

    if not skip_NER_extraction and "GLiNER" in run_packages:
        if language != "English":
            mb.showwarning(
                title="Warning",
                message="NER with GLiNER is only available for the English language. Your currently selected language is "
                + language
                + ".\n\nYou can change the language with the Setup dropdown menu at the bottom of this GUI.",
            )
            return
        import GLiNER_util

        outputFiles = GLiNER_util.NER_tags_GLiNER(
            window,
            inputFilename,
            inputDir,
            outputDir,
            config_filename,
            chartPackage,
            dataTransformation,
            # '*' (run all) asks for every tag, as for BERT; GLiNER on its own, for the user's selection
            NERs=", ".join(GLiNER_util.PROMPTS) if "*" in NER_package else tags,
            own=own_types,
        )
        if outputFiles:
            filesToOpen.extend(outputFiles)

    # spaCy -------------------------------------------------------------------------

    if not skip_NER_extraction and "spaCy" in run_packages:
        document_length_var = 1
        limit_sentence_length_var = 1000
        # '*' (run all) extracts every tag; an explicit spaCy run honors the user's tag selection
        if "*" in NER_package:
            NER_selection = ", ".join(spaCy_util.NER_dict)
        else:
            NER_selection = tags
        outputFiles = spaCy_util.spaCy_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            ["NER"],
            False,
            language,
            memory_var,
            document_length_var,
            limit_sentence_length_var,
            NERs=NER_selection,
            filename_embeds_date_var=filename_embeds_date_var,
            date_format=date_format_var,
            items_separator_var=items_separator_var,
            date_position_var=date_position_var,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # Stanford CoreNLP -------------------------------------------------------------------------

    if not skip_NER_extraction and "CoreNLP" in run_packages:
        NER_list = tags
        outputFiles = Stanford_CoreNLP_util.CoreNLP_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            "NER",
            language=language_var,
            NERs=NER_list,
            DoCleanXML=False,
            export_json_var=export_json_var,
            memory_var=memory_var,
            document_length=document_length_var,
            sentence_length=limit_sentence_length_var,
            extract_date_from_text_var=extract_date_from_text_var,
            filename_embeds_date_var=filename_embeds_date_var,
            date_format=date_format_var,
            items_separator_var=items_separator_var,
            date_position_var=date_position_var,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # Stanza -------------------------------------------------------------------------

    if not skip_NER_extraction and "Stanza" in run_packages:
        document_length_var = 1
        limit_sentence_length_var = 1000

        # '*' (run all) extracts every tag, as does a Stanza run with no tag ticked: its language's own tags, where the
        # OntoNotes list kept a corpus not in English from finding any; an explicit Stanza run honors the ticks
        if "*" in NER_package or not tags_ticked:
            NER_selection = ", ".join(get_NER_list("Stanza", language))
        else:
            NER_selection = tags

        outputFiles = Stanza_util.Stanza_annotate(
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            "NER",
            False,
            language_list,
            memory_var,
            document_length_var,
            limit_sentence_length_var,
            filename_embeds_date_var=filename_embeds_date_var,
            NERs=NER_selection,
            date_format=date_format_var,
            items_separator_var=items_separator_var,
            date_position_var=date_position_var,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # NER Entity Timeline (Stanza) -------------------------------------------------------------------------

    if NER_entity_timeline:
        if not timeline_only and "Stanza" not in NER_package and NER_package != "*":
            mb.showwarning(
                title="NER Entity Timeline",
                message="The NER Entity Timeline always uses Stanza as its NER engine, regardless of the NER package selected above ("
                + NER_package
                + ").\n\nThe NER extraction selected above will still run with "
                + NER_package
                + ".",
            )
        outputFiles = NER_entity_timeline_util.main(
            GUI_util.inputFilename.get(),
            GUI_util.input_main_dir_path.get(),
            GUI_util.output_dir_path.get(),
            chartPackage,
            dataTransformation,
        )
        if outputFiles is not None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # Offer to geocode & map extracted locations -------------------------------------------------
    if not skip_NER_extraction:
        ner_csv = _find_main_NER_csv(filesToOpen)
        nLocations = _count_location_entities(ner_csv) if ner_csv else 0
        if nLocations > 0:
            if mb.askyesno(
                "Map extracted locations?",
                str(nLocations) + " location entities were extracted.\n\n"
                "Would you like to geocode and map them now (Google Earth Pro + folium pin/heat maps)?\n\n"
                "Note: geocoding contacts an online service for each location, so this can take some time "
                "(especially with Nominatim, which is rate-limited to about 1 request per second).\n\n"
                "For many more mapping options - choice of geocoder (Nominatim/Google), folium pin & heat maps, "
                "proportional-circle maps, QGIS, Tableau, TimeMapper, date-based animation, custom icons and "
                "labels - use the dedicated GIS GUI (GIS_main), which can take this NER output as its input.",
            ):
                import GIS_pipeline_util

                # place GIS output inside the NER folder, in a 'GIS' subfolder (like SVO),
                # so only one output folder is opened. Resolve ner_csv to an absolute path first
                # so the GIS subfolder (and the KML path GEP receives) is absolute, not relative
                # to the process cwd.
                ner_csv = os.path.abspath(ner_csv)
                gis_subdir = IO_files_util.make_output_subdirectory(
                    "", "", os.path.dirname(ner_csv), label="GIS", silent=True
                )
                # GIS_pipeline requires a 'Location' column; the raw NER csv has 'Form'/'Word' and
                # BIOES tags. Normalize it (Form->Location, tag normalization, multi-word merge) first.
                prepared_csv = os.path.join(gis_subdir, os.path.basename(ner_csv))
                prepared_csv = GIS_pipeline_util.normalize_NER_csv_for_GIS(
                    ner_csv,
                    prepared_csv,
                    filename_embeds_date_var=filename_embeds_date_var,
                    date_format=date_format_var,
                    items_separator=items_separator_var,
                    date_position=date_position_var,
                )
                if prepared_csv == "":
                    mb.showinfo(
                        "No mappable locations",
                        "No mappable location entities were found in the NER output, so no map was produced.",
                    )
                    gis_out = None
                else:
                    # auto-pick the geocoder silently: Google only if a key is already configured,
                    # otherwise Nominatim (no "enter API key" nag for users without a Google key)
                    geocoder = (
                        "Google"
                        if GIS_pipeline_util.has_google_api_key("Google-geocode-API_config.csv")
                        else "Nominatim"
                    )
                    date_present = bool(filename_embeds_date_var)
                    gis_out = GIS_pipeline_util.GIS_pipeline(
                        GUI_util.window,
                        config_filename,
                        prepared_csv,
                        inputDir,
                        gis_subdir,
                        geocoder,
                        "Google Earth Pro & Google Maps & Python folium pin map & heatmap",
                        chartPackage,
                        dataTransformation,
                        date_present,
                        "",
                        "",
                        False,
                        "Location",
                        "utf-8",
                        0,
                        1,
                        [""],
                        [""],
                        ["Pushpins"],
                        ["red"],
                        [0],
                        ["1"],
                        [0],
                        [""],
                        [1],
                        [1],
                    )
                if gis_out is not None:
                    if isinstance(gis_out, str):
                        gis_out = [gis_out]
                    # the user explicitly chose to map -> open the maps NOW, regardless of the
                    # 'open output files' checkbox; let non-map GIS files go through normal handling
                    for f in gis_out:
                        if not isinstance(f, str):
                            continue
                        is_map = f.endswith(".kml") or (f.endswith(".html") and "Folium" in f)
                        if is_map and os.path.isfile(f):
                            if f.endswith(".kml"):
                                IO_files_util.open_kmlFile(GUI_util.window, f)
                            else:
                                try:
                                    IO_files_util.openFile(GUI_util.window, f)
                                except Exception:
                                    pass
                        else:
                            filesToOpen.append(f)

    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)

    # the tags chosen stay for the next run: emptying them after an "All packages" run stopped the next one with
    # "No options have been selected"


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=390,  # height at brief display
    GUI_height_full=460,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Named Entity Recognition (NER)"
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
config_input_output_numeric_options = [2, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
inputFilename = GUI_util.inputFilename

input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

encoding_var = tk.StringVar()
NER_entry_var = tk.StringVar()  # the tags run() extracts, comma-separated: kept from the ticks by tags_chosen()

GUI = ""


# the file checker was a full-width button above the options (batch 3 review question 3, as in Parsers & annotators)
OTHER_TOOLS = GUI_IO_util.other_tools(
    "file_checker_converter_cleaner_main.py",
)
other_tool_var = tk.StringVar()
other_tool_flag = tk.IntVar()


def open_other_tool(*_):
    script = OTHER_TOOLS.get(other_tool_var.get())
    if script:
        run_script_util.run_script(script)


other_tool_var.trace_add("write", open_other_tool)
_, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    other_tool_var,
    other_tool_flag,
    text_info="Open another tool of the NLP Suite: file checking & cleaning before you extract entities (utf-8 "
    "encoding, non-ASCII apostrophes and quotes, % signs and very long sentences, which can break Stanford CoreNLP). "
    "It opens at once, without Run.",
)

# the timeline alone was Reset with no tag added and the timeline ticked; with no tick meaning all tags, it is an
# entry of the package menu (batch 3 review question 1)
TIMELINE_ONLY = "Entity timeline only (Stanza)"
NER_PACKAGES = [
    NER_packages_util.ALL_LABEL,
    "BERT (English language model)",
    "GLiNER (zero-shot, English)",
    "spaCy",
    "Stanford CoreNLP",
    "Stanza",
    TIMELINE_ONLY,
]
package_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(package_row, "NER package").pack(side="left", padx=(0, 10))
NER_packages_var = tk.StringVar()
NER_packages_var.set("BERT (English language model)")
NER_packages_menu = theme.menu_button(package_row, NER_PACKAGES, NER_packages_var)
NER_packages_menu.pack(side="left", padx=(0, 12))
package_note = theme.label(package_row, "", muted=True, size=12)  # "English only" for BERT and GLiNER
package_note.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    package_row,
    row_help=GUI_IO_util.help_text("NER", "package_row"),
)

# the tags as a menu of ticks (1.6.58), in place of a menu, +, Reset and a greyed list of the tags added: one menu
# per tag scheme, the package's shown. Nothing ticked extracts all the package's tags, the old default
tags_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(tags_row, "NER tags").pack(side="left", padx=(0, 10))
ticked_tags = {"CoreNLP": [], "OntoNotes": []}


def scheme():
    return "CoreNLP" if "CoreNLP" in NER_packages_var.get() else "OntoNotes"


def tags_chosen(*_):
    NER_entry_var.set(NER_packages_util.tag_selection(ticked_tags[scheme()], NER_packages_var.get()))


tag_menus = {
    "CoreNLP": theme.tick_menu(
        tags_row, list(NER_packages_util.CORENLP_TAGS), ticked_tags["CoreNLP"], command=tags_chosen, empty="All tags"
    ),
    "OntoNotes": theme.tick_menu(
        tags_row,
        list(NER_packages_util.ONTONOTES_TAGS),
        ticked_tags["OntoNotes"],
        command=tags_chosen,
        empty="All tags",
    ),
}
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    tags_row,
    row_help=GUI_IO_util.help_text("NER", "tags_row"),
)

# GLiNER finds any type of entity named in plain words (1.6.57): the user's own types, beside the tags ticked above
own_types_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(own_types_row, "Own entity types").pack(side="left", padx=(0, 10))
NER_own_types_var = tk.StringVar()
NER_own_types_entry = theme.text_field(own_types_row, NER_own_types_var, GUI_IO_util.widget_width_short)
NER_own_types_entry.pack(side="left", padx=(0, 16))
# searching only one's own types was Reset with nothing added after it; with no tick meaning all tags, it is a tick
NER_own_only_var = tk.IntVar()
theme.checkbox(own_types_row, "Only these", NER_own_only_var).pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    own_types_row,
    row_help=GUI_IO_util.help_text("NER", "own_types_row"),
)

NER_entity_timeline_var = tk.IntVar()
NER_entity_timeline_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "NER entity timeline (when people, places and organizations appear across the narrative, with Stanza)",
    NER_entity_timeline_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    NER_entity_timeline_checkbox,
    row_help=GUI_IO_util.help_text("NER", "NER_entity_timeline_checkbox"),
)


def clear(e):
    NER_entity_timeline_var.set(0)
    NER_own_types_var.set("")
    NER_own_only_var.set(0)
    NER_packages_var.set("BERT (English language model)")
    for chosen in ticked_tags.values():
        chosen.clear()
    for menu in tag_menus.values():
        theme.tick_refresh(menu)
    tags_chosen()
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def get_NER_list(package, language):
    import Stanza_util

    NER_list = []
    if "Stanza" in package:
        import constants_util

        for short, long in constants_util.languages:
            if long == language:
                break
        try:
            NER_list = Stanza_util.NER_dict[short]
        except Exception:
            # check that NER is available first
            if Stanza_util.check_Stanza_annotator_availability(["NER"], short, long, silent=False):
                # then check for specific NER tags for the selected language
                import IO_user_interface_util

                IO_user_interface_util.timed_alert(
                    GUI_util.window,
                    4000,
                    "Warning",
                    "There are no ad-hoc NER tags for the "
                    + language
                    + " language in Stanza.\n\nPlease, check NER output for "
                    + language
                    + "-specific NER tags.",
                )
    return NER_list


def corpus_language():
    try:
        return config_util.read_NLP_package_language_config()[4]
    except Exception:  # noqa: BLE001 (an unreadable setting: RUN says so)
        return ""


def language_fit(_event=None):
    """Grey BERT and GLiNER, English models, for a corpus in another language, and say so beside the menu; asked
    again when the window gets the focus back, as after the Parser and language setup closes (batch 2 review
    question 7, as Word2Vec's BERT)."""
    language = corpus_language()
    english_only = bool(language) and language != "English"
    try:
        for i in (1, 2):  # BERT, GLiNER
            NER_packages_menu.menu.entryconfigure(i, state="disabled" if english_only else "normal")
        package_note.configure(text="BERT and GLiNER: English only" if english_only else "")
    except tk.TclError:
        return  # the window was closed
    if english_only and any(p in NER_packages_var.get() for p in NER_packages_util.ENGLISH_ONLY):
        NER_packages_var.set("Stanza")


NER_packages_var.trace_add("write", tags_chosen)
window.bind("<FocusIn>", language_fit, add="+")
tags_chosen()

# only what applies shows (1.6.58): the package's tag scheme (all packages run every tag), GLiNER's own types
GUI_IO_util.show_when(
    lambda: NER_packages_var.get() not in (NER_packages_util.ALL_LABEL, TIMELINE_ONLY), [NER_packages_var], tags_row
)
GUI_IO_util.show_when(lambda: NER_packages_var.get() != TIMELINE_ONLY, [NER_packages_var], NER_entity_timeline_checkbox)


def show_scheme_menu(*_):
    """The tags menu of the package's scheme, in the tags row (show_when shows whole rows, not a widget in one)."""
    for name, menu in tag_menus.items():
        if name == scheme():
            if not menu.winfo_manager():
                menu.pack(side="left")
        else:
            menu.pack_forget()


NER_packages_var.trace_add("write", show_scheme_menu)
show_scheme_menu()
GUI_IO_util.show_when(lambda: "GLiNER" in NER_packages_var.get(), [NER_packages_var], own_types_row)


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start."""
    if NER_own_only_var.get() and "GLiNER" in NER_packages_var.get() and not NER_own_types_var.get().strip():
        return "Type your entity types"
    return ""


GUI_util.run_requirement = run_reason

videos_lookup = {"NER extractor": "https://www.youtube.com/watch?v=QyvzjYp5D6s"}
videos_options = "NER extractor"

TIPS_lookup = {
    "Stanford CoreNLP (parser, languages, speed and accuracy, memory)": "TIPS_NLP_Stanford CoreNLP.pdf",
    "CoreNLP NER (Named Entity Recognition)": "TIPS_NLP_NER tags across packages.pdf",
    "NER with GLiNER": "TIPS_NLP_NER GLiNER.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
}
TIPS_options = (
    "CoreNLP NER (Named Entity Recognition)",
    "NER with GLiNER",
    "csv files - Problems & solutions",
    "Statistical measures",
    "Stanford CoreNLP (parser, languages, speed and accuracy, memory)",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "NER")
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

# reminders are based on the script name
# reminders_util.checkReminder(scriptName, reminders_util.NER_frequencies,
#                              reminders_util.message_NER_frequencies, True)

language_fit()

GUI_util.window.mainloop()
