---
title: "Box plots"
---

# Boxplots

Boxplots are used to show distributions of **numeric** data values. They provide descriptive statistical information at a glance about a group of data’s symmetry, skewness, variance, and outliers. Boxplots can display the **five-number summary** of a set of data: the minimum, first quartile, median, third quartile, and maximum. In a box plot, we draw a box from the first quartile to the third quartile. A vertical line goes through the box at the median.

The NLP Suite provides several options for Boxplots.

The Boxplot tool typically graphs each data point alongside a boxplot produced from the data. The result is a side-by-side frame with a scatter plot and a boxplot. You can change which points are drawn with the “Data” menu in the Boxplot row of the Numeric tab. You will select “all” most often, but you can select “outliers” to examine the data points that might be skewing your data. If you only want the boxplot, without the scatterplot of the points, select “None”.

Suppose that you want a boxplot for the Latitude values you have obtained from running the GIS scripts (here, on the five sample newspaper articles; the two low points are New Zealand and Brazil).

![](media/TIPS_NLP_Charts_Boxplots/0001-08.png)

![](media/TIPS_NLP_Charts_Boxplots/latitude_all.png)

You can also choose to split data by category, for instance, Latitude by the country the geocoder found (Country from Geocoder), or, with Stanford CoreNLP, by type of NER location tag (COUNTRY, CITY).

![](media/TIPS_NLP_Charts_Boxplots/0002-02.png)

By selecting “Split data by category,” you can group the boxplots by a selected CATEGORY field. The CATEGORICAL field you select in “csv file field” becomes the X-axis on which the points are graphed. A second CATEGORICAL field selected in “Color field” adds color to your plots.

![](media/TIPS_NLP_Charts_Boxplots/latitude_by_country.png)

![](media/TIPS_NLP_Charts_Boxplots/latitude_by_country_color.png)

The following example compares line length (in words) in the HIV in Africa Corpus. All data points were graphed, and the data was not split by category.

![](media/TIPS_NLP_Charts_Boxplots/0003-02.png)

The user can observe that there is a clear outlier. To identify the source of this outlier, you could split the data by Line ID.

![](media/TIPS_NLP_Charts_Boxplots/0004-00.png)
