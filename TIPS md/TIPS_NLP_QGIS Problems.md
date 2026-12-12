---
title: "QGIS: problems and solutions"
---

## Why don’t the data points appear on the map?

What if QGIS does not display the data points on the map after you run a query from PC-ACE?

![](media/TIPS_NLP_QGIS_Problems/01-0001-02.png)

Pan the map left or right to see whether the data points are mapped elsewhere in the space. To find out, click on the ZOOM OUT icon; you should then see something like this:

![](media/TIPS_NLP_QGIS_Problems/01-0002-00.png)

## KML file error

The KML file produced by PC-ACE as input to QGIS is corrupted. If you are exporting to KML NAME and/or DESCRIPTION fields, try to export Latitude and Longitude only and rerun QGIS. QGIS is very sensitive to any illegal characters, typically contained in the NAME and DESCRIPTION fields.

![](media/TIPS_NLP_QGIS_Problems/02-0001-02.png)

## Layer error

![](media/TIPS_NLP_QGIS_Problems/03-0001-01.png)

The message reads: “The layer …\QGIS.kml is not a valid layer and can not be added to the map.” QGIS could not read the KML file. Usually the file is corrupted or contains characters QGIS rejects, typically in the NAME and DESCRIPTION fields. Export Latitude and Longitude only and add the layer again (see the TIPS “QGIS KML file error”), or import the geocoded csv instead: Layer > Add Layer > Add Delimited Text Layer, with Latitude and Longitude as the coordinate fields.

## Why has the map disappeared from the screen?

You have lost the map because it has moved out of the screen.

![](media/TIPS_NLP_QGIS_Problems/04-0001-02.png)

To bring the map back, right-click the layer in the Layers panel (here, “QGIS”) and select Zoom to Layer Extent (Zoom to Layer in QGIS 3).

![](media/TIPS_NLP_QGIS_Problems/04-0002-00.png)

It will visualize the map in its default shape.

![](media/TIPS_NLP_QGIS_Problems/04-0002-02.png)

## Shapefile error: the project cannot find the shapefile

![](media/TIPS_NLP_QGIS_Problems/05-0001-01.png)

The QGIS Project files expect to find the shapefile in a folder as originally set when creating the Project file. QGIS is complaining that it can no longer find the shapefile in the expected directory. You must have moved them!

To remedy, click on the layer’s cell in the New file column and then Browse to select the correct shapefile and save the project. (If you opened QGIS from PC-ACE, you cannot save the project from there: open the project file in QGIS directly and save it.)

![](media/TIPS_NLP_QGIS_Problems/05-0002-00.png)

![](media/TIPS_NLP_QGIS_Problems/05-0002-01.png)

Not changing the shapefile will result in the following error!

![](media/TIPS_NLP_QGIS_Problems/05-0003-00.png)
