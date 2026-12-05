---
title: "Geocoding: from place names to coordinates"
---

# Geocoding

## Geocoding: What is it?

Geocoding is the process of converting addresses (like “1600 Amphitheatre Parkway, Mountain View, CA”) into geographic coordinates (like latitude 37.423021 and longitude −122.083739), which you can use to place markers on a map, or position the map.

## Geocoding in the NLP Suite

The NLP Suite provides two free approaches to geocoding locations, via Nominatim and via Google. These options are available from GIS_main.

![](media/TIPS_NLP_GIS_Geocoding/0001-06.png)

Other NLP Suite scripts (e.g., GIS_Google_Earth_main, SVO_main), also have geocoding capabilities. GIS_Google_Earth_main and SVO_main use Google when a Google geocoder API key is set up, and Nominatim otherwise. To choose the geocoder yourself, use the GIS_main script.

**Whichever option is chosen for geocoding (Nominatim, Google) the NLP Suite will carry out the geocoding automatically. But… other options are available. See below.**

### _Nominatim_

Nominatim is an open-source, freeware geocoding tool. Nominatim uses OpenStreetMap data to find locations on Earth by name and address (geocoding) (see below for additional information on OpenStreetMap). Nominatim can also do the reverse, find an address for any location on the planet.

Nominatim is the default geocoding option when running the GIS_main script.

![](media/TIPS_NLP_GIS_Geocoding/0002-05.png)

### _Nominatim limitations_

If the Nominatim geocoder service exits with the error “**too many requests**,” simply run again later: places already geocoded are remembered between runs and are not looked up again. You can also break up the csv location file and process each subfile as a normal csv file.

### _Google_

When you select Google in the Geocoder menu, the NLP Suite looks for your Google geocoder API key in the file Google-geocode-API_config.csv of the config subfolder. If there is none, it tells you so, offers [Google API key](<TIPS_NLP_GIS_Google API Key.pdf>) on how to get a key, and then asks you to enter the key; without a key, geocoding stays with Nominatim. With Google, the Area and Restrict options are switched off.

![](media/TIPS_NLP_GIS_Geocoding/0002-10.png)

You will need to enter the API key only once. From then on, the Suite will use the saved key whenever you select Google as the geocoder.

![](media/TIPS_NLP_GIS_Geocoding/0002-12.png)

### _Google limitations_

With the basic Google Earth or Google Maps, you can find only one location at a time by typing its physical address or geographic coordinates (latitude and longitude) into the search box. **Google Earth Pro lets you import up to 2,500 locations at a time**. For larger datasets, you can break up the location data into batches of 2,500 items or less, then import each batch separately. To perform batch geocoding, you need to have the addresses or coordinates in one or more .csv (comma separated values) or .txt (plain text) files. You can export such files from Microsoft Excel and other spreadsheets. Check the “Importing Addresses” section of the Google Earth help documentation for information about formatting these files.

### _Faulty geocoding results and how to deal with it_

Whether you use Google or Nominatim as your geocoding tool, after the geocoding and mapping is done, please, check carefully the results. If you are geocoding locations such as Athens or Rome in Georgia, most likely they will be geocoded in Greece and Italy. If you specify the United States as the country bias, the geocoder may select Rome, New York, or Indiana, or Illinois, rather than Georgia. To make sure the geocoded Rome is in Georgia, you may need to edit the geocoded csv file, adding Georgia as the state, e.g., Rome, Georgia.

## Databases/Gazetteers

There are also freeware available databases that one can download and then search for waypoints or build an application that can read an Excel file and batch geocode. The problem with these databases is that waypoints are given in decimal degrees and these will need to be converted since most GIS programs do not work with decimal waypoints. You are better off using the applications listed above and that, in any case, rely on the databases listed here.

### _OpenStreetMap_

[openstreetmap.org/about](http://www.openstreetmap.org/about)

OpenStreetMap is the database used by **Nominatim**, the NLP Suite’s default geocoder, and many other applications.

### _GeoNames_

The **GeoNames** geographical database covers all countries and contains over eight million placenames that are available for download free of charge. See the GeoNames website at [geonames.org](http://www.geonames.org/)

### _Who’s On First_

**Who’s On First** is an online system for developers that is attempting to eliminate some of the errors in the previous two databases ([whosonfirst.org](https://whosonfirst.org/)).

## Further geocoding options

### _Google Maps_

**Google Maps** provides an API that will do geocoding for you via an HTTP request, where an API is an Application Programming Interface, i.e., a set of routines, protocols, and tools for building software applications.

[developers.google.com/…/overview](https://developers.google.com/maps/documentation/geocoding/overview)

### _Google Earth Pro_

**Google Earth Pro** ([google.com/earth](http://www.google.com/earth/))

In January 2015, Google made available for free its Google Earth Pro. You can download it at [google.com/earth/versions](https://www.google.com/earth/versions/#download-pro)

Google Earth Pro is free and needs no licence key. It runs on Windows, Mac and Linux.

From the Google Earth Pro menu, click on File and then Import to open a dialog box that lets you select the file with the addresses. The Data Import Wizard lets you verify that the .csv or .txt file structure was correct. If the data contains latitude/longitude information, users would click Next to go to a second page, where they’d verify that the proper latitude/longitude fields have been selected.

**Otherwise, click the checkbox “This dataset does not contain latitude/longitude information, but street addresses”, then click Next.**

![](media/TIPS_NLP_GIS_Geocoding/0004-06.png)

At the end of the geocoding process, you may get a form that displays all records that could not be geocoded

![](media/TIPS_NLP_GIS_Geocoding/0004-08.png)

You will then get a progress form for data import

![](media/TIPS_NLP_GIS_Geocoding/0005-00.png)

When errors are encountered, Google Earth will display the following message:

![](media/TIPS_NLP_GIS_Geocoding/0005-02.png)

The table below compares the features of Google Earth and Google Earth Pro.

![](media/TIPS_NLP_GIS_Geocoding/0005-03.png)

### _OpenRefine_

OpenRefine ([openrefine.org](http://openrefine.org/)) allows you to geocode using the Google Geocoding API.

To do so, first import a file with at least the list of addresses you wish to geocode. OpenRefine supports the following file formats: TSV, CSV, *SV, Excel (.xls and .xlsx), JSON, XML, RDF as XML, and Google Data documents.

We have imported a list of three cities in Georgia that we’d like to geocode. It is important that both city and state are listed together in the same column formatted as: City, State

![](media/TIPS_NLP_GIS_Geocoding/0006-00.png)

Now, click on the arrow in the column containing your addresses with the City, State format  and select **Edit column** > **Add column by fetching URLs** …

![](media/TIPS_NLP_GIS_Geocoding/0006-02.png)

In the form that pops up, give your new column a name such as “geocodingResponse”. Paste the following into the “Expression” box:

```
"https://maps.googleapis.com/maps/api/geocode/json?key=YOUR_API_KEY&address=" +
escape(value, "url")
```

Replace YOUR_API_KEY with your Google geocoder API key (see [Google API key](<TIPS_NLP_GIS_Google API Key.pdf>)).

![](media/TIPS_NLP_GIS_Geocoding/0006-05.png)

Set the throttle delay to 5000 milliseconds, as in the screenshot. Hit OK. The next step may take some time, but you will eventually have a new column looking something like this:

![](media/TIPS_NLP_GIS_Geocoding/0007-00.png)

In order to clean up this data, click on the arrow in your newly-created column and select **Edit column** > **Add column based on this column** …

![](media/TIPS_NLP_GIS_Geocoding/0007-02.png)

In the form that pops up, give your new column a name such as “latlng”. Then, paste the following into the “Expression” box:

```
with(value.parseJson().results[0].geometry.location, pair, pair.lat +", " +
pair.lng)
```

![](media/TIPS_NLP_GIS_Geocoding/0007-05.png)

Hit OK. You will now have a third column containing the coordinates of your addresses. To clean up further, you can remove the geocodingResponse column (**Edit column** > **Remove this column**) to get the final result:

![](media/TIPS_NLP_GIS_Geocoding/0008-00.png)

If you wish to have latitude and longitude in separate columns, you can do so by going to **Edit column** > **Split into several columns** …

The comma serves as the delimiter, so you can leave the settings as they are and hit OK. OpenRefine will then split the “latlng” column into two columns, labeled “latlng 1” and “latlng 2”. You can rename them for clarity (**Edit column** > **Rename this column**), such as in the following screenshot:

![](media/TIPS_NLP_GIS_Geocoding/0008-03.png)

You can then export this data to various formats:

![](media/TIPS_NLP_GIS_Geocoding/0008-05.png)

### _CartoDB & QGIS_

You can also use a combination of CARTO (formerly CartoDB; a paid service, with a free trial) and QGIS (free software) to geocode placenames and export coordinates, respectively. CARTO is a web-based map-making and GIS analysis platform.

#### Geocoding in CartoDB

Open the CARTO website ([carto.com](https://carto.com/)) in your default browser. Create a free account and you will enter a page similar to this:

![](media/TIPS_NLP_GIS_Geocoding/0009-00.png)

You can now import a csv file with the locations to be geocoded into CartoDB. Either drag and drop the spreadsheet onto this page or select **New Map** and **Connect Your Dataset**.

****Note**** If you already have a CartoDB account with existing datasets/maps, then select **New Map** at the top right of the screen and follow the instructions above.

Either way, once your spreadsheet is uploaded into CartoDB you will be shown a blank world map in the **Map View** and your spreadsheet in the **Data View**.

![](media/TIPS_NLP_GIS_Geocoding/0009-04.png)

The map is blank because your spreadsheet/data is not georeferenced (creating latitude/longitude points based on locations, in this case, city names).

To Georeference your data, go to the **Edit** button at the top right of the page and select **Georeference Layer**. Once there you will enter a new screen. This is where you will specify which columns to link to geographic coordinates.

![](media/TIPS_NLP_GIS_Geocoding/0010-00.png)

Go to the **City Names** tab and then select the column where the city names are located, enter the state name in the **Admin Region** field and Country name in the **Country** field. The more fields you can fill out, the more accurate your georeferencing will be.

![](media/TIPS_NLP_GIS_Geocoding/0010-02.png)

Hit the **Continue** button at the bottom of the screen and select the **Georeference your data with points** option. CartoDB will then begin quickly georeferencing your spreadsheet.

Shortly after, data points (the place names) will now be layered over a world map.

![](media/TIPS_NLP_GIS_Geocoding/0010-05.png)

Go back to the **Data View** at the top of the screen to view the actual dataset underlying the map. Your spreadsheet will now have values (lon/lat data) in the **the_geom** column (2<sup>nd</sup> column)

****Note**** When you first ingested your spreadsheet, the geom column existed, but had null values.

**Unfortunately, you cannot simply export the longitude/latitude data via a spreadsheet.** What you need to do is export the data in a shapefile. You can do this by hitting **Edit** in the top right of the screen and selecting **Export Layer**. Select SHP (shapefile) and download the zipped file. Unzip the file and you will have a folder with 5 files within. Make sure you keep the five files together in that folder. With that, we turn to the other software, QGIS.

Alternatively, if you would prefer not to use QGIS, you can export the data as a KML file and convert the KML to an Excel spreadsheet. This process is described in [Google Earth Pro: from KML to Excel](<TIPS_NLP_GIS_Google Earth Pro From KML to Excel.pdf>).

#### Geocoding in QGIS

QGIS is a free, open-source GIS software that is an alternative to ArcGIS. It is useable on Windows, Macs and Linux. You can download QGIS from [qgis.org/download](https://qgis.org/download/).

You can geocode data in QGIS but you will need to download and install the **plugin “mmqgis”**, which has batch geocoding capabilities.

You have the option of using either Google Maps or OpenStreetMap as the web service to locate addresses, cities, or states.

**Warning!!! Geocoding is VERY slow. Be patient!!! Most importantly, don’t give up thinking that QGIS has frozen up.**

#### QGIS – Exporting the Longitude/Latitude file from the Shapefile

Once you have QGIS installed, open it. You should enter a blank home screen. Select **Add Vector Layer** from the left panel (highlighted in red)

![](media/TIPS_NLP_GIS_Geocoding/0011-10.png)

Select the shape file (file ending in .shp) you should get a screen like this.

![](media/TIPS_NLP_GIS_Geocoding/0012-01.png)

What you want to do is right click the shape file on the left-side panel (in the screen above the filename is Table_29) and select **Save As**

![](media/TIPS_NLP_GIS_Geocoding/0012-03.png)

You can then select where you want to save the file on your computer. Make sure the settings are the same as in the screen below. It is important to save it as a CSV file.

![](media/TIPS_NLP_GIS_Geocoding/0013-00.png)

When you open the newly created CSV file, you should see your longitude in the X Column (first column) and the latitude in the Y Column (2<sup>nd</sup> column).

![](media/TIPS_NLP_GIS_Geocoding/0013-02.png)
