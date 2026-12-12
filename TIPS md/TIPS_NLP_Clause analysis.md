---
title: "Clause analysis"
---

A sentence is built of clauses, and clauses of phrases. In “When the bell rang, all the children ran out of the classroom,” *all the children ran out of the classroom* is the main clause and *when the bell rang* a subordinate clause of time; *the children* is a noun phrase, *out of the classroom* a prepositional phrase. Clause analysis counts these units. Long, embedded, inverted sentences read differently from short, simple ones, and the mix of clause types is part of a writer's style (see [Style analysis](<TIPS_NLP_Style analysis.pdf>)): successful novels use more subordinate and inverted clauses than unsuccessful ones (Ashok, Feng and Choi 2013).

# Which parsers give clause tags

Clause tags come from a **constituency** parse, which brackets a sentence into nested phrases, not from the **dependency** parse every parser gives (word-to-word links: subject, object). Stanza (with its constituency parser) and Stanford CoreNLP's PCFG parser give them, in the **Clause Tag** column of the CoNLL table; CoreNLP's neural parser and spaCy do not. Choose the parser in **Setup › Setup NLP package (parsers & annotators) and corpus language** before you parse. The tags are those of the Penn Treebank (Bies et al. 1995).

# Running it

In the **CoNLL table analyzer**, choose the table, tick **Basic CoNLL analyses** and choose **Clause analysis** in its menu (or **All analyses**). It writes, in your output folder, the list of clause tags by sentence and their frequency in the corpus, with a bar chart of the frequency of each type.

# Clause tags

| Tag | Meaning |
|---|---|
| S | **Sentence** – simple declarative clause, i.e. one that is not introduced by a (possibly empty) subordinating conjunction or a wh-word and that does not exhibit subject-verb inversion. |
| SBAR | **Subordinate clause**. Clause introduced by a (possibly empty) subordinating conjunction. |
| SBARQ | Direct question introduced by a wh-word or a wh-phrase. Indirect questions and relative clauses should be bracketed as SBAR, not SBARQ. <br>John shuddered to think what the neighbors would say… <br>May wondered who else had a key to the door… |
| SINV | Inverted declarative sentence, i.e. one in which the subject follows the tensed verb or modal. <br>“‘You will beat them,’ he said, and – marking the town of Preston with his thumbnail on the map – ‘you will beat them there!’ And on November 13, **beaten there they were**.” Winston Churchill, The Birth of Britain |
| SQ | Inverted yes/no question, or main clause of a wh-question, following the wh-phrase in SBARQ. <br>Where was John, and what was he doing? |

# Phrase tags

| Tag | Meaning |
|---|---|
| ADJP | Adjective Phrase. |
| ADVP | Adverb Phrase. |
| CONJP | Conjunction Phrase. |
| FRAG | Fragment. |
| INTJ | Interjection. Corresponds approximately to the part-of-speech tag UH. |
| LST | List marker. Includes surrounding punctuation. |
| NAC | Not a Constituent; used to show the scope of certain prenominal modifiers within an NP. |
| NP | Noun Phrase. |
| NX | Used within certain complex NPs to mark the head of the NP. Corresponds very roughly to N-bar level but used quite differently. |
| PP | Prepositional Phrase. |
| PRN | Parenthetical. |
| PRT | Particle. Category for words that should be tagged RP. |
| QP | Quantifier Phrase (i.e. complex measure/amount phrase); used within NP. |
| RRC | Reduced Relative Clause. |
| UCP | Unlike Coordinated Phrase. |
| VP | Verb Phrase. |
| WHADJP | Wh-adjective Phrase. Adjectival phrase containing a wh-adverb, as in how hot. |
| WHAVP | Wh-adverb Phrase. Introduces a clause with an NP gap. May be null (containing the 0 complementizer) or lexical, containing a wh-adverb such as how or why. |
| WHNP | Wh-noun Phrase. Introduces a clause with an NP gap. May be null (containing the 0 complementizer) or lexical, containing some wh-word, e.g. who, which book, whose daughter, none of which, or how many leopards. |
| WHPP | Wh-prepositional Phrase. Prepositional phrase containing a wh-noun phrase (such as of which or by whose authority) that either introduces a PP gap or is contained by a WHNP. |
| X | Unknown, uncertain, or unbracketable. X is often used for bracketing typos and in bracketing the...the-constructions. |
| 0 | Zero variant of “that” in subordinate clause. |

## Prepositional phrases

A prepositional phrase (PP) is a preposition and its object: *with the long hair*, *on the table*, *in the morning*. It says where, when, why or which: “the girl *with the long hair*”, “I run *in the morning*.” Literary novels have more prepositional phrases than popular ones, since description is largely built of them (Jautze et al. 2013).

# What clauses say about style

Sentences can be constructed in very different ways, with a mixture of the different types of clauses, of different types of combinations of phrase types. As John O’Hayre writes in his _Gobbledygook Has Gotta Go_ (1966):

> Well-handled inversion (SINV tag) makes for true and interesting variety. Winston Churchill, a master of the long sentence, was also a master of the inverted sentence; see how effectively he uses inversion in this sentence from The Birth of Britain: “‘You will beat them,’ he said, and – marking the town of Preston with his thumbnail on the map – ‘you will beat them there!’ And on November 13, beaten there they were.”

Counts of clause types, inversion (SINV) among them, are one way to measure that.

# Other measures of sentences

The **Sentence analysis** window has more: **Compute sentence length**, **Sentence complexity** (the depth of each sentence's parse; see [Sentence complexity](<TIPS_NLP_Sentence complexity.pdf>)), **Sentence/text readability (textstat)** (see [Text readability](<TIPS_NLP_Text readability.pdf>)), and **Visualize sentence structure (dependency tree)**, which draws each sentence's parse:

![](media/TIPS_NLP_Clause_analysis/image2.png)

# References

- Ashok, Vikas Ganjigunte, Song Feng and Yejin Choi. 2013. “Success with Style: Using Writing Style to Predict the Success of Novels.” In *Proceedings of EMNLP 2013*, 1753–1764.
- Bies, Ann, Mark Ferguson, Karen Katz and Robert MacIntyre. 1995. *Bracketing Guidelines for Treebank II Style: Penn Treebank Project*. University of Pennsylvania.
- Jautze, Kim, Corina Koolen, Andreas van Cranenburgh and Hayco de Jong. 2013. “From High Heels to Weed Attics: A Syntactic Investigation of Chick Lit and Literature.” In *Proceedings of the Second Workshop on Computational Linguistics for Literature*, 72–81.
- O’Hayre, John. 1966. *Gobbledygook Has Gotta Go*. Washington, DC: U.S. Government Printing Office.
