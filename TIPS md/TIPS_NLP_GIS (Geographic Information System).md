---
title: "Maps (GIS): an introduction"
---

# GIS (Geographic Information System): Mapping Locations

## GIS: What is it?

A geographic information system (GIS) is a system that puts data on a geographic map. GIS connects data to a map, integrating location data (where things are, e.g., “Chicago, Illinois, USA”) with all types of descriptive information (what things are like there, “I walked along Lake Michigan in Chicago on a beautiful spring day.”).

## GIS in the NLP Suite: Three Steps

Going from text to maps _automatically_ involves three steps.

1. First, you need to **extract the locations** mentioned in the text (via the NER of the NLP package selected in the setup: Stanford CoreNLP, Stanza or spaCy).

2. Second, you need to **geocode the locations**, i.e., find the latitude and longitude so that these locations can be mapped (via Nominatim or Google).

3. **Mapping** is indeed the last step in the process, a tool that, given latitude and longitude, will place a location on a map, along with any desired information (e.g., the sentence where the specific location is mentioned, a photograph of a building). By default the NLP Suite draws a pin map and a heat map with Python folium, which needs nothing installed; the Software menu also offers Google Earth Pro (pin maps) and Google Maps (heat maps, which need a Google API key).

The script GIS_main provides a complete pipeline to go from text to maps.

![](media/TIPS_NLP_GIS_Geographic_Information_System/gis_gui.png)

Other NLP Suite scripts (e.g., GIS_Google_Earth_main, SVO_main) also have geocoding capabilities. They geocode with Google when a Google geocoder API key is set up, and with Nominatim otherwise. To choose the geocoder yourself, use the GIS_main script.

Whichever option is chosen for geocoding (Nominatim or Google), the NLP Suite will carry out the geocoding automatically.

## _Finding locations (via NER)_

Given a text, you will need to find all the locations mentioned in the text. The NLP Suite relies on the NER (Named Entity Recognition) annotator of the package selected in the setup (Stanford CoreNLP, Stanza or spaCy). This annotator will extract automatically from texts, continents, countries, cities, provinces/states, and more generic locations.

The GIS pipeline produces in output, besides the maps, csv files with the extracted NER locations, so that they can be checked for accuracy.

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

## _Geocoding locations_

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

## _Mapping locations_

The NLP Suite displays maps with Python folium (the default), Google Earth Pro or Google Maps, as pin maps (where each location is mapped with a specific pin) or heat maps, where most frequent locations are shown with different colors (from green, less frequent, to red, the “hottest”, most frequent locations). Heat maps are particularly useful to visualize instantly the “hottest” spots of a text.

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

## References

There are several TIPS files in the NLP Suite that deal with GIS issues.

- [Geocoding: from place names to coordinates](<TIPS_NLP_GIS_Geocoding.pdf>)
- [Geocoding with Nominatim](<TIPS_NLP_GIS_Geocoding Nominatim.pdf>)
- [Google Earth Pro](<TIPS_NLP_GIS_Google Earth Pro.pdf>)
- [Google API key](<TIPS_NLP_GIS_Google API Key.pdf>)
- [Google Earth Pro: icons](<TIPS_NLP_GIS_Google Earth Pro Icon.pdf>)
- [Google Earth Pro: HTML in descriptions](<TIPS_NLP_GIS_Google Earth Pro HTML.pdf>)
- [Google Earth Pro: from KML to Excel](<TIPS_NLP_GIS_Google Earth Pro From KML to Excel.pdf>)
- [Google Earth Pro: pop-up descriptions](<TIPS_NLP_GIS_Google Earth Pro Description.pdf>)
