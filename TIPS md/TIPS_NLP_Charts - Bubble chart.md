---
title: "Bubble charts"
---

# Bubble Chart

## What is a bubble chart?

A bubble chart is a scatter plot with an extra dimension. Like a scatter plot it places each data point at an (x, y) position, but it also varies the size of each point (the “bubble”) to encode a third value, and it can use color for a fourth. It lets you see several variables at once in a single picture.

## When to use it

Use a bubble chart when you want to compare items on two measures and, at the same time, show how large or frequent each item is. For example, plot words by their length (x) against their average sentiment (y), with bubble size showing how often each word occurs; large bubbles sitting high or low jump out immediately.

## The Bubble chart in the NLP Suite

The bubble chart is available in the **Data visualization** GUI (on the **Numeric** tab, select **Bubble chart** from the Visualization options dropdown). It reads a csv file and expects:

- **X-axis**: a csv field you select for the horizontal position.

- **Y-axis**: the csv field you select in “csv file field for visualization (Y-axis)” for the vertical position.

- **Bubble size**: the frequency of each value (how many times it occurs); larger counts make larger bubbles.

- **Color (optional)**: tick **Color** and enter an RGB value (e.g. 135, 207, 236) to set the bubble color.

**INPUT:** a csv file containing the fields you want on the two axes.

**OUTPUT:** an interactive Plotly HTML chart that opens in your browser. Hover over any bubble to read its exact values; use the toolbar (top-right) to zoom, pan, or save the chart as a PNG.

## The bubble chart output

The example below plots a corpus’s words by length (x) against their rounded sentiment (y). Each bubble is one (length, sentiment) pair and its size is how many words share that pair, so the large neutral bubbles at short lengths (the frequent function words) stand out at a glance. By default the bubbles are color-coded by the Y-axis value (a color scale appears on the right when Y is a number, a legend when it is text).

![](media/TIPS_NLP_Charts_Bubble_chart/0002-00.png)

_Bubble chart: word length × sentiment, bubble size = frequency (default color-coding by Y value)._

If you tick **Color** and enter an RGB value (e.g. **135, 207, 236**), every bubble is drawn in that single color instead, which is useful for a clean, uniform look or to match a house palette:

![](media/TIPS_NLP_Charts_Bubble_chart/0002-03.png)

_The same chart with a single user-chosen bubble color (RGB 135, 207, 236)._

## How to read it

- **Position (x, y)**: the two measures you chose.

- **Size** is frequency: a bigger bubble means a more frequent value.

- **Color**: the single color you set, or the automatic color-coding by Y value.

Look for bubbles that are unusually large (very frequent) or that sit far from the crowd (outliers on your two measures).

## Tip

Because bubble size encodes frequency, a bubble chart is most useful when values repeat: word counts, category counts, and the like. If every row is unique (frequency 1), all bubbles are the same size and a plain scatter plot is clearer.

## Further readings: more TIPS files

[Sankey charts](<TIPS_NLP_Charts - Sankey chart.pdf>)  ·  [Treemaps](<TIPS_NLP_Charts - Treemap chart.pdf>)  ·  [Statistical measures: centrality, spread and shape](<TIPS_NLP_Statistical measures.pdf>)
