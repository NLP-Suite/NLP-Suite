---
title: "Ngram and Word Co-Occurrence VIEWER"
---

# Ngram and Word Co-Occurrence Viewer

## A GUI for N-grams, Ngram and Word Co-Occurrence Viewer

The NLP Suite provides a specialized GUI for computing and plotting N-grams and for viewing N-grams and word co-occurrences (the NLT Ngram and Word Co-Occurrence Viewer).

![](media/TIPS_NLP_Ngram_and_Word_Co_Occurrence_VIEWER/0001-04.png)

## Why not use the Google Ngram Viewer?

Google has a powerful freeware tool for viewing N-grams (https://books.google.com/ngrams). Why, then, bother writing a new tool for the NLP Suite? A case of re-inventing the wheel, and probably not as good as the Google wheel? Good question. But… as the Google Ngram Viewer url shows, the url contain the word _books_ . Indeed, the Google Ngram Viewer applies to the

millions of books digitized by Google (some 25 millions! https://www.edsurge.com/news/2017- 08-10-what-happened-to-google-s-effort-to-scan-millions-of-university-library-books).

**If you have your own corpus, made up of blogs, of your own in-depth interviews, you could not use the Google Ngram Viewer. This is why we created a Java tool (NGrams_CoOccurrences.jar), so that you can visualize n-grams with your corpus, just like the Google Ngram Viewer.**

**How does the NLP NGram and Word Co-Occurrence Viewer work?**

The tool works in exactly the same way as the Google tool. You enter keyword searches and you search, with the option of viewing N-grams and/or word co-occurrences.

## _Ngrams search_

The NGrams_CoOccurrences.jar is a Java routine that allows searches for Ngrams, i.e., key words (e.g., “nursery school” (a 2-gram or bigram), “kindergarten” (a 1-gram or unigram), and “child care” (another bigram) that occur in different documents within a selected time period (e.g., month, year). It works similarly to **Google Ngram Viewer** except this routine works on documents supplied by the user rather than on the millions of Google books (see <https://books.google.com/ngrams/info).>

The routine relies on the Stanford CoreNLP for lemmatizing words.

## The routine will display the FREQUENCY OF NGRAMS (WORDS), NOT the frequency of documents where searched word(s) appear, as with Word Co-Occurrences.

_Date in filename required_

**The NGrams part of the NGrams_CoOccurrences.jar routine requires date metadata, i.e., a date embedded in the filename (e.g., The New York Time_2-18-1872).**

## _Normalization_

Hovering over each data point in the Excel line chart will display the following information: the Group size (i.e., the number of all available documents at that specific data point, regardless of whether any of the documents contain any of the searched words) and the total number of documents in the corpus.

## _Inherent bias_

THE INHERENT BIAS OF SUCH A SEARCH IS THAT A SPECIFIC EVENT (E.G., AN “ASSAULT”) THAT IS MENTIONED REPEATEDLY IN A SINGLE DOCUMENT WILL LEAD TO A HIGH FREQUENCY, ALTHOUGH THE ACTUAL NUMBER OF DISTINCT “ASSAULT” EVENTS MAY BE LOW.

## _Word Co-occurrences search_

The word co-occurrences part of the Java routine will allow searches for word co-occurrence, i.e., key words that occur together in the same document.

The routine uses a SET OF TEXT FILES in input and produce an Excel line chart in output. **The word co-occurrences part of the NGrams_CoOccurrences.jar routine DOES NOT require date metadata, i.e., a date embedded in the filename (e.g., The New York Time_218-1872).**

**The routine will display the FREQUENCY OF DOCUMENTS where searched word(s) appear together in the same document, NOT the frequency of the searched word(s) as with NGrams.**

Hovering over each data point in the Excel line chart will display the following information: the Group size (i.e., the number of all available documents at that specific data point, regardless of whether any of the documents contain any of the searched words) and the total number of documents in the corpus.

_Inherent bias_

THE INHERENT BIAS OF SUCH A SEARCH IS THAT A SPECIFIC EVENT (E.G., AN “ASSAULT”) THAT APPEARED IN MANY DCUMENTS WILL LEAD TO A HIGH FREQUENCY, ALTHOUGH THE ACTUAL NUMBER OF DISTINCT “ASSAULT” EVENTS MAY BE LOW.

## Input

The routine uses a SET OF TEXT FILES in input.

NGRAM AND WORD CO-OCCURRENCE SEARCHES DO NOT MAKE MUCH SENSE WITH A SINGLE FILE; A POINT WOULD BE PLOTTED!

## Output

In output the Java routine produces an Excel line chart with hover-over effects.

## More TIPS

TIPS_NLP_Ngram (word & character).pdf TIPS_NLP_Ngram Google Ngram Viewer.pdf
