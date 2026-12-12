---
title: "Excel charts"
---

Most tools draw their charts in Excel or in Plotly, as the **Charts package** menu at the bottom of their window says. A Plotly chart is an interactive HTML file that opens in the browser; an Excel chart is a workbook (`.xlsx`, or `.xlsm` when it has hover-over labels) that opens in Excel, where you can restyle it, change its type and copy it into a paper. You need Excel installed to open it; without Excel, choose Plotly.

# The Excel charts window

**Excel charts** draws a chart from any csv file:

- **Select X-Axis Column** and **Select Y-Axis Column**, with **Enter X-Axis label** and **Enter Y-Axis label** to name the axes. **Plot chart with 2 Y-Axes** adds a second Y column, on its own scale at the right (**Enter second Y-Axis label**).
- **Count the Y-Axis values** plots how many times each value occurs instead of the values; **Enter Y-Axis column specific value** counts only that value (only the rows where NER is PERSON, say).
- **Select column containing hover over data**: the text that shows when you point at a point or bar, the sentence behind a score, say. It needs macros (see [Enabling macros in Excel](<TIPS_NLP_Excel Enabling macros.pdf>)).
- **Select Excel chart type**: bar, bubble, line, pie, radar or scatter, and **Enter the chart title to be displayed**.

For the other kinds of chart (box plots, Sankey, sunburst, time mapper), use **Data visualization** (see [Charts](<TIPS_NLP_Charts.pdf>)).

# Which type

| Type | Shows | Use it for |
|---|---|---|
| **bar** | one bar per category | comparing counts: the frequencies of POS or NER tags |
| **line** | values joined in order | a series: sentiment by sentence, counts by year |
| **scatter** | points at two numeric values | whether two measures go together: sentence length and readability |
| **bubble** | a scatter whose point sizes carry a third value | three measures at once |
| **pie** | shares of a whole | a few categories that add up to 100%; bars compare better |
| **radar** | one axis per category, around a circle | profiles of a few items on the same few measures |

Excel calls a bar chart with vertical bars a column chart, and one with horizontal bars a bar chart; the Suite's bar charts are vertical.

# Editing in Excel

The chart is on a sheet of its own, named Chart, beside the data. In Excel you can:

- change the type (**Chart Design** › **Change Chart Type**): to an area, column, stacked or 100% stacked chart, for example;
- change titles, axis labels and their font: click the text and type;
- change an axis's scale, or make it logarithmic: right-click the axis, **Format Axis**;
- smooth a jagged line (see [Smoothing data series in Excel](<TIPS_NLP_Excel smoothing data series.pdf>));
- copy the chart and paste it into Word or PowerPoint.

Microsoft's [chart types page](https://support.microsoft.com/en-us/office/available-chart-types-in-office-a6187218-807e-4103-9e0a-27cdb19afb90) shows every type Excel has, and [Change the display of chart axes](https://support.microsoft.com/en-us/office/change-the-display-of-chart-axes-7d7f394c-c791-4cd2-9069-7ca3fb9cd559) the axis settings.

# When a chart goes wrong

- **The hover-over labels do not show**: macros are off (see [Enabling macros in Excel](<TIPS_NLP_Excel Enabling macros.pdf>)).
- **A chart with thousands of categories is unreadable**: Excel draws them all. Keep the most frequent ones first (Data manipulation, or the tool's own options).
- **Odd characters in the labels**: see [csv files: problems and solutions](<TIPS_NLP_csv files - Problems & solutions.pdf>).
