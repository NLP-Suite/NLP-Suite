---
title: "Charts: box plots, bubbles, bars, heat maps, Sankey, sunburst, time mapper, treemaps"
---

Every tool in the Suite writes csv files, and most draw a few charts of their own. **Data visualization** draws the others, from any csv file: a CoNLL table, an SVO table, a sentiment table, or a file of your own.

# Running it

Open **Data visualization** from the menu and select a csv file. Its columns fill every column menu in the window; a **Document** column is chosen for you wherever a chart usually starts from it. Then choose a **Kind of chart**: only that kind's options show.

| Kind of chart | Charts | For |
|---|---|---|
| **Numeric** | Excel/Plotly charts, Boxplots, Bubble chart, Correlation heatmap, Histogram, Violin plot | numbers: scores, counts, lengths |
| **Categorical** | Colormap/heatmap, Comparative bar charts, Grouped bar, Stacked bar, Sunburst, Treemap, Waffle chart | labels and their frequencies: POS tags, NER tags, words |
| **Relational** | Gephi, Network graph (vis.js), Sankey | who or what is linked to what: subjects, verbs and objects |
| **Temporal** | Time mapper, Timeline plot, Calendar heatmap | change over dates |
| **Geographic** | an animated map of people moving across places | see [Characters moving in time and space](<TIPS_NLP_Characters moving in time and space.pdf>) |
| **Hierarchical tree** | an interactive tree from a **Parent column** and a **Child column** | genealogies, organization charts |

Most charts are interactive HTML files (Plotly) that open in the browser: point at any part for its numbers, zoom with the toolbar at the top right, and save a png from the camera button. **Open another tool** reaches the maps, word clouds and Data manipulation, which reshapes a csv file before you chart it.

# Numeric

**Excel/Plotly charts** plot the **Y-axis** column, and any **More Y-axes**, against an **X-axis** column, as Excel or Plotly according to the **Charts package** at the bottom of the window (see [Excel charts](<TIPS_NLP_Excel Charts.pdf>)).

**Boxplots** show how a column's values are spread: the box runs from the first to the third quartile, the line inside is the median, and the whiskers reach the farthest values that are not outliers (see [Statistical measures](<TIPS_NLP_Statistical measures.pdf>)). **Data points** draws all the points beside the box, only the outliers, or none. **Split by category** draws one box per value of a column, optionally colored by another. The latitudes of the places named in the five sample newspaper articles, split by the country the geocoder found:

![](media/TIPS_NLP_Charts/01-latitude_by_country_color.png)

**Bubble chart**: each point sits at its X-axis and Y-axis values, and its size is how many rows share that pair; **Color…** sets one color for all of them. Words by length and sentiment: the big bubbles at short lengths and neutral sentiment are the function words.

![](media/TIPS_NLP_Charts/02-0002-00.png)

A bubble chart needs values that repeat. If every row is different, all the bubbles are the same size and a plain scatter plot says as much.

**Histogram**: how many rows fall in each range of the Y-axis column (**Bins** 0 lets the chart choose), optionally colored by a **Group by** column, with a rug, box or violin plot in the margin. **Violin plot**: the shape of the distribution, with a box plot inside. **Correlation heatmap**: the correlation of every pair of numeric columns.

# Categorical

**Sunburst**, **Treemap**, **Grouped bar**, **Stacked bar** and **Waffle chart** count rows by levels you build. Choose a **Field**, type in **values** the ones to keep (comma-separated; parts of the filenames for **Document**; blank keeps all), and press **Add**; then the next field. Each field is a level of the chart, in the order added, and the line beside the buttons shows them. **Reset** starts over.

In a CoNLL table of the Chinese Government Work Reports, whose filenames carry the president's name (1954_Mao_Zhou.txt): **Document** with Mao, Hu, Jiang, Deng, Xi; then **NER** with PERSON; then **Word**, blank. The sunburst shows, for each president's reports, the people they name; click a slice to zoom in, and the center to come back.

![](media/TIPS_NLP_Charts/06-0002-00.png)

A treemap shows the same levels as nested boxes. Here, the adjectives used with *government* in the State of the Union addresses (found with the CoNLL table analyzer's search):

![](media/TIPS_NLP_Charts/08-0002-00.png)

With hundreds of values, the outer rings break into slivers. **Fixed parameter** keeps the 15 most frequent values at each level; **Propagating parameter** keeps a base number at the first level (15) and multiplies it by a rate (3) at each deeper one (15, 45, 135).

**Colormap/heatmap**: a grid of counts, one column per value of the first level (the documents, usually) and a row per value of the last, darker where the count is higher. **Max rows** keeps the most frequent rows; **Start color…** and **End color…** set the gradient; **Normalize** (Min-Max, Z-score, square root, log) evens out very unequal counts. The table behind it is written too. The proper nouns tagged PERSON in the five sample reviews (Document, then POS NNP, NER PERSON, then Lemma):

![](media/TIPS_NLP_Charts/04-colormap_blue.png)

Use a heatmap for values that have an order or a size (counts, scores), not to tell categories apart.

**Comparative bar charts**: the same column across several csv files, the 20 most frequent values of each, as grouped bars. Choose the **Y-axis** column and press **Add csv file…** for each file beyond the INPUT one. The POS tags of three corpora (State of the Union addresses, the sample newspaper articles, a corpus on HIV in Africa):

![](media/TIPS_NLP_Charts/03-0002-00.png)

# Relational

**Field 1**, **Field 2** and **Field 3** are the columns to connect, in order: for an SVO table, Subject, Verb, Object. **Gephi** and **Network graph (vis.js)** need three (node, edge, node) and can change over time with a **Date field for a dynamic graph** (see [Gephi network graphs](<TIPS_NLP_Gephi network graphs.pdf>)). Gephi has to be installed; **All** skips it when it is not.

**Sankey** draws two or three columns as flows: the thicker the band, the more rows join those two values. **Most items shown** keeps the most frequent values of each field (5 or 10 for the first, up to 20 and 30 for the next two); more makes a tangle. Point at a box for its count and the flows in and out; drag a box to untangle the chart.

![](media/TIPS_NLP_Charts/05-0004-00.png)

A rare value's bands may be too thin to see: that is its count, not an error.

# Temporal

All three need dates, and **Date format** says how they are written (mm-dd-yyyy, dd-mm-yyyy, yyyy-mm-dd, yyyy-dd-mm, yyyy-mm or yyyy). The date column is the one you choose or, left at None, a **Date** column or else the dates in the filenames of the **Document** column (see [Date embedded in the filename](<TIPS_NLP_Date embedded in filename.pdf>)). A row whose date is not in that format is left out.

**Time mapper**: an animated bar chart of a column's values over time, **Daily**, **Monthly** or **Yearly**, optionally **Cumulative**. Choose a column with a few values (NER tags, not words). Play runs through the dates; the slider goes to one. The NER tags of the presidents' speeches, yearly and cumulative:

![](media/TIPS_NLP_Charts/07-0003-00.png)

**Timeline plot**: a column as a line over its dates, in Excel or Plotly. **Calendar heatmap**: one square per day, weeks by columns, colored by a value column or, without one, by the number of rows on that day; it shows weekly and seasonal rhythms.

# Choosing a chart

Ask first what the chart must show: a distribution (boxplot, histogram), a comparison of categories (bars), parts of a whole by levels (sunburst, treemap), flows and links (Sankey, networks) or change over time (temporal). Then keep it small: a chart of the 20 most frequent values says more than one of 2,000. The NLP Suite gives the counts; deciding what a reader needs to see is yours.
