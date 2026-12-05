---
title: "Word embeddings with BERT"
---

## What are word embeddings?

Word embeddings are vector values corresponding to specific words. There are many different models that can construct these vector values (BERT models, Word2Vec, etc.). Words are converted into such vectors so that they can be plotted easily on XY or XYZ axes, and we can analyze words with close relations to one another in a semantic space.

## Differences between Word Embeddings using BERT and using Word2Vec

### Word2Vec

The biggest difference is that Word2Vec is a _context-independent_ model. This means that there is only one vector representation for a specific word. The context in which it is used is not considered. “Different senses of the word (if any) are combined into one vector” (Gupta, 2020).

### BERT

Contrary to Word2Vec, BERT models for word embeddings are _context-dependent_. Thus, we are able to get multiple vector representations for the same word, based on the context it has been used in.

Take the following example from Gupta (2020):

![](media/TIPS_NLP_BERT_word_embeddings/0002-00.png)

<mark>“The word</mark> _<mark>bank</mark>_ <mark>is being used in two different contexts — a) financial entity b) land along the river (geography). Word2Vec will generate the same single vector for the word</mark> _<mark>bank</mark>_ <mark>for both the sentences.</mark> <mark>Whereas BERT will generate two different vectors for the word</mark> _<mark>bank</mark>_ <mark>being used in two different contexts. One vector will be similar to words like money, cash etc. The other vector would be similar to vectors like beach, coast etc.”</mark>

## How the NLP Suite computes them

The NLP Suite reads every sentence of your corpus through the BERT model (sentence-transformers all-distilroberta-v1). Each time a word occurs, the model gives it a vector that depends on the sentence around it; a word the model splits into pieces (_un-believ-ably_) gets the average of its pieces. The suite then averages a word's vectors over all its occurrences, so you get **one vector per word, built from how your corpus uses it**. In a corpus about rivers, _bank_ lands near _shore_; in a corpus about loans, near _money_. Two corpora give different vectors for the same word, and the nearest neighbours tell you about the corpus, not only about English.

One vector per word still mixes the word's senses within the corpus. To separate the senses of a word (the river _bank_ from the money _bank_ in the same corpus), use Word Sense Induction (WSI), which keeps one vector per occurrence and groups them.

Before version 1.6.53, each word was given to the model on its own, without a sentence, so its vector was the same whatever the corpus.

## Results: HTML files

Word embeddings with BERT in the NLP Suite will create two **html files**. One will show words when you hover over a plot, the other will already display words on the graph.

### HTML visual

The resulting vectors for each word will be displayed in either two-dimensional or three-dimensional Cartesian space in an html file using t-SNE. When you hover over with the mouse on specific points, you can display words. Look carefully to see whether the spatial distribution of words suggests connections you had not thought about.

### What is t-SNE?

T-SNE is a machine learning algorithm for visualization based on nonlinear dimensionality reduction technique. The basic idea of t-SNE is to reduce dimensional space keeping relative pairwise distance between points, so points which were initially far from each other are also located far away, and close points are also converted to close ones. However, the t-SNE has a non-convex objective function, which is minimized using a gradient descent optimization with random initiation, so a different corpus or different settings can move the points a lot; the NLP Suite fixes the random seed, so running it again on the same corpus with the same settings draws the same map.

### The html files

The NLP Suite writes two html files for the plot, one with the words as points (NLP_Word2Vec_vector_ALL_words.html) and one with the words written out (NLP_Word2Vec_vector_ALL_words_words.html). Here they are for the five sample newspaper articles:

![](media/TIPS_NLP_BERT_word_embeddings/vectors_points.png)

![](media/TIPS_NLP_BERT_word_embeddings/vectors_words.png)

### Zooming in on the chart area

Unfortunately, these visual outputs look pretty messy. **Hard to tell which words come together**. Fortunately, there is an easy solution to that problem. With your mouse, just select an area of the chart you are interested in. It will zoom into the words in the selected area. Things start to look better (and the smaller the area you draw with your mouse and the easier it will be to read the words in the new selected chart area).

![](media/TIPS_NLP_BERT_word_embeddings/vectors_zoom1.png)

And you can repeat the same operation on the new chart to zoom in further. You can do that to your heart’s fill.

![](media/TIPS_NLP_BERT_word_embeddings/vectors_zoom2.png)

In the closer zoom, _work_, _job_ and _career_ sit together.

**_How do I get back to the original chart?_**

Click your browser’s Reload button to reload the page and display the original chart (or double-click the chart area).

### X-Y axes: What do they mean?

The distribution of words in the Cartesian plane, negative-positive axes does not mean anything in t-SNE. t-SNE only cares about the pairwise distance, so the X-Y axes of the plot do not have any specific meaning.

## References

Gupta, Lavanya. 2020. “Differences Between Word2Vec and BERT.” [medium.com](https://medium.com/swlh/differences-between-word2vec-and-bert-c08a3326b5d1)

Mikolov, Tomas, Kai Chen, Greg Corrado, and Jeffrey Dean. 2013. “Efficient Estimation of Word Representations in Vector Space.” _arXiv_. [arxiv.org/abs/1301.3781](https://arxiv.org/abs/1301.3781)

See also [Word2Vec](<TIPS_NLP_Word2Vec.pdf>).
