---
title: "Word2Vec"
---

A word embedding gives each word a list of numbers, a vector, so that words used in similar ways get similar vectors. The idea is old: “you shall know a word by the company it keeps” (Firth 1957, 11). Word2Vec (Mikolov et al. 2013) made it practical, by training a small neural network to predict each word from its neighbors, or its neighbors from the word. Words that keep the same company end up close together: in a corpus of newspapers, *mob*, *crowd* and *posse* may sit together, apart from *jail*, *sheriff* and *prisoner*.

Distance between vectors becomes a measure of similarity in use, and that is what makes embeddings useful to a social scientist: which words does *your* corpus treat as alike? Embeddings learned from a corpus also carry its associations, prejudices included, which is a finding when the corpus is the object of study (Garg et al. 2018; Kozlowski, Taddy and Evans 2019).

# Two methods

The **Word embeddings (Word2Vec, BERT)** window offers two, in its **Method** menu.

- **Gensim Word2Vec** trains a new model on your corpus alone. Its vectors describe only how your corpus uses each word, which is the point; but it needs a lot of text. Below a few hundred thousand words its neighbors change from run to run; on a small corpus, lower **Minimum count** and **Vector size**, run it twice, and trust only the neighbors both runs share.
- **BERT** starts from a model of general English, trained on billions of words, and reads every sentence of your corpus with it: each word gets the average of its vectors in your sentences (see [BERT word embeddings](<TIPS_NLP_BERT word embeddings.pdf>)). It works on small corpora, and its neighbors mix your corpus's usage with the language's. The model is the **Embedding model** set in **Setup › Setup NLP package (parsers & annotators) and corpus language**; the default is English only, and BERT is greyed for another corpus language until you choose a multilingual model there.

Running both and comparing is itself a result: where Gensim's neighbors of a word differ from BERT's, your corpus uses the word differently from English at large.

# Settings for Gensim

- **Training model architecture**: **Skip-Gram** (the default) predicts the neighbors from the word, and does better with small corpora and rare words; **CBOW** (continuous bag of words) predicts the word from its neighbors, and is faster and better for frequent words (Mikolov et al. 2013).

  ![](media/TIPS_NLP_Word2Vec/0002-07.png)

- **Vector size** (100 by default): the number of dimensions. The models trained on billions of words use 300; for a corpus of a few million words, 100 or fewer.
- **Window size** (5): how many words before and after a word count as its company. Small windows (2 to 5) find words that can stand in for each other (*mob*, *crowd*); large ones (10 or more) find words of the same subject (*mob*, *lynching*, *rope*).
- **Minimum count** (5): words rarer than this are left out. On a small corpus lower it, or few words are left.

For both methods, **Remove stopwords & punctuation** and **Lemmatize** are ticked by default (see [Stopwords](<TIPS_NLP_Stopwords.pdf>)).

# Distances

Every run writes the **cosine similarity** between pairs of words: 1 for words used in the same way, near 0 for words unrelated. **Top words for distances** (200 by default) sets how many of the corpus's most frequent words are paired; more takes longer. With **Compute word distances** ticked (the default), the Euclidean distances are written too.

**Keywords** focuses the search: enter comma-separated words, case-sensitive, and the window lists the similarity of each to every other word, closest first. A keyword must be in your corpus (as a word or a lemma), or it is skipped. To look up other keywords later without training again, tick **Search the distances of an earlier run** and choose its `…_Cos_Similarity.csv` or `…_Euclidean_dist.csv` file with **Select distance file**.

Read the neighbors, not the numbers alone: a similarity of 0.6 means little by itself, but the ten words nearest *negro* in a Georgia newspaper corpus, against the ten nearest *white*, say a great deal.

# Plots

**Visualization** is **Do not plot word vectors** by default. **Plot word vectors**, in **2D** or **3D**, squeezes the vectors into two or three dimensions with t-SNE and draws them in an html page you can zoom by dragging a box over an area (double-click to go back). On a large corpus a plot can take hours, particularly with BERT.

![](media/TIPS_NLP_Word2Vec/vectors_zoom1.png)

A plot is a map of neighborhoods, not of distances: t-SNE keeps close words close, but the distance between clusters, and the axes, mean nothing, and another corpus or setting can move everything (van der Maaten and Hinton 2008; Wattenberg, Viégas and Johnson 2016). Use it to find words to look up, then check them with the cosine similarities.

# What the window writes

In your output folder: a csv file of every word's vector, with its sentence and document; the cosine similarities (and, with Compute word distances, the Euclidean distances) between the top words; the similarities of the keywords; and, with Plot word vectors, the html plots, one with the words as points and one with the words written out.

# References

- Firth, John R. 1957. “A Synopsis of Linguistic Theory, 1930–1955.” In *Studies in Linguistic Analysis*, 1–32. Oxford: Blackwell.
- Garg, Nikhil, Londa Schiebinger, Dan Jurafsky and James Zou. 2018. “Word Embeddings Quantify 100 Years of Gender and Ethnic Stereotypes.” *Proceedings of the National Academy of Sciences* 115 (16): E3635–E3644.
- Kozlowski, Austin C., Matt Taddy and James A. Evans. 2019. “The Geometry of Culture: Analyzing the Meanings of Class through Word Embeddings.” *American Sociological Review* 84 (5): 905–949.
- Maaten, Laurens van der and Geoffrey Hinton. 2008. “Visualizing Data Using t-SNE.” *Journal of Machine Learning Research* 9: 2579–2605.
- Mikolov, Tomas, Kai Chen, Greg Corrado and Jeffrey Dean. 2013. “Efficient Estimation of Word Representations in Vector Space.” arXiv:1301.3781.
- Řehůřek, Radim. “[Word2Vec Embeddings](https://radimrehurek.com/gensim/models/word2vec.html).” Gensim documentation.
- Wattenberg, Martin, Fernanda Viégas and Ian Johnson. 2016. “[How to Use t-SNE Effectively](https://distill.pub/2016/misread-tsne/).” *Distill*.
