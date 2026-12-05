---
title: "Text classifier"
---

# Text classifier

_Label some documents yourself; a classifier learns from them, says how well it does, and labels the rest._

## What it does

Content analysis often starts with a coding scheme: you read documents and put each in a category (editorial or news story, favourable or critical, fiction or review). Coding a whole corpus by hand takes long. A supervised classifier learns from the documents you have coded which words go with which category, and codes the others. Its results are only as good as your coding and as the words' power to tell the categories apart, so the tool also measures how well it does on documents you have already coded.

## Input: a csv file of labels

A csv file with two columns:

- **Document**: the path of each document (a path relative to the INPUT folder, or to the csv file's own folder, works too; the NLP Suite's hyperlinked Document columns work as they are);
- **Label**: your category for the documents you have coded, and nothing for the documents you want the classifier to code.

You need at least two labels, and at least two coded documents for each. More is better: a few dozen documents per label is a reasonable start.

Tick **Write a label template** and RUN to get a csv of the INPUT folder's .txt files with an empty Label column: fill in labels for some of them, save, select the file with **Select labels csv file**, untick the template box, and RUN again.

The NLP Suite comes with an example, lib/sampleData/classifier_labels_sample.csv: four book reviews and four short stories labeled, one of each left for the classifier.

## How it works

1. Each document becomes a list of numbers. With **Features** set to Words (the default), there is one number for each word and each two-word phrase in the corpus: its TF-IDF weight (high for a word frequent in that document and rare in the others). The stopwords of the corpus language are left out (see the Stopwords setting in the Parser & language setup).

2. A logistic regression learns a weight for each word and each label from the coded documents. Labels with fewer documents count as much as the others (balanced class weights).

3. **Cross validation.** The coded documents are split into up to 5 parts, each with the same mix of labels. Each part is coded by a model trained on the other parts, so every coded document is predicted by a model that never saw it. Comparing those predictions with your labels says how well the classifier would do on new documents.

4. A model trained on all the coded documents codes the rest.

## Words or meaning

The **Features** menu chooses what the numbers of step 1 are.

- **Words (TF-IDF)**, the default: the numbers stand for words, so the tool can list the words that weigh most for each label (see below). But the classifier knows only the words your coded documents use: if they talk about “goalkeepers” and a new document about “strikers”, nothing links the two.
- **Meaning (sentence embeddings)**: a sentence-embedding model, trained on a large amount of English, turns each document into a vector of 384 numbers (with the default model, all-MiniLM-L6-v2) in which documents about the same thing lie close together even when they share few words. The model reads about 200 words at a time, so a long document is read in pieces of 150 words and its vector is the average of theirs. The model is the Embedding model of the Parser & language setup, if one is chosen there; it is downloaded the first time (about 80 MB for the default).

Meaning needs far fewer coded documents. On four topics of a standard collection of newsgroup posts (hockey, medicine, computer graphics, gun politics), with 400 posts held out, the F1 averaged over the topics was:

| Coded documents per label | Words | Meaning |
|---|---|---|
| 5 | 0.65 | 0.94 |
| 10 | 0.67 | 0.95 |
| 25 | 0.85 | 0.95 |
| 50 | 0.89 | 0.97 |

What Meaning cannot do is explain itself: the 384 numbers are not words, so there is no top words file. A good way to work is to run both. If Meaning does much better, your categories are about topics the words of a few documents do not capture yet; if both do about as well, Words tells you why.

## Output

- **NLP_text_classifier_predictions.csv**: every document, your label, the predicted label (cross-validated for the coded ones), and, for the documents the classifier coded, the probability of its choice. A probability near 1 / (number of labels) means the classifier could hardly tell; read those documents yourself.
- **NLP_text_classifier_report.csv**: for each label, precision (of the documents predicted with that label, the share that have it), recall (of the documents with that label, the share predicted with it) and F1 (their harmonic mean), plus the overall accuracy.
- **NLP_text_classifier_confusion_matrix.csv**: for each true label (rows), how many of its documents were predicted with each label (columns). The off-diagonal cells show which categories the classifier confuses.
- **NLP_text_classifier_top_words.csv** (Words only): for each label, the 15 words and phrases that weigh most for it.

## Read the top words

The top words show what the classifier actually learned, and that is not always the category you meant. On the sample, the words that weigh most for “book review” include “novel” but also “rowling” and “robin”: names of one book that happens to be among the reviews. With few documents a classifier latches onto such accidents, and it would code any story that mentions Robin as a review. More coded documents, and documents that vary within each category, are the remedy. A classifier whose top words make sense to you, and whose cross-validated scores are high, is one you can use.
