---
title: "Language concreteness analysis"
---

# Language Concreteness

## What is language concreteness?

Brysbaert et al. (2014) argue that concreteness measures the degree of a concept denoted by a word that refers to a perceptible entity. In contrast to abstract words, concrete words are psycholinguistically easier for people to remember. In psychological research, concreteness has been an important and popular variable due to the availability of norms of words.

Previous research related to concreteness measurements includes the MRC database (Coltheart, 1981), English Lexicon Project (Balota et al., 2007), and the British Lexicon Project (Keuleers, Lacey, Rastle, & Brysbaert, 2012). But they are limited in word samples, word choices, and measurements in the concreteness ratings. For example, in measuring the adjective, five senses including touch, hearing, seeing, smelling, and tasting are not equivalently presented in the concreteness rating. So to improve the existing limitations from previous concreteness measuring approaches and scales, Brysbaert et al. collected new ratings for larger numbers of stimuli and developed a more standard word list for future studies. In the experiment, participants used a **5-point rating scale from abstract, 1,** (language-based) **to concrete, 5,** (experience-based) to measure their feelings of words. In total, they measured about 40 thousand (37,058 words and 2,896 two-word expressions) generally known English word lemmas.

## What do concreteness results tell us?

This file is the result of Brysbaert et al. research, which includes about 40 thousand words with their concreteness.

![](media/TIPS_NLP_Language_concreteness_analysis/0002-00.png)

NLP Suite → lib → concretenessLib → Concreteness_ratings_Brysbaert_et_al_BRM.csv

- Word: the word
- Bigram: whether it is a single word or a two-word expression
- Conc.M: the mean concreteness rating
- Conc.SD: the standard deviation of the concreteness ratings
- Unknown: the number of participants indicating they did not know the word
- Total: the total number of participants who rated the word
- Percent_known: percentage of participants who knew the word
- SUBTLEX: the SUBTLEX-US frequency count (on a total of 51 million; Brysbaert & New, 2009)
- Dom_Pos: the dominant part of speech (adjective, adverb, article, conjunction, determiner...)

## How to understand the output file

To calculate the concreteness for each sentence in the text file, the algorithm would count the number of words found in Concreteness_ratings_Brysbaert_et_al_BRM.csv (# Words Found, Percentage). Then, the mean and median concreteness scores are computed.

![](media/TIPS_NLP_Language_concreteness_analysis/0002-05.png)

Example from the New York Times Book Review Corpus (Spring 2021 Project)

The auto-generated chart shows the frequency distribution of the sentences’ mean concreteness scores by document, with summary statistics. The csv file has the mean and median score of every sentence, if you want to chart them yourself (as in the chart below, from an earlier version, which plots both scores by sentence).

![](media/TIPS_NLP_Language_concreteness_analysis/0003-02.png)

Example from the New York Times Book Review Corpus (Spring 2021 Project)

## References

- Balota, D. A., Yap, M. J., Cortese, M. J., Hutchison, K. A., Kessler, B., Loftis, B., ... Treiman, R. (2007). The English Lexicon Project. _Behavior Research Methods_, 39, 445–459.

- Coltheart, M. (1981). The MRC psycholinguistic database. _The Quarterly Journal of Experimental Psychology_, 33, 497–505.

- Brysbaert, M., & New, B. (2009). Moving beyond Kucera and Francis: A critical evaluation of current word frequency norms and the introduction of a new and improved word frequency measure for American English. _Behavior Research Methods_, 41(4), 977–90.

- Brysbaert, M., New, B., & Keuleers, E. (2012). Adding Part-of-Speech information to the SUBTLEX-US word frequencies. _Behavior Research Methods_, 44, 991–997.

- Brysbaert, M., Warriner, A.B., Kuperman, V. (2014). Concreteness ratings for 40 thousand generally known English word lemmas. _Behavior Research Methods_, 46, 904–911.

- Keuleers, E., Lacey, P., Rastle, K., & Brysbaert, M. (2012). The British Lexicon Project: Lexical decision data for 28,730 monosyllabic and disyllabic English words. _Behavior Research Methods_, 44, 287–304.
