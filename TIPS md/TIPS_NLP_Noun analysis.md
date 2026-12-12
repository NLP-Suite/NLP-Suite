---
title: "Noun analysis"
---

Nouns name the people, things and ideas a text is about, and how a text uses them says who acts and who is acted upon. The CoNLL table records three things about every noun: its part of speech (POS), its role in the sentence (DepRel) and, for names, its kind of entity (NER). Noun analysis counts all three.

# What the table records

**Kind of noun** (POS, Penn Treebank tags): NN a singular or mass noun (*door*, *police*), NNS a plural (*doors*), NNP a singular proper noun (*John*), NNPS a plural proper noun (*Vikings*). A text dense in proper nouns is about particular people and places, news more than fiction; check them against the NER column, where most should be PERSON, ORGANIZATION or a place.

**Role in the sentence** (DepRel, Universal Dependencies):

- **nsubj**, the subject of an active verb: *Clinton* in “Clinton defeated Dole.”
- **nsubj:pass**, the subject of a passive verb: *Dole* in “Dole was defeated by Clinton.”
- **obj**, the direct object: *apple* in “John gave Lucy an apple”; **iobj**, the indirect object: *Lucy*.
- **obl**, a noun attached to the verb through a preposition: *jail* in “they took him from the jail.”

The roles are where agency shows. Do some social actors (*the mob*, *the negro*, *the sheriff*) end up as subjects, doing things, and others as objects or passive subjects, having things done to them? Together with the passive voice (see [Verb analysis](<TIPS_NLP_Verb analysis.pdf>)) and nominalization (see [Nominalization](<TIPS_NLP_Nominalization.pdf>)), these counts measure who a text makes responsible (Franzosi, De Fazio and Vicari 2012).

The share of nouns is also a mark of style and of its authors: writing with more nouns, especially concrete ones, has been associated with men, and writing with more verbs with women (Chung and Pennebaker 2007; see [Style analysis](<TIPS_NLP_Style analysis.pdf>)). How concrete the nouns are can be measured too: see [Concreteness of language](<TIPS_NLP_Language concreteness analysis.pdf>).

# Running it

In the **CoNLL table analyzer**, choose the table, tick **Basic CoNLL analyses** and choose **Noun analysis** (or **All analyses**). It writes, with a chart for each, the frequency of the nouns as written and as lemmas, of their POS tags, of their NER tags and of their DepRel tags.

To find one noun in one role, for instance every sentence where *mob* is a subject, use the search of the same window instead (see [Searching your texts](<TIPS_NLP_NLP searches.pdf>)). To group the nouns into categories (person, artifact, location), see [Lexical databases](<TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf>).

# References

- Chung, Cindy and James W. Pennebaker. 2007. “The Psychological Functions of Function Words.” In *Social Communication*, edited by Klaus Fiedler, 343–359. New York: Psychology Press.
- Franzosi, Roberto, Gianluca De Fazio and Stefania Vicari. 2012. “Ways of Measuring Agency: An Application of Quantitative Narrative Analysis to Lynchings in Georgia (1875–1930).” *Sociological Methodology* 42: 1–42.
