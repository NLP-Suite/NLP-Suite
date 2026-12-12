---
title: "QGIS: making and styling maps"
---

## How can I construct a dot density map?

![](media/TIPS_NLP_QGIS_Making_maps/01-0001-01.png)

You can add dots to your map in two ways: by importing data from a file or by importing a KML file. For more information, read the TIPS files QGIS: Import a KML file in QGIS and QGIS: Import data from Excel in QGIS.

## QGIS: feature maps

![](media/TIPS_NLP_QGIS_Making_maps/02-0001-01.png)

## Heatmaps

To create a heatmap you will first need to have a map with a series of points displayed on it.

To add points to a map you can import a delimited text file with some data and a set of coordinates for each point.

After you added a layer from the imported file double click on the layer in the layer panel or right click on it and then choose “Properties”.

From the Layer Properties form, choose the “Style” section, on the top of it there is a combo box where you will have to select the “Heatmap” option.

![](media/TIPS_NLP_QGIS_Making_maps/03-0001-05.png)

You can select the colors used to create the map by selecting an option among the presets in the combo box displayed in the picture below.

![](media/TIPS_NLP_QGIS_Making_maps/03-0002-00.png)

If you are not happy with any of the colors you can click on the “Edit” button next to the list of options and change the color gradient and the opacity for example.

![](media/TIPS_NLP_QGIS_Making_maps/03-0002-02.png)

Note that in the picture above the first color picked for the gradient has the minimum level of opacity. This way, all the areas that have no data or correspond to the lowest level of “heat” are left with their previous color. In our case, if we hadn’t changed the opacity level we would have had a map with a light orange tint all over it.

Then you can choose to weight each point in the map according to a field in the imported data. In our data we have a dataset that contains a point for each of the counties in Georgia and another field that contains the frequency of lynchings of African Americans for each county. We choose in this example to weight each of our points according to the lynching frequencies when creating the heatmap.

![](media/TIPS_NLP_QGIS_Making_maps/03-0003-02.png)

Finally from the section “Layer rendering” at the bottom of the form you can choose how the layer blends with the map and other options.

![](media/TIPS_NLP_QGIS_Making_maps/03-0003-04.png)

The following picture shows our results with the options described above.

![](media/TIPS_NLP_QGIS_Making_maps/03-0004-01.png)

You can also overlap multiple layers containing heatmaps creating each of them as it was described above. To toggle the display of multiple layers you can use the check boxes in the Layer Panel next to each layer name.

![](media/TIPS_NLP_QGIS_Making_maps/03-0004-03.png)

## QGIS: choropleth maps

How can I construct a graduated color map (choropleth), a map where counties (or regions, or states) display different characteristics (e.g., type of event by different time period)?

![](media/TIPS_NLP_QGIS_Making_maps/04-0001-01.png)

Right-click the layer in the Layers panel and select Properties.

![](media/TIPS_NLP_QGIS_Making_maps/04-0002-00.png)

Then open the Single symbol menu and select Graduated.

![](media/TIPS_NLP_QGIS_Making_maps/04-0003-00.png)

![](media/TIPS_NLP_QGIS_Making_maps/04-0003-01.png)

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

## QGIS: proportional symbol maps

How can I construct a proportional symbol map, a map, in other words, where symbols are proportional to the frequency of events (as given in Description or one of the attributes)?

![](media/TIPS_NLP_QGIS_Making_maps/05-0001-01.png)

## The commands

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

## Change dots style

From the properties form of a layer that you can open by double clicking on it you can change the style of the visualization on the map of the data. If your data contains geographical coordinates then, right after the import in QGIS, you will see some dots appear on the map (note that you will not see any map behind the dots if you will not add also a shape file with the map data).

If you click on the Symbology tab (called Style before QGIS 3) of the property form you have access to a series of options.

![](media/TIPS_NLP_QGIS_Making_maps/06-0001-03.png)

You can change the shape of the dots appearing on the map by clicking for example on “Simple marker” in the top box and then scroll down to pick a different shape.

![](media/TIPS_NLP_QGIS_Making_maps/06-0002-00.png)

Or if you click back on the “Marker” label in the top box you can select for example the color or the size of the chosen shape for the dots.

You can set the size of each of those dots to a fixed value or make it proportional to some data contained in the data table for that layer.

![](media/TIPS_NLP_QGIS_Making_maps/06-0002-03.png)

To do that you can click on the button next to the “Size” option then select the field from the data corresponding to the current layer that you want to associate to the size of the dots. From the other boxes in the form you should select, among the other options, the range of the values of your data and the range of the size for the dots.

![](media/TIPS_NLP_QGIS_Making_maps/06-0003-01.png)

If you want to use the dots in your map to create a heat map you can do it by selecting the option displayed in the following picture.

![](media/TIPS_NLP_QGIS_Making_maps/06-0004-00.png)

## QGIS: pin style

Double-click the pin symbol of the layer in the QGIS Layers panel.

![](media/TIPS_NLP_QGIS_Making_maps/07-0001-02.png)

Then change the style. You could also apply any style you may have saved!

## QGIS: pin and map colors

In QGIS, right-click the layer and open Properties, then the Style (Symbology) tab. To change the color of every pin, keep ‘Single symbol’ and click Color. To shade pins or areas by a value, choose ‘Graduated’ instead, select the column and a color ramp, and click Classify. To change the map’s background color, open Project > Properties > General and set Background color.

![](media/TIPS_NLP_QGIS_Making_maps/08-0001-02.png)

## Change style of displayed data

1. Right click on a layer in the layers panel

![](media/TIPS_NLP_QGIS_Making_maps/09-0001-02.png)

2. Select “Properties”

3. In the new window, click “Symbology” (“Style” in QGIS 2) on the left side of the screen. This is where you will be able to select options for how the variables in your data file are displayed.

![](media/TIPS_NLP_QGIS_Making_maps/09-0001-05.png)

![](media/TIPS_NLP_QGIS_Making_maps/09-0002-00.png)

The default is **“Single symbol”**. It just shows the shape file completely filled.

**“Categorized”** shows different colors for different categories within the variable. For example, the variable has a 0 for if a county does not have access to water and a 1 if it does. These are two distinct categories that could be displayed with two different colors. To automatically add categories, click the “Classify” button. The first image below shows the result.

![](media/TIPS_NLP_QGIS_Making_maps/09-0002-03.png)

Sometimes the default colors are not the most informative. You can quickly change any color in the Layers Panel. Simply right click on the box where the color appears. For even more options, select the “Edit Symbol” button.

![](media/TIPS_NLP_QGIS_Making_maps/09-0002-05.png)

Not only does this look cleaner, but it is also more informative because green now represents land and blue represents water.

A third option for visualizing your variables is the **“Graduated”** option. This is useful for a continuous variable. For example, total population has many different values, so it is better to display with gradual colors than all different colors for every single number.

You have many options for which range of numbers each color will represent. These are all under the “Classes” tab. I find Natural Breaks (Jenks) to be best for showing clear variation, but the way you choose to define each category will depend on your data.

![](media/TIPS_NLP_QGIS_Making_maps/09-0003-00.png)

For automatic classifications, select the mode you would like, how many classes you would like it to be broken into and click “Classify”.

![](media/TIPS_NLP_QGIS_Making_maps/09-0003-02.png)

This is the result. The darkest colors represent the counties with the highest populations.

## QGIS: showing a point's attributes

**Attributes are displayed only if they have been passed to QGIS in the fields DESCRIPTION and NAME.**

![](media/TIPS_NLP_QGIS_Making_maps/10-0001-02.png)

1. Click first on the QGIS layer on the left-hand side.
2. Click on the Identify Features icon.
3. Click on any of the points displayed on the map to open the Identify Results form.

![](media/TIPS_NLP_QGIS_Making_maps/10-0002-00.png)

To see the attributes of all points at once, right-click the layer on the left-hand side and select Open Attribute Table.

![](media/TIPS_NLP_QGIS_Making_maps/10-0002-01.png)

The attribute table lists every point with its Name and Description.

![](media/TIPS_NLP_QGIS_Making_maps/10-0003-00.png)

## QGIS: showing different attributes

How can I construct a map where counties (or regions, or states) display different characteristics (e.g., type of event by different time period)?

![](media/TIPS_NLP_QGIS_Making_maps/11-0001-01.png)

In the Layers panel, right-click on the layer (here Counties_GA) and select Properties.

![](media/TIPS_NLP_QGIS_Making_maps/11-0002-00.png)

On the Style tab, click the Single symbol dropdown and select Graduated.

![](media/TIPS_NLP_QGIS_Making_maps/11-0003-00.png)

![](media/TIPS_NLP_QGIS_Making_maps/11-0003-01.png)

Then select the Column (the attribute to map, e.g., type of event or time period), the number of Classes, the Color ramp and the Mode, click Classify, and click OK. QGIS colors each county by its class, as in the map at the top of this page.

The screenshots are from QGIS 1.8. In QGIS 3, the same settings are on the Symbology tab of the layer’s Properties.

## View data behind layers

To view the data corresponding to any of the project layers you can right-click the layer element that you want to inspect in the Layer Panel and select the option “Open Attribute Table”.

![](media/TIPS_NLP_QGIS_Making_maps/12-0001-02.png)

From there you can view the data in a table-like form.

![](media/TIPS_NLP_QGIS_Making_maps/12-0001-04.png)

If you choose the “Properties” option after right-clicking a layer element then you will be able to change all the options of that layer. You can also double-click the element in the Layer Panel to open its properties form.

## Finishing Touches in Producing a Map

An accurate map requires a title, legend, scale bar, and north arrow. You can find the scale bar and north arrow under “View”, “Decorations”.

![](media/TIPS_NLP_QGIS_Making_maps/13-0001-02.png)

To add the rest of the features:

1. Select “Project”, “New Print Layout” (called “New Print Composer” in QGIS 2)

2. In the new window, select “Layout”, “Add Map”. Then drag on the white space to create a red box. This is where your map will appear on the page.

3. Under “Layout,” you can select “Add Label” for a title and “Add Legend” for a legend. (You can also add a north arrow and scale bar in this window.)

Now you are ready to export your image. Simply click “Layout”, “Export as Image…” (“Composer”, “Export as…” in QGIS 2) to export your image.
