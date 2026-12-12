---
title: "Word sense induction (WSI)"
---

Most words have more than one sense. *Wooden* describes a chair made of wood and an actor who cannot act; *bank* is the side of a river and a place that lends money. Word sense induction (WSI) finds the senses in which **your corpus** uses a word, without a dictionary: it groups the word's occurrences by the sentences around them, and each group is a sense. In a corpus of newspapers, *book* may split into a group about reading (*a new book by*) and a group about arrests (*booked at the county jail*).

WSI is the inductive cousin of [word sense disambiguation](<TIPS_NLP_Word Sense Disambiguation (WSD).pdf>), which assigns each occurrence to a sense already listed in WordNet. Use WSI when you want the senses your documents actually use, including ones no dictionary has; use WSD to map words onto established categories.

# How it works

The NLP Suite follows Lucy and Bamman (2021):

1. Every sentence containing a keyword is read by BERT (bert-base-uncased, English), which gives that occurrence of the keyword a vector shaped by its sentence (see [BERT word embeddings](<TIPS_NLP_BERT word embeddings.pdf>)). A word BERT splits into pieces gets the average of its pieces.
2. The occurrences are grouped by k-means, trying each number of groups in the range you set, and keeping the number that separates them best (the highest silhouette score; the smaller number on a tie).
3. Each group, a sense, is named by its most distinctive key terms: the n-grams frequent in its sentences and rare in the others' (TF-IDF).

The model is always bert-base-uncased, whatever **Embedding model** you chose in the setup: the sentence models offered there are not trained to tell apart the senses of one word. WSI is therefore English only.

# Running it

In the **Semantic analysis** window, tick **Word sense induction (WSI), with BERT (English only)** and set:

- **K-means from** and **to** (4 to 6 by default; from can go 2 to 9, to 3 to 15): the range of numbers of senses to try. A word rarely has more than a few senses in one corpus; a wide range finds splits that are not senses.
- **Key terms**, **1-grams (unigrams)** by default up to 4-grams, and **Top key terms** (10), how many to list for each sense. Bigrams often name a sense better than single words.
- **Keywords (WSI)**: the words whose senses you want, comma-separated (case does not matter). Or list them, one per row, in a csv file chosen with **Select dictionary file**, which is used in place of the typed words. WSI does not run without keywords.

A keyword needs enough occurrences to split: with fewer than a few dozen, the groups are noise.

# What it writes

A `WSI_` folder named after your input, in your output folder:

```
WSI_articles/
    NLP_WSI_senses.csv
    results/
        keywords_ngram_range=1_1.csv
        book/
            book_clusters.txt
            Frequency Distribution of Senses of 'book'.png
```

`keywords_ngram_range=1_N.csv` lists the key terms of each sense; each keyword's folder holds its occurrences grouped by sense, in `<word>_clusters.txt`, and a chart of how often each sense occurs.

![](media/TIPS_NLP_Word_Sense_Induction_WSI/senses_book.png)

The groups are only as good as your reading of them. Open the clusters file and read a dozen sentences of each sense before you name it: two groups may be one sense split by topic, and one group may hold two senses.

# References

- Lucy, Li and David Bamman. 2021. “Characterizing English Variation across Social Media Communities with BERT.” *Transactions of the Association for Computational Linguistics* 9: 538–556.
