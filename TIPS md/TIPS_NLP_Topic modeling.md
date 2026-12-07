---
title: "Topic modeling"
---

# Topic Modeling

A topic-modeling tool takes a text corpus and looks for patterns in the use of words. For large amounts of text, topic modeling provides a quick way to get “the lay of the land”, to get a sense of what the corpus is all about. This “**distant reading**” of a corpus is not a substitute for “**close reading**”, but it is a good start, like statistics’ EDA (Exploratory Data Analysis).

Topic models are computer programs that extract topics from texts. A **topic**, for these computer programs, is a list of words that occur in statistically meaningful ways. A **text** can be anything: a novel, a university mission statement, a newspaper editorial, an email, a blog post, a book chapter, a journal article, a diary entry. This text is unstructured, i.e., it does not contain any computer-readable annotations (tags) that tell the computer the semantic meaning of the words in the text.

There are many different topic-modeling programs available; MALLET, written in Java, is one of the best known ones, albeit its development has now been abandoned by its developers, for a different approach. Gensim is a Python-based topic-modeling tool. BERTopic builds topics from BERT sentence embeddings rather than word counts; the NLP Suite offers all three (via BERTopic, via MALLET, via Gensim).

Topic Modeling and LDA are often cited together. But LDA is a special case of topic modeling created by David Blei et al. in 2002. Among the many topic modeling approaches, LDA is by far the most popular. The myriad variations of topic modeling have resulted in an alphabet soup of techniques and programs to implement them that might be confusing or overwhelming to the uninitiated; ignore them for now. They all work in much the same way. Both MALLET and Gensim use LDA.

MALLET also uses an implementation of Gibbs sampling, a statistical technique meant to quickly construct a sample distribution, to create its topic models.

## Your Corpus

You want to put everything you wish to topic model into a single folder. This folder needs **not** be inside the MALLET directory (e.g., c:\mallet\mydata). But, wherever you put it, the full directory path of your corpus data should **not contain any blanks** or MALLET will fail; the NLP Suite checks your input and output paths and warns you if they contain a space.

Your texts should be in **.txt format** (that is, you create them with Notepad, or in Word choose Save As → Plain Text).

What should your text files contain? It all depends upon the kind of analyses you want to carry out. Do you want to explore topics at a paragraph by paragraph level? Then each txt file should contain one paragraph. Things like page numbers or other identifiers can be indicated in the name you give the file, e.g., pg32_paragraph1.txt. If you are working with a diary, each text file might be a single entry, e.g., april_25_1887.txt. **Note that when naming folders or files, do not leave spaces in the name. Instead use underscores to represent spaces**. If the texts that you are interested in are on the web, you might be able to automate this process.

## Chronologically-ordered Corpus

With a corpus of text files arranged in chronological order (e.g., 1.txt is earlier than 2.txt), then you can graph this output in your spreadsheet program, and begin to see changes over time (see Robert Nelson _[Mining the Dispatch](http://dsl.richmond.edu/dispatch/)_).

![](media/TIPS_NLP_Topic_modeling/0002-07.png)

## Software Options

### R

R provides a topic-modeling algorithm (Structural Topic Modeling) that takes advantage of a date embedded in the filename as metadata (e.g., The New York Times_8-9-1999) to construct dynamic topics that may change over time.

### Stanford Topic Modeling Toolbox

The Stanford Topic Modeling Toolbox ([TMT](http://web.archive.org/web/20210308175018/https://nlp.stanford.edu/software/tmt/tmt-0.4/), archived) brings topic modeling tools to social scientists and others who wish to perform analysis on datasets that have a substantial textual component. The toolbox features the ability to:

![](media/TIPS_NLP_Topic_modeling/0003-03.png)

- Import and manipulate text from cells in Excel and other spreadsheets.

- Train topic models (LDA, Labeled LDA, and PLDA _new_) to create summaries of the text.

- Select parameters (such as the number of topics) via a data-driven process.

- Generate rich Excel-compatible outputs for tracking word usage across topics, time, and other groupings of data.

**“TMT was written during 2009-10 in what is now a very old version of Scala, using a linear algebra library that is also no longer developed or maintained.”**

### Gensim

Gensim is a Python-based topic-modeling LDA algorithm ([this Gensim tutorial](https://www.machinelearningplus.com/nlp/topic-modeling-gensim-python/)). Gensim will display dynamic topic results as an html file. Since it is not easy to install Gensim, we created a Python algorithm for you.

![](media/TIPS_NLP_Topic_modeling/ldavis.png)

### MALLET

For an easy tutorial on MALLET, see the online document by Shawn Graham, Scott Weingart, and Ian Milligan [Getting Started with Topic Modeling and MALLET](http://programminghistorian.org/lessons/topic-modeling-and-mallet) from which some of this documentation was taken.

### MALLET Installation

Download MALLET 2.0.8 from [the MALLET download page](http://mallet.cs.umass.edu/download.php) (not MALLET 2.1, which needs a full Java Development Kit; see [Installing MALLET](<TIPS_NLP_Topic modeling MALLET installation.pdf>)) and point the NLP Suite to its folder with Setup external software (e.g., MALLET).

**Wherever you install MALLET, remember that MALLET will bomb if the full installation file path contains blanks. Thus, `C:\Program files\Mallet` will cause MALLET to fail. But not `C:\Mallet_Installation\Mallet`.**

**The same is true for the directory where the txt corpus files are stored. You do not need to have these files under the MALLET subdirectory. But wherever you store your txt files, do not leave any blanks in the full directory path of your corpus files. Thus, `C:\My Text Corpus\` will cause MALLET to fail. But not `C:\MyTextCorpus\` or `C:\My_Text_Corpus\`.**

You do not need to set the MALLET_HOME environment variable or use the command line: the NLP Suite sets MALLET_HOME itself from the MALLET folder you selected in Setup.

## MALLET Options

You can specify a number of different options in MALLET. The NLP Suite runs MALLET with its default options (plus stopword removal and a fixed random seed), except for the two you can set in the GUI: Number of topics (default 20) and Optimize topic intervals (on by default). To set other options, run MALLET from the command prompt.

### Number of Topics

How do you know the number of topics to search for? Is there a natural number of topics? What we have found is that one has to run the train-topics with varying numbers of topics to see how the composition file breaks down. If we end up with the majority of our original texts all in a very limited number of topics, then we take that as a signal that we need to increase the number of topics; the settings were too coarse. There are computational ways of searching for this, including using MALLET’s hlda command, but for the reader of this tutorial, it is probably just quicker to cycle through a number of iterations (but for more see Griffiths, T. L., & Steyvers, M. (2004). “Finding scientific topics”. _Proceedings of the National Academy of Sciences_, 101, 5228–5235).

### Optimize Topics Interval

In general, including `--optimize-interval` leads to better identification of topics.

### hlda Parameter

The hlda parameter may help you identify the “best” number of topics in your corpus.

## What MALLET Output Looks Like

**MALLET’s sampler is random, but the NLP Suite starts it from a fixed seed, so the same corpus gives the same keyword lists on every run. Change the documents or the number of topics and the lists change.**

### Keys File

With the five sample newspaper articles and 5 topics, this is what the keys file looks like (the first 12 keywords of each topic):

| Topic # | Weight | Keywords |
|---|---|---|
| 0 | 0.00361 | chef tess it's danler back york book restaurant kitchen young waiters written … |
| 1 | 0.00345 | forest barkskins proulx duke duquet forests good micmac sel trees wife line … |
| 2 | 0.00328 | rowling robin strike career evil it's book robin's galbraith harry cedric death … |
| 3 | 0.00489 | rick finder money career father's fixer number relieved found author suspicion finder's … |
| 4 | 0.00329 | family abby denny red house tyler children son place it's he's i'm … |

- Column 1: the topic number, as many as specified in “Number of topics” (topic 0, 1, 2, …);

- Column 2: the weight of that topic across all the documents analyzed (the Dirichlet parameter for the topic); if this parameter is not specified, the values in the second column will all be the same;

- Column 3: the key words that belong to each topic, one topic per line.

### Composition File

The composition file has as many lines as documents imported (one document per line): column 1, Document ID; column 2, Document (name and directory path); then one column per topic (Topic #0 Weight in Document, Topic #1 Weight in Document, …), each giving the proportion of words in the document attributed to that topic (the topic number corresponds to column 1 of the keys file).

| Document ID | Document | Topic #0 | Topic #1 | Topic #2 | Topic #3 | Topic #4 |
|---|---|---|---|---|---|---|
| 0 | A Spool of Blue Thread.txt | 0.001% | 0.001% | 0.001% | 0.001% | 99.997% |
| 1 | Sweetbitter.txt | 99.998% | 0.001% | 0.001% | 0.001% | 0.001% |
| 2 | The Fixer.txt | 0.001% | 0.001% | 0.001% | 99.995% | 0.001% |
| 3 | Career of Evil.txt | 0.001% | 0.001% | 99.997% | 0.001% | 0.001% |
| 4 | Barkskins.txt | 0.001% | 99.997% | 0.001% | 0.001% | 0.001% |

With five reviews and five topics, each review takes almost all of its words from one topic of its own: _A Spool of Blue Thread_ (document # 0) from topic 4 (family abby denny red …); _Sweetbitter_ (document # 1) from topic 0 (chef tess it's danler …); _The Fixer_ (document # 2) from topic 3 (rick finder money career …); _Career of Evil_ (document # 3) from topic 2 (rowling robin strike career …); _Barkskins_ (document # 4) from topic 1 (forest barkskins proulx duke …). On a corpus this small, LDA mostly rediscovers the documents; on a larger corpus, documents share topics in varying proportions, and the composition file shows which documents a topic connects.
