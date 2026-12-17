---
title: "What the NLP Suite does"
---

The NLP Suite is a free, open-source set of tools for analyzing and visualizing text, made for humanists and social scientists who do not program. It is built for the corpora they work with: the works of one novelist, a few dozen interviews, a few thousand newspaper articles. It is developed by Roberto Franzosi and a team at Emory University and distributed under the [GNU General Public License v3](https://www.gnu.org/licenses/gpl-3.0.en.html).

# How it works

The NLP Suite menu lists its tools by kind on the left; click a kind to see its tools, or type in **Search all tools** (*topic*, *sentiment*), then open one. Each tool is a window: choose your input (a txt file, a folder of them, or a csv file) and output folder (see [Setting up input and output](<TIPS_NLP_Setup INPUT-OUTPUT options.pdf>)), set its options, and click **RUN**. While it runs, a small window shows the step under way, how many documents it has read and the time so far. The results, csv files, charts and maps, go to the output folder and open when the run ends; the same window then says how many files the run produced, with an **Open folder** button.

![](media/TIPS_NLP_NLP_Suite_Package_description/menu-1.6.58.png)

Help is at three levels: the ⓘ beside a row explains that row, **Read Me** explains the window, and **Open TIPS files** opens pages like this one. Many tools parse the text first, with Stanza (the default), spaCy or Stanford CoreNLP, in the language chosen in **Setup › Parser & language** (see [NLP packages](<TIPS_NLP_NLP software options.pdf>)).

# The tools

**Files and corpora.** Convert pdf (with OCR), Word and other files to txt; check, clean and correct spelling; merge, split and rename files; put dates and newspaper titles in file names; classify files by date or by the entities they name; collect texts from the web and Wikipedia. See [How the NLP Suite handles files](<TIPS_NLP_File handling in NLP Suite.pdf>), [File checker, converter and cleaner](<TIPS_NLP_File checker & converter & cleaner.pdf>), [File merger](<TIPS_NLP_File merger.pdf>), [Web scraping](<TIPS_NLP_Web scraping.pdf>).

**Words and style.** Word clouds; n-grams and co-occurrences over time; stopwords and function words; nouns, verbs and clauses; nominalization; vocabulary richness; sentence complexity and readability; concreteness, iconicity and objectivity; style and the differences between authors. See [Word clouds](<TIPS_NLP_Wordclouds Visualizing word clouds.pdf>), [N-grams](<TIPS_NLP_Ngram (word & character).pdf>), [Style analysis](<TIPS_NLP_Style analysis.pdf>), [Sentence complexity](<TIPS_NLP_Sentence complexity.pdf>).

**Parsers.** The CoNLL table of every word's lemma, part of speech, dependency relation and named entity, and searches on it; named entities with five packages, GLiNER's among them for types you name; coreference; quote attribution. See [The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>), [Named entity recognition](<TIPS_NLP_NER (Named Entity Recognition).pdf>), [Coreference resolution](<TIPS_NLP_Coreference resolution.pdf>), [Searching your texts](<TIPS_NLP_NLP searches.pdf>).

**Topics and meaning.** Topic modeling (BERTopic, Gensim, MALLET); word embeddings (Word2Vec, BERT) and document similarity; word senses (WSI, WSD); WordNet, VerbNet and FrameNet categories; DBpedia, YAGO and dictionary annotators; a text classifier that learns your categories from documents you label. See [Topic modeling](<TIPS_NLP_Topic modeling.pdf>), [Word2Vec](<TIPS_NLP_Word2Vec.pdf>), [Lexical databases](<TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf>), [Text classifier](<TIPS_NLP_Text classifier.pdf>).

**Sentiment and emotion.** Sentiment with BERT and with dictionaries (VADER, ANEW, the hedonometer, SentiWordNet); emotions (NRC, SEANCE); the shape of stories, the arcs of sentiment across a corpus. See [Sentiment analysis](<TIPS_NLP_Sentiment analysis.pdf>), [Shape of stories](<TIPS_NLP_Shape of stories.pdf>).

**Narrative and networks.** Subject-verb-object triplets, who does what to whom; networks of characters and of actors and actions, in Gephi or in the browser; characters' emotion arcs and their movements in space. See [SVO](<TIPS_NLP_SVO extraction and visualization.pdf>), [Character network](<TIPS_NLP_Character network.pdf>), [Gephi](<TIPS_NLP_Gephi network graphs.pdf>).

**Maps.** From the places a text names to maps: extract, geocode (Nominatim or Google) and map (folium, Google Earth Pro, Google Maps); distances; symbolic space. See [Maps (GIS)](<TIPS_NLP_GIS (Geographic Information System).pdf>).

**Charts.** Bar, line, box, bubble and Sankey charts, heat maps, sunbursts, treemaps and timelines from any csv file. See [Charts](<TIPS_NLP_Charts.pdf>).

**PC-ACE and databases.** Analysis of PC-ACE's Access databases and SQL queries. See [PC-ACE](<TIPS_NLP_PC-ACE Access DB Analyzer.pdf>).

Not sure where to start? [Questions and the tools that answer them](<TIPS_NLP_Questions & answers.pdf>) goes from research questions to tools.

# Getting it

Download the zip for Windows or Mac, unzip it and start it: it brings Python, Java and every library the tools use (see [Installing the NLP Suite](https://nlp-suite.github.io/NLP-Suite/start/installation-of-the-nlp-suite/)). A few programs are optional (see [Installing external software](<TIPS_NLP_Setup external software.pdf>)); to run from the source code, see [Running from source](<TIPS_NLP_Running from source.pdf>).
