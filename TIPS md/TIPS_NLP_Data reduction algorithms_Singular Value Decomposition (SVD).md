---
title: "Data reduction: singular value decomposition (SVD)"
---

# Singular Value Decomposition (SVD)

## What is Singular Value Decomposition?

The Singular Value Decomposition (SVD) of a matrix is a factorization of that matrix into three matrices. It has some interesting algebraic properties and conveys important geometrical and theoretical insights about linear transformations.

The SVD of the m × n matrix A is given by the formula:

$$A = U \Sigma V^T$$

where:

- U: m × m orthogonal matrix

- Σ: m × n diagonal matrix with nonnegative real entries on the diagonal.

- Vᵀ: n × n orthogonal matrix

![](media/TIPS_NLP_Data_reduction_algorithms_Singular_Value_Decomposition_SVD/0001-10.png)

The goal of SVD is to reduce the dimension of your problem in order to get rid of any noise impacting your analysis. If A is a matrix representing some dataset, in our case the table of sentiment scores of each document (computed by default with BERT), and you provide a small integer k, then the singular value decomposition computes the rank k matrix Aₖ which best approximates A. And since now we’re comfortable identifying a data matrix with the subspace defined by the data, this is the same thing as finding the k-dimensional subspace of the sentiments scores in A which is the best approximation of the data. Here k would be the number of clusters.

## Output

### Positive & Negative Decomposition graphs

In the NLP Suite, the Singular Value decomposition is displayed by two plots per cluster (SVD_Positive_cluster_N.png and SVD_Negative_cluster_N.png) showing the Sentiment Score breakdown done by the decomposition. SVD has broken down sentiment scores into positive and negative sentiment scores for each cluster.

Here is a quick preview of the output of the Shape of Stories tool for a single cluster:

![](media/TIPS_NLP_Data_reduction_algorithms_Singular_Value_Decomposition_SVD/svd_positive_1.png)

![](media/TIPS_NLP_Data_reduction_algorithms_Singular_Value_Decomposition_SVD/svd_negative_1.png)

You will notice that unsurprisingly Negative and Positive decomposition seem to follow opposite symmetric path which is to be expected since they model opposite sentiments!

### csv

In addition to the 2 above graphs, you can use the csv file generated to find the content of each cluster in both the Positive and Negative Decompositions _SVD_Positive_Documents.csv_ and _SVD_Negative_Documents.csv_.

_SVD_Positive_Documents.csv_ for the ten sample texts:

| Cluster ID | Original File Name |
|---|---|
| Cluster 1 | Career of Evil_JK Rowling_Charles Finch_10-29-2015.txt |
| Cluster 1 | Professor Dumbass.txt |
| Cluster 1 | Sweetbitter_Stephanie Danler_Gabrielle Hamilton_05-24-2016.txt |
| Cluster 1 | The Fixer_Joseph Finder_Ken Tucker_06-10-2015.txt |
| Cluster 2 | The Three Little Pigs.txt |
| Cluster 3 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| Cluster 4 | Barkskins_Annie Proulx_William T Vollmann_06-17-2016.txt |
| Cluster 4 | Bunin - Gentle breath.txt |
| Cluster 4 | Faulkner - Dry September.txt |
| Cluster 4 | Murphy - Miracles thicker than fog.txt |

The csv file has three columns: Cluster ID, Sentiment Score File Name (the csv of the document’s sentiment scores) and Original File Name (the .txt document), both written as links to the files. You can use the csv file generated to find the content of each cluster (the file name and cluster number) for the SVD results.

## References

Burrows, J.F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” _Literary and Linguistic Computing_, Vol. 2, No. 2, pp. 61-70.

Franzosi, Roberto. 2004. _From Words to Numbers_. Cambridge, UK: Cambridge University Press.

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.

Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes”. _EPJ Data Science_, Vol. 5, No. 31, pp. 1-12.

Vonnegut, Kurt. [Shape of Stories (YouTube)](https://www.youtube.com/watch?v=oP3c1h8v2ZQ)

Vonnegut, Kurt. [Shape of Stories lecture (YouTube)](https://www.youtube.com/watch?v=GOGru_4z1Vc)

Vonnegut, Kurt. 2005. “Here is a Lesson in Creative Writing.” In: pp. 23-28, Kurt Vonnegut, _A Man Without a Country_. Edited by Daniel Simon. New York: Seven Stories Press.

Nakagome, S. (2019, February 10). _Linear Algebra 101 - part 9: Singular value decomposition (SVD)_. Medium. Retrieved April 17, 2022, from [medium.com](https://medium.com/sho-jp/linear-algebra101-part-9-singular-value-decomposition-svd-a6c53ed2319e)
