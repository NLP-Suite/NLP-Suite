---
title: "Character network"
---

A network of characters shows a story's social world at a glance: who is at its center, which characters form groups, who connects those groups. A common way to build one from text is co-occurrence: two characters are linked when they are named close to each other, and the more often they are, the stronger the link (Hutchinson, Datla and Louwerse 2012 showed that such co-occurrence statistics recover a story's social network).

The NLP Suite builds two networks from the same table:

1. characters **named in the same sentence**;
2. characters **named within 5 words** of each other, also across the end of a sentence.

Every pair of mentions of two different characters counts once, so a sentence naming Harry twice and Ron once adds two to Harry and Ron's link.

# Running it

Open the **CoNLL table analyzer** from the menu, select a CoNLL table (see [The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>)), tick **Advanced CoNLL analyses** and select **Character network (characters named in the same sentence)** from its menu. The table can come from any parser (Stanza, spaCy or Stanford CoreNLP) with NER tags.

# How characters are found and merged

The characters are the PERSON entities of the table, whole names when the table has the Multi-Word Expression column (“Minnie Cooper” is one mention, not two). Names are then folded into one name per character across the corpus, the same way the Character emotion arcs do: titles such as Mr. and possessives are dropped, and a name whose words all appear in a fuller name already seen is folded into it (“Minnie” into “Minnie Cooper”). A name that could belong to two characters is left separate.

**Check the Name variants column of the characters table before you trust the network:** it lists, for each character, every name folded into it and how often each occurs. NER makes mistakes, especially on fiction: a capitalized word at the start of a sentence, a place or a dog can be tagged PERSON.

# What it writes

For each of the two windows (the files of the 5-word window are named NLP_character_network_5_words_...):

- **NLP_character_network_pairs.csv**: each pair of characters, how many times they co-occur and in how many documents;
- **NLP_character_network_characters.csv**: each character, its mentions, its documents and its name variants;
- **NLP_character_network_edges.csv**: one row per co-occurrence, with the sentence and document it comes from; it can be opened in Gephi (see [Gephi network graphs](<TIPS_NLP_Gephi network graphs.pdf>)) and in **Data visualization**;
- an interactive network (.html) of the most frequent characters, to open in the browser: drag the nodes, zoom, hover for the counts.

# Limits

Only names count. A character referred to as “he”, “the barber” or “her husband” adds nothing to the network, so characters who are rarely named are under-counted, and a narrator who is never named is missing. Co-occurrence is not interaction: two characters named in the same sentence may be talking to each other, or one may be thinking of the other far away.

# References

- Hutchinson, Sterling, Vivek Datla and Max M. Louwerse. 2012. “Social Networks Are Encoded in Language.” *Proceedings of the Annual Meeting of the Cognitive Science Society* 34: 491–496.
