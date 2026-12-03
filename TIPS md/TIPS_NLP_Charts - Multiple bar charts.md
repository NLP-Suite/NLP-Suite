---
title: "Charts - Multiple bar charts"
---

# Multiple bar charts

# Multiple bar charts

The Multiple bar charts tool is used to compare different datasets across the same categorical measure. It does this by producing different bar charts in a side-by-side frame. To use this tool, the user must have at least two csv files that can be compared to each other. The csv files must have a data column, such as POS, that is shared between them and can be graphed on the bar charts for comparison purposes. You must first start by uploading one of the csv files. By clicking the csv file field for visualization widget, all the columns in your csv field will appear as an option to select, and you can choose what you want on the x-axis of your bar charts. Under the Visualization options widget, you can then click “Comparative bar charts.” After that, all you need to adjust is the Multiple Bar Charts Parameters section. This is where you can upload the other csv files that you wish to compare to your input csv. To do this, simply click the plus button, which will lead you directly to your file finder. When your files are all selected, the tool can be run. The output is an html file. It is important to note that the tool will not automatically title the bar charts for you. Instead, the bar charts come with a key; each one is labeled “Algorithm 1, Algorithm 2” and so on. Algorithm 1 corresponds to the csv file that you added first, Algorithm 2 corresponds to the csv file that you added second, and so on.

There are many applications of this tool, such as comparing CoNLL tables from various datasets. The following example compares the CoNLL tables from a POTUS State of the Union corpus, the sample newspaper articles corpus, and an HIV in Africa corpus. To do this, the initial csv file was uploaded (HIV in Africa CoNLL table), and then the two other csv files were added under the Multiple Bar Charts Parameters Section. The order in which the graphs are graphed is related to the order in which the csv files are inputted. Thus, the Algorithm 1 bar chart that was produced corresponds to the HIV in Africa dataset.

![](media/TIPS_NLP_Charts_Multiple_bar_charts/0002-00.png)
