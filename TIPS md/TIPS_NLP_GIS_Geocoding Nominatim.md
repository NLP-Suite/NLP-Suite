---
title: "Geocoding with Nominatim"
---

# Geocoding with Nominatim

_How to Improve Geocoding Results_

## Geocoding: What is it?

Geocoding is the process of converting addresses (like “1600 Amphitheatre Parkway, Mountain View, CA”) into geographic coordinates (like latitude 37.423021 and longitude −122.083739), which you can use to place markers on a map, or position the map.

## Geocoding in the NLP Suite

The NLP Suite provides two approaches to geocoding locations, via Nominatim (free, no setup) and via Google (which needs a Google geocoding API key). Both are available from the Geocoder menu of the GIS GUI (Geographic maps: From texts to maps via Google Earth Pro and Google Maps).

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0001-07.png)

Other NLP Suite scripts (e.g., GIS_Google_Earth_main, SVO_main), also have geocoding capabilities. GIS_Google_Earth_main and SVO_main geocode with Google when a Google geocoding API key is set up, and with Nominatim otherwise. If you wish to choose the geocoder yourself, please, use the GIS_main script.

**Whichever option is chosen for geocoding (Nominatim, Google) the NLP Suite will carry out the geocoding automatically. But… other options are available. See below.**

## Nominatim

Nominatim is an open-source, freeware geocoding tool. Nominatim uses **OpenStreetMap** (OSM) data to find locations on Earth by name and address (geocoding).

## How Nominatim Works

See [Nominatim's search API](https://nominatim.org/release-docs/latest/api/Search/) for the arguments used by the Nominatim script.

For every location passed to the Nominatim server for geocoding (for example, Athens), it will return up-to-fifty (default 10) best-matched OSM (OpenStreetMap) records with latitude and longitude values and address. The NLP Suite automatically picks the top OSM record.

Thus, the sentence:

_When I visited Athens, I thought it was a beautiful city. But Rome was really in my heart._

The two cities are mapped in Greece and Italy since the two top Nominatim OSM records are indeed:

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0002-08.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0002-09.png)

What if you want Athens and Rome as cities in the United States? There are dozens of Romes in the United States, for instance ([towns named Rome](http://web.archive.org/web/20251118193601/https://whalebonemag.com/us-cities-named-rome/)).

Let’s rewrite the sentence above:

_When I visited Athens, in the United States, I thought it was a beautiful city. But Rome, in the United States, was really in my heart._

Now, Athens is mapped in Georgia and Rome in New York State.

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0002-14.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0003-00.png)

## Country bias widget

You obtain the same result with the same sentence without the country specification, the United States, but with the United States of America selected as the Country bias:

_When I visited Athens, I thought it was a beautiful city. But Rome was really in my heart._

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0003-04.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0003-05.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0003-06.png)

## Area widget

What if the Rome you want to geocode and map is the one in Georgia? Let’s go back to the sentence:

_When I visited Athens, I thought it was a beautiful city. But Rome was really in my heart._

In the Area widget of the GIS_main GUI, enter the coordinates for a rectangle encompassing Georgia, in the United States. Two sets of lat/long coordinates must be entered, the first for the top left-most point of an ideal rectangle and the second for the lower right-most point in the form (34.98527, -85.59790), (30.770444, -81.521974).

Now, both Athens and Rome will be mapped in the state of Georgia, U.S. regardless of Country bias selected and/or ticking the Restrict checkbox.

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0004-01.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0004-02.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0004-03.png)

## Restrict checkbox

The Country bias and Area widgets tell Nominatim to use the selected Country bias and Area rectangle as _preferred_ locations.

If, however, you tick the Restrict checkbox

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0004-07.png)

only OSM records falling in the selected rectangle will be returned.

## Editing the LOCATIONS csv file

Let’s run the following sentence through the NLP Suite GIS pipeline.

_During my trip to Europe, last year, I visited several countries, from England, to France, Belgium, Italy, and Greece. It was quite a tour de force, from London to Paris, Brussels, Rome and Florence, and Athens._

The algorithms will return a csv file containing a set of locations extracted from the input text by the NER (Named Entity Recognition) annotator of the package selected in the GUI (LOCATIONS, caps, in the filename).

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0005-00.png)

It will also return the csv file of geocoded values…

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0005-02.png)

And it will map the geocoded values.

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0005-04.png)

Besides manipulating the Country bias and Area widgets, you can also edit the LOCATIONS file directly to alter the geocoded values. If you do not have too many locations to edit, this approach will give you the exact results you want. In the edited file below, Paris, Rome and Athens were renamed “Paris, United States”, “Rome, New York, United States” and “Athens, Georgia”, and the geocoder now places them in the United States.

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0006-00.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0006-01.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0006-02.png)
