---
title: "Function words analysis"
---

**Function words** are the small words that hold a sentence together: pronouns (*I*, *you*, *we*, *mine*), articles (*a*, *the*), conjunctions (*and*, *or*), prepositions (*after*, *in*, *to*, *with*) and auxiliary verbs (*can*, *would*, *was*). **Content words**, nouns, verbs, adjectives and adverbs, carry the meaning. English has more than 100,000 content words and only a few hundred function words, yet the function words make up about half of what we write (Pennebaker, Mehl and Niederhoffer 2003, 570).

Most tools drop function words as stopwords (see [Stopwords](<TIPS_NLP_Stopwords.pdf>)). Function words analysis does the opposite and counts them, because they are where style shows: they mark authors (Kestemont 2014), and their rates differ with age, gender and state of mind (Chung and Pennebaker 2007), even with lying (Newman et al. 2003). [Style analysis](<TIPS_NLP_Style analysis.pdf>) gives the findings.

Ask of your corpus: does one source, period or author use *we* where another uses *they*? Do the pronouns change along a text, if you chart them by sentence?

# Running it

In the **CoNLL table analyzer**, choose the table, tick **Basic CoNLL analyses** and choose **Function (junk/stop) words analysis** (or **All analyses**). It writes, with a chart for each, the frequencies of pronouns and of their types, of prepositions, of articles, of conjunctions and of auxiliaries. **Content/Function ratio analysis**, in the same menu, gives the share of each word class among content and function words.

The words are found by their tags in the CoNLL table (Penn Treebank POS tags and Universal Dependencies relations):

- Pronouns: POS PRP, PRP\$, WP, WP\$
- Prepositions: POS IN
- Articles: POS DT
- Conjunctions: POS CC, IN
- Auxiliary verbs: DepRel aux, aux:pass (auxpass in tables made by older parsers)

# Pronouns

Pronouns can be personal pronouns (PRP), possessive pronouns (PRP\$), Wh-pronouns (WP) and Wh-possessive pronouns (WP\$)

**_PRP_ Personal pronoun**

I, you, she, he, it, we, they (as subjects of the sentence)

me, you, her, him, it, us, them (as objects of the sentence)

**_PRP\$ Possessive pronoun_**

my, your, his, her, its, our, their (the independent forms mine, yours, hers, ours and theirs are tagged PRP and counted with the personal pronouns)

**_WP_ Wh-pronoun**

what, who, whom, whoever

**_WP\$_ Possessive Wh-pronoun**

whose

**_WDT_** Wh-determiner, not a WP Wh-pronoun for CoreNLP, and not counted among the pronouns

which

For the other tags, see [POSTAG](<TIPS_NLP_POSTAG (Part of Speech Tags) Stanford CoreNLP.pdf>) and [DEPREL](<TIPS_NLP_DEPREL (Dependency Relations) Stanford CoreNLP.pdf>).

# References

- Chung, Cindy and James Pennebaker. 2007. “The Psychological Functions of Function Words.” In: pp. 343-359, Klaus Fiedler (Ed.), _Social Communication_, New York: Psychology Press.
- Kestemont, Mike. 2014. “Function Words in Authorship Attribution. From Black Magic to Theory?” Proceedings of the 3rd Workshop on Computational Linguistics for Literature (CLfL) @ EACL 2014, pp. 59–66, Gothenburg, Sweden, April 27, 2014.
- Newman, Matthew L, James W. Pennebaker, Diane S. Berry, and Jane M. Richards. 2003. “Lying Words: Predicting Deception from Linguistic Styles.” _Personality and Social Psychology Bulletin_, Vol. 29 No. 5, pp. 665-675.
- Pennebaker, James W., Matthias R. Mehl, and Kate G. Niederhoffer. 2003. “Psychological Aspects of Natural Language Use: Our Words, Our Selves.” _Annual Review of Psychology_, Vol. 54, pp. 547–77.
