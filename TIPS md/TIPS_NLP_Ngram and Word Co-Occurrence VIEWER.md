---
title: "N-gram and co-occurrence viewer"
---

# Ngram and Word Co-Occurrence Viewer

## A GUI for N-grams, Ngram and Word Co-Occurrence Viewer

The NLP Suite provides a specialized GUI for computing and plotting N-grams and for viewing N-grams and word co-occurrences (the NLP Suite Ngram and Word Co-Occurrence Viewer).

![](media/TIPS_NLP_Ngram_and_Word_Co_Occurrence_VIEWER/0001-04.png)

## Why not use the Google Ngram Viewer?

Google has a powerful freeware tool for viewing N-grams ([books.google.com/ngrams](https://books.google.com/ngrams)). Why, then, bother writing a new tool for the NLP Suite? A case of re-inventing the wheel, and probably not as good as the Google wheel? Good question. But… as the Google Ngram Viewer url shows, the url contains the word _books_. Indeed, the Google Ngram Viewer applies to the millions of books digitized by Google (some 25 million! [edsurge.com](https://www.edsurge.com/news/2017-08-10-what-happened-to-google-s-effort-to-scan-millions-of-university-library-books)).

**If you have your own corpus, made up of blogs, of your own in-depth interviews, you could not use the Google Ngram Viewer. This is why we created the NLP Suite N-grams and Co-Occurrences VIEWERs, so that you can visualize n-grams with your corpus, just like the Google Ngram Viewer.**

**How does the NLP NGram and Word Co-Occurrence Viewer work?**

The tool works in exactly the same way as the Google tool. You enter keyword searches and you search, with the option of viewing N-grams and/or word co-occurrences.

## _Ngrams search_

The N-grams VIEWER allows searches for Ngrams, i.e., key words (e.g., “nursery school” (a 2-gram or bigram), “kindergarten” (a 1-gram or unigram), and “child care” (another bigram) that occur in different documents within a selected time period (e.g., month, year). It works similarly to **Google Ngram Viewer** except this routine works on documents supplied by the user rather than on the millions of Google books (see [books.google.com/ngrams/info](https://books.google.com/ngrams/info)).

The routine relies on Stanza for lemmatizing words.

The routine will display the FREQUENCY OF NGRAMS (WORDS), NOT the frequency of documents where searched word(s) appear, as with Word Co-Occurrences.

### Date in filename required

**The N-grams VIEWER requires date metadata, i.e., a date embedded in the filename (e.g., The New York Times_2-18-1872).**

## _Normalization_

The N-grams VIEWER counts each search word or phrase per year, quarter, month or group of years and charts it per 10,000 words of that period, so periods with more text are not favoured.

## _Inherent bias of N-gram searches_

THE INHERENT BIAS OF SUCH A SEARCH IS THAT A SPECIFIC EVENT (E.G., AN “ASSAULT”) THAT IS MENTIONED REPEATEDLY IN A SINGLE DOCUMENT WILL LEAD TO A HIGH FREQUENCY, ALTHOUGH THE ACTUAL NUMBER OF DISTINCT “ASSAULT” EVENTS MAY BE LOW.

## _Word Co-occurrences search_

The Co-Occurrences VIEWER allows searches for word co-occurrence, i.e., key words that occur together in the same sentence (the default) or the same document (“Search within document”).

The routine uses a SET OF TEXT FILES in input and produces a csv file and a bar chart (Excel or Plotly, depending on the chart package selected) in output. **The Co-Occurrences VIEWER DOES NOT require date metadata, i.e., a date embedded in the filename (e.g., The New York Times_2-18-1872).**

**The routine will display the FREQUENCY OF SENTENCES OR DOCUMENTS where searched word(s) appear together, NOT the frequency of the searched word(s) as with NGrams.**

## _Inherent bias of co-occurrence searches_

THE INHERENT BIAS OF SUCH A SEARCH IS THAT A SPECIFIC EVENT (E.G., AN “ASSAULT”) THAT APPEARED IN MANY DOCUMENTS WILL LEAD TO A HIGH FREQUENCY, ALTHOUGH THE ACTUAL NUMBER OF DISTINCT “ASSAULT” EVENTS MAY BE LOW.

## Input

The routine uses a SET OF TEXT FILES in input.

NGRAM AND WORD CO-OCCURRENCE SEARCHES DO NOT MAKE MUCH SENSE WITH A SINGLE FILE; A POINT WOULD BE PLOTTED!

## Output

In output the routines produce csv files and charts (Excel or Plotly, depending on the chart package selected): a line chart for the N-grams VIEWER, a bar chart for the Co-Occurrences VIEWER.

## More TIPS

- [N-grams (words and characters)](<TIPS_NLP_Ngram (word & character).pdf>)
- [Google Ngram Viewer](<TIPS_NLP_Ngram Google Ngram Viewer.pdf>)
