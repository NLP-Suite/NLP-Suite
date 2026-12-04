---
title: "Charts - Multiple bar charts"
---

# Multiple bar charts

The Comparative bar charts option compares different datasets across the same categorical measure. It draws one grouped bar chart, with a series of bars for each csv file (the 20 most frequent values in each). To use this tool, the user must have at least two csv files that can be compared to each other. The csv files must have a data column, such as POS, that is shared between them and can be graphed on the bar charts for comparison purposes. Select one of the csv files as input. On the Numeric tab, choose the field to compare in ‘csv file field for visualization (Y-axis)’. On the Categorical tab, select ‘Comparative bar charts’ in ‘Visualize categorical data’, then use the + button on the ‘Comparative bar charts’ row to add the other csv files to compare (the input csv file is already in the list; at least two files in all; Reset clears the list back to the input file). The output is an html file named NLP_comparative_bar_chart_ followed by the field name (e.g., NLP_comparative_bar_chart_POStag.html). The chart’s legend names each series after its csv file.

There are many applications of this tool, such as comparing CoNLL tables from various datasets. The following example compares the CoNLL tables from a POTUS State of the Union corpus, the sample newspaper articles corpus, and an HIV in Africa corpus. To do this, the three CoNLL tables were added with the + button on the Comparative bar charts row, and POStag was chosen as the field. Each corpus’s bars are named after its csv file in the legend. (The chart below was made with an earlier version, which drew one panel per file and named the series Algorithm 1, 2 and 3.)

![](media/TIPS_NLP_Charts_Multiple_bar_charts/0002-00.png)
