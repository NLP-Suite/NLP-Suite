# Written by Roberto Franzosi May, September 2020
# Written by Roberto Franzosi September 2021

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(GUI_util.window, "GIS", ["os", "tkinter", "pandas", "subprocess"])
    == False
):
    sys.exit(0)

import os
import tkinter.messagebox as mb

import tkinter as tk
from tkinter import ttk

import config_util  # used for Google API
import CoNLL_util
import constants_util
import GIS_file_check_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_csv_util
import IO_files_util
import reminders_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import GIS_pipeline_util
    import Stanford_CoreNLP_util
    import BERT_util
    import spaCy_util
    import Stanza_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    csv_file = csv_file_var.get()
    NER_extractor = NER_extractor_var.get()
    NER_package = NER_package_var.get()
    location_menu = location_menu_var.get()
    geocoder = geocoder_var.get()
    geocode_locations = geocode_locations_var.get()
    country_bias_var = globals()["country_bias_var"].get()
    area_var = globals()["area_var"].get()
    restrict_var = globals()["restrict_var"].get()
    map_locations = map_locations_var.get()
    GIS_package_var = globals()["GIS_package_var"].get()
    Google_Earth_OpenGUI = globals()["Google_Earth_OpenGUI"].get()
    map_characters = map_characters_var.get()

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []
    locationColumnName = ""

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

    # get the date options from filename
    filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = (
        config_util.get_date_options(config_filename, config_input_output_numeric_options)
    )
    extract_date_from_text_var = 0

    # get last two characters for ISO country code
    country_bias = country_bias_var[-2:]

    box_tuple = ""
    if "e.g.," not in area_var:
        if (area_var.count("(") + area_var.count(")") != 4) or (area_var.count(",") != 3):
            mb.showwarning(
                "Warning",
                "The area variable is not set correctly. The expected value should be something like this: (34.98527, -85.59790), (30.770444, -81.521974)\n\nThe two sets of values refer to the upper left-hand and lower right-hand corner latitude and longitude coordinates of the area to wich you wish to restrict geocoding.\n\nPlease, enter the correct value and try again.",
            )
            area_var.set("(34.98527, -85.59790), (30.770444, -81.521974)")
            return
        box_tuple = area_var

    # Save GIS settings to the input directory so other GUIs (analyzer, SQL)
    # can pick them up automatically when geocoding from that database.
    _save_dir = inputDir if inputDir else (os.path.dirname(inputFilename) if inputFilename else "")
    if _save_dir and os.path.isdir(_save_dir):
        GIS_pipeline_util.save_GIS_settings(
            _save_dir,
            country_bias=country_bias_var,
            area=area_var if "e.g.," not in area_var else "",
            restrict=bool(restrict_var),
        )

    # The GIS output subdirectory, made ONCE per run. make_output_subdirectory DELETES the directory if
    # it already exists (shutil.rmtree) and makes it again empty, so the second call for the same label
    # wiped whatever the first option had just written -- the character-movement CSVs were written,
    # destroyed by the GIS options that ran after them, and then handed to Excel to open, which is the
    # "Sorry, we couldn't find ..." box.
    outputDir_GIS = ""

    if map_characters:
        outputDir_mc = IO_files_util.make_output_subdirectory(
            inputFilename, inputDir, outputDir, label="GIS", silent=True
        )
        outputDir_GIS = outputDir_mc
        if outputDir_mc == "":
            return
        import charts_util
        import NER_location_tracking_util

        trackingFiles = NER_location_tracking_util.main(inputFilename, inputDir, outputDir_mc)
        if trackingFiles:
            csv_files = [f for f in trackingFiles if f.endswith(".csv")]
            if csv_files:
                # ordered by Sentence ID and filterable by document: the checkbox promises movement in
                # TIME and space, and with no sequence column the animation plays in CSV row order,
                # which is a chronology of nothing. The Corpus Profiler always passed these two.
                mapFiles = charts_util.animated_migration_map(
                    csv_files[0], outputDir_mc, "Entity", "Location", sequence_col="Sentence ID", doc_col="Document"
                )
                if mapFiles:
                    filesToOpen.extend(mapFiles if isinstance(mapFiles, list) else [mapFiles])
            filesToOpen.extend(trackingFiles)
            if openOutputFiles:
                IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir_mc, scriptName)
        else:
            mb.showwarning(
                "No results",
                "No person-location pairs were found in the input text.\n\nThe animated character movement map requires text that mentions both people and places.",
            )
        if NER_extractor == False and geocode_locations == False and map_locations == False:
            return

    if NER_extractor == False and geocode_locations == False and GIS_package_var == "":
        mb.showwarning("Warning", "No options have been selected.\n\nPlease, select an option to run and try again.")
        return

    if display_csv_file_options() == True:
        return
    if display_txt_file_options() == True:
        return

    if csv_file != "":
        result = mb.askokcancel(
            "GIS pipeline input file",
            "This is a reminder that you are running the GIS pipeline with the csv input file\n\n"
            + csv_file
            + "\n\nand the GIS package "
            + GIS_package_var
            + "\n\nPress Cancel then Esc to clear the csv file widget if you want to run the GIS pipeline from your input txt file(s) (you can select a different mapping software using the dropdown menu) and try again.",
            default="ok",
        )  # silent/unattended mode proceeds
        if result == False:
            return
        inputFilename = csv_file

    # geocoder = 'Nominatim'
    geoName = "geo-" + str(geocoder[:3])
    kmloutputFilename = ""
    # locationColumnName = 'Location'
    # locationColumnName = location_menu_var #.get()
    if geocode_locations == True:
        geocodedLocationsoutputFilename = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputDir, ".csv", "GIS", geoName, locationColumnName, "", "", False, True
        )
        locationsNotFoundoutputFilename = IO_files_util.generate_output_file_name(
            inputFilename, inputDir, outputDir, ".csv", "GIS", geoName, "Not-Found", locationColumnName, "", False, True
        )

        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_geocoder, reminders_util.message_geocoder, True
        )

        locationFiles = []

    # START PROCESSING ---------------------------------------------------------------------------------------------------

    # ----------------------------------------------------------------------------------------------------------------------------------------------
    # NER extraction via CoreNLP, Stanza, or spaCy

    # create a subdirectory of the output directory -- REUSING the one the character-movement option
    # already made, because making it again deletes it and everything written into it
    if outputDir_GIS:
        outputDir = outputDir_GIS
    else:
        outputDir = IO_files_util.make_output_subdirectory(inputFilename, inputDir, outputDir, label="GIS", silent=True)
    if outputDir == "":
        return

    # checking for txt: NER=='LOCATION', provide a csv output with column: [Locations]
    if NER_extractor and csv_file == "":
        if "BERT" in NER_package:
            # --- BERT NER extraction (highest accuracy, slowest) ---
            locationFiles = BERT_util.NER_tags_BERT(
                GUI_util.window,
                inputFilename,
                inputDir,
                outputDir,
                config_filename,
                "",
                chartPackage,
                dataTransformation,
            )
        elif "Stanza" in NER_package:
            # --- Stanza NER extraction ---
            locationFiles = Stanza_util.Stanza_annotate(
                config_filename,
                inputFilename,
                inputDir,
                outputDir,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "NER",
                False,
                [language_var],
                memory_var,
                90000,
                1000,
                filename_embeds_date_var=filename_embeds_date_var,
                date_format=date_format_var,
                items_separator_var=items_separator_var,
                date_position_var=date_position_var,
            )
        elif "spaCy" in NER_package:
            # --- spaCy NER extraction ---
            locationFiles = spaCy_util.spaCy_annotate(
                config_filename,
                inputFilename,
                inputDir,
                outputDir,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                ["NER"],
                False,
                language_var,
                memory_var,
                90000,
                1000,
                filename_embeds_date_var=filename_embeds_date_var,
                date_format=date_format_var,
                items_separator_var=items_separator_var,
                date_position_var=date_position_var,
            )
        else:
            # --- Stanford CoreNLP NER extraction (default) ---
            NERs = ["COUNTRY", "STATE_OR_PROVINCE", "CITY", "LOCATION"]
            locationFiles = Stanford_CoreNLP_util.CoreNLP_annotate(
                config_filename,
                inputFilename,
                inputDir,
                outputDir,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "NER",
                False,
                language_var,
                export_json_var,
                memory_var,
                NERs=NERs,
                extract_date_from_text_var=0,
                filename_embeds_date_var=filename_embeds_date_var,
                date_format=date_format_var,
                items_separator_var=items_separator_var,
                date_position_var=date_position_var,
            )

        if locationFiles is None or len(locationFiles) == 0:
            mb.showwarning(
                "No locations",
                "There are no NER locations to be geocoded and mapped in the selected input txt file.\n\nPlease, select a different txt file and try again.",
            )
            return
        else:
            filesToOpen.extend(locationFiles)
            NER_outputFilename = locationFiles[0]

        # Normalize the raw NER csv in place via the shared helper: Form/Word -> Location,
        # scheme-aware NER tags (GPE/LOC), multi-word-entity merge, AND Date extracted from each
        # filename (so the maps get a time slider). Same logic the NER->map prompt uses.
        prepared = GIS_pipeline_util.normalize_NER_csv_for_GIS(
            NER_outputFilename,
            NER_outputFilename,
            filename_embeds_date_var=filename_embeds_date_var,
            date_format=date_format_var,
            items_separator=items_separator_var,
            date_position=date_position_var,
        )
        if prepared == "":
            mb.showwarning(
                "No locations",
                "There are no NER locations to be geocoded and mapped in the selected input txt file.\n\nPlease, select a different txt file and try again.",
            )
            return
        location_menu_var.set("Location")
        csv_file_var.set(NER_outputFilename)
        filesToOpen.append(NER_outputFilename)
        locationColumnName = "Location"
        check_csv_file_headers(NER_outputFilename)

    else:
        NER_outputFilename = csv_file_var.get()
        locationColumnName = location_menu  # RF

    # ----------------------------------------------------------------------------------------------------------------------------------------------
    # running the GIS options
    #
    # ----------------------------------------------------------------------------------------------------------------------------------------------

    if "Proportional" in GIS_package_var:
        import charts_util

        outputfilename = charts_util.proportional_circle_map(NER_outputFilename, outputDir, locationColumnName)
        if outputfilename:
            filesToOpen.append(outputfilename)
        if len(filesToOpen) > 0:
            IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)

    elif "folium" in GIS_package_var or "Google" in GIS_package_var:
        # if GIS_package_var=='Google Earth Pro': # check installation
        # locationColumnName where locations to be geocoded (or geocoded) are stored in the csv file;
        #   any changes to the columns will result in error
        # outputFiles includes both kml file and Google Earth files
        outputFiles = GIS_pipeline_util.GIS_pipeline(
            GUI_util.window,
            config_filename,
            NER_outputFilename,
            inputDir,
            outputDir,
            geocoder,
            GIS_package_var,
            chartPackage,
            dataTransformation,
            extract_date_from_text_var,
            country_bias,
            box_tuple,
            restrict_var,
            locationColumnName,
            encoding_var,
            0,
            1,
            [""],
            [""],  # group_var, group_number_var, group_values_entry_var_list, group_label_entry_var_list,
            ["Pushpins"],
            ["red"],  # icon_var_list, specific_icon_var_list,
            [0],
            ["1"],
            [0],
            [""],  # name_var_list, scale_var_list, color_var_list, color_style_var_list,
            [1],
            [1],
        )  # bold_var_list, italic_var_list)

        if outputFiles != None:
            if len(outputFiles) > 0:
                filesToOpen.extend(outputFiles)
                csv_file_var.set(outputFiles[1])
                NER_extractor_var.set(0)
                geocode_locations_var.set(0)

        if len(filesToOpen) > 0:
            IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)
    elif GIS_package_var != "":
        mb.showwarning(
            "Option not available",
            "The " + GIS_package_var + " option is not available yet.\n\nSorry! Please, check back soon...",
        )
        return

    if Google_Earth_OpenGUI:
        run_script_util.run_script("GIS_Google_Earth_main.py")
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
    GUI_height_brief=560,  # height at brief display
    GUI_height_full=640,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Geographic Information System (GIS): From Text to Map"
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
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

csv_file_var = tk.StringVar()

location_menu_var = tk.StringVar()
NER_extractor_var = tk.IntVar()
geocode_locations_var = tk.IntVar()
geocoder_var = tk.StringVar()
country_bias_var = tk.StringVar()
area_var = tk.StringVar()
restrict_var = tk.IntVar()
GIS_package_var = tk.StringVar()
Google_Earth_OpenGUI = tk.IntVar()
map_locations_var = tk.IntVar()
open_API_config_var = tk.StringVar()

inputIsGeocoded = False


def clear(e):
    csv_file_var.set("")
    NER_extractor_var.set(1)
    NER_package_var.set("Stanza")
    location_menu_var.set("")
    geocode_locations_var.set(1)
    geocode_locations_checkbox.configure(state="normal")
    map_locations_var.set(1)
    # GIS_package_var.set('Google Earth Pro & Google Maps')
    GIS_package_var.set("Python folium pin map & heatmap")
    geocoder_var.set("Nominatim")
    country_bias_var.set("")
    area_var.set("e.g., (34.98527, -85.59790), (30.770444, -81.521974)")
    map_characters_var.set(0)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)


def check_csv_file_headers(csv_file):
    cannotRun = False
    NER_extractor = False
    geocode_locations = False
    location_menu = ""
    inputIsCoNLL, inputIsGeocoded, withHeader, headers, datePresent, filenamePositionInCoNLLTable = (
        GIS_file_check_util.CoNLL_checker(csv_file_var.get())
    )
    if inputIsCoNLL:
        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_Google_Earth_CoNLL, reminders_util.message_Google_Earth_CoNLL, True
        )

        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_input_csv_file, reminders_util.message_input_csv_file, True
        )
        location_menu_var.set("NER")
        location_menu = "NER"
        geocoder_var.set("Nominatim")
        geocoder = "Nominatim"
        location_field.configure(state="disabled")
    if ("Location" in headers and "Latitude" not in headers) or "Word" in headers:
        geocode_locations_var.set(1)
        geocode_locations_checkbox.configure(state="disabled")
        if "Word" in headers:
            location_menu_var.set("Word")  # RF
            location_menu = "Word"  # RF
        else:
            geocoder_var.set("Nominatim")
            location_menu_var.set("Location")  # RF
            location_menu = "Location"  # RF
    elif "Latitude" in headers and "Longitude" in headers:
        NER_extractor_var.set(0)
        geocode_locations_var.set(0)
        geocode_locations_checkbox.configure(state="disabled")
        geocode_locations = False
        location_menu_var.set("Location")  # RF
        location_menu = "Latitude"
    # Word is the header from Stanford CoreNLP NER annotator
    elif "Location" not in headers and "Word" not in headers and "NER" not in headers:
        mb.showwarning(
            title="Warning",
            message="The selected input csv file does not contain the word 'Location' in its headers.\n\nThe GIS algorithms expect in input either\n 1. txt file(s) from which to extract locations (via the NER annotator of the selected NLP package: Stanza, BERT, spaCy or Stanford CoreNLP) to be geocoded and mapped;\n 2. a csv file\n a. with a column of locations (with header 'Location') to be geocoded and mapped;\n b. a csv file with a column of locations (with header 'Location'; the header 'Word' from the CoreNLP NER annotator will be converted automatically to 'Location')';\n c. already geocoded and to be mapped (this file will also contain latitudes and longitudes, with headers 'Latitude' and 'Longitude').\n\nPlease, select the appropriate input csv file and try again. Or simply run the complete pipeline, going from text to maps, with txt file(s) in input.",
        )
        geocoder_var.set("Nominatim")
        csv_file_var.set("")
        NER_extractor_var.set(1)
        NER_extractor = True
        # cannotRun = True
        # return cannotRun
    else:  # no location or lat long
        geocoder_var.set("Nominatim")
        geocode_locations_var.set(1)
        geocode_locations = True
        NER_extractor_var.set(1)
        NER_extractor = True

    if inputIsGeocoded:
        geocode_locations_var.set(0)
        geocode_locations_checkbox.configure(state="disabled")
        geocode_locations = 0
        geocode_locations_checkbox.config(state="disabled")
    elif location_menu_var.get() == "":
        mb.showwarning(
            title="Warning",
            message="You have selected the 'Geocode locations' option, but you have not selected the column containing location names.\n\nYou cannot geocode without selecting the column containing locations to be coded.",
        )
        cannotRun = True
    elif geocoder_var.get() == "":
        mb.showwarning(title="Warning", message="No geocoder service option selected.\n\nThe GIS script will exit.")
        cannotRun = True
    elif geocode_locations_var.get() == False:
        if map_locations_var.get() == True:
            mb.showwarning(
                title="Warning",
                message="You have selected the 'Map locations' option, but the current csv input file is not geocoded and the 'Geocode locations' widget is unchecked.\n\nYou cannot map without geocoding.",
            )
            # geocode_locations_var.set(1)
            # geocode_locations_checkbox.configure(state='disabled')
            cannotRun = True

    if map_locations_var.get() == False and inputIsGeocoded == True:
        mb.showwarning(
            title="Warning",
            message="The 'map locations' checkbox is ticked off with a csv file of geocoded locations in input.\n\nThere is nothing to do for the GIS pipeline...",
        )
        cannotRun = True

    return cannotRun, NER_extractor, geocode_locations, location_menu


def display_csv_file_options():
    cannotRun = False
    if csv_file_var.get() == "":
        return cannotRun
    menu_values = IO_csv_util.get_csvfile_headers(csv_file_var.get())
    # must change all 3 widgets where menus must be updated after changing the filename
    location_field.set_values(list(menu_values))
    location_field.configure(state="normal")
    # if Google_Earth_OpenGUI.get() == False:
    #     # GIS_package_var.set('Google Earth Pro & Google Maps')
    #     GIS_package_var.set('Python folium pin map & heatmap')
    # the csv_file Entry widget is created once at GUI setup and auto-updates via csv_file_var;
    # do NOT re-create it here (the old line crashed unpacking an Entry into 3 names).
    # check_csv_file_headers returns 4 values; capture all of them.
    cannotRun, NER_extractor, geocode_locations, location_menu = check_csv_file_headers(csv_file_var.get())

    return cannotRun


def _is_geocoded_csv(path):
    """True if the csv has Latitude AND Longitude columns (a geocoded GIS file)."""
    try:
        hdrs = set(h.strip().lower() for h in IO_csv_util.get_csvfile_headers(path))
        return "latitude" in hdrs and "longitude" in hdrs
    except Exception:
        return False


def find_geocoded_csv(outputDir, inputFilename="", inputDir=""):
    """Newest-first list of geocoded GIS csv files (Latitude/Longitude) for the current corpus. Only csvs whose
    path mentions 'gis'/'geocod' are header-validated, to stay fast on large trees. Thin wrapper over the shared
    CoNLL_util.find_corpus_csv discovery (no stem-narrowing: a geocoded file may not carry the corpus name)."""
    return CoNLL_util.find_corpus_csv(
        outputDir,
        inputFilename,
        inputDir,
        path_filter=lambda p: "gis" in p.lower() or "geocod" in p.lower(),
        validator=_is_geocoded_csv,
        narrow_by_stem=False,
    )


def get_csv_file(window, title, fileType, annotate):
    # csv_file_var.set('')
    # First offer the geocoded csv files discovered in the output (incl. GIS subfolders under SVO); only fall
    # back to a file dialog if none are found or the user chooses to browse.
    chosen = IO_files_util.select_path_from_list(
        window,
        find_geocoded_csv(
            GUI_util.output_dir_path.get(), GUI_util.inputFilename.get(), GUI_util.input_main_dir_path.get()
        ),
        "Select a geocoded csv file (with Latitude/Longitude) found in your output, or browse for another file:",
        title="Available geocoded csv files",
    )
    if chosen is None:
        return ""
    if chosen != "__BROWSE__":
        filePath = chosen
    else:
        if csv_file_var.get():
            initialFolder = os.path.dirname(os.path.abspath(csv_file_var.get()))
        else:
            initialFolder = os.path.dirname(os.path.abspath(__file__))
        filePath = tk.filedialog.askopenfilename(title=title, initialdir=initialFolder, filetypes=fileType)

    if len(filePath) > 0:
        nRecords, nColumns = IO_csv_util.GetNumberOf_Records_Columns_inCSVFile(filePath, "utf-8")
        if nRecords == 0:
            mb.showwarning(
                title="Warning",
                message="The selected input csv file is empty.\n\nPlease, select a different file and try again.",
            )
            filePath = ""
        else:
            csv_file_var.set(filePath)
            display_csv_file_options()
    return filePath


OTHER_TOOLS = GUI_IO_util.other_tools(
    "GIS_symbolic_main.py",
    "GIS_Google_Earth_main.py",
)
extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()
extra_GUIs_menu_var.trace_add(
    "write",
    lambda *_: (
        OTHER_TOOLS.get(extra_GUIs_menu_var.get())
        and run_script_util.run_script(OTHER_TOOLS[extra_GUIs_menu_var.get()])
    ),
)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info="Symbolic (non-geocodable) space: the companion to this tool for kinds of place that carry social "
    "meaning but have NO map coordinates (house, field, threshold, woods), and how gender / race / class map onto "
    "them.\n\nGoogle Earth Pro: its own GUI for more map options; select there the csv file produced here by the NER "
    "location extractor or the geocoder. It opens at once, without Run.",
)

csv_file_row = theme.row_frame(GUI_IO_util.tool_parent(window))
csv_file_button = theme.button(
    csv_file_row,
    "Select csv file of locations",
    command=lambda: get_csv_file(window, "Select INPUT csv file", [("csv files", "*.csv")], True),
)
csv_file_button.pack(side="left", padx=(0, 10))
csv_file = theme.file_field(csv_file_row, csv_file_var)
csv_file.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    csv_file_row,
    row_help=GUI_IO_util.help_text("GIS", "csv_file_row"),
)

map_characters_var = tk.IntVar()
map_characters_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Map characters moving in time and geocodable space", map_characters_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    map_characters_checkbox,
    row_help=GUI_IO_util.help_text("GIS", "map_characters_checkbox"),
)

# the locations are extracted from txt files only: the EXTRACT tick was always greyed, ticked or not by the input,
# so the row now shows only with no csv file chosen, and NER_extractor_var keeps what the input implies
NER_extractor_var.set(0)
NER_package_var = tk.StringVar()
NER_package_var.set("Stanza")
extract_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(extract_row, "Extract locations with").pack(side="left", padx=(0, 10))
NER_package_menu = theme.menu_button(extract_row, ["BERT", "Stanza", "spaCy", "Stanford CoreNLP"], NER_package_var)
NER_package_menu.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    extract_row,
    row_help=GUI_IO_util.help_text("GIS", "extract_row"),
)

location_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(location_row, "Column of location names").pack(side="left", padx=(0, 10))
location_field = theme.menu_button(location_row, [], location_menu_var)
location_field.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    location_row,
    row_help=GUI_IO_util.help_text("GIS", "location_row"),
)

geocode_row = theme.row_frame(GUI_IO_util.tool_parent(window))
geocode_locations_var.set(0)
geocode_locations_checkbox = theme.checkbox(geocode_row, "Geocode locations", geocode_locations_var)
geocode_locations_checkbox.pack(side="left", padx=(0, 24))
theme.label(geocode_row, "Geocoder").pack(side="left", padx=(0, 10))
geocoder_var.set("Nominatim")
geocoder = theme.menu_button(geocode_row, ["Nominatim", "Google"], geocoder_var)
geocoder.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    geocode_row,
    row_help=GUI_IO_util.help_text("GIS", "geocode_row"),
)


def activate_Google_API_geocode(*args):
    if geocoder_var.get() == "Google":
        import GIS_pipeline_util  # here, not at the top: it imports pandas and geopy, and this runs at open

        key = GIS_pipeline_util.getGoogleAPIkey(window, "Google-geocode-API_config.csv")
        if key == "" or key == None:
            geocoder_var.set("Nominatim")
        area.configure(state="disabled")
        restrict_checkbox.configure(state="disabled")
    else:
        area.configure(state="normal")
        restrict_checkbox.configure(state="normal")


geocoder_var.trace_add("write", activate_Google_API_geocode)

bias_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(bias_row, "Country bias").pack(side="left", padx=(0, 10))
country_bias_var.set("")
country_bias = theme.combo(bias_row, constants_util.ISO_GIS_country_menu, country_bias_var, width=240)
country_bias.pack(side="left", padx=(0, 24))
theme.label(bias_row, "Area").pack(side="left", padx=(0, 10))
area_var.set("e.g., (34.98527, -85.59790), (30.770444, -81.521974)")
area = theme.text_field(bias_row, area_var, GUI_IO_util.area_width)
area.pack(side="left", padx=(0, 16))
restrict_var.set(0)
restrict_checkbox = theme.checkbox(bias_row, "Restrict", restrict_var)
restrict_checkbox.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    bias_row,
    row_help=GUI_IO_util.help_text("GIS", "bias_row"),
)

map_row = theme.row_frame(GUI_IO_util.tool_parent(window))
map_locations_var.set(0)
map_locations_checkbox = theme.checkbox(map_row, "Map locations", map_locations_var)
map_locations_checkbox.pack(side="left", padx=(0, 24))
theme.label(map_row, "Software").pack(side="left", padx=(0, 10))
GIS_package_var.set("Python folium pin map & heatmap")
# QGIS, Tableau and TimeMapper are out of the menu (1.6.58): picking one only cleared it with a popup. The
# kml written here maps in QGIS by hand, as the ⓘ and the three QGIS TIPS say
GIS_package = theme.menu_button(
    map_row,
    [
        "Python folium pin map & heatmap",
        "Proportional circle map",
        "Google Earth Pro & Google Maps",
        "Google Earth Pro",
        "Google Maps",
    ],
    GIS_package_var,
)
GIS_package.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    map_row,
    row_help=GUI_IO_util.help_text("GIS", "map_row"),
)


def display_txt_file_options(*args):
    global inputIsGeocoded
    cannotRun = False
    if csv_file_var.get() == "":
        if inputFilename.get() != "" or input_main_dir_path.get() != "":
            if geocode_locations_var.get() == False and map_locations_var.get() == True:
                mb.showwarning(
                    title="Warning",
                    message="The 'Geocode locations' checkbox is ticked off but you have the 'Map locations' checkbox ticked.\n\nYou cannot map without geocoding.",
                )
                cannotRun = True
            else:
                location_menu_var.set("")
                location_field.configure(state="disabled")
                NER_extractor_var.set(1)
                if inputIsGeocoded:
                    geocode_locations_var.set(0)
                else:
                    geocode_locations_var.set(1)
                map_locations_var.set(1)
        else:
            location_menu_var.set("")
            location_field.configure(state="disabled")
    else:
        display_csv_file_options()
    return cannotRun


inputFilename.trace_add("write", display_txt_file_options)
input_main_dir_path.trace_add("write", display_txt_file_options)
display_txt_file_options()


def activate_geocoder(*args):
    if geocode_locations_var.get() == True:
        geocoder.configure(state="normal")
    else:
        geocoder_var.set("")
        geocoder.configure(state="disabled")

    if geocode_locations_var.get() == 0:
        if display_csv_file_options() == True:
            return
        if display_txt_file_options() == True:
            return


geocode_locations_var.trace_add("write", activate_geocoder)


def call_reminders(*args):
    if map_locations_var.get() == True:
        if GIS_package_var.get() == "":
            GIS_package_var.set("Python folium pin map & heatmap")
        GIS_package.configure(state="normal")
    else:
        GIS_package_var.set("")
        GIS_package.configure(state="disabled")
    if display_csv_file_options():
        return


map_locations_var.trace_add("write", call_reminders)

API_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(API_row, "View Google API key").pack(side="left", padx=(0, 10))
open_API_config_var.set("Google Maps")
API = theme.menu_button(API_row, ["Google Maps", "Google geocoding"], open_API_config_var)
API.pack(side="left", padx=(0, 10))


def _view_Google_API_key(config_file):
    import GIS_pipeline_util

    GIS_pipeline_util.getGoogleAPIkey(window, config_file, True)


def _selected_API_config_file():
    # read at click time: the key file follows the menu beside the button (#1824)
    if "Maps" in open_API_config_var.get():
        return "Google-Maps-API_config.csv"
    return "Google-geocode-API_config.csv"


open_API_config_button = theme.open_button(API_row, lambda: _view_Google_API_key(_selected_API_config_file()))
open_API_config_button.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    API_row,
    row_help=GUI_IO_util.help_text("GIS", "API_row"),
)


def activate_Google_API_Google_Maps(*args):
    if "Maps" in GIS_package_var.get():
        import GIS_pipeline_util  # here, not at the top: it imports pandas and geopy, and this runs at open

        key = GIS_pipeline_util.getGoogleAPIkey(window, "Google-Maps-API_config.csv")
        if key == "" or key == None:
            GIS_package_var.set("Google Earth Pro")


GIS_package_var.trace_add("write", activate_Google_API_Google_Maps)

# only what applies shows (1.6.58): extraction for txt input, the column for a csv file, the bias while geocoding,
# the API key row while a Google service is chosen
GUI_IO_util.show_when(lambda: not csv_file_var.get(), [csv_file_var], extract_row)
GUI_IO_util.show_when(lambda: bool(csv_file_var.get()), [csv_file_var], location_row)
GUI_IO_util.show_when(geocode_locations_var.get, [geocode_locations_var], bias_row)
GUI_IO_util.show_when(
    lambda: geocoder_var.get() == "Google" or "Google" in GIS_package_var.get(),
    [geocoder_var, GIS_package_var],
    API_row,
)

videos_lookup = {"GIS: From texts to maps": "https://www.youtube.com/watch?v=kIgXoxa6Az0"}
videos_options = "GIS: From texts to maps"

TIPS_lookup = {
    "utf-8 encoding": "TIPS_NLP_Text encoding (utf-8).pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "GIS (Geographic Information System): Mapping Locations": "TIPS_NLP_GIS (Geographic Information System).pdf",
    "Characters moving in time and space": "TIPS_NLP_Characters moving in time and space.pdf",
    "Symbolic (non-geocodable) space": "TIPS_NLP_GIS Narrative non-geocodable symbolic space.pdf",
    "Extracting locations: NER (Named Entity Recognition)": "TIPS_NLP_NER tags across packages.pdf",
    "Geocoding: How to Improve Nominatim": "TIPS_NLP_GIS_Geocoding Nominatim.pdf",
    "Geocoding": "TIPS_NLP_GIS_Geocoding.pdf",
    "Google Earth Pro": "TIPS_NLP_GIS_Google Earth Pro.pdf",
    "Google API Key": "TIPS_NLP_GIS_Google API Key.pdf",
    "HTML": "TIPS_NLP_GIS_Google Earth Pro HTML.pdf",
    "Google Earth Pro Icon": "TIPS_NLP_GIS_Google Earth Pro Icon.pdf",
    "Google Earth Pro Description": "TIPS_NLP_GIS_Google Earth Pro Description.pdf",
    "Google Earth Pro From kml to Excel": "TIPS_NLP_GIS_Google Earth Pro From KML to Excel.pdf",
    # QGIS is not driven by the Suite: it writes the kml, the user maps it in QGIS by hand.
    # These three documents (importing, making maps, problems) describe that manual work.
    "QGIS: getting your data in": "TIPS_NLP_QGIS Importing data.pdf",
    "QGIS: making and styling maps": "TIPS_NLP_QGIS Making maps.pdf",
    "QGIS: problems and solutions": "TIPS_NLP_QGIS Problems.pdf",
}
TIPS_options = (
    "utf-8 encoding",
    "csv files - Problems & solutions",
    "Statistical measures",
    "GIS (Geographic Information System): Mapping Locations",
    "Characters moving in time and space",
    "Symbolic (non-geocodable) space",
    "Extracting locations: NER (Named Entity Recognition)",
    "Geocoding",
    "Geocoding: How to Improve Nominatim",
    "Google Earth Pro",
    "Google API Key",
    "HTML",
    "Google Earth Pro Icon",
    "Google Earth Pro Description",
    "Google Earth Pro From kml to Excel",
    "QGIS: getting your data in",
    "QGIS: making and styling maps",
    "QGIS: problems and solutions",
)


# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "GIS")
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

reminders_util.checkReminder(
    scriptName, reminders_util.title_options_GIS_default, reminders_util.message_GIS_default, True
)

# routine_options = reminders_util.getReminders_list(config_filename)
result = reminders_util.checkReminder(scriptName, reminders_util.title_options_GIS_GUI, reminders_util.message_GIS_GUI)
if result != None:
    routine_options = reminders_util.getReminders_list(scriptName)

activate_Google_API_geocode()
activate_Google_API_Google_Maps()

GUI_util.window.mainloop()
