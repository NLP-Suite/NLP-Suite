---
title: "Data reduction: HC, NMF and SVD"
---

**Shape of stories** turns each story into a curve of sentiment from beginning to end, then looks for the few shapes that most of the curves follow: Vonnegut's “Man in Hole”, “Cinderella” and the rest (Vonnegut 2005; Reagan et al. 2016). Finding those shapes is a problem of data reduction: many curves, a few patterns. The window offers three ways to do it, under **Data reduction**: **Hierarchical clustering (HC)**, **Non-negative matrix factorization (NMF)** and **Singular value decomposition (SVD)**. For the window itself, see [Shape of stories](<TIPS_NLP_Shape of stories.pdf>).

# From sentences to curves

The sentiment scores come from the **Algorithm** chosen in the window, sentence by sentence (see [Sentiment analysis](<TIPS_NLP_Sentiment analysis.pdf>), and [Sentiment analysis with BERT](<TIPS_NLP_BERT Sentiment Analysis.pdf>) for what a BERT score measures). When it runs, three windows ask for the settings, each starting at a value the Suite recommends for your corpus:

- **Window size**: how many sentences are averaged into one point of the curve. Smaller windows keep more detail and more noise; larger ones smooth the curve and take longer.
- **Sentiment vector size**: how many points each story's curve is reduced to, so that stories of different lengths can be compared point by point. Too many points and the patterns found fit the noise.
- **Number of clusters**: how many shapes to look for. Too few and the shapes are vague; too many and each is a story or two. **Best topic estimation** compares several numbers for you (see [Shape of stories: choosing the number of topics](<TIPS_NLP_Shape of stories_Best topic estimation.pdf>)).

The horizontal axis of every chart is that vector: position in the story, from beginning to end, not sentence number or time.

# Hierarchical clustering (HC)

Starts with each story as its own cluster and joins, again and again, the two clusters whose curves are most alike, until one is left. The record of the joins is a tree, the **dendrogram**: stories joined low down are alike, stories joined only near the top are not. Cutting the tree at the chosen number of clusters gives the groups. The ten sample texts of the Suite, scored with Stanza:

![](media/TIPS_NLP_Data_reduction_algorithms/02-dendrogram.png)

For each cluster, a chart draws each story's curve in blue and the cluster's mean in red, and a second chart gives each story a panel of its own, for a closer reading:

![](media/TIPS_NLP_Data_reduction_algorithms/02-hc_cluster_1.png)

A dendrogram of hundreds of stories cannot be read; use the cluster charts.

# Non-negative matrix factorization (NMF)

Writes each story's curve as a weighted sum of a few typical curves, with no negative numbers anywhere: the typical curves are the shapes, and the weights say how much of each shape is in a story (Lee and Seung 1999). Each story goes to the cluster of the shape it has most of. Because nothing is subtracted, the shapes look like story curves themselves, which makes them easy to read; but the scores must be shifted to be positive first, so the level of a shape says less than its rise and fall.

![](media/TIPS_NLP_Data_reduction_algorithms/03-nmf_cluster_2.png)

# Singular value decomposition (SVD)

Finds the curves that account for the most variation among the stories, in order: the first is the single shape that best describes the corpus, the second the next best, independent of the first (Reagan et al. 2016 used it to find their six shapes). A story can follow a shape or its mirror image, so each shape comes in two: **SVD_Positive** and **SVD_Negative**, rise-then-fall and fall-then-rise. The two charts of a cluster are mirror images by construction.

![](media/TIPS_NLP_Data_reduction_algorithms/04-svd_positive_1.png)

# What it writes

In a subfolder per method (HC_cluster, NMF_cluster, SVD), the charts above, one per cluster, and a csv file of which story is in which cluster, with links to each story and to its sentiment scores (`Hierarchical Clustering Documents.csv`, `NMF_Documents.csv`, `SVD_Positive_Documents.csv` and `SVD_Negative_Documents.csv`). On the ten sample texts, HC puts *The Three Little Pigs*, Murphy's story and the review of *Barkskins* together, and Bunin's story with the review of *A Spool of Blue Thread*.

The three methods group the same stories differently, and none is right by definition: a short corpus of mixed genres has no common shapes to find. Read the stories of a cluster before naming its shape, and trust a shape that the methods agree on.

# References

- Burrows, John F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” *Literary and Linguistic Computing* 2 (2): 61–70.
- Franzosi, Roberto. 2010. *Quantitative Narrative Analysis*. Thousand Oaks, CA: Sage.
- Lee, Daniel D. and H. Sebastian Seung. 1999. “Learning the Parts of Objects by Non-Negative Matrix Factorization.” *Nature* 401: 788–791.
- Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes.” *EPJ Data Science* 5: 31.
- Vonnegut, Kurt. 2005. “Here Is a Lesson in Creative Writing.” In *A Man Without a Country*, edited by Daniel Simon, 23–28. New York: Seven Stories Press. See also his [lecture on the shapes of stories](https://www.youtube.com/watch?v=oP3c1h8v2ZQ).
