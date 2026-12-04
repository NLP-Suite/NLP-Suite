---
title: "Charts - Colormap-heatmap"
---

# The Colormap/heatmap chart

A colormap, also called heatmap, is a two-dimensional data visualization technique that uses color to represent the magnitude of values in a dataset. The map represents two sets of values (X axis and Y axis) with colors. Typically using a single hue (e.g., blue), value frequencies change in color from lighter to darker hue. **Colormaps should be used for representing information that has ordering (e.g., frequencies).**

# The Colormap/heatmap chart GUI and input csv file

![](media/TIPS_NLP_Charts_Colormap_heatmap/0001-06.png)

Suppose that you have selected in input the CoNLL table csv file produced by the Stanford CoreNLP neural network parser with the newspaper articles stored in the sampleData subdirectory of the NLP Suite lib directory. The csv file has the following layout.

![](media/TIPS_NLP_Charts_Colormap_heatmap/0002-00.png)

When you select Colormap/heatmap in the Visualize categorical data menu of the Categorical tab, like all visualization options of the Suite, if the csv file contains a Document header, it will be automatically selected for convenience, since you may typically want to see how some field values change across documents.

![](media/TIPS_NLP_Charts_Colormap_heatmap/0002-02.png)

The colormap/heatmap option also allows you to set a limit to the number of rows you want to display not to clutter the chart with too many, perhaps, small values. **The rows displayed will contain the most frequent values.**

Suppose that you select the Document field (the search field row is greyed out while Colormap/heatmap is selected, so add the fields with another chart type, or * (all), selected, then switch to Colormap/heatmap; your fields are kept), leaving blank the search values for all documents, then add the POS (Part of Speech) tag value of NNP (i.e., Proper noun), NER (Named Entity Recognition) tag of PERSON, and Lemma, leaving blank the search values for all Lemma values.

Upon clicking RUN, the algorithm will summarize your selection telling you how it will use your selection.

![](media/TIPS_NLP_Charts_Colormap_heatmap/0003-00.png)

And here is the resulting chart, with default values (blue hue and top 20 rows only).

![](media/TIPS_NLP_Charts_Colormap_heatmap/0004-00.png)

The darker blues tell you how frequently each Lemma word is used across the different documents.

The Colormap/heatmap row also allows you to change the number of rows displayed (Max rows), the colors to be used, and whether any data transformation is requested (Normalize: Min-Max, Z-score, Square root, Log, Ln).

![](media/TIPS_NLP_Charts_Colormap_heatmap/0004-03.png)

Of particular significance are the 2 Color checkboxes for lighter and darker colors to be used left to right on the chart.

Click on the lighter color checkbox. It will display the color picker GUI for you (blue as default).

![](media/TIPS_NLP_Charts_Colormap_heatmap/0005-00.png)

To change the default blue, click on any of the color buttons, e.g., red.

![](media/TIPS_NLP_Charts_Colormap_heatmap/0006-00.png)

With your mouse or touchpad, select the part of the color area you want to use for the lighter hue, then click OK.

Do the same for the darker red hue.

![](media/TIPS_NLP_Charts_Colormap_heatmap/0007-00.png)

In output you will also see a csv file with the dataframe values (colormap_dataframe.csv), where you can see the actual computed frequencies grouped by Document (or whichever group field you would have selected).

![](media/TIPS_NLP_Charts_Colormap_heatmap/0007-02.png)
