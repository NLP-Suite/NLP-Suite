---
title: "Stopwords"
---

Stopwords are the words a tool leaves out before counting: *the*, *of*, *and*, *is*, *it*, *which*. They are the commonest words of a language and carry grammar more than meaning, so a word count, a word cloud or a topic model without them shows the words a corpus is about. With them, the top of every list is the same in every corpus.

There is no single list. Most hold articles, prepositions, pronouns, auxiliaries and common adverbs, but each list draws the line differently, and any list can be cut to a purpose. Search engines have moved from long lists of 200 to 300 words to short ones and then to none (Manning, Raghavan and Schütze 2008, 27).

# When to keep them

Leaving stopwords out is a choice, not a cleaning step. Function words are where a writer's habits show: Pennebaker and colleagues found that the rates of pronouns, articles and prepositions mark personality, mood and status better than content words do (Pennebaker and King 1999; Pennebaker, Mehl and Niederhoffer 2003; Chung and Pennebaker 2007), and the classic tests of who wrote a text count words such as *upon* and *whilst* (Mosteller and Wallace 1964). *We* against *they* in a corpus of speeches, or *not* in a corpus of reviews, is the finding, not noise.

Keep them for style, authorship, pronouns and negation; drop them for topics, word clouds and the most frequent words or n-grams. If you are unsure, run the analysis both ways and compare.

# The list the NLP Suite uses

Tools that can remove stopwords have their own tick for it (**Stopwords** in **Word clouds**, **Exclude all stopwords** in **N-grams & co-occurrences**, **Remove stopwords & punctuation** in **Word embeddings (Word2Vec, BERT)**, and others). Which words they remove is set once for every tool, in **Setup › Setup NLP package (parsers & annotators) and corpus language** (or the button at the top right of a window that names your parser and language, such as *Stanza · English*), in its **Stopwords** menu:

- **Default (the corpus language's list).** For English, each tool keeps the list it has always used: the NLP Suite's own list of 319 words, `lib/wordLists/stopwords.txt`, or NLTK's list for topic modeling with Gensim and for collocations. For another corpus language, spaCy's list for that language (spaCy has lists for about 75 languages); a language without one gets the English list, with a message.
- **My own file...** Choose a txt file with your stopwords, one per line or separated by spaces; lines starting with `#` are ignored. Every tool then uses it, whatever the language. The easiest start is a copy of `lib/wordLists/stopwords.txt`, with words added or removed: add the names of your newspapers, say, or remove *we* and *they* if pronouns matter to your question.

The choice is saved as soon as you make it. The sentiment and concreteness tools that score words from English word lists (ANEW, hedonometer, SentiWordNet, VADER, concreteness, iconicity) keep the English stopwords.

# References

- Chung, Cindy and James W. Pennebaker. 2007. “The Psychological Functions of Function Words.” In *Social Communication*, edited by Klaus Fiedler, 343–359. New York: Psychology Press.
- Manning, Christopher D., Prabhakar Raghavan and Hinrich Schütze. 2008. *Introduction to Information Retrieval*. Cambridge: Cambridge University Press.
- Mosteller, Frederick and David L. Wallace. 1964. *Inference and Disputed Authorship: The Federalist*. Reading, MA: Addison-Wesley.
- Pennebaker, James W. and Laura A. King. 1999. “Linguistic Styles: Language Use as an Individual Difference.” *Journal of Personality and Social Psychology* 77 (6): 1296–1312.
- Pennebaker, James W., Matthias R. Mehl and Kate G. Niederhoffer. 2003. “Psychological Aspects of Natural Language Use: Our Words, Our Selves.” *Annual Review of Psychology* 54: 547–577.
