---
title: "Excel: smoothing a data series"
---

# Options for smoothing data series in Excel

# Why smoothing

A data series, particularly long series, can display an erratic behavior up and down from which it is hard to see a clear pattern. Is there a trend, up or down? Are there regular cycles? **Smoothing a series is particularly useful for line plots of NLP measures that present a great deal of variability (such as the results of sentiment analysis, sentence complexity, verb voices and more) plotted by sentence index.**

# The Excel Analysis ToolPak add-ins

In order to perform data series smoothing in Excel you will need to add an add-in first.

## Add the Analysis ToolPak add-in to Excel

The Analysis ToolPak is an Excel add-in program that provides data analysis tools for financial, statistical and engineering data analysis.

To load the Analysis ToolPak add-in, execute the following steps.

1. Click on the green File tab. The File tab in Excel 2010 or later replaces the Office Button (or File Menu) in previous versions of Excel.

2. Click on Options.

![](media/TIPS_NLP_Excel_smoothing_data_series/0002-00.png)

3. Under Add-ins, select Analysis ToolPak and click on the **Go** button.

![](media/TIPS_NLP_Excel_smoothing_data_series/0003-00.png)

4. Check Analysis ToolPak and click on the **OK** button.

![](media/TIPS_NLP_Excel_smoothing_data_series/0004-00.png)

# Two smoothing options in Excel

Excel offers two options for “smoothing” a series (i.e., removing the fine-grained variation between successive steps in a line plot, where these steps can be measured by time or sentence index):

1. Exponential smoothing

2. Moving average

Once you have installed the Analysis ToolPak, on the main page, click on Data; the Data Analysis tab will appear. Click on Data Analysis.

![](media/TIPS_NLP_Excel_smoothing_data_series/0004-06.png)

Both Exponential smoothing and Moving average options will be displayed among the Data Analysis options.

![](media/TIPS_NLP_Excel_smoothing_data_series/0005-00.png)

## Exponential smoothing

Let’s now focus on Exponential smoothing by considering an example.

1. First, let’s take a look at our time series.

![](media/TIPS_NLP_Excel_smoothing_data_series/0005-04.png)

2. On the Data tab, click Data Analysis.

![](media/TIPS_NLP_Excel_smoothing_data_series/0005-06.png)

3. Select Exponential Smoothing and click OK.

![](media/TIPS_NLP_Excel_smoothing_data_series/0006-00.png)

4. Click in the Input Range box and select the range B2:M2.

5. Click in the Damping factor box and type 0.9. Literature often talks about the smoothing constant α (alpha). The value (1 − α) is called the damping factor.

6. Click in the Output Range box and select cell B3.

7. Click OK.

![](media/TIPS_NLP_Excel_smoothing_data_series/0006-05.png)

8. Plot a graph of these values.

![](media/TIPS_NLP_Excel_smoothing_data_series/0007-00.png)

Explanation: because we set alpha to 0.1, the previous data point is given a relatively small weight while the previous smoothed value is given a large weight (i.e. 0.9). As a result, peaks and valleys are smoothed out. The graph shows an increasing trend. Excel cannot calculate the smoothed value for the first data point because there is no previous data point. The smoothed value for the second data point equals the previous data point.

9. Repeat steps 2 to 8 for alpha = 0.3 and alpha = 0.8.

![](media/TIPS_NLP_Excel_smoothing_data_series/0008-00.png)

### Conclusion

The smaller alpha (larger the damping factor), the more the peaks and valleys are smoothed out. The larger alpha (smaller the damping factor), the closer the smoothed values are to the actual data points.

## Moving average

Let’s now consider another example based on sentiment analysis for the Moving average option.

![](media/TIPS_NLP_Excel_smoothing_data_series/0008-05.png)

Before you get started, you need to insert a new column for the moving average output not to overwrite any of your data.

You will be required to enter the range of your data to be smoothed (here A1:A227, header included, since Labels in First Row is ticked).

![](media/TIPS_NLP_Excel_smoothing_data_series/0009-01.png)

Enter the appropriate values: the range of values in the column input. Click the checkbox Labels in First Row, since we do have headers. In the Output Range start from row 2. The Chart Output option will automatically create a chart. Click OK to visualize the output.

![](media/TIPS_NLP_Excel_smoothing_data_series/0009-03.png)

![](media/TIPS_NLP_Excel_smoothing_data_series/0010-00.png)

### Two things to notice

1. The #N/A values indicate that values are Not Available since with an interval of 10 the first available value would be at 11.

2. The chart itself is pretty messy. Click on the chart, expand it, and right click on it to select Change Series Chart Type to change it to a simpler line chart.

![](media/TIPS_NLP_Excel_smoothing_data_series/0010-04.png)

![](media/TIPS_NLP_Excel_smoothing_data_series/0010-05.png)

Click on the first option and voilà. Here is your chart (after changing the chart title by adding 10 as your interval option).

![](media/TIPS_NLP_Excel_smoothing_data_series/0011-00.png)

The same chart with a moving average based on an interval of 20 gives you an even smoother series.

![](media/TIPS_NLP_Excel_smoothing_data_series/0011-02.png)

For a good video of various options, watch [youtube.com/watch](https://www.youtube.com/watch?v=cP7VTj9xFqM)
