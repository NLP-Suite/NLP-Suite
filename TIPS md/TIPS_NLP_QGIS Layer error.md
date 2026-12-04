---
title: "Why do I get this screen?"
---

![](media/TIPS_NLP_QGIS_Layer_error/0001-01.png)

The message reads: “The layer …\QGIS.kml is not a valid layer and can not be added to the map.” QGIS could not read the kml file. Usually the file is corrupted or contains characters QGIS rejects, typically in the NAME and DESCRIPTION fields. Export Latitude and Longitude only and add the layer again (see the TIPS “QGIS KML file error”), or import the geocoded csv instead: Layer > Add Layer > Add Delimited Text Layer, with Latitude and Longitude as the coordinate fields.
