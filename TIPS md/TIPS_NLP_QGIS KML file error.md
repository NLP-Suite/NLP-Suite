---
title: "QGIS: KML file error"
---

# Why do I get this screen when QGIS fires up?

The kml file produced by PC-ACE as input to QGIS is corrupted. If you are exporting to kml NAME and/or DESCRIPTION fields, try to export Latitude and Longitude only and rerun QGIS. QGIS is very sensitive to any illegal characters, typically contained in the NAME and DESCRIPTION fields.

![](media/TIPS_NLP_QGIS_KML_file_error/0001-02.png)
