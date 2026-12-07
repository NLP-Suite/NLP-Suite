---
title: "QGIS: showing different attributes"
---

How can I construct a map where counties (or regions, or states) display different characteristics (e.g., type of event by different time period)?

![](media/TIPS_NLP_QGIS_Display_different_attributes/0001-01.png)

In the Layers panel, right-click on the layer (here Counties_GA) and select Properties.

![](media/TIPS_NLP_QGIS_Display_different_attributes/0002-00.png)

On the Style tab, click the Single symbol dropdown and select Graduated.

![](media/TIPS_NLP_QGIS_Display_different_attributes/0003-00.png)

![](media/TIPS_NLP_QGIS_Display_different_attributes/0003-01.png)

Then select the Column (the attribute to map, e.g., type of event or time period), the number of Classes, the Color ramp and the Mode, click Classify, and click OK. QGIS colors each county by its class, as in the map at the top of this page.

The screenshots are from QGIS 1.8. In QGIS 3, the same settings are on the Symbology tab of the layer’s Properties.
