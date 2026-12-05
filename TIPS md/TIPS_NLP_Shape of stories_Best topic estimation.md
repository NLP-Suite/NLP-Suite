---
title: "Shape of stories: choosing the number of topics"
---

# Best Topic Estimation

## The Best Topic Estimation tool

Our ‘Shape of Stories’ Algorithms all consider one specific crucial parameter: the number of clusters. The ‘Shape of Stories’ Algorithms are performing two main steps:

1. Sorting texts into clusters using the sentiment scores patterns throughout each text.

2. Creating Visualization of the sentiment score ‘story’ for each cluster on the texts belonging to those clusters.

The defining parameter of this process is the number of clusters. In order to get optimized results and avoid overfitting or underfitting issues, an optimal number of clusters will allow us to accurately rank texts according to the shape of the sentiment scores throughout a text.

## The Best Number of Topics k Algorithm

The algorithm to find the best number of clusters or topics (k) is using Non-Negative Matrix Factorization (NMF) as our technique to separate texts in clusters.

To learn more about Non-Negative Matrix Factorization, read the TIPS Data reduction algorithms: Non-negative Matrix Factorization (NMF).

The basic concept of NMF is that it breaks down a matrix A of size mxn in two lower dimensions matrices W of size mxk and H of size kxn such that:

$$A = W H$$

where k is the number of topics.

To find the optimal k, the Best Topic Estimation script iteratively tests different values for k and computes the coefficient of dispersion and average number of empty clusters for each value of k.

The **dispersion coefficient** measures how stable the clusters are. The script reruns NMF on 50 random samples of 80% of the documents, records how often each pair of documents ends up in the same cluster (the consensus matrix C), and computes $\frac{1}{n^2} \sum_{i,j} 4 (c_{ij} - 0.5)^2$, where n is the number of documents. It ranges from 0 to 1: 1 means every pair of documents is always, or never, clustered together; look for the k where the curve levels off.

The **Average Number of Empty Topics** is computed using the number of topics left blank due to a k too large for our dataset.

## Outputs

Using the two coefficients described above, the script creates two scatterplots (dispersion coefficient vs topic number.png and avg. number of empty clusters over total.png) and one csv file (best_topic_estimation_stats.csv).

### Average Number of Blank Topics Plot

Below is the graph showing, for each value of k (the number of clusters), the average number of empty clusters as a share of k. The _x axis_ is the value of k (2 to 149) and the _y axis_ is that share, from 0 to 1.

![](media/TIPS_NLP_Shape_of_stories_Best_topic_estimation/empty_clusters.png)

#### Dispersion Coefficient Plot

Below is the graph showing the dispersion coefficient for each value of k (the number of clusters). The _x axis_ is the value of k and the _y axis_ is the dispersion coefficient (0 to 1).

![](media/TIPS_NLP_Shape_of_stories_Best_topic_estimation/dispersion.png)

#### csv File

Below is a short part of the table displaying the results from the Best Topic Estimation script.

| topic number | dispersion coefficient | avg. number of empty clusters over total |
|---|---|---|
| 2 | 0.362 | 0.050 |
| 3 | 0.487 | 0.053 |
| 4 | 0.613 | 0.055 |
| 5 | 0.583 | 0.176 |
| 6 | 0.727 | 0.127 |
| 7 | 0.805 | 0.180 |
| 8 | 0.746 | 0.287 |
| 9 | 0.812 | 0.311 |
| 10 | 0.853 | 0.338 |
| 11 | 0.814 | 0.404 |

The table contains 3 categories:

- The number of topics or clusters k

- The dispersion coefficient

- The Average number of Empty Clusters

## References

Burrows, J.F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” _Literary and Linguistic Computing_, Vol. 2, No. 2, pp. 61-70.

Franzosi, Roberto. 2004. _From Words to Numbers_. Cambridge, UK: Cambridge University Press.

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.

Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes”. _EPJ Data Science_, Vol. 5, No. 31, pp. 1-12.

Vonnegut, Kurt. [Shape of Stories (YouTube)](https://www.youtube.com/watch?v=oP3c1h8v2ZQ)

Vonnegut, Kurt. [Shape of Stories lecture (YouTube)](https://www.youtube.com/watch?v=GOGru_4z1Vc)

Vonnegut, Kurt. 2005. “Here is a Lesson in Creative Writing.” In: pp. 23-28, Kurt Vonnegut, _A Man Without a Country. Edited by Daniel Simon._ New York: Seven Stories Press.
