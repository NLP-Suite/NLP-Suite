---
title: "Charts - Treemap chart"
---

## Specialized visualization tools in Plotly

# The Treemap chart

The Treemap chart is very similar to the Sunburst pie chart, with the difference that it can also convey numerical data. The option to split the documents is not available for the treemap. You still input filename labels to split the data, like the cultures in the sunburst example, and choose a CSV field, like sentiment label. Now, you have the option to choose to convey numerical data, and you can choose a second CSV field to do so. This will show you the average of that numerical data for every category in which we split the corpus. The following Treemap example is one where we split the Harry Potter corpus by book, representing sentiment label, and where the numerical variable is sentiment score.

![](media/TIPS_NLP_Charts_Treemap_chart/0001-05.png)

The color scale legend on the right tells you what color corresponds to what sentiment score. Much like the Sunburst pie chart, you have the option to click on the boxes to zoom into them.

There are many novel uses of the Treemap Tool. For the following example, the tool was used to analyze co-occurring adjectives for the word “government” in a POTUS State of the Union Corpus. The word “government” and its co-occurring adjectives was searched for using the CoNLL search function. With the Treemap Tool, the co-occurring adjectives were split by President. At the top of each same-colored group of boxes you can observe the name of a different president (Roosevelt, Taft, Tyler, Wilson, Taylor, Truman, Washington, and Trump). The individual boxes are the adjectives that co-occurred with that specific president’s usage of the word “government”.

![](media/TIPS_NLP_Charts_Treemap_chart/0002-00.png)

If your files encode date in their file name, you can also use the Treemap to separate by date. In this example, co-occurrences for “HIV” are examined in the HIV in Africa Corpus, which was collected in 2005, 2008, and 2014. The co-occurring verbs for the word “HIV” are graphed across the three years.

![](media/TIPS_NLP_Charts_Treemap_chart/0002-02.png)
