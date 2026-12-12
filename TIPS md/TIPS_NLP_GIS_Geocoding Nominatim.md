---
title: "Geocoding with Nominatim"
---

Place names are ambiguous: there are dozens of Romes in the United States. This page shows how to get the place you mean when Nominatim, the free geocoder and the default in the **GIS** window, does the geocoding. On geocoding itself, and on choosing Nominatim or Google, see [Geocoding](<TIPS_NLP_GIS_Geocoding.pdf>).

# Nominatim

Nominatim is an open-source, freeware geocoding tool. Nominatim uses **OpenStreetMap** (OSM) data to find locations on Earth by name and address (geocoding).

# How Nominatim works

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

# Country bias

You obtain the same result with the same sentence without the country specification, the United States, but with the United States of America chosen as the **Country bias**:

_When I visited Athens, I thought it was a beautiful city. But Rome was really in my heart._

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0003-04.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0003-05.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0003-06.png)

# Area

What if the Rome you want to geocode and map is the one in Georgia? Let’s go back to the sentence:

_When I visited Athens, I thought it was a beautiful city. But Rome was really in my heart._

In **Area**, in the **GIS** window, enter the coordinates for a rectangle encompassing Georgia, in the United States. Two sets of lat/long coordinates must be entered, the first for the top left-most point of an ideal rectangle and the second for the lower right-most point in the form (34.98527, -85.59790), (30.770444, -81.521974).

Now, both Athens and Rome will be mapped in the state of Georgia, U.S. regardless of Country bias selected and/or ticking the Restrict checkbox.

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0004-01.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0004-02.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0004-03.png)

# Restrict

**Country bias** and **Area** tell Nominatim to use the selected Country bias and Area rectangle as _preferred_ locations.

If, however, you tick **Restrict**, only OSM records falling in the selected rectangle will be returned.

# Editing the csv file of locations

Let’s run the following sentence through the NLP Suite GIS pipeline.

_During my trip to Europe, last year, I visited several countries, from England, to France, Belgium, Italy, and Greece. It was quite a tour de force, from London to Paris, Brussels, Rome and Florence, and Athens._

The algorithms will return a csv file containing a set of locations extracted from the input text by the NER of the package chosen in **Extract locations with** (LOCATIONS, caps, in the filename).

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0005-00.png)

It will also return the csv file of geocoded values…

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0005-02.png)

And it will map the geocoded values.

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0005-04.png)

Besides **Country bias** and **Area**, you can also edit the LOCATIONS file directly to alter the geocoded values. If you do not have too many locations to edit, this approach will give you the exact results you want. In the edited file below, Paris, Rome and Athens were renamed “Paris, United States”, “Rome, New York, United States” and “Athens, Georgia”, and the geocoder now places them in the United States.

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0006-00.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0006-01.png)

![](media/TIPS_NLP_GIS_Geocoding_Nominatim/0006-02.png)
