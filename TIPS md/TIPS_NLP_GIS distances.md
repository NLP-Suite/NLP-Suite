---
title: "GIS distances"
---

# Computing Distances between Locations

## Computing Distances

The GIS_distance_main GUI allows you to compute distances between locations.

Distances can be computed from a list of two sets of geocoded locations in a csv file, computing the distance between each pair of geocoded locations.

Distances can also be computed from a fixed location (e.g., the distance from Paris of all locations listed in a csv file).

![](media/TIPS_NLP_GIS_distances/0001-06.png)

## _Why computing distances?_

The two types of distance computed by the GIS distance algorithms provide answers to different questions.

## _Pairwise distances_

In a project on marriages celebrated in the city of Turin, in Northern Italy, in the second half of the 19<sup>th</sup> century, knowing brides’ and grooms’ locations of residence would allow you to answer such question as: were bride and groom coming from the same villages? How far apart did they

come from? Similarly, knowing the location of birth and current residence, would allow to answer questions about an individual’s geographical mobility.

![](media/TIPS_NLP_GIS_distances/0002-01.png)

## _Baseline distances_

Knowing the distance from a specific location may help to find answers to questions such as: Did US presidents stay close to home (e.g., DC) in mentioning locations in the earlier days of the republic? When did they start mentioning locations far and wide?

## The Python geopy library

The NLP Suite uses the Python geopy library for computing distances (https://geopy.readthedocs.io/en/stable/#module-geopy.distance).

Distances are computed in kilometers and miles along the surface of the earth, by either _geodesic_ distance or by _great circle distance_ .

The two types of distances – geodesic and great circle – are typically used as synonyms, but geopy keeps them separate.

## _Geodesic & great-circle distance in miles & kilometers_

Geodesic distance provides the shortest path along the surface of an ellipsoid between two points on the surface.

Great-circle distance uses a spherical model of the earth, using the mean earth radius as defined by the International Union of Geodesy and Geophysics.

![](media/TIPS_NLP_GIS_distances/0003-00.png)

Great-circle distance between point P and Q (illustration taken from <https://en.wikipedia.org/wiki/Great-circle_distance).>
