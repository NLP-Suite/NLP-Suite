---
title: "Topic modeling"
---

# Topic Modeling

## Topic Modeling

A topic-modeling tool takes a text corpus and looks for patterns in the use of words. For large amounts of text, topic modeling provides a quick way to get “the lay of the land”, to get a sense of what the corpus is all about. This “ **distant reading** ” of a corpus is not a substitute for “ **close reading** ”, but it is a good start, like statistics’ EDA (Exploratory Data Analysis).

Topic models are computer programs that extract topics from texts. A **topic** , for these computer programs, is a list of words that occur in statistically meaningful ways. A **text** can be anything: a novel, a university mission statement, a newspaper editorial, an email, a blog post, a book chapter, a journal article, a diary entry. This text is unstructured, i.e., it does not contain any computer-readable annotations (tags) that tell the computer the semantic meaning of the words in the text.

There are many different topic-modeling programs available; Mallet, written in Java, is one of the best known ones, albeit its development has now been abandoned by its developers, for a different approach. Gensim is a Python-based topic-modeling tool.

Topic Modeling and LDA are often cited together. But LDA is a special case of topic modeling created by David Blei et al. in 2002. Among the many topic modeling approaches, LDA is by far the most popular. The myriad variations of topic modeling have resulted in an alphabet soup of techniques and programs to implement them that might be confusing or overwhelming to the uninitiated; ignore them for now. They all work in much the same way. Both MALLET and Gensim use LDA.

Mallet also uses an implementation of Gibbs sampling, a statistical technique meant to quickly construct a sample distribution, to create its topic models.

Your Corpus

You want to put everything you wish to topic model into a single folder. This folder needs NOT be inside the Mallet directory (e.g., c:\mallet\mydata). But, wherever you put it, the full directory path of your corpus data should **NOT contain any blanks** or Mallet will bomb.

Your texts should be in **.txt format** (that is, you create them with Notepad, or in Word choose Save As -> MS Dos text).

What should your text files contain? It all depends upon the kind of analyses you want to carry out. Do you want to explore topics at a paragraph by paragraph level? Then each txt file should contain one paragraph. Things like page numbers or other identifiers can be indicated in the name you give the file, e.g., pg32_paragraph1.txt. If you are working with a diary, each text file might be a single entry, e.g., april_25_1887.txt. **Note that when naming folders or files, do not leave spaces in the name. Instead use underscores to represent spaces** . If the texts that you are interested in are on the web, you might be able to automate this process.

Chronologically-ordered Corpus

With a corpus of text files arranged in chronological order (e.g., 1.txt is earlier than 2.txt), then you can graph this output in your spreadsheet program, and begin to see changes over time (see Robert Nelson _Mining the Dispatch_ , http://dsl.richmond.edu/dispatch/).

![](media/TIPS_NLP_Topic_modeling/0002-07.png)

## Software Options

R

R provides a topic-modeling algorithm (Structural Topic Modeling) that takes advantage of a date embedded in the filename as metadata (e.g., The New York imes_8-9-1999) to construct dynamic topics that may change overtime. Structural Topic Modeling.

Stanford Topic Modeling Toolbox

The Stanford Topic Modeling Toolbox (TMT) (https://nlp.stanford.edu/software/tmt/tmt-0.4/) brings topic modeling tools to social scientists and others who wish to perform analysis on datasets that have a substantial textual component. The toolbox features that ability to:

![](media/TIPS_NLP_Topic_modeling/0003-03.png)

- Import and manipulate text from cells in Excel and other spreadsheets.

- Train topic models (LDA, Labeled LDA, and PLDA _new_ ) to create summaries of the text.

- Select parameters (such as the number of topics) via a data-driven process.

- Generate rich Excel-compatible outputs for tracking word usage across topics, time, and other groupings of data.

**Like Mallet, “TMT was written during 2009-10 in what is now a very old version of Scala, using a linear algebra library that is also no longer developed or maintained.”**

Gensim

Gensim is a Python-based topic-modeling LDA algorithm (https://www.machinelearningplus.com/nlp/topic-modeling-gensim-python/). Gensim will display dynamic topic results as an html file. Since it is not easy to install Gensim, we created a Python algorithm for you.

![](media/TIPS_NLP_Topic_modeling/0004-00.png)

Mallet

For an easy tutorial on Mallet, see the online document by Shawn Graham, Scott Weingart, and Ian Milligan http://programminghistorian.org/lessons/topic-modeling-and-mallet from which some of this documentation was taken.

## Mallet

Mallet Installation

The PC-ACE setup comes with Mallet. It will be automatically setup for you. But, Mallet can be downloaded from <http://mallet.cs.umass.edu/download.php.>

**Wherever you install Mallet, remember that Mallet will bomb if the full installation file path contains blanks. Thus, C:\Program files\Mallet will cause Mallet to fail. But not C:\Mallet_Installation\Mallet.**

**The same is true for the directory where the TXT corpus files are stored. You do not need to have these files under the Mallet subdirectory. But wherever you store your TXT files, do not leave any blanks in the full directory path of your corpus files. Thus, C:\My Text Corpus\ will cause Mallet to fail. But not C:\MyTextCorpus\ or C:\My_Text_Corpus\**

**MALLET installation also requires modifying an environment variable (essentially, setting up a short-cut so that your computer always knows where to find the MALLET program) and working with the command line (i.e., by typing in commands manually, rather than clicking on icons or menus). From PC-ACE, these line commands are carried out automatically by the Mallet routine.**

**To modify environment variable, goto Start and enter environment in the search bar.**

![](media/TIPS_NLP_Topic_modeling/0005-00.png)

## Click on the first entry and click on NEW.

![](media/TIPS_NLP_Topic_modeling/0005-02.png)

**Enter MALLET_HOME under Variable name and the full Mallet installation directory path (e.g., C:\Installation_path\Mallet) under Variable value. Then click OK. And OK again in the previous form.**

![](media/TIPS_NLP_Topic_modeling/0005-04.png)

## Mallet Options

You can specify a number of different options in Mallet. PC-ACE, by and large, will run Mallet with default options. To set non-default options, please run Mallet from the command promt, setting the options you want.

Number of Topics

How do you know the number of topics to search for? Is there a natural number of topics? What we have found is that one has to run the train-topics with varying numbers of topics to see how the composition file breaks down. If we end up with the majority of our original texts all in a very limited number of topics, then we take that as a signal that we need to increase the number of topics; the settings were too coarse. There are computational ways of searching for this, including using MALLETs hlda command, but for the reader of this tutorial, it is probably just quicker to cycle through a number of iterations (but for more see Griffiths, T. L., & Steyvers, M. (2004). “Finding scientific topics”. _Proceedings of the National Academy of Science_ , 101, 52285235).

Optimize Topics Interval

In general, including **–optimize-interval** leads to better identification of topics.

hlda Parameter

The hlda parameter may help you identify the “best” number of topics in your corpus.

Dirichlet Parameter for the Topic

What Mallet Output Looks Like

**It is important to note that MALLET includes an element of randomness, so the keyword lists will look different every time the program is run, even if on the same dataset.**

Keys File

Using the sample-data EN in Mallet, this is what the keys file output looks like.

![](media/TIPS_NLP_Topic_modeling/0007-00.png)

- Column 1: contains the topic number, as many as specified in the parameter “Number of Topics” (topic 0, 1, 2, …);

Column 2: gives an indication of the weight of that topic across all the documents analyzed; it is the Dirichlet parameter for the topic; if this parameter is not specified, the values in the second columns will all be the same; Column 3: The list of words in column 3 are key words that belong to each topic, one topic per line.

## Composition File

The composition file has as many lines as documents imported (one document per line) and several columns, column 1, document number, column 2, document name and directory path, column 3, the topic number corresponding to the number in column 1 in the keys file followed by a column of numbers with the proportion of words in the document corresponding to that topic. Pairs of columns follow on each row for each computed topic: topic, proportion, topic, proportion, topic, proportion, topic, proportion, …

![](media/TIPS_NLP_Topic_modeling/0007-05.png)

Document # 0 (the first document loaded into MALLET), elizabeth_needham.txt has topic 5 as its principal topic, with 22.7%; topic 7 with 16.7%, topic 6 at 14.5% and so on in decreasing weight; equipartition_theorem.txt (document # 1) and zinta.txt (document # 11) also have topic 5 as their largest topic, at 26.4% and 23% respectively. The topic model suggests a connection between these three documents that you might not at first have suspected.
