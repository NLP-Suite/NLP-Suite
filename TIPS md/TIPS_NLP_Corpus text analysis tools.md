---
title: "TF-IDF, lexical diversity and word frequency"
---

Three measures of a corpus's vocabulary, in **Statistics: sentences, words, lines** (tick **Compute corpus statistics** and pick them from its menu; see [Corpus statistics](<TIPS_NLP_Statistical tools.pdf>)) and in the Corpus profiler. TF-IDF asks which words set a document apart, lexical diversity how varied its words are, and Zipf's law how a corpus's word frequencies are spread.

# TF-IDF: the most distinctive words

A plain word count of any English text is topped by *the*, *of* and *and*. TF-IDF (term frequency, inverse document frequency) ranks instead the words that are frequent in one document and rare in the others: in a corpus of book reviews, the characters' names and the subject of each book, not *novel* or *author*, which every review uses.

- **Term frequency** is how often the word occurs in the document, damped as 1 + log(count) so that a word used 100 times does not count 100 times more than one used once.
- **Inverse document frequency** is ln((1 + N) / (1 + df)) + 1, where N is the number of documents and df the number that contain the word: low for a word every document uses, high for a word few use.
- A word's score in a document is the product of the two. Each document's scores are then scaled so that documents of different lengths compare.

It writes a table of the scores (the 50 most frequent words, stopwords left out, by document), the 20 most distinctive words of each document, a bar chart of the 20 most distinctive words across the corpus, and the cosine similarity of every pair of documents (1 when two documents use the same words in the same proportions, 0 when they share none), with a heatmap for up to 50 documents.

TF-IDF needs several documents: with one, every word is in every document and none stands out.

# Lexical diversity

How many different words a text uses for its length. A children's story that repeats *the wolf huffed and puffed* is low; an essay that rarely uses a word twice is high. Five measures:

- **TTR** (type-token ratio): different words divided by all words. It falls as a text grows, because the common words keep coming back, so compare TTRs only between texts of about the same length.
- **Root TTR** (Guiraud): different words divided by the square root of all words.
- **Log TTR** (Herdan): the log of different words divided by the log of all words.
- **MTLD** (McCarthy and Jarvis 2010): reads the text word by word and counts how many stretches it takes for the running TTR to fall to 0.72; the text's length divided by that number. A text that keeps bringing in new words needs fewer, longer stretches, and scores higher.
- **vocd-D** (Malvern et al. 2004): draws random samples of 35 to 50 words, 100 each, and fits a curve to how their TTR falls with sample size; the curve's parameter D is the score.

MTLD and vocd-D hardly depend on the length of the text, so they are the two to compare across documents of different lengths. McCarthy and Jarvis (2010) recommend reporting both. There is no fixed scale for “diverse”: compare the documents of a corpus with each other, or with a corpus of the same kind.

# Word frequency and Zipf's law

Rank the words of a corpus by frequency, and the second is about half as frequent as the first, the tenth a tenth as frequent: frequency falls in proportion to rank (Zipf 1949). On a chart with both axes in logarithms, the words fall on a line of slope −1.

The option writes every word with its rank and frequency, and a chart in three parts: the 50 most frequent words; the log-log plot of rank and frequency, with the line of slope −1 to compare against; and how many of the most frequent words it takes to cover 50% and 90% of the corpus. A summary table gives the number of words, the number of different words, and the hapax legomena, the words that occur only once.

In a single novel, the hapax legomena are often around half of the different words. Many of them are names, misspellings and OCR errors: look at the list before reading anything into the number.

# References

- Malvern, David, Brian Richards, Ngoni Chipere and Pilar Durán. 2004. *Lexical Diversity and Language Development: Quantification and Assessment*. Basingstoke: Palgrave Macmillan.
- McCarthy, Philip M. and Scott Jarvis. 2010. “MTLD, vocd-D, and HD-D: A Validation Study of Sophisticated Approaches to Lexical Diversity Assessment.” *Behavior Research Methods* 42 (2): 381–392.
- Salton, Gerard and Christopher Buckley. 1988. “Term-Weighting Approaches in Automatic Text Retrieval.” *Information Processing & Management* 24 (5): 513–523.
- Zipf, George Kingsley. 1949. *Human Behavior and the Principle of Least Effort*. Cambridge, MA: Addison-Wesley.
