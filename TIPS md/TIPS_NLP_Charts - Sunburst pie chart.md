---
title: "Charts - Sunburst pie chart"
---

# Sunburst Pie Chart

The Sunburst pie chart, known by multiple names such as **ring chart** and **radial treemap**, is used to visualize a hierarchical dataset. It shows hierarchy through **a series of concentric rings**, where **each ring corresponds to a level in the hierarchy. Each ring is segmented proportionally to represent its constituent details**.

![](media/TIPS_NLP_Charts_Sunburst_pie_chart/0002-00.png)

# _The Sunburst pie chart GUI and input csv file_

Suppose that you want to visualize the values of the NER PERSON for the corpus of Chinese Government Work Reports (CGWR). The filenames in the corpus (e.g., 1954_Mao_Zhou.txt) contain the year of the report (e.g., 1954), the name of the President (e.g., Mao), and the name of the Premier (e.g., Zhou).

![](media/TIPS_NLP_Charts_Sunburst_pie_chart/0003-00.png)

On the Categorical tab of the Data visualization GUI, start by selecting Document in the Search field menu and entering, as Search values, the names embedded in the filenames (Mao, Hu, Jiang, Deng, Xi).

![](media/TIPS_NLP_Charts_Sunburst_pie_chart/0003-02.png)

Then you hit +

![](media/TIPS_NLP_Charts_Sunburst_pie_chart/0003-04.png)

Using the Search field dropdown menu, you select NER and enter PERSON as Search value. Then hit + again and select Word, the field that contains the actual instances of NER PERSON. **You leave the Search values field blank so that ALL PERSON values will be used.**

![](media/TIPS_NLP_Charts_Sunburst_pie_chart/0003-06.png)

You can click on Show to display the combination of csv file field and value entered.

![](media/TIPS_NLP_Charts_Sunburst_pie_chart/0004-00.png)

The display tells you that you have selected the files with the following embedded names: Mao, Hu, Jiang, Deng, Xi. Any other csv file record without these names would be ignored (although these are all the Presidents in the corpus, so we do not need to worry about ignoring data), with NER value PERSON, and all the values for Word inside PERSON.

Now you hit RUN to display the following chart.

# _The Sunburst pie chart output_

And here is the output, the fully interactive html Sunburst pie chart.

![](media/TIPS_NLP_Charts_Sunburst_pie_chart/0005-00.png)

You can click on any slice of the pie, the chart will activate. For instance, click on PERSON inside Deng, to obtain a new chart.

![](media/TIPS_NLP_Charts_Sunburst_pie_chart/0006-00.png)

Hovering over any part of the chart will display information about that slice.

![](media/TIPS_NLP_Charts_Sunburst_pie_chart/0007-00.png)

Click repeatedly at the center core of the pie to return to the original display.

# _The Filtering options_

By default, the Filtering options is set to **No filtering**. This option allows for all values in the selected variables (i.e., slices in the circles) potentially resulting in very dense circles, depending on the number of values in each slice.

Fixed parameter (default 15) keeps only the 15 most frequent values at each level of the chart.

Propagating parameter (Rate default 3, Base default 15) keeps the Base most frequent values at the first level and multiplies that number by Rate at each deeper level (15, then 45, then 135).

Basically, filtering enables the display of the most frequent values, eliminating the creation of minute slice sections for infrequent values that become invisible to the eye.
