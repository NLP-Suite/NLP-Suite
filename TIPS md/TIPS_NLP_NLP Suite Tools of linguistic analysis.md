---
title: "NLP Suite Tools of linguistic analysis"
---

# NLP Suite Tools of Linguistic Analysis

## The NLP Suite main GUI (Graphical User Interface)

When you start the NLP Suite (or run NLP_menu_main.py if you work from source code), the main NLP Suite GUI opens.

![](media/TIPS_NLP_NLP_Suite_Tools_of_linguistic_analysis/0001-05.png)

As the GUI makes clear, the NLP Suite provides two sets of tools: general utility tools and tools for linguistic analysis of texts via Natural Language Processing (NLP). This TIPS file provides a brief introduction to the tools of linguistic analysis. For the general tools, read the TIPS file NLP Suite General tools.

Pick a category on the left (or type in the search box), select a tool and click Open to open its own GUI. The main GUI is only a front end to all the things you can do with the NLP Suite.

## Tools of linguistic analysis

The label groups together a number of tools for dealing with the automatic computational analysis of texts, an approach better known as Natural Language Processing (NLP). The tools, listed under LINGUISTIC ANALYSIS in the menu, are divided into three categories (Corpus, Corpus / document, Sentence) depending upon what they require in input: a corpus of multiple documents, a corpus or a single file. And whatever the input (corpus or single document) the Sentence Analysis Tools allow you to zoom into a more fine-grained analysis of texts at the sentence level.

## _Corpus_

The tools in this group can ONLY be applied to a set of documents in input. They cannot be applied to a single document. Topic modeling with Mallet requires a further download and installation of the freeware Mallet.

![](media/TIPS_NLP_NLP_Suite_Tools_of_linguistic_analysis/0002-03.png)

## _Corpus / document_

The tools under this label are the largest set of NLP tools in the Suite. At the heart of the group are the parsers and annotators (**Stanford CoreNLP**, **spaCy** and **Stanza**, chosen in Setup; CoreNLP also brings the coreference, gender, date and quote annotators). The parser produces in output the CoNLL table which is the basis of a large number of analytical tools in the NLP Suite (e.g., clausal analysis, noun and verb analysis). You will also find here such tools as Sentiment or Concreteness analysis or the SVO (Subject-Verb-Object) extractor.

![](media/TIPS_NLP_NLP_Suite_Tools_of_linguistic_analysis/0002-06.png)

## _Sentence_

This category holds one entry, Sentence analysis (ALL options GUI), which opens a GUI gathering the tools that allow you to go deeper into the analysis of texts. Instead of broad, sweeping views of your corpus afforded by Topic modeling tools or the Co-Occurrences VIEWER, the sentence-level tools act more like a microscope rather than a telescope. By visualizing the behavior of various textual indicators by sentence index, the tools give you a way to explore the tempo of writing.

![](media/TIPS_NLP_NLP_Suite_Tools_of_linguistic_analysis/0003-02.png)
