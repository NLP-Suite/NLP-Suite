---
title: "English language benchmarks"
---

# The COCA dataset

From the website of _Corpus of Contemporary American English (COCA)_ [wordfrequency.info/intro.asp](https://www.wordfrequency.info/intro.asp) we read: “The Corpus of Contemporary American English (COCA) is the most widely-used corpus in the world. In March 2020 it was updated for the last time (with data up through Dec 2019), and the word frequency data from the corpus was updated in April 2020. The following are the major changes and improvements in the word frequency data. … This site contains what is probably the most accurate word frequency data for English. The data is based on the one billion word Corpus of Contemporary American English (COCA) — the only corpus of English that is large, up-to-date, and balanced between many genres.”

Basically, the COCA corpus, provides a frequency distribution of thousands of English-language lemmatized words by their POS tag value (Part of Speech tag), namely, verb, noun, adjective,…, and genre of text.

“The most basic data shows the frequency of each of the top 60,000 words (lemmas) in each of the eight main genres in the corpus. Unlike word frequency data that is just based on web pages, the COCA data lets you see the frequency across genre, to know if the word is more informal (e.g. blogs or TV and movies subtitles) or more formal (e.g. academic). The following are just a few entries of words at different frequency levels (rank), 1-60,000.”

![](media/TIPS_NLP_English_Language_Benchmarks/0001-06.png)

# Sentence length

Modern English is characterized by an **average sentence length between 12 and 25 words**, depending upon corpus type and corpus size; see Kučera and Francis (1967:368–405) and Francis and Kučera (1982:549–553); for a critique, at least with regard to word frequency in relation to corpus size, see Brysbaert and New (2009).

# Language concreteness

Brysbaert et al. (2014) provide measures of concreteness of some 40,000 English words. Using these ratings, Hills and Adelman (2015) show a **long-term trend toward concreteness** in English language use.

# Clause distribution

The frequency distribution of clausal tags tells us something about sentence complexity and style. For Ashok et al. (2013: 1758) “more successful books involve more clausal tags that are necessary for **complex sentence structure and inverted sentence structure** (SBAR, SBARQ and SQ) whereas less successful books rely more on simple sentence structure (S).” Jautze et al. (2013) reach similar conclusions whereby sentence complexity is the discriminant feature between literary novels and chick lit. Literary novels make lesser use of diminutives and have a higher number of relative clauses, of prepositional phrases (PPs), especially PP-adjuncts, and of noun phrases (NPs) – all indicative of the descriptive language more typical of literary novels, than chick lit (Jautze et al. 2013: 77, 79). Churchill, who loved long sentences, was a master of the inverted clause (SINV clausal tag) (e.g., “Never was so much owed by so many to so few.”).

# Noun density & types

How many nouns, and what kinds of nouns are used? Singular, plural, proper, improper? **Males** use more nouns than females, particularly concrete nouns and more geographical references (NER LOCATION, COUNTRY, STATE_OR_PROVINCE, CITY), references to quantity, illustratives, location adverbs.

See Biber’s claim of ‘involvement-informational’ dichotomy of females’ (involved) and males’ (informational) writing styles (1988: 115).

# Verb density & types

What is the distribution of verbs? And what types of verbs are used? Which verb voice (active/passive), tense (past, present, future, gerundive), modality (as expressed by auxiliary verbs e.g., obligation, permission, possibility)? **Females** use more verbs, particularly auxiliary verbs than males.

See Biber’s claim of ‘involvement-informational’ dichotomy of females’ (involved) and males’ (informational) writing styles (1988: 115).

For a brilliant analysis of the use of gerundives, see Moretti and Pestre (2015).

## Active and passive forms

On the distribution of active and passive forms in large corpora of modern English, see Francis and Kučera (1982:554–555).

## Nominalization

Nominalization: turning verbs into nouns (e.g., “The _scolding_ of the child was inappropriate.”). Biber (1988: 14–19 and Chapter 7) shows passive syntactic sentence structures and nominalization always go hand-in-hand in a variety of text genres.

## “Junk” words/Stop words

Fewer than 400 function words account for over half of the words we use in daily speech, considering that the average native English speaker has a vocabulary of over 100,000 words (e.g., Pennebaker et al. 2003: 570; Chung and Pennebaker 2007: 347)

In computer science, function words, variously labeled as junk words or stop words, are typically disregarded from analysis. But pronouns and auxiliaries have been used as markers of gender-based style in the field of stylometry. **Males**, for instance, since they tend to use more nouns, concrete nouns in particular, will have a higher use of determiners (e.g., ‘the’). **Females** use more negations, pronouns – I, you, she, her, their, myself, yourself, herself – prepositions for and with, and conjunction. They use the “I” more frequently than men. **Depressed individuals** also tend to use the “I” more often.

# References

Ashok, Vikas Ganjigunte, Song Feng, and Yejin Choi. 2013. “Success with Style: Using Writing Style to Predict the Success of Novels.” _Proceedings of the 2013 Conference on Empirical Methods in Natural Language Processing_, pp. 1753–1764.

Biber, D. 1988. _Variation Across Speech and Writing_. Cambridge University Press, Cambridge.

Brysbaert, M., New, B. 2009. “Moving beyond Kučera and Francis: A critical evaluation of current word frequency norms and the introduction of a new and improved word frequency measure for American English.” _Behav. Res. Methods_ 41(4), 977–990.

Brysbaert, M., Warriner, A.B., Kuperman, V. 2014. “Concreteness ratings for 40 thousand generally known English word lemmas.” _Behav. Res. Methods_ 46(3), 904–911.

Chung, Cindy and James Pennebaker. 2007. “The Psychological Functions of Function Words.” In: pp. 343-359, Klaus Fiedler (Ed.), _Social Communication_, New York: Psychology Press.

Francis, W. N., Kučera H. (with the assistance of Andrew W. Mackie). 1982. _Frequency Analysis of English Usage: Lexicon and Grammar_. Boston: Houghton Mifflin Company.

Hills, T.T., Adelman, J.S. 2015. “Recent evolution of learnability in American English from 1800 to 2000.” _Cognition_ 143, 87–92.

Jautze, Kim, Corina Koolen, Andreas van Cranenburgh, and Hayco de Jong. 2013. “From High Heels to Weed Attics: A Syntactic Investigation of Chick Lit and Literature.” _Proceedings of the Second Workshop on Computational Linguistics for Literature_, pp. 72–81.

Kučera H., & Francis. W.N. 1967. _Computational Analysis of Present-day American English_. Providence, RI: Brown University Press.

Moretti, Franco and Dominique Pestre. 2015. “BANKSPEAK: The Language of World Bank Reports.” _New Left Review_, Vol. 92, pp. 75-99.

Pennebaker, J.W., Mehl, M.R., Niederhoffer, K.G. 2003. “Psychological aspects of natural language use: our words, our selves.” _Annu. Rev. Psychol._ 54, 547–577.

## TIPS

- [Style analysis](<TIPS_NLP_Style analysis.pdf>)
- [Clause analysis](<TIPS_NLP_Clause analysis.pdf>)
- [Noun analysis](<TIPS_NLP_Noun analysis.pdf>)
- [Verb analysis](<TIPS_NLP_Verb analysis.pdf>)
- [Function words analysis](<TIPS_NLP_Function Words Analysis.pdf>)
- [Nominalization](<TIPS_NLP_Nominalization.pdf>)
