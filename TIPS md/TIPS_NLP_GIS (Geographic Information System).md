---
title: "GIS (Geographic Information System)"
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

![](media/TIPS_NLP_GIS_Geographic_Information_System/0001-10.png)

Other NLP Suite scripts (e.g., GIS_Google_Earth_main, SVO_main) also have geocoding capabilities. They geocode with Google when a Google geocoder API key is set up, and with Nominatim otherwise. To choose the geocoder yourself, use the GIS_main script.

Whichever option is chosen for geocoding (Nominatim or Google), the NLP Suite will carry out the geocoding automatically.

## _Finding locations (via NER)_

Given a text, you will need to find all the locations mentioned in the text. The NLP Suite relies on the NER (Named Entity Recognition) annotator of the package selected in the setup (Stanford CoreNLP, Stanza or spaCy). This annotator will extract automatically from texts, continents, countries, cities, provinces/states, and more generic locations.

The GIS pipeline produces in output, besides the maps, csv files with the extracted NER locations, so that they can be checked for accuracy.

![](media/TIPS_NLP_GIS_Geographic_Information_System/0002-05.png)

## _Geocoding locations_

Geocoding is the process of converting addresses (e.g., “Chicago, Illinois” or “1600 Amphitheatre Parkway, Mountain View, CA”) into geographic coordinates (like latitude 37.423021 and longitude -122.083739 for 1600 Amphitheatre Parkway, Mountain View, CA), which you can use to place markers on a map or position the map.

The NLP Suite offers two options for geocoding: Nominatim and Google. Nominatim is an open-source, freeware geocoding tool; Google is more accurate but needs an API key (see TIPS_NLP_GIS_Google API Key.pdf). Nominatim uses **OpenStreetMap** (OSM) data to find locations on Earth by name and address (geocoding).

**The GIS pipeline produces in output, besides the maps, csv files with the geocoded locations, so that they can be checked for accuracy.**

![](media/TIPS_NLP_GIS_Geographic_Information_System/0003-00.png)

On geocoding, please read the following TIPS files.

TIPS_NLP_GIS_Geocoding.pdf

TIPS_NLP_GIS_Geocoding Nominatim.pdf

## _Mapping locations_

The NLP Suite displays maps with Python folium (the default), Google Earth Pro or Google Maps, as pin maps (where each location is mapped with a specific pin) or heat maps, where most frequent locations are shown with different colors (from green, less frequent, to red, the “hottest”, most frequent locations). Heat maps are particularly useful to visualize instantly the “hottest” spots of a text.

_Google Earth Pro (Pin Map)_

![](media/TIPS_NLP_GIS_Geographic_Information_System/0004-00.png)

_Google Maps (Heat Map)_

![](media/TIPS_NLP_GIS_Geographic_Information_System/0004-02.png)

On Google Earth Pro, see the following TIPS files.

TIPS_NLP_GIS_Google Earth Pro.pdf

TIPS_NLP_GIS_Google API Key.pdf

TIPS_NLP_GIS_Google Earth Pro Icon.pdf

TIPS_NLP_GIS_Google Earth Pro HTML.pdf

TIPS_NLP_GIS_Google Earth Pro From KML to Excel.pdf

TIPS_NLP_GIS_Google Earth Pro Description.pdf

## References

There are several TIPS files in the NLP Suite that deal with GIS issues.

- TIPS_NLP_GIS_Geocoding.pdf
- TIPS_NLP_GIS_Geocoding Nominatim.pdf
- TIPS_NLP_GIS_Google Earth Pro.pdf
- TIPS_NLP_GIS_Google API Key.pdf
- TIPS_NLP_GIS_Google Earth Pro Icon.pdf
- TIPS_NLP_GIS_Google Earth Pro HTML.pdf
- TIPS_NLP_GIS_Google Earth Pro From KML to Excel.pdf
- TIPS_NLP_GIS_Google Earth Pro Description.pdf
