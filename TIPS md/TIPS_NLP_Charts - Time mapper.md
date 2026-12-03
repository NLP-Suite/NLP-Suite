---
title: "Charts - Time mapper"
---

# Time mapper

# Time mapper

The Time mapper is an animated bar chart that shows the evolution of the frequency of a chosen variable across time. In input, the algorithm requires a csv file that contains either:

1. a field with header ‘Document’ that has dates imbedded in the filenames (e.g, New York Time_10-2-1941);

2. a field with header ‘Date’.

# Whenever a Date field is present it takes precedence over the Document field, even if the filename embeds a date.

![](media/TIPS_NLP_Charts_Time_mapper/0001-08.png)

# _Time mapper GUI and input_

![](media/TIPS_NLP_Charts_Time_mapper/0002-00.png)

The GUI for the time mapper requires the selection of:

1. the variable that you want to visualize using the dropdown menu for csv file field for visualization (Y-axis); **the selected variable should be categorical, or at least have only a few values not to clutter the output;**

2. the appropriate date format contained in the date embedded in the filename under Document or in the Date field, using the dropdown menu for Date format;

3. the desired timeline (daily, monthly, yearly);

4. whether the output displayed by the visualization algorithm should be cumulative.

# _Time mapper output_

The following example is **yearly cumulative data of the NER variable from the CoNLL table** using the POTUS inaugural addresses and State of the Union speeches.

![](media/TIPS_NLP_Charts_Time_mapper/0003-00.png)

Once you obtain your output, the triangular button will automatically run through all the dates, the square button will stop the animation, and the cursor underneath the graph will allow you to manually drag the date circle left-right and start visualizing data from the selected date onward. You can also run your mouse over the bars to see the current values of the frequencies.

The values displayed may change as the timeline moves forward, thus DATE is on top, i.e., more frequent than COUNTRY, at some point in time.

![](media/TIPS_NLP_Charts_Time_mapper/0004-00.png)
