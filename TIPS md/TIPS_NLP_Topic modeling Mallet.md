---
title: "Topic modeling with MALLET"
---

# Topic Modeling: Mallet

## What is Mallet

Mallet is a Java-based topic-modeling LDA (Latent Dirichlet Allocation) algorithm that aims to provide a simple way to analyze large volumes of unlabeled text ([mallet.cs.umass.edu/topics.php](http://mallet.cs.umass.edu/topics.php)). Different from other topic modeling tools like Gensim, Mallet uses an implementation of Gibbs sampling, a statistical technique meant to quickly construct a sample distribution, to create its topic models.

## _Installing Mallet_

Read carefully the Mallet installation TIPS file. You do not need to set the MALLET_HOME environment variable: the NLP Suite sets it each time it runs MALLET.

## _File path with blanks_

Wherever you install Mallet, remember that Mallet will bomb if the full installation file path contains blanks. Thus, C:\Program files\Mallet will cause Mallet to fail. But not C:\Mallet_Installation\Mallet.

The same is true for the directory where the TXT corpus files are stored. You do not need to have these files under the Mallet subdirectory. But wherever you store your TXT files, do not leave any blanks in the full directory path of your corpus files. Thus, C:\My Text Corpus\ will cause Mallet to fail. But not C:\MyTextCorpus\ or C:\My_Text_Corpus\

## _Installing JAVA_

Mallet also requires Java. The NLP Suite downloaded as a zip (Windows or Mac) includes Java and runs MALLET with it; only when running from source code do you need to install Java (read the Java installation TIPS file).

## Topic modeling and LDA

A topic-modeling tool takes a text corpus and looks for patterns in the use of words. For large amounts of text, topic modeling provides a quick way to get “the lay of the land”, to get a sense of what the corpus is all about. This “distant reading” of a corpus is not a substitute for “close reading”, but it is a good start, like statistics’ EDA (Exploratory Data Analysis).

Topic models are computer programs that extract topics from texts. A topic, for these computer programs, is a list of words that occur in statistically meaningful ways. A text can be anything: a novel, a university mission statement, a newspaper editorial, an email, a blog post, a book chapter, a journal article, a diary entry. This text is unstructured, i.e., it does not contain any computer-readable annotations (tags) that tell the computer the semantic meaning of the words in the text.

Topic Modeling and LDA are often cited together. But LDA is a special case of topic modeling created by Blei et al. (2002). Among the many topic modeling approaches, LDA is by far the most popular. The myriad variations of topic modeling have resulted in an alphabet soup of techniques and programs to implement them that might be confusing or overwhelming to the uninitiated; ignore them for now. They all work in much the same way.

## Number of Topics

How do you know the number of topics to use? Is there a natural number of topics? What we have found is that one has to run the train-topics with varying numbers of topics to see how the composition file breaks down. If we end up with the majority of our original texts all in a very limited number of topics, then we take that as a signal that we need to increase the number of topics; the settings were too coarse. (For more see Griffiths and Steyvers 2004).

## What Mallet Output Looks Like

**It is important to note that MALLET includes an element of randomness, so the keyword lists will look different every time the program is run, even if on the same dataset.**

## _Keys File (NLP-MALLET_Output_Keys.csv) and its chart_

With the five sample newspaper articles and 5 topics, this is what the keys file looks like (the first 12 keywords of each topic):

| Topic # | Weight | Keywords |
|---|---|---|
| 0 | 0.00361 | chef tess it's danler back york book restaurant kitchen young waiters written … |
| 1 | 0.00345 | forest barkskins proulx duke duquet forests good micmac sel trees wife line … |
| 2 | 0.00328 | rowling robin strike career evil it's book robin's galbraith harry cedric death … |
| 3 | 0.00489 | rick finder money career father's fixer number relieved found author suspicion finder's … |
| 4 | 0.00329 | family abby denny red house tyler children son place it's he's i'm … |

- Column 1: contains the topic number, as many as specified in the parameter “Number of Topics” (topic 0, 1, 2, …);

- Column 2: gives an indication of the weight of that topic across all the documents analyzed; it is the Dirichlet parameter for the topic;

- Column 3: the key words that belong to each topic, one topic per line.

The NLP Suite also draws a bar chart of the topic weights (Excel or Plotly, as selected in the GUI).

![](media/TIPS_NLP_Topic_modeling_Mallet/topic_weights.png)

## _Composition File (NLP-MALLET_Output_Composition.csv)_

The composition file has as many lines as documents imported (one document per line): column 1, Document ID; column 2, Document (name and directory path); then one column per topic (Topic #0 Weight in Document, Topic #1 Weight in Document, …), each giving the proportion of words in the document attributed to that topic (the topic number corresponds to column 1 of the keys file).

| Document ID | Document | Topic #0 | Topic #1 | Topic #2 | Topic #3 | Topic #4 |
|---|---|---|---|---|---|---|
| 0 | A Spool of Blue Thread.txt | 0.001% | 0.001% | 0.001% | 0.001% | 99.997% |
| 1 | Sweetbitter.txt | 99.998% | 0.001% | 0.001% | 0.001% | 0.001% |
| 2 | The Fixer.txt | 0.001% | 0.001% | 0.001% | 99.995% | 0.001% |
| 3 | Career of Evil.txt | 0.001% | 0.001% | 99.997% | 0.001% | 0.001% |
| 4 | Barkskins.txt | 0.001% | 99.997% | 0.001% | 0.001% | 0.001% |

With five reviews and five topics, each review takes almost all of its words from one topic of its own: _A Spool of Blue Thread_ (document # 0) from topic 4 (family abby denny red …); _Sweetbitter_ (document # 1) from topic 0 (chef tess it's danler …); _The Fixer_ (document # 2) from topic 3 (rick finder money career …); _Career of Evil_ (document # 3) from topic 2 (rowling robin strike career …); _Barkskins_ (document # 4) from topic 1 (forest barkskins proulx duke …). On a corpus this small, LDA mostly rediscovers the documents; on a larger corpus, documents share topics in varying proportions, and the composition file shows which documents a topic connects.

## Gensim vs. Mallet

The Python package Gensim has an LDA topic modeling implementation available in the NLP Suite. Gensim has excellent visualization of topics. The Mallet LDA algorithm, however, typically gives a better quality of topics; Mallet is also faster. Mallet has no visualization options of its own; the NLP Suite charts the topic weights, draws a heatmap of the topics by document, and shows the MALLET topics in the same pyLDAvis view as Gensim (NLP-MALLET_topics_pyLDAvis.html).

## References

- Blei, David M., Andrew Y. Ng, and Michael I. Jordan. 2002. “Latent Dirichlet Allocation.” _Advances in Neural Information Processing Systems_, 14.

- Griffiths, T. L. and M. Steyvers. 2004. “Finding scientific topics”. _Proceedings of the National Academy of Science_, 101, 5228-5235.

- Sievert, Carson and Kenneth Shirley. 2014. “LDAvis: A Method for Visualizing and Interpreting Topics.” Pp. 63–70 in Proceedings of the Workshop on Interactive Language Learning, Visualization, and Interfaces. Baltimore, Maryland, USA: Association for Computational Linguistics.

See also [Installing MALLET](<TIPS_NLP_Topic modeling Mallet installation.pdf>) and [Topic modeling with Gensim](<TIPS_NLP_Topic modeling Gensim.pdf>).
