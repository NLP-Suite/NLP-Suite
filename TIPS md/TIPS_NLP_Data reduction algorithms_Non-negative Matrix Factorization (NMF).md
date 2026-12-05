---
title: "Data reduction: non-negative matrix factorization (NMF)"
---

# Non-Negative Matrix Factorization (NMF)

## What is Non-Negative Matrix Factorization (NMF)?

Non-negative matrix factorization (NMF) is a group of algorithms in multivariate analysis and linear algebra where a matrix V is factorized into two matrices W and H, with the property that all three matrices have no negative elements. This non-negativity makes the resulting matrices easier to inspect.

## Clustering in NMF

Non-Negative Matrix Factorization (NMF) is an unsupervised technique which means that there are no labeling of clusters that the model will be trained on. The way it works is that, NMF decomposes high-dimensional vectors into a lower-dimensional representation. These lower-dimensional vectors are non-negative which also means their coefficients are non-negative. Using the original matrix V, NMF will give you two matrices (W and H). W gathers the clusters found and H is the coefficients (weights) for those clusters. In other words, V is the table of sentiment scores (computed with the package selected in the Shape of Stories GUI, BERT by default), W holds the clusters and H the weight of each cluster in each text.

$$V_{(:,j)} \approx \sum_{i=1}^{k} W_{(:,i)} \, H_{(i,j)}, \qquad W \ge 0,\; H \ge 0$$

where $V_{(:,j)}$ is the $j$-th document, $W_{(:,i)}$ the $i$-th cluster (a typical story shape) and $H_{(i,j)}$ the importance of cluster $i$ in document $j$.

## Output

The NLP Suite produces 2 different output graphs for each cluster: a main plot showing NMF sentiment score throughout each cluster and a more precise subplot that shows distinct sentiment score for each text in each cluster.

## NMF Clusters plots

NMF Clusters are displayed in the NLP Suite by line plots. Each Blue line represents a single text while the red line represents the general trend of the cluster.

![](media/TIPS_NLP_Data_reduction_algorithms_Non_negative_Matrix_Factorization_NMF/nmf_cluster_2.png)

It is important to notice that the x-axis corresponds to the vector size set up by the user before running the algorithm and the y-axis is the sentiment score. One graph will be created for each cluster.

## NMF Clusters Subplots

The subplots generated let you have separated graphs for each text in your cluster. These subplots are ideal if you want to do closer reading onto a single text.

![](media/TIPS_NLP_Data_reduction_algorithms_Non_negative_Matrix_Factorization_NMF/nmf_cluster_2_subplot.png)

(The first four of the cluster's five texts.)

## csv

In addition to the 2 above graphs, you can use the csv file generated to find the content of each cluster in _NMF_Documents.csv_ (in the NMF_cluster subfolder of the output directory)

| Cluster ID | Original File Name |
|---|---|
| Cluster 1 | Barkskins_Annie Proulx_William T Vollmann_06-17-2016.txt |
| Cluster 1 | The Three Little Pigs.txt |
| Cluster 2 | Career of Evil_JK Rowling_Charles Finch_10-29-2015.txt |
| Cluster 2 | Murphy - Miracles thicker than fog.txt |
| Cluster 2 | Professor Dumbass.txt |
| Cluster 2 | Sweetbitter_Stephanie Danler_Gabrielle Hamilton_05-24-2016.txt |
| Cluster 2 | The Fixer_Joseph Finder_Ken Tucker_06-10-2015.txt |
| Cluster 3 | Faulkner - Dry September.txt |
| Cluster 4 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| Cluster 4 | Bunin - Gentle breath.txt |

The csv file contains the Cluster ID of each text as well as the directory of the original .txt file and the directory of the Sentiment Scores of the .txt file. You can use the csv file generated to find the content of each cluster (the file name and cluster number) for the NMF results.

## References

Burrows, J.F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” _Literary and Linguistic Computing_, Vol. 2, No. 2, pp. 61-70.

Franzosi, Roberto. 2004. _From Words to Numbers_. Cambridge, UK: Cambridge University Press.

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.

Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes”. _EPJ Data Science_, Vol. 5, No. 31, pp. 1-12.

Vonnegut, Kurt. [Shape of Stories (YouTube)](https://www.youtube.com/watch?v=oP3c1h8v2ZQ)

Vonnegut, Kurt. [Shape of Stories lecture (YouTube)](https://www.youtube.com/watch?v=GOGru_4z1Vc)

Vonnegut, Kurt. 2005. “Here is a Lesson in Creative Writing.” In: pp. 23-28, Kurt Vonnegut, _A Man Without a Country. Edited by Daniel Simon._ New York: Seven Stories Press.

Salgado, R. (2020, April 16). _Topic modeling articles with NMF_. Medium. Retrieved April 17, 2022, from [towardsdatascience.com](https://towardsdatascience.com/topic-modeling-articles-with-nmf-8c6b2a227a45)
