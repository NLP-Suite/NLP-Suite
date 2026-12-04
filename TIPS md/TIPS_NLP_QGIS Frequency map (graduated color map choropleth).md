---
title: "QGIS Frequency map (graduated color map choropleth)"
---

How can I construct a graduated color map (choropleth), a map where counties (or regions, or states) display different characteristics (e.g., type of event by different time period)?

![](media/TIPS_NLP_QGIS_Frequency_map_graduated_color_map_choropleth/0001-01.png)

Right-click the layer in the Layers panel and select Properties.

![](media/TIPS_NLP_QGIS_Frequency_map_graduated_color_map_choropleth/0002-00.png)

Then open the Single symbol menu and select Graduated.

![](media/TIPS_NLP_QGIS_Frequency_map_graduated_color_map_choropleth/0003-00.png)

![](media/TIPS_NLP_QGIS_Frequency_map_graduated_color_map_choropleth/0003-01.png)

Then select the column (attribute) and the number of classes.

These are the commands:

1. Add Vector Layer (Directory-Encoding “System”-Type “U.S. Census TIGER/Line”)
2. Vector/Geometry Tools/Centroids (Polygon centroids in QGIS 2) (Input polygon vector layer “Subcounties” - Output point shapefile “FREQUENCY” [After the creation of the output shapefile you add the new layer to the TOC])
3. Select the FREQUENCY layer, then Layer/Layer Properties/Symbology (Style in QGIS 2):
    - Graduated (Column “FREQUENCY OF LYNCHING”)
    - Symbol “Simple marker” [here you have to play with the options and choose the ones you prefer]
    - Classes “3”
    - Color ramp “Greys”
    - Mode “Natural breaks (Jenks)”
    - Range “1-2;3-5;6-12” Label “1-2;3-5;6-12”
4. View/Decorations/North arrow (Default values: Angle 0, placement bottom left, enable north arrow, set directions automatically)
5. View/Decorations/Scale bar (Default values)
6. Project/Import/Export/Export Map to Image (File/Save as image in QGIS 2): tiff, jpg, bmp or other formats [tiff is the best]
