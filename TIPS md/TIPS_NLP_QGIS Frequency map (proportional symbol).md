---
title: "QGIS Frequency map (proportional symbol)"
---

How can I construct a proportional symbol map, a map, in other words, where symbols are proportional to the frequency of events (as given in Description or one of the attributes)?

![](media/TIPS_NLP_QGIS_Frequency_map_proportional_symbol/0001-01.png)

# The commands

1. Add Vector Layer (Directory; Encoding “System”; Type “U.S. Census TIGER/Line”).
2. Vector/Geometry Tools/Centroids (Polygon centroids before QGIS 3) (Input polygon vector layer “Subcounties”; Output point shapefile “FREQUENCY”). After the output shapefile is created, add the new layer to the TOC.
3. Select the FREQUENCY layer, then Layer/Properties/Style and set:
   - Graduated (Column “FREQUENCY OF LYNCHING”)
   - Symbol “Simple marker” [here you have to play with the options and choose the ones you prefer]
   - Classes “3”
   - Color ramp “Greys”
   - Mode “Natural breaks (Jenks)”
   - Range “1-2;3-5;6-12” Label “1-2;3-5;6-12”
4. View/Decorations/North arrow (Default values: Angle 0, placement bottom left, enable north arrow, set directions automatically)
5. View/Decorations/Scale bar (Default values)
6. File/Save as image/tiff or jpg or bmp or other formats [tiff is the best] [Indeed, I did not use the simple solution of “Save as” but I used the Project/New Print Layout command (File/New print composer before QGIS 3), but this means going manually working on the layout and I don’t think this is what you need]
