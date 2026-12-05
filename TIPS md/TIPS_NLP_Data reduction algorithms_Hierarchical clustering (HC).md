---
title: "Data reduction: hierarchical clustering (HC)"
---

# Hierarchical Clustering (HC)

## What is Hierarchical Clustering?

Hierarchical clustering is an algorithm that groups similar objects into clusters. In the NLP Suite it groups texts with similar Sentiment Analysis Score patterns together. The endpoint is a set of clusters, where each cluster is distinct from each other cluster, and the objects within each cluster are broadly similar to each other.

The way the algorithm works is that it iteratively identifies the 2 most similar clusters and merges them together until a tree is created. This tree is called a Dendrogram.

![](media/TIPS_NLP_Data_reduction_algorithms_Hierarchical_clustering_HC/0001-05.png)

![](media/TIPS_NLP_Data_reduction_algorithms_Hierarchical_clustering_HC/0001-06.png)

Images from Tim Bock, Displayr (see References).

## Output

### _Dendrogram_

The first plot produced by the HC algorithm is the Dendrogram which shows hierarchies between clusters. It allows you to judge which clusters have strong links between themselves and which are far away in terms of sentiment analysis.

![](media/TIPS_NLP_Data_reduction_algorithms_Hierarchical_clustering_HC/0002-03.png)

One issue with the dendrogram is that it is very hard to read when you have a large corpus.

### _HC Clusters graphs_

HC Clusters are displayed in the NLP Suite by line plots. Each Blue line represents a single text while the red line represents the general trend of the cluster.

![](media/TIPS_NLP_Data_reduction_algorithms_Hierarchical_clustering_HC/0002-07.png)

It is important to notice that the x-axis corresponds to the vector size set up by the user before running the algorithm and the y-axis is the sentiment score. One graph will be created for each cluster.

### _HC Clusters Subplots_

The subplots generated let you have separated graphs for each text in your cluster. These subplots are ideal if you want to do closer reading onto a single text.

![](media/TIPS_NLP_Data_reduction_algorithms_Hierarchical_clustering_HC/0003-03.png)

### _CSV_

In addition to the 3 above graphs, you can use the csv file _Hierarchical Clustering Documents.csv_ (in the HC_cluster subfolder of your output directory) to find the content of each cluster.

![](media/TIPS_NLP_Data_reduction_algorithms_Hierarchical_clustering_HC/0004-02.png)

The CSV file contains the Cluster ID of each text as well as the directory of the original .txt file and the directory of the Sentiment Scores of the .txt file. You can use the csv file generated to find the content of each cluster (the file name and cluster number) for the HC results.

## References

Burrows, J.F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” _Literary and Linguistic Computing_, Vol. 2, No. 2, pp. 61-70.

Franzosi, Roberto. 2004. _From Words to Numbers_. Cambridge, UK: Cambridge University Press.

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.

Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes.” _EPJ Data Science_, Vol. 5, No. 31, pp. 1-12.

Vonnegut, Kurt. [youtube.com/watch](https://www.youtube.com/watch?v=oP3c1h8v2ZQ)

Vonnegut, Kurt. [youtube.com/watch](https://www.youtube.com/watch?v=GOGru_4z1Vc)

Vonnegut, Kurt. 2005. “Here is a Lesson in Creative Writing.” In: pp. 23-28, Kurt Vonnegut, _A Man Without a Country_. Edited by Daniel Simon. New York: Seven Stories Press.

Bock, T. (2022, January 17). _What is hierarchical clustering?_ Displayr. Retrieved April 16, 2022, from [displayr.com/…/what-is-hierarchical-clustering](https://www.displayr.com/what-is-hierarchical-clustering/)
