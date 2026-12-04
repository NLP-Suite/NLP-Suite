---
title: "Charts - Treemap chart"
---

# The Treemap chart

The Treemap chart is very similar to the Sunburst pie chart: it shows the same nested categories as boxes instead of rings. On the Categorical tab of the Data visualization GUI, select ‘Treemap’ in ‘Visualize categorical data’. Choose a ‘Search field’ (for instance Document) and type its ‘Search values’ (for instance parts of the filenames), press +, and repeat for at least one more field. ‘Filtering options’ can drop rare items. Each box’s size is the number of rows in that combination; the treemap writes an html chart and a csv of the counts (sunburst_treemap_intermediate.csv). The following Treemap example splits the Harry Potter corpus by book and by sentiment label.

![](media/TIPS_NLP_Charts_Treemap_chart/0001-05.png)

Much like the Sunburst pie chart, you have the option to click on the boxes to zoom into them.

There are many novel uses of the Treemap Tool. For the following example, the tool was used to analyze co-occurring adjectives for the word “government” in a POTUS State of the Union Corpus. The word “government” and its co-occurring adjectives was searched for using the CoNLL search function. With the Treemap Tool, the co-occurring adjectives were split by President. At the top of each same-colored group of boxes you can observe the name of a different president (Roosevelt, Taft, Tyler, Wilson, Taylor, Truman, Washington, and Trump). The individual boxes are the adjectives that co-occurred with that specific president’s usage of the word “government”.

![](media/TIPS_NLP_Charts_Treemap_chart/0002-00.png)

If your files encode date in their file name, you can also use the Treemap to separate by date. In this example, co-occurrences for “HIV” are examined in the HIV in Africa Corpus, which was collected in 2005, 2008, and 2014. The co-occurring verbs for the word “HIV” are graphed across the three years.

![](media/TIPS_NLP_Charts_Treemap_chart/0002-02.png)
