---
title: "Word sense disambiguation (WSD)"
---

“They had a picnic on the river bank” and “She went to the bank to withdraw cash” use the same word in two senses. This is **polysemy**, and word sense disambiguation (WSD) is the task of deciding which sense a word has in a given sentence.

WSD needs a list of senses to choose from, and the standard one for English is WordNet (Fellbaum 1998; see [Lexical databases](<TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf>)), which lists ten senses of the noun *bank*. Dictionaries divide senses differently, and finely divided ones are hard to tell apart, for machines and for people. Its counterpart, [word sense induction](<TIPS_NLP_Word Sense Induction (WSI).pdf>), needs no list: it finds the senses a word has in your corpus.

# How the NLP Suite disambiguates

The NLP Suite uses the Lesk algorithm (Lesk 1986), in NLTK's version. For each noun and verb, it compares the words of the sentence with the WordNet definition of each of the word's senses, and picks the sense whose definition shares the most words with the sentence. In *pine cone*, the senses of *pine* and *cone* whose definitions both mention *evergreen* and *tree* win.

It then counts the word under that sense's WordNet category, one of 26 for nouns (*noun.person*, *noun.location*, *noun.artifact*, *noun.feeling*…) and 15 for verbs (*verb.motion*, *verb.communication*, *verb.contact*…). The **WordNet, VerbNet & FrameNet** tools do the same aggregation, but give every word its first, most common sense, whatever the sentence: WSD reads the sentence first.

Lesk is simple and transparent, but often wrong: definitions are short, and an overlap of one word can decide. Treat its categories as a rough count, and read a sample of words with their categories before you rely on them.

# Running it

WSD reads a CoNLL table, which you make with **Parsers & annotators** (any parser; see [Stanford CoreNLP CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>)). In the **Semantic analysis** window, choose the table with **Select INPUT csv file** (the button lists the tables found for your corpus), or set it as your INPUT file, and tick **Word sense disambiguation (WSD), from a CoNLL table**.

# What it writes

In a `WSD` subfolder of your output folder, for nouns and for verbs: `NLP_WSD_WordNet_NOUN_…csv`, each noun with its lemma and WordNet category; a `…_frequency.csv` file counting the categories; and a bar chart of them.

For people, places and organizations, which WordNet barely covers, link the names to encyclopedic entries instead with the DBpedia annotator (see [DBpedia annotator](<TIPS_NLP_Annotator DBpedia.pdf>)).

# References

- Fellbaum, Christiane, ed. 1998. *WordNet: An Electronic Lexical Database*. Cambridge, MA: MIT Press.
- Lesk, Michael. 1986. “Automatic Sense Disambiguation Using Machine Readable Dictionaries: How to Tell a Pine Cone from an Ice Cream Cone.” In *Proceedings of SIGDOC '86*, 24–26.
- Navigli, Roberto. 2009. “Word Sense Disambiguation: A Survey.” *ACM Computing Surveys* 41 (2): 10:1–10:69.
