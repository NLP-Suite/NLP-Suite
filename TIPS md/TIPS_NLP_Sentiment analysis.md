---
title: "Sentiment analysis"
---

Sentiment analysis scores how positive or negative a text is, sentence by sentence. Some algorithms go further and score emotions (anger, fear, joy) or how calm or excited a word makes us feel. The **Sentiment analysis** window runs one algorithm, or all of them with **All algorithms**, and charts the scores along each document.

# Choosing an algorithm

The algorithms come in three families, as in the window’s **Algorithm** menu.

**Large language models.** BERT reads each sentence as a whole, so it handles negation (*not bad*), sarcasm and context far better than a word list. It is the best choice for most work. Use the English model for English and the multilingual one otherwise. See [BERT sentiment analysis](<TIPS_NLP_BERT Sentiment Analysis.pdf>).

**Dictionary approaches.** These look each word up in a list of rated words and combine the ratings. They are fast, transparent (you can see why a sentence scored as it did) and easy to explain in a paper, but they miss what the words do together. On benchmarks they score below BERT (Ribeiro et al. 2016; Reagan et al. 2017).

**Legacy models.** Stanford CoreNLP, Stanza, spaCy (TextBlob) and SentiWordNet are kept so you can compare with earlier work.

| Algorithm | What it scores | Scale, per sentence | Notes |
|---|---|---|---|
| BERT | sentiment | a label (negative, neutral, positive) and the model’s confidence in it, 0 to 1 | best overall; RoBERTa models from Cardiff NLP, English or multilingual (Barbieri et al. 2022) |
| ANEW | sentiment (valence), arousal, dominance | 1 to 9, the mean and/or median of the words | ratings of 13,915 English lemmas (Warriner et al. 2013) |
| Hedonometer | happiness | 0 to 10, the mean and/or median of the words; below 4 negative, above 6 positive | built for social media and news (Dodds et al. 2011) |
| NRC (emotion wheel) | eight emotions: anger, anticipation, disgust, fear, joy, sadness, surprise, trust | the share of each emotion, and the dominant one | also draws Plutchik’s wheel of emotions for the corpus |
| VADER | sentiment | −1 to 1 (“compound”); below −0.05 negative, above 0.05 positive | built for social media; handles emphasis (*GREAT!!!*) and some negation (Hutto and Gilbert 2014) |
| Stanford CoreNLP | sentiment | 0 (very negative) to 4 (very positive) | a neural model of the sentence’s grammatical structure (Socher et al. 2013) |
| Stanza | sentiment | 0 negative, 1 neutral, 2 positive | |
| spaCy (TextBlob) | polarity | −1 to 1 | |
| SentiWordNet | sentiment | 1 negative, 2 neutral, 3 positive | from each word’s most common WordNet sense |

For ANEW and the hedonometer, **Sentence value** chooses whether a sentence gets the mean of its words’ ratings, the median, or both. The other algorithms score the sentence as a whole.

The ANEW, hedonometer and VADER word lists ship with the NLP Suite, in `lib/sentimentLib`, so you can read the rating of any word.

# What the window writes

Each algorithm writes a csv file with one row per sentence: its score, a label (negative, neutral, positive) where the algorithm gives one, the sentence itself, and its document. The window then charts the scores along each document (a line chart, one point a sentence, showing the sentence when you hover over it) and the share of each label (a pie chart), with the chart package chosen in the window (Excel or Plotly).

Sentence-by-sentence scores jump around. To see the trend, smooth the line (see [Smoothing a data series in Excel](<TIPS_NLP_Excel smoothing data series.pdf>)).

# Going further

- **Character emotion arcs.** Tick it to follow the emotions around each person, organization or place the text names (Stanza finds them, NRC scores the sentences they appear in). English only. See [Character emotion arcs](<TIPS_NLP_Character emotion arcs.pdf>).
- **Do sentiments fluctuate across documents?** Tick it to open **Shape of stories** with the new scores: it groups documents whose sentiment rises and falls alike. See [Shape of stories](<TIPS_NLP_Shape of stories.pdf>).

# References

- Barbieri, Francesco, Luis Espinosa Anke and Jose Camacho-Collados. 2022. “XLM-T: Multilingual Language Models in Twitter for Sentiment Analysis and Beyond.” *Proceedings of LREC 2022*, 258–266.
- Bradley, Margaret M. and Peter J. Lang. 1999. *Affective Norms for English Words (ANEW): Instruction Manual and Affective Ratings*. Technical Report C-1, Center for Research in Psychophysiology, University of Florida.
- Dodds, Peter Sheridan, Kameron Decker Harris, Isabel M. Kloumann, Catherine A. Bliss and Christopher M. Danforth. 2011. “Temporal Patterns of Happiness and Information in a Global Social Network: Hedonometrics and Twitter.” *PLoS ONE* 6 (12): e26752.
- Hutto, C. J. and Eric Gilbert. 2014. “VADER: A Parsimonious Rule-Based Model for Sentiment Analysis of Social Media Text.” *Proceedings of the International AAAI Conference on Web and Social Media* 8 (1): 216–225.
- Jagdale, R. S., V. S. Shirsat and S. N. Deshmukh. 2018. “Review on Sentiment Lexicons.” *3rd International Conference on Communication and Electronics Systems (ICCES)*.
- Mohammad, Saif M. and Peter D. Turney. 2013. “Crowdsourcing a Word–Emotion Association Lexicon.” *Computational Intelligence* 29 (3): 436–465.
- Reagan, Andrew J., Christopher M. Danforth, Brian Tivnan, Jake Ryland Williams and Peter Sheridan Dodds. 2017. “Sentiment Analysis Methods for Understanding Large-Scale Texts: A Case for Using Continuum-Scored Words and Word Shift Graphs.” *EPJ Data Science* 6: 28.
- Ribeiro, Filipe N., Matheus Araújo, Pollyanna Gonçalves, Marcos André Gonçalves and Fabrício Benevenuto. 2016. “SentiBench: A Benchmark Comparison of State-of-the-Practice Sentiment Analysis Methods.” *EPJ Data Science* 5: 23.
- Socher, Richard, Alex Perelygin, Jean Y. Wu, Jason Chuang, Christopher D. Manning, Andrew Y. Ng and Christopher Potts. 2013. “Recursive Deep Models for Semantic Compositionality Over a Sentiment Treebank.” *Proceedings of EMNLP 2013*.
- Warriner, Amy Beth, Victor Kuperman and Marc Brysbaert. 2013. “Norms of Valence, Arousal, and Dominance for 13,915 English Lemmas.” *Behavior Research Methods* 45 (4): 1191–1207.
