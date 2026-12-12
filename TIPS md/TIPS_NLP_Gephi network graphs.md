---
title: "Network graphs with Gephi"
---

A network shows who is connected to whom: actors as nodes, the actions between them as edges. Gephi, a free program, lays out, colors, filters and animates such networks. This page is about Gephi itself; the NLP Suite writes the files it opens.

# Making a network in the NLP Suite

Two windows write Gephi files (`.gexf`):

- **SVO**, with **Visualize SVO relations (networks, charts and a wordcloud)** ticked: subjects and objects as nodes, linked by verbs, with the sentence order as a timeline (see [Subject-verb-object (SVO) extraction](<TIPS_NLP_SVO extraction and visualization.pdf>)).
- **Data visualization**, from any csv file: choose **Relational** as the **Kind of chart** and **Gephi** as the **Chart**, then three columns, in the order node, edge, node (Subject, Verb, Object, or Person, Verb, Organization). A **Date field for a dynamic graph** makes the network change over time.

Open the file in Gephi (File › Open). Install Gephi first (see [Setup external software](<TIPS_NLP_Setup external software.pdf>)).

# Gephi

## What is Gephi?

According to the [project website](https://gephi.org/), Gephi is an interactive visualization and exploration platform for all kinds of networks and complex systems, dynamic and hierarchical graphs. Download the latest version at [gephi.org](https://gephi.org/users/download/) (the NLP Suite’s network files are written for Gephi 0.10 or later). The screenshots below were taken with Gephi 0.9.2; menus may look slightly different in later versions.

![](media/TIPS_NLP_Gephi_network_graphs/0001-05.png)

### General tutorial

[Gephi tutorial (YouTube)](https://www.youtube.com/watch?v=WpFZmIJTjA8)

## Unreadable or “crowded” graphs: How can you make things better?

Graphs can appear “unreadable” and “crowded” when first displayed in Gephi, with overlapping edges and node labels. The top right corner “Context” (labeled in red) can tell the number of nodes and edges of your graph. A large corpus takes time to process.

![](media/TIPS_NLP_Gephi_network_graphs/0002-03.png)

Example from the New York Times Book Review Corpus (Spring 2021 Project)

## Filtering huge networks

For huge networks with thousands of nodes you may consider filtering the network. Under **Filters** click on the **Topology** folder.

![](media/TIPS_NLP_Gephi_network_graphs/0003-01.png)

Select **Giant Component** and drag it down where it says _Drag filter here_. Click on **Filter**. This will reduce the network size considerably.

![](media/TIPS_NLP_Gephi_network_graphs/0003-03.png)

If you want to further reduce the network size, click on the arrow next to Giant Component and drag there the **Degree Range** tab from above where it says _Drag subfilter here_.

At this point, run any of the layout options (e.g., Fruchterman Reingold).

![](media/TIPS_NLP_Gephi_network_graphs/0003-06.png)

For a very good tutorial on the use of filters, watch this video.

[Gephi Tutorial: Filtering Networks (YouTube)](https://www.youtube.com/watch?v=UrrWA_t1rjc)

You have two approaches to expand the graph: manual and automatic (highly recommended for large corpus).

## Manual option

### Scroll to zoom: Center the graph

You can start by placing the pointer to the center of the graph and scroll to zoom in and out until the graph has expanded to a size you like. But this way can be very time-consuming, and the graph is not very visually appealing.

### Hover over: Highlight selected nodes

When you point to/hover over a specific node, that node with some edges will be highlighted and others would be transparent. Then, drag the node around the screen in a preferred position and repeat this operation for all nodes you wish to disentangle.

### Right-click: Delete or copy nodes

You can also right-click on the nodes to do some operations including deletion and copy.

## Automatic option

### Re-center the graph button

There is no undo button in Gephi. Sometimes you may expand the graph beyond the display area like this without knowing how to retrieve it. But you can adjust the graph by clicking on the recenter button (labeled in red) to bring the graph back to the center of the display area.

![](media/TIPS_NLP_Gephi_network_graphs/0005-01.png)

Example from the New York Times Book Review Corpus (Spring 2021 Project)

### The layout button (the most useful feature!)

The layout button allows you to change the layout of a graph. In some computers, the layout feature would not be shown by default when you first open Gephi, so you need to click on the button on the top of the computer to have it on your interface: Window > Layout. In this way, you can improve the visualization of your graph.

![](media/TIPS_NLP_Gephi_network_graphs/0005-05.png)

There are many options in the Layout. You can select one of the following options: Force Atlas, Force Atlas 2, or Fruchterman Reingold. Then click the “Run” button. **Warning!** The automatic resizing process can go on forever! Once you are satisfied with the expansion of the graph, you need to click on the “Stop” button.

![](media/TIPS_NLP_Gephi_network_graphs/0006-01.png)

#### Example 1: Force Atlas

You can use the default settings provided and click the “Run” button. You also can adjust the options to improve your graph.

**Repulsion strength:** The larger the value, the more spread out will be the nodes. Trial and error!

**Attraction distrib.:** Particularly useful for larger graphs.

**Adjust by sizes:** Particularly useful for larger graphs.

**Speed:** Larger graphs will be redrawn more rapidly but… with lower precision.

![](media/TIPS_NLP_Gephi_network_graphs/0006-07.png)

![](media/TIPS_NLP_Gephi_network_graphs/0006-08.png)

![](media/TIPS_NLP_Gephi_network_graphs/0006-09.png)

![](media/TIPS_NLP_Gephi_network_graphs/0007-01.png)

The final look of the Force Atlas layout. Example from the New York Times Book Review Corpus (Spring 2021 Project)

**_Example 2: Fruchterman Reingold_** The process of visualization is as follows.

![](media/TIPS_NLP_Gephi_network_graphs/0007-04.png)

![](media/TIPS_NLP_Gephi_network_graphs/0007-05.png)

![](media/TIPS_NLP_Gephi_network_graphs/0007-06.png)

![](media/TIPS_NLP_Gephi_network_graphs/0007-07.png)

![](media/TIPS_NLP_Gephi_network_graphs/0008-01.png)

The final look of the Fruchterman Reingold layout. Example from the New York Times Book Review Corpus (Spring 2021 Project)

After finishing the Fruchterman Reingold layout, you can further look into the “Modularity” statistic in the “Statistics” panel on the right-hand side, under “Network Overview”. Click its “Run” button, then “OK” in the Modularity settings. A modularity report window opens; you can close it. Now we can turn to look at the left-hand side “Appearance” section. Click on “Nodes - Partition - choose Modularity Class as an attribute”. Then click the “Apply” button.

![](media/TIPS_NLP_Gephi_network_graphs/0009-01.png)

![](media/TIPS_NLP_Gephi_network_graphs/0009-02.png)

In this way, the graph would be redrawn with different colors for similarly grouped nodes.

![](media/TIPS_NLP_Gephi_network_graphs/0010-01.png)

Example from the New York Times Book Review Corpus (Spring 2021 Project)

Click on the **T** button (labeled in red) to display the text of each node. You can also adjust the font, size, and color of the text. Now the graph becomes more informative.

![](media/TIPS_NLP_Gephi_network_graphs/0010-04.png)

Then zoom in the graph as you like, and hover over the nodes to get more specific information about the SVO.

![](media/TIPS_NLP_Gephi_network_graphs/0011-01.png)

![](media/TIPS_NLP_Gephi_network_graphs/0011-02.png)

Example from the New York Times Book Review Corpus (Spring 2021 Project)

## Options for nodes and edges

How can I vary the thickness of lines between nodes, change their color, add node labels, and change labels’ size and color, highlight a relation between two specific nodes using a different color?

**Nodes**

- a. To display node labels, click on the T (labeled in red).

- b. To vary the size of the labels, slide the bar (labeled in green) to the left or right.

- c. To vary the colors click on the icon labeled in black.

- d. To vary the colors, with different colors for different nodes, click on the icon labeled in blue.

**Lines/edges**

- e. To vary the thickness of the line (edge), slide the bar (labeled in yellow) to the left or right.

- f. To vary the colors click on the icons labeled in blue.

- g. You can even set a specific edge to a specific color to draw attention to that relation. Just click on the lower of the two icons labeled in blue, choose a color, and hold down the left mouse. Click on the two nodes whose relation you want to highlight.

![](media/TIPS_NLP_Gephi_network_graphs/0012-05.png)

Or you can further adjust it in the following interface by clicking the small arrow on the right-hand side (labeled in red).

![](media/TIPS_NLP_Gephi_network_graphs/0012-07.png)

## Dynamic network graphs

If your network data includes a time dimension, Gephi can produce a dynamic network graph that changes automatically with time.

![](media/TIPS_NLP_Gephi_network_graphs/0013-01.png)

Data for dynamic graphs must include a beginning and end date for each point. But time can also be approximated by sentence index as in the SVO algorithm to display SVOs with the tempo of writing.

Click on “Enable Timeline” at the bottom.

![](media/TIPS_NLP_Gephi_network_graphs/0013-04.png)

Then place the mouse over the right-hand side of the time bar (labeled in red) and shrink the bar by dragging it to the left. You can experiment with different widths of the time horizon.

![](media/TIPS_NLP_Gephi_network_graphs/0013-06.png)

Click the “Play” button to enjoy your dynamic visualization!

![](media/TIPS_NLP_Gephi_network_graphs/0014-01.png)

For your preference, you can also change the settings such as speed and display of dates by clicking on the setting button in the lower left-hand corner.

![](media/TIPS_NLP_Gephi_network_graphs/0014-03.png)

## References

Gephi GitHub Page. [Gephi's GitHub wiki](https://github.com/gephi/gephi/wiki)
