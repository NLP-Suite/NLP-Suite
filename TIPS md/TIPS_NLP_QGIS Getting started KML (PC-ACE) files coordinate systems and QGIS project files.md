---
title: "QGIS: Getting started (KML files, coordinate systems and project files)"
---

# Project files

The NLP Suite does not run QGIS for you: in the GIS GUI, geocode your locations with one of the Google or folium options, which writes a kml file, then open that file in QGIS. The first thing that QGIS will ask you is to select a project file (see figure below for three examples of what a QGIS project file looks like).

![](media/TIPS_NLP_QGIS_Getting_started_KML_PC_ACE_files_coordinate_systems_and_QGIS_project_files/0001-02.png)

# Importing basemap shapefiles

How do you build a project file?

The first step is to import a country’s basemap shapefiles (or state, region, etc. depending upon your project).

Where do you get the shapefiles? The statistical offices of any country provide on their websites the country’s shapefiles for free download. Many GIS organizations also provide free shapefiles. Search on the web for a country’s shapefiles and download.

**Warning!** Shapefiles are based on specific coordinate systems. Unfortunately… there are different coordinate systems. Google Earth (and KML files) uses the **WGS84** system. **Before importing your basemap shapefile into QGIS**, define the properties of the project as WGS84 and enable on the fly projection. How do you do that?

![](media/TIPS_NLP_QGIS_Getting_started_KML_PC_ACE_files_coordinate_systems_and_QGIS_project_files/0002-00.png)

1. Click on Project

2. Click on Properties, then the CRS tab

(The screenshots show QGIS 1.8, where the same dialog is under Settings, Project Properties; in QGIS 3 it is under Project, Properties.)

![](media/TIPS_NLP_QGIS_Getting_started_KML_PC_ACE_files_coordinate_systems_and_QGIS_project_files/0002-03.png)

3. In QGIS 2, tick the check box “Enable on the fly CRS transformation” (the whole form will then be enabled); QGIS 3 always transforms on the fly, so skip this step.

![](media/TIPS_NLP_QGIS_Getting_started_KML_PC_ACE_files_coordinate_systems_and_QGIS_project_files/0003-01.png)

4. Select the WGS 84 coordinate system

5. Click on Apply

6. Click OK

# You now need to add the shapefile vector layer

1. Click on Layer ▸ Add Layer ▸ Add Vector Layer and in Browse select the file name (make sure you set the file type to .shp)

![](media/TIPS_NLP_QGIS_Getting_started_KML_PC_ACE_files_coordinate_systems_and_QGIS_project_files/0004-00.png)

2. Select the appropriate .shp file

![](media/TIPS_NLP_QGIS_Getting_started_KML_PC_ACE_files_coordinate_systems_and_QGIS_project_files/0005-00.png)

![](media/TIPS_NLP_QGIS_Getting_started_KML_PC_ACE_files_coordinate_systems_and_QGIS_project_files/0005-01.png)

3. Save as a Project: click on Project (File in older versions), then Save As, and save in the Documents folder with an appropriate name:

![](media/TIPS_NLP_QGIS_Getting_started_KML_PC_ACE_files_coordinate_systems_and_QGIS_project_files/0006-02.png)

![](media/TIPS_NLP_QGIS_Getting_started_KML_PC_ACE_files_coordinate_systems_and_QGIS_project_files/0006-03.png)
