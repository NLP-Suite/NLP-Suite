---
title: "Word clouds"
---

A word cloud draws the words of a text in sizes proportional to how often they occur: the more frequent the word, the bigger. It is the quickest picture of what a text talks about, and the least exact. It has no order and no context, it cannot tell *good* from *not good*, and the eye reads size loosely, so two words of similar frequency can look very different (Viégas and Wattenberg 2008; Harris 2011). Use a cloud to start a question about a corpus, then answer it with counts: n-grams, word searches, the CoNLL table.

# The four services

The **Word clouds** window offers four ways to draw a cloud, in its **Word cloud service** menu.

- **Python WordCloud** (the default) draws the cloud on your computer with Andreas Mueller's WordCloud package, with no internet needed. It reads a txt file, a folder of txt files, or a csv file, and it has every option below.
- **TagCrowd**, **WordArt** and **Wordclouds** are free websites. The window opens them in your browser; you paste the text or upload a file there and set the options on the site. They need an internet connection, and they read one text at a time: for a whole corpus, merge its files first with the **File merger** (see [File merger](<TIPS_NLP_File merger.pdf>)).

Here is an article from the *Atlanta Constitution* of February 9, 1888, about the lynching of a prisoner taken from the jail in Hinesville, Georgia, as TagCrowd draws it:

![](media/TIPS_NLP_Wordclouds_Visualizing_word_clouds/01-0001-10.png)

TagCrowd can lemmatize, so that *worked*, *works* and *working* count as one word, exclude a list of words you paste in, and show each word's count beside it:

![](media/TIPS_NLP_Wordclouds_Visualizing_word_clouds/02-0001-05.png)

# The options of Python WordCloud

**Which words.** **Max no. of words** (100 by default) caps the cloud; raise it if words you expect are missing. Four boxes, all ticked by default, clean the words first: **Stopwords** leaves out words such as *the*, *of* and *and* (see [Stopwords](<TIPS_NLP_Stopwords.pdf>)); **Lemmas** counts the forms of a word together; **Punctuation** leaves out punctuation; **Lowercase** stops a word from counting twice because it opens a sentence. Stanza does the lemmatizing, which on a large corpus takes a while. These four apply to txt files only, not to a csv file.

**Words together.** **Collocations** keeps common pairs together (*South Carolina*, *White House*), at the cost of some words appearing twice, once alone and once in a pair. **Different colors by POS tags** colors words by part of speech: nouns red, verbs blue, adjectives green, adverbs grey.

**Layout.** Give the cloud a **Title** (otherwise it is named after the input) and a **Font**. **Horizontal** sets every word horizontally, which is easier to read but fits fewer words.

**A shape.** **Select png image** draws the cloud inside a picture, which must have a white background; **Prepare image (remove.bg)** opens a website that whitens a picture's background for you. **Image contour only** uses the picture's outline rather than the whole picture. WordArt and Wordclouds draw shapes too; here is the same article in WordArt, as a heart and as a stop sign:

![](media/TIPS_NLP_Wordclouds_Visualizing_word_clouds/01-0003-02.png)

![](media/TIPS_NLP_Wordclouds_Visualizing_word_clouds/01-0004-00.png)

# Clouds from a csv file

Any csv file a tool writes can become a cloud: choose it as the input. A **CoNLL table** (see [Stanford CoreNLP CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>)) is drawn at once, with words colored by part of speech. For another csv, choose the column to draw. Tick **Different colors for different columns (csv file as INPUT)** to give each column its own color: in a file of subjects, verbs and objects, for instance, choose each column under **csv field**, click **Pick color…**, and the cloud shows subjects in one color and objects in another. **Reset** clears the columns and colors.

# What the window writes

Python WordCloud writes the cloud as a png image in your output folder, one cloud for the whole input. For a folder of txt files, untick **Do not produce intermediate word cloud files when processing all txt files in a directory** to get a cloud for each file as well; on a large corpus that is many files.

**Open another tool** opens **Statistics for csv files**, **Data visualization** or **Parsers & annotators** (to make the CoNLL table a cloud can color). For other ways to chart words and their frequencies, see [Charts](<TIPS_NLP_Charts.pdf>).

# References

- Harris, Jacob. 2011. “[Word Clouds Considered Harmful](https://www.niemanlab.org/2011/10/word-clouds-considered-harmful/).” *Nieman Lab*, October 13.
- Mueller, Andreas. “[WordCloud for Python](https://amueller.github.io/word_cloud/).”
- Viégas, Fernanda B. and Martin Wattenberg. 2008. “Tag Clouds and the Case for Vernacular Visualization.” *Interactions* 15 (4): 49–52.
