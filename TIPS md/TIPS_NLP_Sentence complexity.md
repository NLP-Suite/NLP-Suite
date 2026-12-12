---
title: "Sentence complexity and length"
---

How hard is a sentence to produce or to follow? Its length is the first answer, and a poor one: “Apples, pears, plums, cherries and figs were on the table” is long and simple. Psycholinguists measure instead the shape of the sentence's grammatical tree: how deep its phrases nest inside each other, and how much a reader has to hold in mind before a phrase closes. Two such measures, Yngve's and Frazier's, are in the Suite.

# Running it

In **Sentence analysis (all options)**, choose a txt file or a folder of them and tick:

- **Compute sentence length**: words per sentence, for each document, with a count of the sentences over 100 words.
- **Sentence complexity**: for each sentence, its length, the Yngve score and sum, and the Frazier score and sum. The sentences are parsed into phrase-structure (constituency) trees with Stanza's English model, whatever parser is chosen in the setup; the measures are for English only.
- **Visualize sentence structure (dependency tree)**: a png drawing of the dependency tree of each sentence (spaCy), to see what the parser made of it. It writes one file per sentence, so use it on a few sentences, not a corpus.

# The measures

**Yngve depth** (Yngve 1960). Read the tree from left to right. At each word, count how many branches to its right are still open, phrases the reader knows must come but has not reached yet. That is the word's depth: a rough count of what must be held in memory. The **Yngve sum** adds the depths of all words; the **Yngve score** is their mean (punctuation marks count as words here).

**Frazier depth** (Frazier 1985). Each word gets a point for each phrase it starts, climbing the tree for as long as the word is the first in its phrase; the sentence node at the top counts 1.5 (Frazier gave 1.5 to every clause node; the Suite gives it to the top one only). A sentence that opens many phrases at once (a long subject before its verb, a clause inside a clause) scores high. The **Frazier sum** adds the points of all words; the **Frazier score** is their mean.

The sums grow with the length of the sentence; the scores (means) do not, so compare sentences and documents of different lengths by their scores. Cheung and Kemper (1992) work both measures out by hand on example trees.

Three sentences from Murphy's *Miracles thicker than fog* (in the sample data):

| Sentence | Words | Yngve score | Yngve sum | Frazier score | Frazier sum |
|---|---|---|---|---|---|
| It was the day after Christmas. | 6 | 1.71 | 12 | 1.21 | 8.5 |
| My wife, Kathleen, held my hand and tried to look calm. | 11 | 2.86 | 40 | 0.96 | 13.5 |
| We had taken off below take-off speed, we had survived a crashing bounce back to earth, we had smashed through trees, we had nearly rolled over on our back, and then we had survived a crash landing through fire. | 39 | 6.63 | 305 | 0.95 | 43.5 |

The last sentence is five clauses strung together with commas. Its Frazier score is no higher than the short sentences' (no clause is buried inside another), but its Yngve score is: at its first words, the reader is still owed the four clauses to come.

To compare the complexity of groups of documents (two authors, two decades), test the difference in **Statistics for csv files** (Mann-Whitney U / Kruskal-Wallis on the score column, grouped by a column that says which group a document belongs to; see [Corpus statistics](<TIPS_NLP_Statistical tools.pdf>)). Pakhomov et al. (2011) compared Iris Murdoch's early and late novels this way.

# Sentence length

Words per sentence. English prose has grown shorter for a century, to an average of around 20 words today; plain-language guides recommend about that (O'Hayre 1966). A long sentence is not necessarily hard (a list) and a short one not necessarily easy (“That that is is”), so read length beside the complexity scores and [Text readability](<TIPS_NLP_Text readability.pdf>).

Clauses are the other way into sentence structure: the **Clause analysis** of the **CoNLL table analyzer** counts the main and subordinate clauses of each sentence (see [Clause analysis](<TIPS_NLP_Clause analysis.pdf>)).

# CLAS

The Computerized Linguistic Analysis System (CLAS), from the University of Minnesota, computed the same Yngve and Frazier measures and dependency lengths with the 2011 Stanford parser (Pakhomov et al. 2011). It is a separate program that the Suite does not run, and its site is gone ([archived copy](http://web.archive.org/web/20200225130250/http://rxinformatics.umn.edu:80/clas.html)); the Suite's own **Sentence complexity** replaces it.

# References

- Cheung, Hintat and Susan Kemper. 1992. “Competing Complexity Metrics and Adults' Production of Complex Sentences.” *Applied Psycholinguistics* 13 (1): 53–76.
- Frazier, Lyn. 1985. “Syntactic Complexity.” In *Natural Language Parsing: Psychological, Computational, and Theoretical Perspectives*, edited by David R. Dowty, Lauri Karttunen and Arnold M. Zwicky, 129–189. Cambridge: Cambridge University Press.
- O'Hayre, John. 1966. *Gobbledygook Has Gotta Go*. Washington, DC: US Government Printing Office.
- Pakhomov, Serguei, Dustin Chacon, Mark Wicklund and Jeanette Gundel. 2011. “Computerized Assessment of Syntactic Complexity in Alzheimer's Disease: A Case Study of Iris Murdoch's Writing.” *Behavior Research Methods* 43 (1): 136–144.
- Yngve, Victor H. 1960. “A Model and an Hypothesis for Language Structure.” *Proceedings of the American Philosophical Society* 104 (5): 444–466.
