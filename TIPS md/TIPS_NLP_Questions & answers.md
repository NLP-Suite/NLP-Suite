---
title: "Questions and the tools that answer them"
---

Humanists and social scientists come to text with questions, not with tool names. This page goes from the question to the window that answers it, and to the page that explains it. Each window is in the NLP Suite menu, or a search away in **Search all tools**.

# Before you start

**What files do I need?** Plain text (.txt), one document to a file, in utf-8. The **File checker, converter & cleaner** turns pdf, Word and rtf files into txt and checks them (see [Converting pdf files](<TIPS_NLP_pdf converters.pdf>), [Text encoding](<TIPS_NLP_Text encoding (utf-8).pdf>)). A date in each file name (*The New York Times_12-01-1992*) lets many tools chart results over time (see [Dates embedded in file names](<TIPS_NLP_Date embedded in filename.pdf>)).

**How many documents?** Most tools work on one document or a folder of them. Topic modeling, embeddings, the shape of stories and the text classifier need many: dozens at least, better hundreds.

# Questions

| Question | Window | Page |
|---|---|---|
| How big is my corpus, how long its documents and sentences? | Corpus statistics | [Statistics tools](<TIPS_NLP_Statistical tools.pdf>) |
| What is my corpus about? | Topic modeling | [Topic modeling](<TIPS_NLP_Topic modeling.pdf>) |
| Which words, and which pairs and triples of words, are most frequent, and how do they change over time? | N-grams & co-occurrences; Word clouds | [N-grams](<TIPS_NLP_Ngram (word & character).pdf>), [Word clouds](<TIPS_NLP_Wordclouds Visualizing word clouds.pdf>) |
| Where does a word appear, and in which sentences? | Search by word | [Searching your texts](<TIPS_NLP_NLP searches.pdf>) |
| Which words are nouns, verbs or adjectives, subjects or objects? Which adjectives go with *princess*, which with *prince*? | Parsers & annotators; CoNLL table analyzer | [The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>) |
| Who acts, who is acted upon? Does a text use the passive, turn actions into nouns, deny agency? | CoNLL table analyzer; Nominalization | [Verb analysis](<TIPS_NLP_Verb analysis.pdf>), [Nominalization](<TIPS_NLP_Nominalization.pdf>) |
| Who did what to whom, where and when? | Subject-verb-object (SVO) | [SVO](<TIPS_NLP_SVO extraction and visualization.pdf>) |
| Who is *he*? | Coreference resolution | [Coreference resolution](<TIPS_NLP_Coreference resolution.pdf>) |
| Which people, places and organizations does a text name? | Named entity recognition (NER) | [Named entity recognition](<TIPS_NLP_NER (Named Entity Recognition).pdf>) |
| Who speaks, in quoted speech? | CoNLL table analyzer; Parsers & annotators (CoreNLP) | [Quote attribution](<TIPS_NLP_Quote attribution.pdf>) |
| Which characters appear together, and how do their feelings change? | CoNLL table analyzer; Narrative analysis | [Character network](<TIPS_NLP_Character network.pdf>), [Character emotion arcs](<TIPS_NLP_Character emotion arcs.pdf>) |
| Where do the stories happen? | Maps from texts (GIS) | [Maps (GIS)](<TIPS_NLP_GIS (Geographic Information System).pdf>) |
| Which words are used like *woman*, and which like *man*? | Word embeddings (Word2Vec, BERT) | [Word2Vec](<TIPS_NLP_Word2Vec.pdf>) |
| Do the verbs cluster into kinds, motion or communication? | WordNet, VerbNet & FrameNet | [Lexical databases](<TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf>) |
| Are the people a text names men or women? | Gender annotator | [Stanford CoreNLP annotators](<TIPS_NLP_Stanford CoreNLP annotators.pdf>) |
| What sentiments and emotions do the texts express? | Sentiment analysis | [Sentiment analysis](<TIPS_NLP_Sentiment analysis.pdf>) |
| Do the stories fall into a few shapes, rags to riches or man in a hole? | Shape of stories | [Shape of stories](<TIPS_NLP_Shape of stories.pdf>) |
| How does an author write? How rich the vocabulary, how complex the sentences, how readable the text? | Style analysis | [Style analysis](<TIPS_NLP_Style analysis.pdf>), [Sentence complexity](<TIPS_NLP_Sentence complexity.pdf>) |
| Can a program sort the rest of my documents into the categories I gave some of them? | Text classifier | [Text classifier](<TIPS_NLP_Text classifier.pdf>) |
| What does the web know about the people and places a text names? | Knowledge graphs | [DBpedia annotator](<TIPS_NLP_Annotator DBpedia.pdf>) |

# Showing the results

Every tool writes charts of its results. To make your own from any csv file, open **Data visualization** and choose the **Kind of chart**: bar and pie charts, box plots, Sankey diagrams and networks of relations, sunbursts and treemaps of categories within categories, timelines, maps (see [Charts](<TIPS_NLP_Charts.pdf>), [Network graphs with Gephi](<TIPS_NLP_Gephi network graphs.pdf>)). The **HTML annotator** colors chosen words in the text itself, names by gender or words from a dictionary (see [HTML annotators](<TIPS_NLP_Annotator.pdf>)).
