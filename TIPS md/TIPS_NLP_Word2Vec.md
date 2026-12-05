---
title: "Word2Vec"
---

# What is Word2Vec?

Word2Vec is one of the word embedding techniques in the Natural Language Processing. It was developed at Google by Tomas Mikolov and his team [Mikolov et al., 2013]. Word2Vec is a shallow, two-layer neural network applied to text by vectorizing its words. The input of Word2Vec is a text corpus [**must be in the English language**] and the output is a set of vectors, typically of several hundred dimensions.

Word2Vec turns text into a numerical form, the vectors of similar words clustered together in vector space. The vectors used to represent words are called **neural word embeddings**. So, a neural word embedding represents a word with numbers. By vectorizing words, Word2Vec makes natural language computer-readable; on vectors we can perform powerful mathematical operations in order to detect similarities among words mathematically, **without human intervention**. Word vectors will place similar words close to each other in space. Thus, the words cat, dog, and chicken would most likely cluster in one corner, while car, road, and toll cluster in another.

Similar things and ideas are shown to be “close.” Their relative meanings have been translated to measurable distances. Qualities become quantities, and algorithms can do their work. But similarity is just the basis of many associations that Word2Vec can learn. For example, it can gauge relations between words of one language, and map them to another.

Given enough data, usage, and contexts, Word2Vec can make highly accurate guesses about a word’s meaning based on past occurrences. Those guesses can be used to establish a word’s association with other words (e.g., “man” is to “boy” and “woman” is to “girl”), or cluster documents and classify them by topic. Those clusters can form the basis of search, sentiment analysis, and recommendations in such diverse fields as scientific research, legal discovery, e-commerce, and customer relationship management.

# How many documents/words do I need?

The NLP Suite Gensim Word2Vec works with either a single file or a set of documents. **The results are better though when your corpus size is large.** There is no rule of thumb for the vocabulary size, but, in general, more words lead to better results.

However, it is possible to squeeze useful results out of smaller datasets with smaller vector dimensionality and more training epochs. Take a look at this.

[stackoverflow.com](https://stackoverflow.com/questions/66267818/minimum-number-of-words-in-the-vocabulary-for-word2vec-models)

# Two model architectures

![](media/TIPS_NLP_Word2Vec/0002-07.png)

There are two architectures of training Word2Vec:  CBOW (Continuous Bag-of-Words) and Skip-gram. Both are to learn the underlying word representation of each word by using neural networks. In the CBOW model, the continuous distributed representations of context (or surrounding words) are combined to predict the target word. While in the Skip-gram model, instead of predicting the target word based on the context, the word is used to predict the context (a certain range before and after). Generally, the CBOW is much faster and slightly better accuracy for the frequent words. However, the Skip-gram produces more accurate results on large datasets, and it also works well with a small amount of the training data, represents well even rare words or phrases.

# Parameters

There are dozens of parameters that can be used to train Word2Vec; the NLP Suite allows the user to set up the following four parameters: the training model architecture (Skip-Gram, the default, or CBOW; see above), vector size, window size, and minimum count.

## Vector size

The dimensionality of the resulting word vectors; if you have a large corpus (> few billion tokens) you can go up to 300 dimensions. Generally, word vectors with more dimensions give better result. Word2Vec guidance is vague of this. The standard Word2Vec model pre-trained with Google News has 300 dimensions, and therefore, usually use 200 or fewer under the rationale that our corpus and vocabulary are much smaller than Google News (default: 100).

## Window size

Maximum distance between the current and predicted word within a sentence; in other words, how many words come before and after your given word. This distance varies depending on what you are interested in (between 2-10 in general). Larger windows tend to capture more topic/domain information – what other words are used in related discussions. However, smaller windows tend to capture more about the word itself – what other words are functionally similar. Therefore, if you are more interested in semantic meaning, smaller window sizes work better (default: 5).

## Minimum count

Ignores all words with total frequency lower than this; if all the frequencies of each word are lower than this, an error is raised; cannot train the model. Therefore, when dealing with single text file with low frequency of words, you should set this very low (default: 5).

# Results: csv and HTML files

Word2Vec in the NLP Suite will create a **csv file** of word vectors and an **html file** of the plot, plus csv files of word distances when Compute word distances (the default) is ticked. The csv file (…Word2Vec_vector_ALL_words.csv) contains 7 columns: a word found in the corpus (column 1), the lemmatized word (column 2, only with Lemmatize ticked), the resulting vector for the word (column 3), the sentence ID of the word (column 4), the sentence where the word appears (column 5), the document ID of the word (column 6), and the document where the word appears (column 7). The resulting vector of each word is multi-dimensional, so the NLP Suite will reduce them in order to represent them in a dimensional space. You can use your own dimension reduction method, and then represent them in 2D or 3D graph.

# HTML visual

The resulting vectors for each word will be displayed in a two-dimensional (2D, the default) or three-dimensional (3D) space in an html file. When you hover over with the mouse on specific points, you can display the words closer together. Look carefully to see whether the spatial distribution of words suggests connections you had not thought about.

# Visualization method: t-SNE

With “Plot word vectors” selected (the default), the NLP Suite reduces the word vectors with t-SNE and plots them in 2D or 3D; “Do not plot word vectors” skips the plot.

## What is t-SNE?

T-SNE is a machine learning algorithm for visualization based on nonlinear dimensionality reduction technique. The basic idea of t-SNE is to reduce dimensional space keeping relative pairwise distance between points, so points which were initially far from each other are also located far away, and close points are also converted to close ones. However, the t-SNE has a non-convex objective function, which is minimized using a gradient descent optimization with random initiation, so different runs produce slightly different results.

# Plot word vectors

“Plot word vectors” literally plots all the words in your corpus in order to see the whole picture. It is very helpful to get some sense of what keywords to enter for the word distances (see below). **Which words come together in the semantic space?**

The plot for the five sample newspaper articles (Gensim):

![](media/TIPS_NLP_Word2Vec/vectors_all.png)

# Keywords and word distances

With Compute word distances ticked, the NLP Suite lists the closest words, by cosine similarity and Euclidean distance, for the Keywords you enter. The format of your keywords should be comma-separated keywords: keyword1, keyword2, keyword3, …, and so on. **The keywords must be in your corpus**, because the Word2Vec model is trained based on your corpus.

# Zooming in into the chart area

Unfortunately, these visual outputs look pretty messy. **Hard to tell which words come together**. Fortunately, there is an easy solution to that problem. With your mouse, just select an area of the chart you are interested in. It will zoom into the words in the selected area. Things start to look better (and the smaller the area you draw with your mouse, the easier it will be to read the words in the new selected chart area).

![](media/TIPS_NLP_Word2Vec/vectors_zoom1.png)

And you can repeat the same operation on the new chart to zoom in further. You can do that to your heart’s fill.

![](media/TIPS_NLP_Word2Vec/vectors_zoom2.png)

# How do I get back to the original chart?

Click your browser’s Reload button to reload the page and display the original chart (or double-click the chart area).

# X-Y axes: What do they mean?

The distribution of words in the Cartesian plane, negative-positive axes does not mean anything in T-SNE. T-SNE only cares about the pairwise distance, so the X-Y axes of the plot don't have any specific meaning.

# References

- Mikolov, Tomas, Kai Chen, Greg Corrado, Jeffrey Dean. 2013. _Efficient Estimation of Word Representations in Vector Space_. CoRR. abs/1301.3781

- Gensim API Reference: Word2Vec embeddings, [radimrehurek.com/…/word2vec.html](https://radimrehurek.com/gensim/models/word2vec.html)
