import sys

import pandas as pd

import csv_words_util
import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "GIS_geocode_util", ["os", "tkinter", "csv", "geopy"]
    )
    == False
):
    sys.exit(0)

import csv
from datetime import datetime  # TODO MINO GIS date option
import json
import os  # TODO MINO GIS create kml record
import re
import time
import tkinter.messagebox as mb

import dateutil
from geopy import Nominatim
from geopy.exc import GeocoderInsufficientPrivileges, GeocoderRateLimited, GeocoderTimedOut
from geopy.geocoders import GoogleV3
import simplekml  # TODO MINO GIS create kml record

import GIS_file_check_util
import GIS_Google_pin_util  # TODO MINO GIS create kml record
import GIS_location_util
import GIS_pipeline_util
import GUI_IO_util
import IO_csv_util  # TODO MINO GIS create kml record
import IO_files_util
import IO_internet_util
import IO_user_interface_util

filesToOpen = []


def extract_date_from_filename(filename):
    """Extract date from filename like 'Document_Name_MM-DD-YYYY.txt'
    Tries multiple date patterns: MM-DD-YYYY, DD-MM-YYYY, YYYY-MM-DD, etc.
    Returns date string or empty string if not found."""
    try:
        # Remove path and extension
        basename = os.path.basename(filename)
        basename = os.path.splitext(basename)[0]

        # Try common date patterns (MM-DD-YYYY, DD-MM-YYYY, YYYY-MM-DD)
        patterns = [
            r"(\d{1,2})-(\d{1,2})-(\d{4})$",  # MM-DD-YYYY or DD-MM-YYYY at end
            r"(\d{4})-(\d{1,2})-(\d{1,2})$",  # YYYY-MM-DD at end
            r"(\d{1,2})-(\d{1,2})-(\d{2})$",  # MM-DD-YY at end
        ]

        for pattern in patterns:
            match = re.search(pattern, basename)
            if match:
                return match.group(0)  # Return matched date string
        return ""
    except Exception:
        return ""


# ── Persistent geocoding cache ────────────────────────────────────────────────
# Saves (lat, lng, address) per location to a JSON file so that Nominatim is queried only once
# per location across runs. The file lives in the config folder, not the output folder:
# make_output_subdirectory deletes the output folder at the start of every GIS run.
# Keys include the geocoder settings that change the answer (country bias, area, restrict,
# featuretype), so "Paris" biased to the US and "Paris" unbiased are cached separately.
# Failures caused by the service (timeouts, HTTP 403/429) are never cached, only real misses.
_GEOCODE_CACHE_FILENAME = "GIS_geocode_cache.json"
_GEOCODE_CACHE_VERSION = 2  # entries are {"key": [lat, lng, address]}; older files are discarded
_GEOCODE_CACHE = {}  # cache key → [lat, lng, address]
_GEOCODE_CACHE_PATH = ""  # set in geocode()
_GEOCODE_CACHE_DIRTY = False


def _geocode_cache_path(cache_dir=None):
    if cache_dir is None:
        cache_dir = GUI_IO_util.configPath
    return os.path.join(cache_dir, _GEOCODE_CACHE_FILENAME)


def _geocode_cache_key(location_str, geocoder, country_bias="", area="", restrict=False, featuretype=""):
    return "|".join(
        [
            str(geocoder),
            str(country_bias or ""),
            str(area or "").replace(" ", ""),
            "1" if restrict else "0",
            str(featuretype or ""),
            str(location_str),
        ]
    )


def _load_geocode_cache(cache_dir=None):
    global _GEOCODE_CACHE, _GEOCODE_CACHE_PATH, _GEOCODE_CACHE_DIRTY
    _GEOCODE_CACHE_PATH = _geocode_cache_path(cache_dir)
    _GEOCODE_CACHE = {}
    _GEOCODE_CACHE_DIRTY = False
    if os.path.isfile(_GEOCODE_CACHE_PATH):
        try:
            with open(_GEOCODE_CACHE_PATH, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and data.get("version") == _GEOCODE_CACHE_VERSION:
                _GEOCODE_CACHE = data.get("entries", {})
            print(f"  Geocode cache loaded: {len(_GEOCODE_CACHE)} cached locations from {_GEOCODE_CACHE_PATH}")
        except Exception as e:
            print(f"  WARNING: Could not read geocode cache {_GEOCODE_CACHE_PATH}: {e}")


def _save_geocode_cache():
    global _GEOCODE_CACHE_DIRTY
    if _GEOCODE_CACHE_DIRTY and _GEOCODE_CACHE_PATH:
        try:
            os.makedirs(os.path.dirname(_GEOCODE_CACHE_PATH), exist_ok=True)
            # write to a temporary file first so an interrupted run cannot leave a half-written cache
            tmp_path = _GEOCODE_CACHE_PATH + ".tmp"
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(
                    {"version": _GEOCODE_CACHE_VERSION, "entries": _GEOCODE_CACHE}, f, ensure_ascii=False, indent=1
                )
            os.replace(tmp_path, _GEOCODE_CACHE_PATH)
        except Exception as e:
            print(f"  WARNING: Could not save geocode cache: {e}")
        _GEOCODE_CACHE_DIRTY = False


def _cache_get(key):
    """Return (lat, lng, address) from cache, or None."""
    entry = _GEOCODE_CACHE.get(key)
    if entry:
        return entry[0], entry[1], entry[2]
    return None


def _cache_put(key, lat, lng, address):
    global _GEOCODE_CACHE_DIRTY
    _GEOCODE_CACHE[key] = [lat, lng, address]
    _GEOCODE_CACHE_DIRTY = True


_CONTINENTS = ("Africa", "Antarctica", "Asia", "Australia", "Europe", "Oceania", "North America", "South America")


def _nominatim_featuretype(location_str, NER_Tag):
    """Map the NER tag to a Nominatim featuretype ('' = no filter)."""
    # CoreNLP NER tag for continents is often wrong and as a result Nominatim geocodes them wrongly
    #   Nominatim has no 'continent' featuretype (only country, state, city, settlement):
    #   with it, South America was found in Florida. Unfiltered, continents are found.
    if location_str in _CONTINENTS:
        return ""
    return {"COUNTRY": "country", "STATE_OR_PROVINCE": "state", "CITY": "city"}.get(NER_Tag, "")


# multi_name_locations is provided in the NLP Suite lib/wordLists to make sure that multiple name locations are processed correctly
# e.g., China, People's Republic of China, US, U.S., United States, United States of America
multi_name_locations = csv_words_util.read_csv(os.path.join(GUI_IO_util.wordLists_libPath, "multi_name_locations.csv"))

# Build lookup dictionary for fast location alias matching (instead of iterating through rows for every location)
_location_alias_lookup = {}
try:
    for _, row in multi_name_locations.iterrows():
        multi_name_location = str(row.iloc[0]).split(", ")
        standard_name = row["Location single name"]
        ner_tag = row.get("NER_Tag", "")
        ner_tag_nominatim = row.get("NER_Tag_Nominatim", "")
        for loc_name in multi_name_location:
            _location_alias_lookup[loc_name] = (standard_name, ner_tag, ner_tag_nominatim)
except Exception as e:
    print(f"Warning: Could not build location alias lookup: {e}")
    _location_alias_lookup = {}

# TODO
# geocode(query, exactly_one=True, timeout=DEFAULT_SENTINEL, limit=None, addressdetails=False, language=False, geometry=None, extratags=False, country_codes=None, viewbox=None, bounded=None)
# Return a location point by address.
# Parameters:
# query (dict or str) –
# The address, query or a structured query you wish to geocode.
# Changed in version 1.0.0: For a structured query, provide a dictionary whose keys are one of: street, city, county, state, country, or postalcode. For more information, see Nominatim’s documentation for structured requests:
# https://wiki.openstreetmap.org/wiki/Nominatim

# processes one loc at a time; only DISTINCT locations are passed to the function by geocode

# The function geocodes a list of input locations (e.g., cities) and maps them using Google Earth Pro
# The current release uses Nominatim as geocoding service
#   Since July 2018 Google requires each request to have an API key
# 		https://developers.google.com/maps/documentation/embed/get-api-key
# 		console.developers.google.com/apis

# for comparative evaluation of geocoding services
# https://dlab.berkeley.edu/blog/locating-geocoding-tool-works-you-and-your-data

# DOCUMENTATION
# https://pypi.org/project/geopy/
# https://geopy.readthedocs.io/en/stable/ geopy documentation

# geolocator will contain a string such as
# <geopy.geocoders.osm.Nominatim object at 0x00000208F97C0438>
# using the geolocator by Nominatim/Google
# compute the Google Earth kml file


# get latitude and longitude via a geocoder service
def get_geolocator(geocoder, Google_API=""):
    if geocoder == "Nominatim":
        # this will renew the SSL certificate indefinitely
        # pip install pyOpenSSL
        # pip install requests[security]
        # import ssl
        # # disable TLS certificate verification completely
        # ctx = ssl.create_default_context()
        # ctx.check_hostname = False
        # ctx.verify_mode = ssl.CERT_NONE

        geolocator = Nominatim(user_agent="NLP Suite")
        # geolocator = Nominatim(user_agent="NLP Suite", timeout=10)

    else:
        # Country specification
        # UK: domain = 'maps.google.co.uk'
        geolocator = GoogleV3(api_key=Google_API, domain="maps.google.com")
    return geolocator


# Country specification; uses 2-digit lowercase ISO_3166 country codes
# Nominatim usage policy: at most 1 request a second. Wait only for what is left of the second since the previous
# request started; sleeping a full second after each request added the request's own time on top.
_NOMINATIM_INTERVAL = 1.0
_nominatim_last_request = [None]


def _nominatim_wait():
    now = time.monotonic()
    last = _nominatim_last_request[0]
    if last is not None and now - last < _NOMINATIM_INTERVAL:
        time.sleep(_NOMINATIM_INTERVAL - (now - last))
        now = time.monotonic()
    _nominatim_last_request[0] = now


def nominatim_geocode(geolocator, loc, country_bias="", box_tuple="", restrict=False, timeout=4, featuretype=None):
    # https://geopy.readthedocs.io/en/stable/#geopy.geocoders.options
    # this will renew the SSL certificate indefinitely
    # pip install pyOpenSSL
    # pip install requests[security]

    # import ssl
    # # disable TLS certificate verification completely
    # ctx = ssl.create_default_context()
    # ctx.check_hostname = False
    # ctx.verify_mode = ssl.CERT_NONE

    # disable TLS certificate verification
    # import certifi
    # import geopy.geocoders
    # geopy.geocoders.options.default_ssl_context = ctx
    # ctx = ssl.create_default_context(cafile=certifi.where())
    # geopy.geocoders.options.default_ssl_context = ctx
    # Limits the search to a specific country or a list of countries. Country codes must be in ISO 3166-1 alpha2.
    if country_bias == "":
        country_bias = None
    # https://github.com/geopy/geopy/issues/261
    # this gives precedence to Georgia
    # bounded=1 this restricts to Georgia
    # https://developer.mapquest.com/documentation/open/nominatim-search/search/ EXPLAINS ALL PARAMS
    # Preferred area to find search results. viewbox=left,top,right,bottom
    # although given on some website the following does NOT work
    # viewbox = 34.98527546066368, -85.59790207354965, 30.770444751951388, -81.5219744485591
    # bounded can take values 0 (No, do not restrict results) or 1 (Yes, restrict results)
    # def string_to_tuples(string: str):
    """
    This function converts a string of tuples into a list of tuples
    :param string: a string of tuples, e.g. '(1,2.3),(4,5.5)'
    :return: a list of tuples, e.g. [(1,2.3),(4,5.5)]
    """
    # return [tuple(map(float, t.strip('()').split(','))) for t in string.split('),(')]

    # a retry passes back the already-parsed area (None or a list), so only parse a string
    if not box_tuple:
        box_tuple = None
    elif isinstance(box_tuple, str):
        box_tuple = box_tuple.replace(" ", "")
        box_tuple = [tuple(map(float, t.strip("()").split(","))) for t in box_tuple.split("),(")]
        # box_tuple = tuple([(34.98527546066368, -85.59790207354965), (30.770444751951388, -81.5219744485591)])
        # georgia viewbox 	34.98527546066368, -85.59790207354965 (upper left);
        # 					30.770444751951388, -81.5219744485591 (lower right)

    try:
        _nominatim_wait()
        return geolocator.geocode(
            loc,
            language="en",
            country_codes=country_bias,
            viewbox=box_tuple,
            bounded=restrict,
            timeout=timeout,
            featuretype=featuretype,
        )
    except (GeocoderInsufficientPrivileges, GeocoderRateLimited):
        # HTTP 403 (blocked) or 429 (rate-limited): retrying at once only makes it worse
        raise
    except Exception:
        print("******************************************** Nominatim TIMEOUT", timeout)
        if timeout < 20:
            # wait before retrying — Nominatim enforces 1 req/sec
            time.sleep(2)
            return nominatim_geocode(
                geolocator,
                loc=loc,
                country_bias=country_bias,
                box_tuple=box_tuple,
                restrict=restrict,
                timeout=timeout + 4,
                featuretype=featuretype,
            )
        else:
            print("Maximum number of retries to access Nominatim server exceeded in geocoding " + loc)
            raise


# featuretype (from the NER tag) narrows the search, but drops places Nominatim files under another type:
#   Leicestershire, tagged STATE_OR_PROVINCE, is a county to Nominatim, so featuretype='state' finds nothing.
#   When the filtered search finds nothing, search once more without the filter.
def nominatim_geocode_any_type(geolocator, loc, *, country_bias, box_tuple, restrict, featuretype):
    location = nominatim_geocode(
        geolocator, loc=loc, country_bias=country_bias, box_tuple=box_tuple, restrict=restrict, featuretype=featuretype
    )
    # nominatim_geocode keeps requests a second apart (Nominatim usage policy)
    if location is None and featuretype:
        location = nominatim_geocode(
            geolocator, loc=loc, country_bias=country_bias, box_tuple=box_tuple, restrict=restrict
        )
    return location


# https://developers.google.com/maps/documentation/embed/get-api-key
# console.developers.google.com/apis
def google_geocode(geolocator, loc, region=None, timeout=10):
    # print("Processing Google location for geocoding:",loc)
    # region: the country bias set in the GUI (a two-letter country code), or none
    try:
        return geolocator.geocode(loc, region=region or None, timeout=timeout)
    except GeocoderTimedOut:
        if timeout < 30:
            return google_geocode(geolocator, loc, region=region, timeout=timeout + 10)
        print("Maximum number of retries to access the Google geocoder exceeded in geocoding " + loc)
        return None


# the function processes an INPUT list of NON DISTINCT locations
#   Since you do NOT want to geocode the same location multiple times and be thrown out by the selected geocoder service
#   the function filters DISTINCT locations to be passed for processing to the function nominatim_geocode
# Expects to have a list with sub lists containing [filename, location name 1, loc name 2...]
# creates csv file of geocoded values
# called by GIS_Google_Earth_util
# return 2 filenames of csv files of geocoded and non-geocoded locations
# filenames are '' if empty, perhaps for a permission error


def pin_description(fields):
    """The html description of a Google Earth pin: one bold label and value per field that has a value; empty
    fields, None and NaN (an empty cell pandas read) are left out, and a date keeps only its day (#1289)."""
    parts = []
    for label, value in fields:
        text = "" if value is None else str(value).strip()
        if text == "" or text.lower() == "nan":
            continue
        if label == "Date":
            text = text.split(" ")[0]
        parts.append("<i><b>" + label + "</b></i>: " + text + "<br/><br/>")
    return "".join(parts)


def process_geocoded_data_for_kml(
    window,
    locations,
    inputFilename,
    outputDir,
    locationColumnName,
    description_csv_field_var_list,
    encodingValue,
    geocoder,
):
    if locationColumnName != "":
        locName = locationColumnName
    else:
        locName = "Location"

    inputIsCoNLL, inputIsGeocoded, withHeader, headers, datePresent, filenamePositionInCoNLLTable = (
        GIS_file_check_util.CoNLL_checker(inputFilename)
    )

    if "Google" in geocoder and not inputIsGeocoded:
        Google_API = GIS_pipeline_util.getGoogleAPIkey(window, "Google-geocode-API_config.csv")
        # if Google_API == '':
        # 	return Google_API
    kml = simplekml.Kml()
    icon_url = GIS_Google_pin_util.pin_icon_select("Pushpins", "red")
    kmloutputFilename = inputFilename.replace(".csv", ".kml")
    head, tail = os.path.split(kmloutputFilename)
    # when you are processing a csv file in input separately from the regular input file,
    # 	you do not want to save the kml file in the input directory of the csv file
    # 	but in the regular output directory
    kmloutputFilename = outputDir + os.sep + tail

    input_df = csv_words_util.read_csv(inputFilename, encoding=encodingValue, on_bad_lines="skip")
    # input_df = input_df[['Location', 'Latitude', 'Longitude']]
    input_df = input_df.reset_index()
    for index, row in input_df.iterrows():
        location = row[locName]
        lat = row["Latitude"]
        lng = row["Longitude"]
        if datePresent:
            date = row["Date"]

        if "Date" in headers:
            date = row["Date"]

        if "Document" in headers:
            document = row["Document"]
        else:
            document = ""

        if "Summary" in headers:
            summary = row["Summary"]
        else:
            summary = ""

        if "Sentence" in headers:
            sentence = row["Sentence"]
        else:
            sentence = ""

        if "Event" in headers:
            event = row["Event"]
        else:
            event = ""

        if "Sentence" not in headers and "Event" not in headers:
            if description_csv_field_var_list[0] != "":
                sentence = row[description_csv_field_var_list[0]]

        # TODO MINO GIS create kml record
        print(
            "   Processing geocoded record for kml file for Google Earth Pro "
            + str(index + 1)
            + "/"
            + str(len(input_df.index))
        )
        pnt = kml.newpoint(coords=[(lng, lat)])
        pnt.style.iconstyle.icon.href = icon_url
        # putting the location on the map creates a VERY busy map
        # pnt.name = location
        pnt.style.labelstyle.scale = "1"
        # pnt.style.labelstyle.color = simplekml.Color.rgb(int(r_value), int(g_value), int(b_value))
        # the code would break if no sentence is passed (e.g., from DB_PC-ACE)
        # an empty field (pandas reads it as NaN, a float) made the string concatenation fail, and the description
        #   was dropped altogether: pins showed no Location, Date or Document (#1289)
        pnt.description = pin_description(
            [
                ("Location", location),
                ("Date", date if datePresent else ""),
                ("Document", document),
                ("Summary", summary),
                ("Sentence", sentence),
                ("Event", event),
            ]
        )
        # TODO MINO GIS date option
        if datePresent:
            try:
                GEPdateFormat = convertToGEP(date)
            except Exception:
                print(date)
                GEPdateFormat = ""
            pnt.timespan.begin = GEPdateFormat
            pnt.timespan.end = GEPdateFormat

    try:
        kml.save(kmloutputFilename)
    except Exception:
        mb.showwarning(
            title="kml file save failure",
            message="Saving the kml file failed. A typical cause of failure is is bad characters in the input text/csv file(s) (e.g, 'LINE TABULATION' or 'INFORMATION SEPARATOR ONE' characters).\n\nThe GIS KML script will now try to automattically clean the kml file, save it in safe mode, and open the kml file in Google Earth Pro.\n\nIf the file cleaning was successful, the map will display correctly. If not, Google Earth Pro will open exactly on the bad character position. Remove the character and save the file. But, you should really clean the original input txt/csv file.",
        )
        # Save kml regardless of validity. Let the user find any bad characters.
        kml.save(kmloutputFilename, False)
        # Clean out any "LINE TABULATION" and "INFORMATION SEPARATOR ONE" characters from the input (causes error with KML).
        with open(kmloutputFilename, "r+", encoding="utf_8", errors="ignore") as kmlfile:
            content = kmlfile.read()
            content = content.replace("\u000b", "")
            content = content.replace("\u001f", "")
            kmlfile.seek(0)
            kmlfile.write(content)
            kmlfile.truncate()
    return kmloutputFilename


def location_NER_tag(item, inputIsCoNLL, datePresent):
    """The NER tag of one row of locations.

    A CoNLL table has it in column 1. A csv of locations has it in column 1 too, unless the csv carries
    dates, which come first: [location, date, NER tag, sentence, document].
    """
    if not inputIsCoNLL and datePresent:
        return item[2]
    return item[1]


def geocode(
    window,
    locations,
    inputFilename,
    outputDir,
    locationColumnName,
    geocoder,
    country_bias,
    area,
    restrict,
    encodingValue,
):

    if not IO_internet_util.check_internet_availability_warning("GIS geocoder"):
        return "", "", "", ""  # empty output files

    # Load persistent disk cache (survives across runs)
    _load_geocode_cache()
    serviceErrors = []  # (location, error) for lookups the geocoder service failed on; not cached

    distinctGeocodedLocations = {}
    distinctGeocodedList = []
    notGeocodedList = []
    notGeocodedFull = []
    locationsNotFound = 0
    geocoded_count = 0
    index = 0

    if "Google" in geocoder:
        Google_API = GIS_pipeline_util.getGoogleAPIkey(window, "Google-geocode-API_config.csv")
    else:
        Google_API = ""

    geolocator = get_geolocator(geocoder, Google_API)
    kml = simplekml.Kml()
    icon_url = GIS_Google_pin_util.pin_icon_select("Pushpins", "red")

    inputIsCoNLL, inputIsGeocoded, withHeader, headers, datePresent, filenamePositionInCoNLLTable = (
        GIS_file_check_util.CoNLL_checker(inputFilename)
    )
    input_df = csv_words_util.read_csv(inputFilename, encoding=encodingValue, on_bad_lines="skip")

    startTime = IO_user_interface_util.timed_alert(
        window,
        2000,
        "GIS geocoder",
        "Started geocoding locations via the online service '" + geocoder + "' at",
        True,
        "",
        True,
        "",
        True,
    )
    # if geocoder=='Nominatim':
    # 	config_filename='GIS-geocode_config.csv'
    # 	reminders_util.checkReminder(scriptName,["GIS Nominatim geocoder"],'',True)

    geoName = "geo-" + str(geocoder[:3])
    geocodedLocationsOutputFilename = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "GIS", geoName, locationColumnName, "", "", False, True
    )
    locationsNotFoundoutputFilename = IO_files_util.generate_output_file_name(
        inputFilename, "", outputDir, ".csv", "GIS", geoName, "LOCATIONS_not-found", locationColumnName, "", False, True
    )
    # locationsNotFoundoutputFilename = locationsNotFoundoutputFilename.replace('LOCATIONS', 'LOCATIONS_not-found')

    locationsNotFoundNonDistinctoutputFilename = IO_files_util.generate_output_file_name(
        inputFilename,
        "",
        outputDir,
        ".csv",
        "GIS",
        geoName,
        "LOCATIONS_Not-Found-Non-Distinct",
        locationColumnName,
        "",
        False,
        True,
    )
    # locationsNotFoundNonDistinctoutputFilename = locationsNotFoundNonDistinctoutputFilename.replace('LOCATIONS', 'LOCATIONS_Not-Found-Non-Distinct')
    # TODO MINO GIS create kml record
    kmloutputFilename = geocodedLocationsOutputFilename.replace(".csv", ".kml")

    if locations == "":
        outputCsvLocationsOnly = ""
        if inputIsCoNLL:
            outputCsvLocationsOnly = IO_files_util.generate_output_file_name(
                inputFilename, "", outputDir, ".csv", "GIS", "NER_locations", "", "", "", False, True
            )
            locations = GIS_location_util.extract_NER_locations(window, inputFilename, encodingValue, datePresent)
        else:
            # locations is a list of names of locations
            locations = GIS_location_util.extract_csvFile_locations(
                window, inputFilename, withHeader, locationColumnName, encodingValue, datePresent, 0
            )

        if locations == None or len(locations) == 0:
            # Check if this is SVO data with no locations linked to SVOs
            if "SVO" in inputFilename.upper():
                mb.showinfo(
                    title="No locations in SVO",
                    message="No locations were found linked to SVO (Subject-Verb-Object) triples.\n\n"
                    "Although NER may have extracted locations from the text, none of them appear in the Subject-Verb-Object extractions.\n\n"
                    "The GIS geocoding process only geocodes locations that are part of SVO relationships.\n\n"
                    "Check your SVO results to confirm.",
                )
            return "", "", "", ""  # empty output files

    # define variable
    NER_Tag = ""

    csvfile = IO_files_util.openCSVFile(geocodedLocationsOutputFilename, "w", encodingValue)
    if csvfile == "":  # permission error
        return "", "", "", ""  # empty output files
    csvfileNotFound = IO_files_util.openCSVFile(locationsNotFoundoutputFilename, "w", encodingValue)
    if csvfileNotFound == "":  # permission error
        return "", "", "", ""  # empty output files
    csvfileNotFoundNonDistinct = IO_files_util.openCSVFile(
        locationsNotFoundNonDistinctoutputFilename, "w", encodingValue
    )
    if csvfileNotFoundNonDistinct == "":  # permission error
        return "", "", "", ""  # empty output files
    geowriter = csv.writer(csvfile)
    geowriterNotFound = csv.writer(csvfileNotFound)
    geowriterNotFoundNonDistinct = csv.writer(csvfileNotFoundNonDistinct)

    # insert headers
    if inputIsCoNLL:  # the filename, sentence, date were exported
        if datePresent:
            # always use the locationColumnName variable passed by algorithms to make sure locations are then matched
            geowriter.writerow(
                [
                    "Location",
                    "NER",
                    "Latitude",
                    "Longitude",
                    "Address",
                    "Country from Geocoder",
                    "Sentence ID",
                    "Sentence",
                    "Document ID",
                    "Document",
                    "Date",
                ]
            )
        else:
            # always use the locationColumnName variable passed by algorithms to make sure locations are then matched
            geowriter.writerow(
                [
                    "Location",
                    "NER",
                    "Latitude",
                    "Longitude",
                    "Address",
                    "Country from Geocoder",
                    "Sentence ID",
                    "Sentence",
                    "Document ID",
                    "Document",
                ]
            )
    # always use the locationColumnName variable passed by algorithms to make sure locations are then matched
    elif datePresent == True:
        # geowriter.writerow(['Location','NER','Latitude','Longitude','Address','Country from Geocoder','Date'])
        geowriter.writerow(
            [
                "Location",
                "NER",
                "Latitude",
                "Longitude",
                "Address",
                "Country from Geocoder",
                "Date",
                "Sentence",
                "Document",
            ]
        )
    else:
        geowriter.writerow(
            [
                "Location",
                "NER",
                "Latitude",
                "Longitude",
                "Address",
                "Country from Geocoder",
            ]
        )

    geowriterNotFound.writerow(["Location", "NER"])
    geowriterNotFoundNonDistinct.writerow(["Location", "NER"])

    # CYNTHIA
    # ; added in SVO list of locations in SVO output (e.g., Los Angeles; New York; Washington)
    tmp_loc = []
    for item in locations:
        if ";" in item[0]:
            sep_locs = item[0].split(";")
            for l in sep_locs:
                tmp_loc.append([l] + item[1:])
        else:
            tmp_loc.append(item)
    locations = tmp_loc
    skipNext = False
    index_list = []
    index_locations = 0
    for item in locations:
        index_locations += 1  # items in locations are NOT DISTINCT
        date = sentence = document = ""  # not every input has them (e.g., a csv of locations without dates)
        if skipNext:
            continue
        if not pd.isna(item[0]) and str(item[0]) != "":
            currRecord = str(index_locations) + "/" + str(len(locations))
            if len(item) == 1:
                print(
                    "Processing location " + currRecord + " for geocoding: " + str(item[0]) + " (NO NER tag available)"
                )
                continue
            else:
                print(
                    "Processing location "
                    + currRecord
                    + " for geocoding: "
                    + str(item[0])
                    + " (NER tag: "
                    + str(location_NER_tag(item, inputIsCoNLL, datePresent))
                    + ")"
                )
            # for CoNLL tables as input rows & columns
            #   refer to the four fields exported by the NER locator
            if inputIsCoNLL:  # the filename was exported in GIS_location_util
                itemToGeocode = item[0]  # location in FORM
                NER_Tag = location_NER_tag(item, inputIsCoNLL, datePresent)  # location in NER
                sentenceID = item[2]
                sentence = item[3]
                documentID = item[4]
                document = item[5]
                if datePresent == True:
                    date = item[6]
                    # If date is empty or 'nan', try to extract from document filename
                    if pd.isna(date) or date == "" or date == "nan":
                        date = extract_date_from_filename(document)
            else:  # not CoNLL
                itemToGeocode = item[0]
                NER_Tag = location_NER_tag(item, inputIsCoNLL, datePresent)
                if datePresent:
                    date = item[1]
                    # If date is empty or 'nan', try to extract from document
                    if pd.isna(date) or date == "" or date == "nan":
                        try:
                            doc = item[4] if len(item) > 4 else ""
                            date = extract_date_from_filename(doc)
                        except Exception:
                            date = ""
                if NER_Tag == "COUNTRY":
                    NER_Tag_Nominatim = "country"
                elif NER_Tag == "STATE_OR_PROVINCE":
                    NER_Tag_Nominatim = "state"
                elif NER_Tag == "CITY":
                    NER_Tag_Nominatim = "city"
                if datePresent:
                    sentence = item[3]
                    document = os.path.split(IO_csv_util.undressFilenameForCSVHyperlink(item[4]))[1]
                else:
                    # code breaks when geocoding PC-ACE_data
                    try:
                        sentence = item[2]
                        document = os.path.split(IO_csv_util.undressFilenameForCSVHyperlink(item[3]))[1]
                    except Exception:
                        sentence = ""
                        document = ""
            # avoid repetition so as not to access the geocoder service several times for the same location;
            # 	location already in list
            if itemToGeocode in distinctGeocodedList:
                # print(len(distinctGeocodedList))
                # print("   Geocoding NON-DISTINCT location: " + itemToGeocode)
                # multi_name_locations is provided in the NLP Suite lib/wordLists to make sure that multiple name locations are processed correctly
                # e.g., China, People's Republic of China, US, U.S., United States, United States of America
                # Fast lookup instead of iterating through all rows
                if itemToGeocode in _location_alias_lookup:
                    standard_name, ner_tag, ner_tag_nominatim = _location_alias_lookup[itemToGeocode]
                    itemToGeocode = standard_name
                    NER_tag = ner_tag
                    NER_tag_nominatim = ner_tag_nominatim
                if itemToGeocode in notGeocodedList:
                    notGeocodedList.append(itemToGeocode)
                    notGeocodedFull.append((itemToGeocode, NER_Tag))
                    lat = lng = 0  # TODO set 0 for lat and lng since itemToGeocode is in notGeocodedList
                else:
                    lat = distinctGeocodedLocations[itemToGeocode][0]
                    lng = distinctGeocodedLocations[itemToGeocode][1]
                    address = distinctGeocodedLocations[itemToGeocode][2]
                    address_list = address.split(",")
                    country_geocoder = address_list[-1].strip()
            else:
                print("   Geocoding DISTINCT location: " + itemToGeocode, end="", flush=True)
                # Fast lookup instead of iterating through all rows
                if itemToGeocode in _location_alias_lookup:
                    standard_name, ner_tag, ner_tag_nominatim = _location_alias_lookup[itemToGeocode]
                    itemToGeocode = standard_name
                    NER_tag = ner_tag
                    NER_tag_nominatim = ner_tag_nominatim
                distinctGeocodedList.append(itemToGeocode)

                # ── Check persistent disk cache first ──────────────────
                NER_Tag_Nominatim = _nominatim_featuretype(itemToGeocode, NER_Tag) if geocoder == "Nominatim" else ""
                cache_key = _geocode_cache_key(itemToGeocode, geocoder, country_bias, area, restrict, NER_Tag_Nominatim)
                cached = _cache_get(cache_key)
                if cached is not None:
                    lat, lng, address = cached
                    if lat != 0 and lng != 0:
                        distinctGeocodedLocations[itemToGeocode] = (lat, lng, address)
                        address_list = address.split(",")
                        country_geocoder = address_list[-1].strip()
                        print(f" -> ({lat}, {lng}) [cached]")
                    else:
                        locationsNotFound += 1
                        geowriterNotFound.writerow([itemToGeocode, NER_Tag])
                        notGeocodedList.append(itemToGeocode)
                        notGeocodedFull.append((itemToGeocode, NER_Tag))
                        print(" NOT FOUND (cached)")
                # ── Not in cache → call geocoder ───────────────────────
                elif geocoder == "Nominatim":
                    service_error = None
                    try:
                        location = nominatim_geocode_any_type(
                            geolocator,
                            itemToGeocode,
                            country_bias=country_bias,
                            box_tuple=area,
                            restrict=restrict,
                            featuretype=NER_Tag_Nominatim,
                        )
                    except Exception as e:
                        location = None
                        service_error = e
                        serviceErrors.append((itemToGeocode, e))
                    if location is not None:
                        lat, lng, address = location.latitude, location.longitude, location.address
                        _cache_put(cache_key, lat, lng, address)
                        print(f" -> ({lat}, {lng})")
                    else:
                        lat, lng, address = 0, 0, " LOCATION NOT FOUND BY " + geocoder
                        locationsNotFound = locationsNotFound + 1
                        geowriterNotFound.writerow([itemToGeocode, NER_Tag])
                        notGeocodedList.append(itemToGeocode)
                        notGeocodedFull.append((itemToGeocode, NER_Tag))
                        if service_error is None:
                            # a real miss: Nominatim answered and found nothing
                            _cache_put(cache_key, 0, 0, address)
                            print(" NOT FOUND")
                        else:
                            print(
                                f" NOT GEOCODED, geocoder error ({type(service_error).__name__}); will retry next run"
                            )
                    # Save cache periodically (every 50 locations)
                    if len(distinctGeocodedList) % 50 == 0:
                        _save_geocode_cache()
                else:
                    location = google_geocode(geolocator, itemToGeocode, country_bias)
                # location is None when not found — extract lat/lng for non-cached paths
                if cached is None and geocoder != "Nominatim":
                    try:  # use a try/except in case requests do not give results
                        lat, lng, address = (
                            location.latitude,
                            location.longitude,
                            location.address,
                        )  # extracting lat from the request results
                        print(f" -> ({lat}, {lng})")
                    except Exception:
                        lat, lng, address = 0, 0, " LOCATION NOT FOUND BY " + geocoder
                        locationsNotFound = locationsNotFound + 1
                        geowriterNotFound.writerow([itemToGeocode, NER_Tag])
                        notGeocodedList.append(itemToGeocode)
                        notGeocodedFull.append((itemToGeocode, NER_Tag))
                        print(" NOT FOUND")
                if lat != 0 and lng != 0:
                    distinctGeocodedLocations[itemToGeocode] = (lat, lng, address)
                    lat = distinctGeocodedLocations[itemToGeocode][0]
                    lng = distinctGeocodedLocations[itemToGeocode][1]
                    address = distinctGeocodedLocations[itemToGeocode][2]
                    address_list = address.split(",")
                    country_geocoder = address_list[-1].strip()
            # print(currRecord + itemToGeocode + str(lat) + str(lng) + address+"\n")
            # WRITE THE RECORD -----------------------------------------------------------------
            # Always write the record (even if geocoding failed) to preserve location data
            if lat != 0 and lng != 0:
                geocoded_count += 1
                if inputIsCoNLL:
                    if datePresent:
                        geowriter.writerow(
                            [
                                itemToGeocode,
                                NER_Tag,
                                lat,
                                lng,
                                address,
                                country_geocoder,
                                sentenceID,
                                sentence,
                                documentID,
                                document,
                                date,
                            ]
                        )
                    else:
                        geowriter.writerow(
                            [
                                itemToGeocode,
                                NER_Tag,
                                lat,
                                lng,
                                address,
                                country_geocoder,
                                sentenceID,
                                sentence,
                                documentID,
                                document,
                            ]
                        )
                elif datePresent:
                    # header is [...,'Date','Sentence','Document']; write all three so they
                    # appear in the geocoded csv (and therefore in the folium popups)
                    geowriter.writerow(
                        [itemToGeocode, NER_Tag, lat, lng, address, country_geocoder, date, sentence, document]
                    )
                else:
                    geowriter.writerow([itemToGeocode, NER_Tag, lat, lng, address, country_geocoder])

                # Create KML point for successfully geocoded location
                print("   Processing geocoded record for kml file for Google Earth Pro")
                pnt = kml.newpoint(coords=[(lng, lat)])
                pnt.style.iconstyle.icon.href = icon_url
                pnt.style.labelstyle.scale = "1"
                # pnt.style.labelstyle.color = simplekml.Color.rgb(int(r_value), int(g_value), int(b_value))
                # build the description from only the fields that have a value (skip empty Date/
                # Document/Sentence so we never print a bare 'Sentence:' label, e.g. for NER output)
                pnt.description = pin_description(
                    [("Location", itemToGeocode), ("Date", date), ("Document", document), ("Sentence", sentence)]
                )

                if datePresent:
                    try:
                        GEPdateFormat = convertToGEP(date)
                    except Exception:
                        print(date)
                        GEPdateFormat = ""
                    pnt.timespan.begin = GEPdateFormat
                    pnt.timespan.end = GEPdateFormat
            # Geocoding failed — preserve location name with empty coordinates (no KML point created)
            elif inputIsCoNLL:
                if datePresent:
                    geowriter.writerow(
                        [
                            itemToGeocode,
                            NER_Tag,
                            "",
                            "",
                            "Geocoding failed",
                            "",
                            sentenceID,
                            sentence,
                            documentID,
                            document,
                            date,
                        ]
                    )
                else:
                    geowriter.writerow(
                        [
                            itemToGeocode,
                            NER_Tag,
                            "",
                            "",
                            "Geocoding failed",
                            "",
                            sentenceID,
                            sentence,
                            documentID,
                            document,
                        ]
                    )
            elif datePresent:
                geowriter.writerow([itemToGeocode, NER_Tag, "", "", "Geocoding failed", "", date, sentence, document])
            else:
                geowriter.writerow([itemToGeocode, NER_Tag, "", "", "Geocoding failed", ""])

    [geowriterNotFoundNonDistinct.writerow([item[0], item[1]]) for item in notGeocodedFull]
    csvfile.close()
    csvfileNotFound.close()
    csvfileNotFoundNonDistinct.close()
    # TODO MINO GIS create kml record
    # only create a kml map when at least one location was actually geocoded
    if geocoded_count > 0:
        try:
            kml.save(kmloutputFilename)
        except Exception:
            mb.showwarning(
                title="kml file save failure",
                message="Saving the kml file failed. A typical cause of failure is is bad characters in the input text/csv file(s) (e.g, 'LINE TABULATION' or 'INFORMATION SEPARATOR ONE' characters).\n\nThe GIS KML script will now try to automattically clean the kml file, save it in safe mode, and open the kml file in Google Earth Pro.\n\nIf the file cleaning was successful, the map will display correctly. If not, Google Earth Pro will open exactly on the bad character position. Remove the character and save the file. But, you should really clean the original input txt/csv file.",
            )
            # Save kml regardless of validity. Let the user find any bad characters.
            kml.save(kmloutputFilename, False)
            # Clean out any "LINE TABULATION" and "INFORMATION SEPARATOR ONE" characters from the input (causes error with KML).
            with open(kmloutputFilename, "r+", encoding="utf_8", errors="ignore") as kmlfile:
                content = kmlfile.read()
                content = content.replace("\u000b", "")
                content = content.replace("\u001f", "")
                kmlfile.seek(0)
                kmlfile.write(content)
                kmlfile.truncate()
    else:
        # no geocoded points -> do not produce a kml file
        kmloutputFilename = ""

    # surface an empty result with an accurate, context-aware message
    if geocoded_count == 0:
        is_svo = "SVO" in str(inputFilename)
        if len(locations) == 0:
            # nothing was available to geocode
            if is_svo:
                msg = (
                    "No locations were found to geocode.\n\n"
                    "For the SVO tool this means that although the NER step may have found locations "
                    "in the corpus, NONE of them are attached to the extracted SVO triples - a location "
                    "is mapped only when it occurs in a sentence that produced a Subject-Verb-Object (SVO) triple.\n\n"
                    "Input file:\n" + str(inputFilename)
                )
            else:
                msg = (
                    "No locations were found to geocode.\n\n"
                    "The input contained no recognized location NER tags (GPE for spaCy/Stanza; "
                    "LOCATION/CITY/STATE_OR_PROVINCE/COUNTRY for Stanford CoreNLP), or the location "
                    "column was not recognized (expected 'Location', 'Word', or 'Form').\n\n"
                    "Input file:\n" + str(inputFilename)
                )
            mb.showwarning(title="No locations to geocode", message=msg)
        else:
            # locations WERE found but none could be geocoded -> a geocoding problem, not a missing-location one
            mb.showwarning(
                title="No locations geocoded",
                message=str(len(locations)) + " location(s) were found in the input, but NONE could be geocoded.\n\n"
                "This is a geocoding problem, not a missing-location problem:\n"
                "  1. Your internet connection or the geocoding service ('" + str(geocoder) + "') is unavailable "
                "or rate-limited (Nominatim allows about 1 request per second; large location lists can be throttled).\n"
                "  2. The place names could not be matched by the geocoder (check spelling/format).\n\n"
                "The locations that were not geocoded are listed in the LOCATIONS_not-found csv file.\n\n"
                "Input file:\n" + str(inputFilename),
            )

    if locationsNotFound == 0:
        locationsNotFoundoutputFilename = ""  # used NOT to open the file since there are NO errors
    elif locationsNotFound == index_locations or locationsNotFound == len(distinctGeocodedList):
        geocodedLocationsOutputFilename = ""  # used NOT to open the file since there are no records
        # Show helpful message to user about why geocoding failed
        mb.showwarning(
            title="Geocoding Failed",
            message="The online geocoding service could not find coordinates for any of your locations.\n\n"
            "This can happen because:\n"
            "• Your internet connection is slow or disconnected\n"
            "• The geocoding service is temporarily unavailable\n"
            "• The location names don't match real places\n\n"
            "Please:\n"
            "1. Check your internet connection\n"
            "2. Try again in a few moments\n"
            "3. Check that your location names are spelled correctly\n\n"
            "If the problem continues, try using Nominatim geocoder instead of Google.",
        )
    # Save geocode cache to disk for future runs
    _save_geocode_cache()
    if serviceErrors:
        first_location, first_error = serviceErrors[0]
        mb.showwarning(
            title="Geocoder service errors",
            message=str(len(serviceErrors))
            + " location(s) were NOT geocoded because the '"
            + str(geocoder)
            + "' service failed, not because the place names are wrong (first: "
            + str(first_location)
            + ", "
            + type(first_error).__name__
            + ": "
            + str(first_error)
            + ").\n\n"
            "An HTTP 403 means the service blocked these requests; 429 means too many requests.\n\n"
            "These locations were not saved to the geocode cache, so running the GIS pipeline again later "
            "will retry only them.",
        )

    IO_user_interface_util.timed_alert(
        window,
        2000,
        "GIS geocoder",
        "Finished geocoding " + str(len(locations)) + " locations via the online service '" + geocoder + "' at",
        True,
        str(locationsNotFound)
        + " location(s) was/were NOT geocoded out of "
        + str(index_locations)
        + ". The list will be displayed as a csv file.\n\nPlease, check your locations and try again.\n\nA Google Earth Pro kml map file will now be produced for all successfully geocoded locations.",
        True,
        startTime,
        True,
    )
    return (
        geocodedLocationsOutputFilename,
        locationsNotFoundoutputFilename,
        locationsNotFoundNonDistinctoutputFilename,
        kmloutputFilename,
    )


# TODO MINO GIS date option
# convert date to Google Earth Pro date (GEP)
def convertToGEP(date):
    GEPdateFormat = ""
    # if 'float' in str(type(date)): # this occurs when dealing with an integer YEAR only
    # 	date=str(int(date))
    # if 'int' in str(type(date)): # this occurs when dealing with an integer YEAR only
    # 	date=str(int(date))
    if not pd.isna(date) and date != "":
        if "float" in str(type(date)):  # this occurs when dealing with an integer YEAR only
            date = str(float(date))
        if "int" in str(type(date)):  # this occurs when dealing with an integer YEAR only
            date = str(int(date))
        fmts = (
            "%Y",
            "%y",
            "%Y-%m-%d",
            "%y-%m-%d",
            "%Y-%m",
            "%y-%m",
            "%Y-%B-%d",
            "%y-%B-%d",
            "%Y-%b-%d",
            "%y-%b-%d",
            "%Y-%B",
            "%y-%B",
            "%Y-%b",
            "%y-%b%m-%d-%Y",
            "%m-%d-%y",
            "%d-%m-%Y",
            "%d-%m-%y",
            "%m-%Y",
            "%m-%y",
            "%B-%d-%Y",
            "%B-%d-%y",
            "%b-%d-%Y",
            "%b-%d-%y",
            "%d-%B-%Y",
            "%d-%B-%y",
            "%d-%b-%Y",
            "%d-%b-%y",
            "%m-%Y",
            "%m-%y",
            "%B-%Y",
            "%B-%y",
            "%b-%Y",
            "%b-%y",
        )
        for e in date.splitlines():
            for fmt in fmts:
                try:
                    t = datetime.strptime(e, fmt)
                    break
                except ValueError:
                    pass
        try:
            currentDateFormat = dateutil.parser.parse(date)
        except Exception:
            mb.showerror(
                title="Date error",
                message="There was an error in processing the date '"
                + date
                + "'.\n\nThe date format '"
                + fmt
                + "' was automatically applied to process the date, where format values are as follows:\n%B or %b   alphabetic month name in full or first 3 characters;\n%m   2-digit month (1 to 12);\n%d   2-digit day of the month (1 to 31);\n%Y   4-digit and %y 2-digit year (1918, 18).\n\nBut... either\n1.   the format automatically applied is incorrect for the date;\n2.   the date is in unrecognized format (e.g., it contains time besides date);\n3.   the date is prior to 1900. The library 'strftime' used here to deal with dates cannot process dates prior to 1900 in Windows.",
            )
        # years before 1900 cannot be used
        # pre 1900 dates may give a problem in Windows: ValueError: format %y requires year >= 1900 on Windows
        try:
            GEPdateFormat = currentDateFormat.strftime("%Y-%m-%d")
        except Exception:
            mb.showerror(
                title="Date error",
                message="There was an error in processing the date '"
                + date
                + "'.\n\nThe date format '"
                + fmt
                + "' was automatically applied to process the date, where format values are as follows:\n%B or %b   alphabetic month name in full or first 3 characters;\n%m   2-digit month (1 to 12);\n%d   2-digit day of the month (1 to 31);\n%Y   4-digit and %y 2-digit year (1918, 18).\n\nBut... either\n1.   the format automatically applied is incorrect for the date;\n2.   the date is in unrecognized format (e.g., it contains time besides date);\n3.   the date is prior to 1900. The library 'strftime' used here to deal with dates cannot process dates prior to 1900 in Windows.",
            )
        return GEPdateFormat
