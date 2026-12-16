---
title: "Statistics: corpus statistics and csv files"
---

Two windows count and test. **Statistics: sentences, words, lines** works on txt files: how long the documents are, how long their sentences, how varied and how hard their vocabulary. **Statistics for csv files** works on tables, including every csv file the other tools write: descriptive statistics of a column, the frequencies of its values, and hypothesis tests. The measures themselves (mean, median, skewness) are explained in [Statistical measures](<TIPS_NLP_Statistical measures.pdf>).

# Corpus statistics (txt files)

Select a txt file or a folder of them, tick **Compute corpus statistics**, and choose from its menu (**All** runs every one):

| Option | What it writes |
|---|---|
| **Frequencies of sentences, words, syllables and the top 20 words** | A row per document: its sentences, words and syllables, and its 20 most frequent words |
| **Sentence length** | Words per sentence, per document, and how many sentences run over 100 words |
| **Line length** | Words per line: for poetry, transcripts and other texts where a line means something |
| **TF-IDF (the most distinctive words of each document)** | The words that set each document apart from the rest of the corpus |
| **Lexical diversity (TTR, MTLD, vocd-D)** | How varied each document's vocabulary is |
| **Readability scores (Flesch, Gunning Fog, Coleman-Liau)** | How hard each document is to read |
| **Word frequency distribution (Zipf's law)** | Every word with its rank and frequency, and how closely they follow Zipf's law |

TF-IDF, lexical diversity and Zipf's law are explained in [TF-IDF, lexical diversity and word frequency](<TIPS_NLP_Corpus text analysis tools.pdf>), readability in [Text readability](<TIPS_NLP_Text readability.pdf>).

**Text options** applies to the frequencies only: **Lemmatize words** counts *said* and *says* as *say*; **Exclude stopwords & punctuation** leaves out *the*, *of* and the like (see [Stopwords](<TIPS_NLP_Stopwords.pdf>)); **All** does both. The other options count every word as written.

The readability option writes five scores, not three: Flesch Reading Ease, Flesch-Kincaid Grade, Gunning Fog, Coleman-Liau and the Automated Readability Index. On the sample texts that come with the Suite:

| Document | Words | Flesch Reading Ease | Flesch-Kincaid Grade |
|---|---|---|---|
| *The Three Little Pigs* | 942 | 95.2 | 4.6 |
| Faulkner, *Dry September* | 4,432 | 89.3 | 3.4 |
| Murphy, *Miracles thicker than fog* | 3,334 | 81.0 | 5.6 |
| Bunin, *Gentle breath* | 2,208 | 72.0 | 7.7 |

Faulkner scores as easier reading than a newspaper column: his dialogue is in short sentences of short words, and the formulas measure only sentence and word length. A readability score describes the surface of a text, not how hard it is to understand.

**Compute corpus statistics by part-of-speech (POS) tag** counts the nouns, verbs, adjectives and other parts of speech in each document. It always tags with Stanza, whatever parser is chosen in the setup, and takes longer than the counts above (see [Parts of speech](<TIPS_NLP_POSTAG (Part of Speech Tags) Stanford CoreNLP.pdf>)).

# Statistics for csv files

Select a csv file, then tick one or more of:

- **Compute statistics on all csv-file fields (numeric fields only)**: for each numeric column, the number of documents, the sum, mean, mode, median, standard deviation, minimum, maximum, skewness, kurtosis and the 25%, 50% and 75% quantiles. The **Sum** column is the sum of the column's values (headed **Count** before version 1.6.60).
- **Compute frequencies of a csv-file field**: how many times each value of the **csv field** occurs. **Group by** counts them separately for each value of another column (the frequencies of each NER tag per document, say); **Hover-over** picks the columns whose values show when you point at a bar (Excel charts only).
- **Hypothesis tests**, with the columns they need in the rows below the menu (**Value column**, **Group column**, **Word column**, **Freq column 1**, **Freq column 2**, **Corpus ID column**).

The tests make no assumption that the data are normally distributed:

| Test | Question it answers | Columns |
|---|---|---|
| **Mann-Whitney U / Kruskal-Wallis** | Do the values differ between groups? Mann-Whitney for two groups, Kruskal-Wallis for three or more, with Dunn's pairwise comparisons to show which groups differ | a value column, a group column |
| **Chi-square (independence)** | Are two categories associated? With Cramér's V for the strength | two category columns |
| **Cross-tabulation (contingency table)** | The counts of every pair of categories, as a table | two category columns |
| **Correlation (Spearman / Kendall)** | Do two numbers rise and fall together? | two numeric columns |
| **Mann-Kendall (temporal trend)** | Does a number rise or fall over time? With Sen's slope | a numeric column, a date column |
| **Change-point detection (temporal)** | Is there a point in time where a series shifts (Pettitt's test)? | a numeric column, a date column |
| **Permutation test (two groups)** | Do two groups' means differ, judged by shuffling the group labels? | a value column, a group column |
| **Bayes factor (two groups)** | How much more do the data favor a difference between two groups than no difference? | a value column, a group column |
| **Adjusted Rand index (clustering agreement)** | Do two ways of grouping the same items agree? | two label columns |
| **Silhouette (cluster cohesion)** | How well separated are the clusters? | numeric columns, a cluster column |
| **Log-likelihood (corpus comparison)** | Which words are over- or under-represented in one corpus against another (keyness)? | a word column, and two frequency columns or a corpus ID column |
| **Inter-annotator agreement (Cohen's / Fleiss' kappa)** | How well do two or more annotators, or two tools, agree on labels (Stanza's and spaCy's NER tags, say)? | a label column per annotator |

**\*** runs Mann-Whitney U / Kruskal-Wallis and Log-likelihood, the two most often wanted. Each test writes a csv file with the statistic, the p-value and an effect size, and a chart.

A p-value says how surprising the difference would be if there were none; on thousands of sentences almost any difference is “significant”. Read the effect size beside it, and the documents behind it.

# Counts over time

To count words or n-grams by year, quarter or month, using the date in the filenames, use the **N-grams VIEWER** (see [N-gram and co-occurrence viewer](<TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf>)). Collocation statistics (PMI, log-likelihood, chi-square, t-score, Dice) for word pairs are in **N-grams & co-occurrences** (see [N-grams](<TIPS_NLP_Ngram (word & character).pdf>)).
