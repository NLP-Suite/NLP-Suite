---
title: "Sentiment analysis"
---

# Sentiment Analysis: What Is It?

Sentiment analysis (also known as opinion mining or emotion AI) refers to the use of natural language processing, text analysis, computational linguistics, and biometrics to systematically identify, extract, quantify, and study affective states and subjective information. A basic task in sentiment analysis is classifying the polarity of a given text at the document, sentence, or feature/aspect level—whether the expressed opinion in a document, a sentence or an entity feature/aspect is positive, negative, or neutral. Advanced, “beyond polarity” sentiment classification looks, for instance, at emotional states such as “angry,” “sad,” and “happy” (Wikipedia).

## The Sentiment Analysis GUI

The NLP Suite Sentiment Analysis GUI groups its algorithms in four families: large language models (BERT, with an English and a multilingual model), dictionary approaches (ANEW, hedonometer, NRC emotion wheel, VADER), a character-level approach (Character Emotion Arcs, NER + NRC), and legacy models kept for comparison (Stanford CoreNLP, Stanza, spaCy (TextBlob), SentiWordNet). “*” runs them all except Character Emotion Arcs. For BERT, see the TIPS “BERT Sentiment Analysis”.

# A Neural-Network Approach to Sentiment Analysis: Stanford CoreNLP (Legacy)

Stanford CoreNLP sentiment analysis annotator uses a neural network approach to sentiment analysis where each **sentence** in an input text document is assigned an integer number from 0 to 4 to indicate the sentiment of the sentence. Each sentiment number corresponds to one of the following labels:

- 0: very negative

- 1: negative

- 2: neutral

- 3: positive

- 4: very positive

From the [Stanford Sentiment Analysis website](http://web.archive.org/web/20261011052450/https://nlp.stanford.edu/sentiment/) (archived copy) we read:

> Most sentiment prediction systems work just by looking at words in isolation, giving positive points for positive words and negative points for negative words and then summing up these points. That way, the order of words is ignored and important information is lost. In contrast, our new deep learning model actually builds up a representation of whole sentences based on the sentence structure. It computes the sentiment based on how words compose the meaning of longer phrases. This way, the model is not as easily fooled as previous models. ... [the model] is based on a new type of Recursive Neural Network that builds on top of grammatical structures.

On sentiment analysis in CoreNLP, see Socher et al. (2013).

# Dictionary-Based Approaches to Sentiment Analysis

The NLP Suite implements four dictionary-based approaches to Sentiment Analysis under “Dictionary approaches”: ANEW, hedonometer, NRC (emotion wheel), and VADER. SentiWordNet, also dictionary-based, is listed under Legacy.

**Dictionary-based sentiment analysis algorithms (such as ANEW, hedonometer, SentiWordNet, and VADER) perform more poorly, in general, than neural network approaches such as BERT or Stanford CoreNLP.**

For a comparative evaluation of different algorithms, see Ribeiro et al. (2016) and Reagan et al. (2016).

For a comparative evaluation of different sentiment lexicons, see Jagdale et al. (2018).

## Sentiment Analysis with ANEW (Affective Norms for English Words)

The NLP Suite Python script – sentiment_analysis_ANEW_util.py – is based on dictionary approach ANEW (Affective Norms for English Words) ratings for SENTIMENT (VALENCE), AROUSAL, and DOMINANCE (CONTROL). The ratings the NLP Suite uses are those of Warriner, Kuperman and Brysbaert (2013), which extended Bradley and Lang's ANEW (1999, about 1,000 words) to 13,915 English lemmas on the same 1–9 scales.

The ANEW word ratings (EnglishShortenedANEW.csv) ship with the NLP Suite, in lib/sentimentLib.

Unlike the Stanford CoreNLP algorithm, which computes only sentiment values, ANEW computes sentiment, arousal, and dominance values.

SENTIMENT or VALENCE measures how _pleasant/unpleasant_ a word makes us feel; AROUSAL measures how _calm/excited_ a word makes us feel;

DOMINANCE or CONTROL measures how _dominated/in control_ a word makes us feel.

Each word rating can have a total of maximum 9 points.

## Sentiment Analysis with hedonometer

The NLP Suite Python script – sentiment_analysis_hedonometer_util.py – uses the [hedonometer.org](https://hedonometer.org/index.html) sentiment analysis function. The script has been shown to work best with social media texts (e.g., Twitter), New York Times editorials, movie reviews, and product reviews.

The hedonometer word scores (hedonometer.json) ship with the NLP Suite, in lib/sentimentLib.

## Sentiment Analysis with SentiWordNet (Legacy)

The NLP Suite script – sentiment_analysis_SentiWordNet_util.py – uses the NLTK’s SentiWordNet sentiment analysis function. The routine relies on the WordNet dictionary.

For each sentence, the SentiWordNet algorithm adds up the positive minus the negative scores of each word’s most common WordNet sense and outputs a Sentiment score of 1, 2 or 3 with its Sentiment label: negative, neutral or positive.

## Sentiment Analysis with VADER (Valence Aware Dictionary and sEntiment Reasoner)

The NLP Suite Python script – sentiment_analysis_VADER_util.py – uses the NLTK VADER sentiment analysis function (VADER, Valence Aware Dictionary and sEntiment Reasoner). VADER has been found to be quite successful when dealing with tweets.

The VADER rated dictionary (vader_lexicon.txt) ships with the NLP Suite, in lib/sentimentLib.

# Charts

The results of any of the sentiment analysis algorithms are displayed in pie charts and line charts by sentence index, drawn with the chart package selected in the GUI (Excel or Python Plotly), with hover-over effects (displaying the sentence at each point of the graph).

# References

- Warriner, Amy Beth, Victor Kuperman, and Marc Brysbaert. 2013. “Norms of Valence, Arousal, and Dominance for 13,915 English Lemmas.” _Behavior Research Methods_ 45 (4): 1191–1207.
- Bradley, Margaret M. and Peter J. Lang. 1999. _Affective Norms for English Words (ANEW): Instruction Manual and Affective Ratings_ . NIMH Center for the Study of Emotion and Attention. Technical Report C-1, The Center for Research in Psychophysiology, University of Florida.

- Jagdale, R. S., V. S. Shirsat, and S. N. Deshmukh. 2018. Review on sentiment lexicons. In 2018 3rd International Conference on Communication and Electronics Systems (ICCES).

- Reagan, Andrew J., Christopher M. Danforth, Brian Tivnan, Jake Ryland Williams, Peter Sheridan Dodds. 2016. “Benchmarking sentiment analysis methods for large-scale texts: A case for using continuum-scored words and word shift graphs.” Download from [arxiv.org/abs/1512.00531](https://arxiv.org/abs/1512.00531).

- Ribeiro, Filipe N., Matheus Araújo, Pollyanna Gonçalves, Marcos André Gonçalves, and Fabrício Benevenuto. 2016. “Sentibench-A Benchmark Comparison of State-of-the-Practice Sentiment Analysis Methods.” _EPJ Data Science_, Vol. 5, No. 1, pp. 1-29.

- Socher, Richard, Alex Perelygin, Jean Y. Wu, Jason Chuang, Christopher D. Manning, Andrew Y. Ng, and Christopher Potts. 2013. “Recursive Deep Models for Semantic Compositionality Over a Sentiment Treebank.” _Conference on Empirical Methods in Natural Language Processing (EMNLP 2013)_.
