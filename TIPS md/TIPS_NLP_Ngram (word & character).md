---
title: "N-grams (words and characters)"
---

An n-gram is a run of n consecutive words. In *The train arrived late because of a hailstorm*, the unigrams (1-grams) are the single words, *the*, *train*, *arrived*; the bigrams (2-grams) are *the train*, *train arrived*, *arrived late*; the trigrams (3-grams) are *the train arrived*, *train arrived late*. Counting n-grams across a corpus shows which words, and which phrases, the documents keep returning to.

The same counting can be done on letters (*th*, *he*, *tr* are character bigrams), which is how spelling checkers and language identifiers work. The NLP Suite counts word n-grams only.

# What n-grams tell you

Counted over time, n-grams trace a culture's vocabulary: Michel and colleagues (2011) called this *culturomics*, using the five million books behind the Google Ngram Viewer (see [Google Ngram Viewer](<TIPS_NLP_Ngram Google Ngram Viewer.pdf>)). Counted by author, they mark style, since writers lean on their own habitual phrases (see [Style analysis](<TIPS_NLP_Style analysis.pdf>)). In your own corpus, the most frequent bigrams and trigrams are often the quickest way to its set phrases: *law and order*, *the American people*, *broke into the jail*.

A count needs a reading. The commonest n-grams are mostly function words (*of the*, *in the*); the interesting ones are further down the list, or show up when you exclude stopwords.

# Computing n-grams

In the **N-grams & co-occurrences** window, tick **Compute N-grams**. **N-grams** sets the longest n-gram (3 by default, up to 6); the window computes every size from 1 up to it.

The **Options** menu changes what is counted:

- **Case insensitive** counts *It is* and *it is* together. Without it, each spelling is listed, with their sum.
- **Lemmatize** counts the forms of a word together (*was*, *is* and *being* as *be*), using Stanza.
- **Exclude punctuation**, **Exclude articles**, **Exclude determiners** and **Exclude all stopwords** (each marked *word N-grams only* in the menu) leave those words out before counting (see [Stopwords](<TIPS_NLP_Stopwords.pdf>)).
- **Normalize N-grams** adds each n-gram's share of its document, so that long and short documents can be compared.
- **By sentence index** records the sentence each n-gram occurs in, to see whether a phrase belongs to a document's opening, middle or end.
- **Collocation statistics (PMI, log-likelihood, chi-squared, t-score)** measures which word pairs occur together more often than their separate frequencies would predict (Manning and Schütze 1999, chapter 5). Frequency alone ranks *of the* first; these measures rank *civil rights* or *grand jury* first.

Words that occur only once, the *hapax legomena*, are always listed. They are often typos, names and rare words, and their share of the vocabulary is a measure of its richness (see [Yule](<TIPS_NLP_Yule - Measures of vocabulary richness.pdf>)). They are listed as words only, unless you pick **Hapax legomena (once-occurring unigrams)**, which keeps numbers and symbols too.

# What the window writes

In your output folder, the window makes a subfolder for the run, with one folder per size (`Ngrams_1`, `Ngrams_2`, …), each with the n-grams of the corpus and of each document, their frequencies and charts; a `Hapax` folder; and, with collocation statistics, a `collocations` folder with the 100 strongest word pairs that occur at least twice.

# Searching and charting n-grams

The rest of the window searches the n-grams you computed and charts words over time:

- **Search word(s)** with **Search N-grams csv file** finds given words in a computed n-grams file, with **-K** and **+K** words of context.
- **N-grams viewer** charts the frequency of words across documents dated in their filenames, like the Google Ngram Viewer for your own corpus, and **Co-occurrences viewer** charts how often words appear together in a sentence or a document. See [N-gram and co-occurrence viewer](<TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf>).

# References

- Manning, Christopher D. and Hinrich Schütze. 1999. *Foundations of Statistical Natural Language Processing*. Cambridge, MA: MIT Press.
- Michel, Jean-Baptiste, Yuan Kui Shen, Aviva Presser Aiden, et al. 2011. “Quantitative Analysis of Culture Using Millions of Digitized Books.” *Science* 331 (6014): 176–182.
