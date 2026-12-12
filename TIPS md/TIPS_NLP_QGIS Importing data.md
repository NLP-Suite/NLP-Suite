---
title: "QGIS: getting your data in"
---

## Project files

The NLP Suite does not run QGIS for you: in the GIS GUI, geocode your locations with one of the Google or folium options, which writes a KML file, then open that file in QGIS. The first thing that QGIS will ask you is to select a project file (see figure below for three examples of what a QGIS project file looks like).

![](media/TIPS_NLP_QGIS_Importing_data/01-0001-02.png)

## Importing basemap shapefiles

How do you build a project file?

The first step is to import a country’s basemap shapefiles (or state, region, etc. depending upon your project).

Where do you get the shapefiles? The statistical offices of any country provide on their websites the country’s shapefiles for free download. Many GIS organizations also provide free shapefiles. Search on the web for a country’s shapefiles and download.

**Warning!** Shapefiles are based on specific coordinate systems. Unfortunately… there are different coordinate systems. Google Earth (and KML files) uses the **WGS84** system. **Before importing your basemap shapefile into QGIS**, define the properties of the project as WGS84 and enable on the fly projection. How do you do that?

![](media/TIPS_NLP_QGIS_Importing_data/01-0002-00.png)

1. Click on Project

2. Click on Properties, then the CRS tab

(The screenshots show QGIS 1.8, where the same dialog is under Settings, Project Properties; in QGIS 3 it is under Project, Properties.)

![](media/TIPS_NLP_QGIS_Importing_data/01-0002-03.png)

3. In QGIS 2, tick the check box “Enable on the fly CRS transformation” (the whole form will then be enabled); QGIS 3 always transforms on the fly, so skip this step.

![](media/TIPS_NLP_QGIS_Importing_data/01-0003-01.png)

4. Select the WGS 84 coordinate system

5. Click on Apply

6. Click OK

## You now need to add the shapefile vector layer

1. Click on Layer ▸ Add Layer ▸ Add Vector Layer and in Browse select the file name (make sure you set the file type to .shp)

![](media/TIPS_NLP_QGIS_Importing_data/01-0004-00.png)

2. Select the appropriate .shp file

![](media/TIPS_NLP_QGIS_Importing_data/01-0005-00.png)

![](media/TIPS_NLP_QGIS_Importing_data/01-0005-01.png)

3. Save as a Project: click on Project (File in older versions), then Save As, and save in the Documents folder with an appropriate name:

![](media/TIPS_NLP_QGIS_Importing_data/01-0006-02.png)

![](media/TIPS_NLP_QGIS_Importing_data/01-0006-03.png)

## Import a KML file in QGIS

To import a KML file created with PC-ACE or with the NLP Suite's GIS tools in QGIS you have to click first on the button in the top left side or, from the menu, click on Layer, Add Layer, Add Vector Layer.

![](media/TIPS_NLP_QGIS_Importing_data/02-0001-03.png)

![](media/TIPS_NLP_QGIS_Importing_data/02-0001-01.png)

Then click on the “Browse” button and select the file to import. QGIS will add all the points in the KML file as you can see them in the map in any of the pictures. If you have a field named “Name” or “Description” in the KML file, QGIS will recognize those fields and add the data to the layer.

You can view the data associated to the layer by right-clicking on the layer in the Layers Panel and then selecting “Open Attribute Table”.

![](media/TIPS_NLP_QGIS_Importing_data/02-0002-01.png)

## Import data from Excel in QGIS

Suppose you have a shape file that holds the geographical shape of counties in Georgia, and an Excel file that has the population and average age of each county. QGIS does not read Excel files with xls or xlsx extensions but you can import text files with data delimited using commas (csv extension), tabs (tsv extension), spaces, colons, semicolons or other delimiters. In our example, you would have to save the Excel table as a csv (MS-DOS) file before importing it.

![](media/TIPS_NLP_QGIS_Importing_data/03-0001-02.png)

To access the import function for delimited text files in QGIS you can go to Layer, Add Layer, Add Delimited Text Layer or just click on the third icon from the bottom on the left panel.

![](media/TIPS_NLP_QGIS_Importing_data/03-0002-00.png)

Then you will be able to choose the file that you wish to import by clicking on the browse button in the top right side of the form.

If your file contains any geographic coordinates, latitude and longitude for example, you can select those fields in the X field (longitude for example) and in the Y field (latitude). Then QGIS will ask you to select the type of coordinates used, if you use latitude and longitude then you can choose the WGS84 format for example.

For more information, you can have a look at the tutorial page of QGIS: [QGIS tutorial on importing spreadsheets](http://www.qgistutorials.com/en/docs/importing_spreadsheets_csv.html).

If your file does not contain any of those fields then you should check the circle “No geometry (attribute only table)” and your data will be imported in the QGIS project without adding any points in the map.

![](media/TIPS_NLP_QGIS_Importing_data/03-0003-02.png)

After importing the file, you will see a new entry in the Layers Panel on the left side of the application window.

![](media/TIPS_NLP_QGIS_Importing_data/03-0004-00.png)

## QGIS: importing more attributes

Put all different attributes in DESCRIPTION and then separate them out once in QGIS (see [QGIS: importing a KML file](<TIPS_NLP_QGIS Importing data.pdf>), which says it can be done but stops short of showing just how to do it).

## QGIS: joining data

If you want to link the data from different layers into a single layer, this is the function that you want to use.

For example, if you have two layers with two different tables of data, one that contains population data and the other one that contains economic data, both organized by state, you can join those tables using the values in the “State” field of each of the tables. The resulting table will contain fields from both of the tables and the rows will be joined according to the values in the field “State” in both of the tables.

![](media/TIPS_NLP_QGIS_Importing_data/05-0001-03.png)

You can access the “Join” option by right-clicking the layer, choosing Properties and selecting the Joins tab. Then you can click on the plus sign to add a new table of data to be joined to the selected layer’s data. From the pop-up menu you should select the field name that you want to use in both of the tables to join the data. You will also be able to set more advanced properties for the operation.

## Shape File

In mapping software, you need to have a way of telling the software what shape the data should take on. For example, the shape of the United States, or state and county borders within the United States. One way is to use a shape file (extension .shp). You can download these files from a variety of websites, but a good one is [NHGIS](https://www.nhgis.org).

Another option is to download default layers available online.

1. In QGIS, click on “Plugins”, “Manage and Install Plugins”

![](media/TIPS_NLP_QGIS_Importing_data/06-0001-04.png)

2. Search for OpenLayers Plugins

![](media/TIPS_NLP_QGIS_Importing_data/06-0001-06.png)

3. Select and click Install

4. To open, click “Web”, “OpenLayers Plugin”

![](media/TIPS_NLP_QGIS_Importing_data/06-0002-00.png)

![](media/TIPS_NLP_QGIS_Importing_data/06-0002-01.png)
