---
title: "Maps (GIS): an introduction"
---

A geographic information system (GIS) puts data on a map: where things are (*Chicago, Illinois*) joined to what is said about them there. For a corpus, it shows where its stories happen and which places it talks about most.

# Running it

Going from text to a map takes three steps, and the **GIS** window does all three in one run, each a row of the window:

1. **Extract locations with** BERT, Stanza (recommended), spaCy or Stanford CoreNLP: the package's NER finds the places the text names (see [NER tags across packages](<TIPS_NLP_NER tags across packages.pdf>)).
2. **Geocode locations** finds the latitude and longitude of each place, with the **Geocoder** Nominatim (free, from OpenStreetMap) or Google (more accurate, but needs an API key: see [Google API key](<TIPS_NLP_GIS_Google API Key.pdf>)). A **Country bias** prefers places in one country (with United States, *Florence* is in Alabama, not Italy); an **Area** of two corner coordinates prefers, or with **Restrict** requires, places inside it.
3. **Map locations** draws them, with the **Software** chosen: **Python folium pin map & heatmap** (the default, nothing to install), **Proportional circle map** (a circle per place, sized by how often it is named), **Google Earth Pro**, **Google Maps**, or both Google programs. Google Maps needs an API key.

![](media/TIPS_NLP_GIS_Geographic_Information_System/gis-window-1.6.58.png)

Each step writes a csv file, and each can start from one: choose a csv file of locations (a column of names) or of coordinates (latitude and longitude) with **Select csv file of locations**, and the window skips the steps already done. So you can correct the locations or the coordinates by hand and run again.

**Map characters moving in time and geocodable space** follows the people of a narrative instead: it maps where each person is, sentence after sentence, with lines from place to place.

# Finding locations

The package chosen in **Extract locations with** finds the continents, countries, states, cities and other places the texts name. Stanford CoreNLP tags them CITY, STATE_OR_PROVINCE, COUNTRY or LOCATION; the other packages' GPE and LOC are written as LOCATION. The csv file of locations is there to be checked: NER misses places and takes some names for places (*Georgia* the woman).

The first lines of the NER file for the five sample newspaper articles (Stanza):

| Location | NER | Sentence ID | Document ID | Document |
|---|---|---|---|---|
| Baltimore | LOCATION | 12 | 1 | A Spool of Blue Thread |
| Baltimore | LOCATION | 24 | 1 | A Spool of Blue Thread |
| Flushing | LOCATION | 10 | 2 | Sweetbitter |
| New York | LOCATION | 21 | 2 | Sweetbitter |
| New York | LOCATION | 32 | 2 | Sweetbitter |
| New York | LOCATION | 55 | 2 | Sweetbitter |
| New York | LOCATION | 64 | 2 | Sweetbitter |
| Boston | LOCATION | 3 | 3 | The Fixer |

# Geocoding locations

Geocoding is the process of converting addresses (e.g., “Chicago, Illinois” or “1600 Amphitheatre Parkway, Mountain View, CA”) into geographic coordinates (like latitude 37.423021 and longitude -122.083739 for 1600 Amphitheatre Parkway, Mountain View, CA), which you can use to place markers on a map or position the map.

The NLP Suite offers two options for geocoding: Nominatim and Google. Nominatim is an open-source, freeware geocoding tool; Google is more accurate but needs an API key (see [Google API key](<TIPS_NLP_GIS_Google API Key.pdf>)). Nominatim uses **OpenStreetMap** (OSM) data to find locations on Earth by name and address (geocoding).

**The GIS pipeline produces in output, besides the maps, csv files with the geocoded locations, so that they can be checked for accuracy.**

The first locations geocoded with Nominatim:

| Location | Latitude | Longitude | Address | Document |
|---|---|---|---|---|
| Baltimore | 39.2909 | -76.6108 | Baltimore, Maryland, United States | A Spool of Blue Thread |
| Flushing | 51.4943 | 3.415 | Vlissingen, Zeeland, Netherlands | Sweetbitter |
| New York | 40.7127 | -74.006 | New York, United States | Sweetbitter |
| Boston | 42.3588 | -71.0578 | Boston, Suffolk County, Massachusetts, United States | The Fixer |
| Wyoming | 43.17 | -107.5685 | Wyoming, United States | Barkskins |
| Maine | 45.7091 | -68.859 | Maine, United States | Barkskins |
| Canada | 61.0667 | -107.9917 | Canada | Barkskins |
| New Zealand | -41.5001 | 172.8344 | New Zealand | Barkskins |

Note Flushing: the Queens neighborhood of _Sweetbitter_ was geocoded to Vlissingen (Flushing in English), in the Netherlands. Errors like this are why the geocoded csv file is there to be checked.

On geocoding, please read the following TIPS files.

[Geocoding: from place names to coordinates](<TIPS_NLP_GIS_Geocoding.pdf>)

[Geocoding with Nominatim](<TIPS_NLP_GIS_Geocoding Nominatim.pdf>)

# Mapping locations

The maps are pin maps (where each location is mapped with a specific pin) or heat maps, where most frequent locations are shown with different colors (from green, less frequent, to red, the “hottest”, most frequent locations). Heat maps are particularly useful to visualize instantly the “hottest” spots of a text.

_Python folium (Pin Map)_, the sample articles' locations

![](media/TIPS_NLP_GIS_Geographic_Information_System/folium_pin.png)

_Google Earth Pro (Pin Map)_

![](media/TIPS_NLP_GIS_Geographic_Information_System/0004-00.png)

_Google Maps (Heat Map)_

![](media/TIPS_NLP_GIS_Geographic_Information_System/0004-02.png)

On Google Earth Pro, see the following TIPS files.

[Google Earth Pro](<TIPS_NLP_GIS_Google Earth Pro.pdf>)

[Google API key](<TIPS_NLP_GIS_Google API Key.pdf>)

[Google Earth Pro: icons](<TIPS_NLP_GIS_Google Earth Pro Icon.pdf>)

[Google Earth Pro: HTML in descriptions](<TIPS_NLP_GIS_Google Earth Pro HTML.pdf>)

[Google Earth Pro: from KML to Excel](<TIPS_NLP_GIS_Google Earth Pro From KML to Excel.pdf>)

[Google Earth Pro: pop-up descriptions](<TIPS_NLP_GIS_Google Earth Pro Description.pdf>)

# References

There are several TIPS files in the NLP Suite that deal with GIS issues.

- [Geocoding: from place names to coordinates](<TIPS_NLP_GIS_Geocoding.pdf>)
- [Geocoding with Nominatim](<TIPS_NLP_GIS_Geocoding Nominatim.pdf>)
- [Google Earth Pro](<TIPS_NLP_GIS_Google Earth Pro.pdf>)
- [Google API key](<TIPS_NLP_GIS_Google API Key.pdf>)
- [Google Earth Pro: icons](<TIPS_NLP_GIS_Google Earth Pro Icon.pdf>)
- [Google Earth Pro: HTML in descriptions](<TIPS_NLP_GIS_Google Earth Pro HTML.pdf>)
- [Google Earth Pro: from KML to Excel](<TIPS_NLP_GIS_Google Earth Pro From KML to Excel.pdf>)
- [Google Earth Pro: pop-up descriptions](<TIPS_NLP_GIS_Google Earth Pro Description.pdf>)
