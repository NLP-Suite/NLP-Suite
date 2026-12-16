# Roberto Franzosi Fall 2019-Spring 2020

# INPUT The function computeDistance assumes that:
#   the location name is always the column of the FIRST location name followed by its latitude and longitude
#       followed by the SECOND location name followed by its latitude and longitude
#   longitude is always in the next column of latitude 1 and 2

# geodesic distance
# Geopy can calculate geodesic distance between two points using
#   the geodesic distance
#   the great-circle distance

# The geodesic distance (also called great circle distance) is the shortest distance on the surface of an ellipsoidal model of the earth.
# There are multiple popular ellipsoidal models.
#   Which one will be the most accurate depends on where your points are located on the earth.
#   The default is the WGS-84 ellipsoid, which is the most globally accurate.
#   geopy includes a few other models in the distance.ELLIPSOIDS dictionary.

import sys

import GUI_util
import IO_libraries_util

if IO_libraries_util.install_all_Python_packages(GUI_util.window, "GIS", ["tkinter"]) == False:
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import GIS_file_check_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import GIS_pipeline_util
    import GIS_geocode_util
    import GIS_distance_util

    inputFilename = GUI_util.inputFilename.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    encoding = encoding_var.get()
    compute_pairwise_distances = compute_pairwise_distances_var.get()
    compute_baseline_distances = compute_baseline_distances_var.get()
    compute_consecutive_distances = compute_consecutive_distances_var.get()
    baselineLocation = baselineLocation_entry_var.get()
    pairwise_scope = "*" if pairwise_scope_var.get() == "All" else pairwise_scope_var.get()  # the menu says All
    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []

    # step 1 - geocoder_Google_Earth
    # step 2 - extract_NER_locations
    # step 3 - geocode
    # step 4 - generate_kml
    # compute geodesic distances
    # compute geodesic distances from specific location

    # this will check the appended country names and short name
    # from iso3166 import countries
    # for c in countries:
    #     print(c)

    inputIsCoNLL, inputIsGeocoded, withHeader, headers, datePresent, filenamePositionInCoNLLTable = (
        GIS_file_check_util.CoNLL_checker(inputFilename)
    )

    if input_main_dir_path.get() != "":
        mb.showwarning(
            title="File type error",
            message="The GIS distance script expects a csv file in input. Please, select a csv file and try again.",
        )
        return
    if not inputFilename.endswith(".csv"):
        mb.showwarning(
            title="File type error",
            message="The input file\n\n"
            + inputFilename
            + "\n\nis not an expected csv file. Please, check the file and try again.",
        )
        return

    if (
        compute_pairwise_distances == False
        and compute_baseline_distances == False
        and compute_consecutive_distances == False
    ):
        mb.showwarning(
            title="Warning", message="No options have been selected.\n\nPlease, select an option and try again."
        )
        return

    # write all outputs (csv, distribution charts, Excel charts) into a dedicated subdirectory,
    # as most NLP Suite scripts do, rather than dumping them into the output directory root
    outputDir = IO_files_util.make_output_subdirectory(inputFilename, "", outputDir, label="GIS_distance", silent=True)
    if outputDir == "":
        return

    # Location / Latitude / Longitude are resolved BY HEADER NAME inside the util functions,
    # so no FIRST/SECOND location-column selection is needed. Pairwise forms all-pairs of the
    # distinct geocoded locations itself; baseline auto-detects the 'Location' column.
    locationColumnNumber = 0

    encodingValue = "utf-8"

    geocoder = "Nominatim"

    if "Google" in geocoder:
        Google_API = GIS_pipeline_util.getGoogleAPIkey(window, "Google-geocode-API_config.csv")
    else:
        Google_API = ""

    geolocator = GIS_geocode_util.get_geolocator(geocoder, Google_API)

    distinctValues = True

    numColumns = len(headers)
    split_locations = ""

    # the two modes are independent and may both run; accumulate the files each produces
    filesToOpen = []

    if compute_baseline_distances and baselineLocation != "":
        baselineFiles = GIS_distance_util.computeDistancesFromSpecificLocation(
            GUI_util.window,
            inputFilename,
            outputDir,
            geolocator,
            geocoder,
            inputIsGeocoded,
            baselineLocation,
            headers,
            locationColumnNumber,
            "",
            distinctValues,
            withHeader,
            inputIsCoNLL,
            split_locations,
            datePresent,
            filenamePositionInCoNLLTable,
            encodingValue,
            chartPackage,
            dataTransformation,
        )
        if baselineFiles:
            filesToOpen.extend(baselineFiles)

    if compute_pairwise_distances:
        # all-pairs of the DISTINCT geocoded locations; scope = per-document or whole-corpus
        pairwiseFiles = GIS_distance_util.computePairwiseDistances(
            GUI_util.window,
            inputFilename,
            outputDir,
            distinctValues,
            encodingValue,
            pairwise_scope,
            chartPackage,
            dataTransformation,
        )
        pairwiseFiles = [f for f in pairwiseFiles if f]
        if pairwiseFiles:
            filesToOpen.extend(pairwiseFiles)

    if compute_consecutive_distances:
        # movement: distance between each geolocated location and the next, within each Document.
        # Resolves Latitude/Longitude/Document/Sentence ID by header name, so it consumes the
        # single-location geocoded csv directly (no hand-built two-location file).
        consecutiveFiles = GIS_distance_util.computeConsecutiveDistances(
            GUI_util.window, inputFilename, outputDir, distinctValues, encoding
        )
        consecutiveFiles = [f for f in consecutiveFiles if f]
        if consecutiveFiles:
            filesToOpen.extend(consecutiveFiles)

    if len(filesToOpen) == 0:
        return

    # a full run (several modes/scopes) writes many files -- csv data, distribution charts and
    # Excel charts -- too many to open them all. Auto-open only the distribution charts to
    # visualize (the readable summary), as several Suite scripts do; fall back to the distance
    # csvs if no charts were produced. All files remain written to the output subdirectory.
    filesToOpenSubset = [f for f in filesToOpen if isinstance(f, str) and f.lower().endswith(".png")]
    if not filesToOpenSubset:
        filesToOpenSubset = [f for f in filesToOpen if isinstance(f, str) and f.lower().endswith(".csv")]

    if openOutputFiles:
        IO_files_util.OpenOutputFiles(
            GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName, filesToOpenSubset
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
    GUI_height_brief=485,  # height at brief display
    GUI_height_full=525,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Distances between Locations"
head, scriptName = os.path.split(os.path.basename(__file__))
# hardcode the default config at module init: config_filename_selected_config is empty this early,
# which would make the startup I/O check falsely report the INPUT/OUTPUT fields as missing
config_filename = "NLP_default_IO_config.csv"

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

config_input_output_numeric_options = [3, 0, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

# ---- INPUT csv picker + related-GUIs launcher (template from nominalization_main; adapted so
# ---- the picker takes ANY geocoded csv, not a CoNLL table) ----------------------------------
csv_file_var = tk.StringVar()
extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()


def _plausible_gis(path):
    # drop the geocoding residue (no coordinates) and this tool's OWN distance output files
    p = os.path.basename(path).lower()
    return not any(n in p for n in ("not-found", "not_found", "non-distinct", "_distance"))


def _is_geocoded_csv(path):
    # a GIS-distance INPUT is a single-location GEOCODED csv: it must carry a 'Location' column
    # plus 'Latitude' and 'Longitude'. Requiring the exact single-location headers excludes this
    # tool's own distance OUTPUT files, which have 'Location 1'/'Location 2', 'Latitude 1' etc.
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            cols = {c.strip().strip('"').lower() for c in (f.readline() or "").split(",")}
    except Exception:
        return False
    return "location" in cols and "latitude" in cols and "longitude" in cols


def _apply_selected_csv(f):
    csv_file_var.set(f)
    GUI_util.inputFilename.set(f)  # trace -> refreshes the location-column dropdowns
    GUI_util.input_main_dir_path.set("")
    try:  # re-evaluate RUN now that a csv is selected
        _missing = "" if GUI_util.output_dir_path.get() != "" else "Output files directory\n"
        GUI_util.activateRunButton(
            GUI_util.config_filename_selected_config.get() or config_filename,
            IO_setup_display_brief,
            scriptName,
            _missing,
            True,
        )
    except Exception as e:
        print("GIS_distance select_csv_file: could not re-evaluate RUN button:", e)


def select_csv_file():
    from tkinter import filedialog

    import CoNLL_util

    # list only the GEOCODED GIS csv files found for this corpus (Latitude + Longitude columns)
    matches = CoNLL_util.find_corpus_csv(
        GUI_util.output_dir_path.get(),
        GUI_util.inputFilename.get(),
        GUI_util.input_main_dir_path.get(),
        path_filter=_plausible_gis,
        validator=_is_geocoded_csv,
    )
    chosen = IO_files_util.select_path_from_list(
        window,
        matches,
        "Select a GEOCODED GIS csv (Latitude & Longitude columns) found for your corpus, or browse for another file:",
        title="Available geocoded GIS csv files",
        browse_filetypes=[("csv files", "*.csv"), ("All files", "*.*")],
        browse_title="Select input geocoded csv file",
    )
    if chosen is None:
        return
    if chosen == "__BROWSE__":
        # empty list -> no highlighted file to anchor on; browse from the default location
        f = filedialog.askopenfilename(
            title="Select input geocoded csv file", filetypes=[("csv files", "*.csv"), ("All files", "*.*")]
        )
    else:
        f = chosen
    if f:
        _apply_selected_csv(f)


P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("GIS_distance", key)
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
    "GIS_Google_Earth_main.py",
    "GIS_symbolic_main.py",
)


def open_GUI(*args):
    import run_script_util

    script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
    if script:
        run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)
extra_GUIs_var.set(0)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info=GUI_IO_util.help_text("GIS_distance", "other_tools"),
)

encoding_var = tk.StringVar()
pairwise_scope_var = tk.StringVar()
compute_baseline_distances_var = tk.IntVar()
baselineLocation_entry_var = tk.StringVar()
compute_pairwise_distances_var = tk.IntVar()
compute_consecutive_distances_var = tk.IntVar()


def clear(e):
    csv_file_var.set("")
    GUI_util.inputFilename.set("")
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")
    encoding_var.set("utf-8")
    compute_pairwise_distances_var.set(0)
    compute_baseline_distances_var.set(0)
    compute_consecutive_distances_var.set(0)
    baselineLocation_entry_var.set("")
    pairwise_scope_var.set("per-document")
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

encoding_var.set("utf-8")
encoding_row = theme.row_frame(P)
pack(theme.label(encoding_row, "Encoding"), 10)
encodingValue = pack(
    theme.menu_button(encoding_row, ["utf-8", "utf-16-le", "utf-32-le", "latin-1", "ISO-8859-1"], encoding_var), 0
)
place_row(encoding_row, "encoding")

# each option's field shows when it is ticked (1.6.58), in place of a field greyed until then
compute_pairwise_distances_var.set(0)
pairwise_scope_var.set("per-document")
pairwise_row = theme.row_frame(P)
compute_pairwise_distances_checkbox = pack(
    theme.checkbox(
        pairwise_row, "Compute pairwise distances (every two distinct locations)", compute_pairwise_distances_var
    )
)
scope_label = pack(theme.label(pairwise_row, "Scope"), 10)
pairwise_scope_menu = pack(
    theme.menu_button(pairwise_row, ["All", "per-document", "whole-corpus"], pairwise_scope_var), 0
)
place_row(pairwise_row, "pairwise")
GUI_IO_util.show_when(
    compute_pairwise_distances_var.get, [compute_pairwise_distances_var], scope_label, pairwise_scope_menu
)

compute_baseline_distances_var.set(0)
baseline_row = theme.row_frame(P)
compute_baseline_distances_checkbox = pack(
    theme.checkbox(baseline_row, "Compute distances from a baseline location", compute_baseline_distances_var)
)
baselineLocation_value_lb = pack(theme.label(baseline_row, "Location"), 10)
baselineLocation_entry = pack(theme.text_field(baseline_row, baselineLocation_entry_var, 30), 0)
place_row(baseline_row, "baseline")
GUI_IO_util.show_when(
    compute_baseline_distances_var.get,
    [compute_baseline_distances_var],
    baselineLocation_value_lb,
    baselineLocation_entry,
)

compute_consecutive_distances_var.set(0)
consecutive_row = theme.row_frame(P)
compute_consecutive_distances_checkbox = pack(
    theme.checkbox(
        consecutive_row,
        "Compute distances between consecutive locations (movement per document)",
        compute_consecutive_distances_var,
    ),
    0,
)
place_row(consecutive_row, "consecutive")


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start: the popups run() gave after RUN."""
    if not GUI_util.inputFilename.get().endswith(".csv"):
        return "Choose a geocoded csv file"
    if not (
        compute_pairwise_distances_var.get()
        or compute_baseline_distances_var.get()
        or compute_consecutive_distances_var.get()
    ):
        return "Tick an option"
    if compute_baseline_distances_var.get() and not baselineLocation_entry_var.get().strip():
        return "Type the baseline location"  # run() skipped the option without a word
    return ""


GUI_util.run_requirement = run_reason

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Geocoding": "TIPS_NLP_GIS_Geocoding.pdf",
    "Geographic distances": "TIPS_NLP_GIS distances.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
}
TIPS_options = "Geocoding", "Geographic distances", "Statistical measures"


# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.

# change the value of the readMe_message
readMe_message = GUI_IO_util.help_text("read_me", "GIS_distance")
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

GUI_util.window.mainloop()
