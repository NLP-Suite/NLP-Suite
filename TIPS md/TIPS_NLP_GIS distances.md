---
title: "GIS distances"
---

# Computing Distances between Locations

## Computing Distances

The GIS_distance_main GUI allows you to compute distances between locations.

The tool reads a single geocoded csv file (with Location, Latitude and Longitude columns, as produced by the GIS mapping tool) and offers three analyses:

1. Pairwise distances between every pair of distinct locations, within each document, across the whole corpus, or both. Per-document pairs are cheap; whole-corpus pairs grow with the square of the number of distinct locations (1,000 locations give about 500,000 pairs) and can be very slow on large, place-rich corpora, and they also pair locations from unrelated documents.

2. Distances from a baseline location you type (e.g., the distance from Paris of all locations in the file).

3. Movement distances between each location and the next one within a document (how far the characters of a story travel).

Each option reports both geodesic and great-circle distances, in miles and kilometers.

![](media/TIPS_NLP_GIS_distances/0001-06.png)

(Older version of the GUI: the geocoder and the two location-column menus are gone; the tool now forms the pairs itself.)

## _Why computing distances?_

The three types of distance computed by the GIS distance algorithms provide answers to different questions.

## _Pairwise distances_

In a project on marriages celebrated in the city of Turin, in Northern Italy, in the second half of the 19<sup>th</sup> century, knowing brides’ and grooms’ locations of residence would allow you to answer such questions as: were bride and groom coming from the same villages? How far apart did they come from? With each marriage record saved as a document, the per-document pairwise option gives the distance between the places named in that record. Similarly, knowing the location of birth and current residence, would allow to answer questions about an individual’s geographical mobility.

![](media/TIPS_NLP_GIS_distances/0002-01.png)

## _Baseline distances_

Knowing the distance from a specific location may help to find answers to questions such as: Did US presidents stay close to home (e.g., DC) in mentioning locations in the earlier days of the republic? When did they start mentioning locations far and wide?

## _Movement distances_

The distance between each location and the next one in the same document measures how far a narrative moves from place to place, for instance how far the characters of a novel travel from chapter to chapter.

## The Python geopy library

The NLP Suite uses the Python geopy library for computing distances (https://geopy.readthedocs.io/en/stable/#module-geopy.distance).

Distances are computed in kilometers and miles along the surface of the earth, by either _geodesic_ distance or by _great circle distance_.

The two types of distances – geodesic and great circle – are typically used as synonyms, but geopy keeps them separate.

## _Geodesic & great-circle distance in miles & kilometers_

Geodesic distance provides the shortest path along the surface of an ellipsoid between two points on the surface.

Great-circle distance uses a spherical model of the earth, using the mean earth radius as defined by the International Union of Geodesy and Geophysics.

![](media/TIPS_NLP_GIS_distances/0003-00.png)

Great-circle distance between point P and Q (illustration taken from <https://en.wikipedia.org/wiki/Great-circle_distance>).
