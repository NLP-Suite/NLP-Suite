---
title: "Searching your texts"
---

# NLP Searches

## NLP searches

There are four types of searches in the NLP Suite: simple word/string search (either single words or collocations, i.e., combinations of two or more words commonly used together, e.g., ‘coming out’, ‘post office’), POSTAG and DEPREL search with Part Of Speech Tag and/or Dependency Relations, N-Grams search, and Word Co-Occurrences search (for the words around a search term, use the -K/+K options of the word search).

## Single words & collocations searches

There are three different types of word/string searches in the NLP form, with different types of input and output, and different units of analysis (sentence or entire document).

**1. Search in multiple txt files in a folder**

**Input:** Any folder containing at least one txt file (files in other formats are ignored) and one or more search terms (wildcards are not supported)

**Output:** A table with the fields “Search Word in Document”, “Frequency of occurrence”, “Document ID”, “Document”; a search within sentences writes “Search Word in Sentence”, “Number of sentences”, “Sentence ID of first occurrence”, “Relative position in document”, “Frequency of occurrence”, “Sentence ID”, “Sentence”, “Document ID”, “Document”.



In this search type there is also an option that allows to visualize the context of each occurrence of the searched terms. By context we mean a prefixed number of words before and after each occurrence of the search term. Set the number of words before (-K) and after (+K) the search word in the search GUI; the output table then gets two more columns, “Minus K words” and “Plus K words”. The -K/+K options apply only to searches within sentences.

**2. Search in a single txt file**

**Input:** Any txt file and one or more search terms (wildcards are not supported)

**Output:** A table with the fields “Search Word in Document”, “Frequency of occurrence”, “Document ID”, “Document”; a search within sentences writes “Search Word in Sentence”, “Number of sentences”, “Sentence ID of first occurrence”, “Relative position in document”, “Frequency of occurrence”, “Sentence ID”, “Sentence”, “Document ID”, “Document”.

**3. Search in a single txt file containing multiple documents separated by their paths enclosed in \< >**

**Input:** Any txt file with several documents separated by their paths and other information enclosed in \< > and one or more search terms (wildcards are not supported)

**Output:** A table with the fields “Search Word in Document”, “Frequency of occurrence”, “Document ID”, “Document”; a search within sentences writes “Search Word in Sentence”, “Number of sentences”, “Sentence ID of first occurrence”, “Relative position in document”, “Frequency of occurrence”, “Sentence ID”, “Sentence”, “Document ID”, “Document”.

The file path field will contain the file path embedded inside the \< > that precede each of the merged documents.

See point 1 for a reference about the content of the other fields of the table.

**Note:** By default the search is case sensitive and matches whole words only, so a search for “sheriff” finds neither “sheriffs” nor “Sheriff”. The Search options menu lets you choose Case insensitive, Partial match (which also finds words that contain the search term), Lemmatize, and Search within document instead of within sentence.

## POSTAG & DEPREL searches

**Input:** A CoNLL table, the result of running the parser selected in the NLP Suite setup (Stanford CoreNLP, Stanza or spaCy) on a txt document of choice and one or more search terms (wildcards are supported) and/or DEPREL tags. **Output:** A table with the fields “Searched Token_Word”, “ID of Searched Token_Word”, “POS Tag of Searched Token_Word”, “DepRel of Searched Token_Word”, “Co-occurring Token_Word” (with its ID, POS tag and DepRel), “Head ID”, “Sentence ID”, “Sentence”, “Document ID”, “Document”.

This search is performed on a CoNLL table and returns a list of the sentences where the specified word(s) (co-)occur.

The user can specify a filter on each of the search terms based on the POSTAG and DEPREL which s/he wants to be associated with the search term. For example, if the user wants to search for the term “sheriff” and only display the sentences where it occurred with the DEPREL tag “nsubj” this could be done by entering “sheriff” as the only search term and by specifying the desired DEPREL tag. More than a single search term (with its DEPREL tag) can be specified for each search.

## N-grams searches

The N-Grams search is a Python routine that allows searches for Ngrams, i.e., key words, e.g., “nursery school” (a 2-gram or bigram), “kindergarten” (a 1-gram or unigram), and “child care” (another bigram), that occur in different documents within a selected time period (e.g., month, year). It works similarly to Google Ngram Viewer except this routine works on documents supplied by the user rather than on the millions of Google books (see [books.google.com/ngrams/info](https://books.google.com/ngrams/info)).

When you select the lemmatize option, the routine lemmatizes words with Stanza.

**The routine will display the FREQUENCY OF NGRAMS (WORDS), NOT the frequency of documents where searched word(s) appear, as with Word Co-Occurrences.**

**Normalization**: the N-grams VIEWER counts each search word or phrase per year, quarter, month or group of years (from the date embedded in the filenames) and charts it per 10,000 words, so that periods with more text are not favoured. It writes one csv with the counts (Period, Search word(s), Frequency, Words in period, Frequency per 10,000 words) and one table per search term for the chart.

THE INHERENT BIAS OF SUCH A SEARCH IS THAT A SPECIFIC EVENT (E.G., AN “ASSAULT”) THAT IS MENTIONED REPEATEDLY IN A SINGLE DOCUMENT WILL LEAD TO A HIGH FREQUENCY, ALTHOUGH THE ACTUAL NUMBER OF DISTINCT “ASSAULT” EVENTS MAY BE LOW.

The routine uses a SET OF TEXT FILES in input and produces an Excel line chart in output.

NGRAMS DO NOT MAKE MUCH SENSE WITH A SINGLE FILE; A POINT WOULD BE PLOTTED!

## Word Co-occurrences searches

The routine allows searches for word co-occurrence, i.e., key words that occur together in the same document.

**The routine will display the FREQUENCY OF DOCUMENTS where searched word(s) appear together in the same document, NOT the frequency of the searched word(s) as with NGrams.**

Hovering over each data point in the Excel line chart will display the following information: the Group size (i.e., the number of all available documents at that specific data point, regardless of whether any of the documents contain any of the searched words) and the total number of documents in the corpus.

THE INHERENT BIAS OF SUCH A SEARCH IS THAT A SPECIFIC EVENT (E.G., AN “ASSAULT”) THAT APPEARED IN MANY DOCUMENTS WILL LEAD TO A HIGH FREQUENCY, ALTHOUGH THE ACTUAL NUMBER OF DISTINCT “ASSAULT” EVENTS MAY BE LOW.

The routine uses a SET OF TEXT FILES in input and produces an Excel line chart in output.

WORD CO-OCCURRENCES DO NOT MAKE MUCH SENSE WITH A SINGLE FILE; A POINT WOULD BE PLOTTED!
