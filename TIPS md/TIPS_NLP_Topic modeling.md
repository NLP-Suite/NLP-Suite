---
title: "Topic modeling"
---

A topic model reads a corpus and finds groups of words that tend to occur in the same documents. Each group is a *topic*: a list of words with weights, such as *chef, kitchen, restaurant, waiters*. The model also says how much of each document comes from each topic. That gives you a quick, distant reading of what a corpus is about. It does not replace reading the documents, but it tells you where to look.

A topic is only a list of words. What it means is your reading of it, and that reading is part of the analysis.

# The three methods

The **Topic modeling** window offers three methods.

- **MALLET** is the classic LDA (Latent Dirichlet Allocation; Blei, Ng and Jordan 2003) in Java. It is fast and its topics are usually the cleanest of the three. MALLET comes with the NLP Suite.
- **Gensim** runs LDA in Python and opens an interactive map of the topics (pyLDAvis, below).
- **BERTopic** works differently: it groups documents by their meaning (BERT sentence embeddings) and names each group by its most distinctive words. It decides the number of topics itself and needs at least 10 documents. With a few long documents, tick **Split documents into sentences**.

For MALLET and Gensim you set the **Number of topics** (default 20). The window can also remove stopwords, model lemmas instead of word forms (*child* for *children*), or use lemmatized nouns only, which often gives clearer topics (Martin and Johnson 2015). MALLET’s **Optimize topic intervals** lets some topics be more common than others; leave it on.

# Your corpus

Put the documents in one folder, as .txt files. What a document is depends on your question: a whole article, a chapter, a paragraph, a diary entry. The model compares documents with each other, so the unit you choose is the unit it can tell apart.

**How many documents?** There is no magic number, but the number of documents matters more than their length. Tens of documents rarely work, even long ones; a few hundred usually do, and results keep improving up to about a thousand. Documents of fewer than about ten words do not work, however many there are. If you have a few long documents, split them into chapters or sections with **File splitter (file content)** (see [File splitter](<TIPS_NLP_File splitter.pdf>)). If you have far too many, sample them.

If your file names carry dates (see [Dates embedded in file names](<TIPS_NLP_Date embedded in filename.pdf>)), you can follow topics over time by charting the composition file by date:

![](media/TIPS_NLP_Topic_modeling/01-0002-07.png)

# Can you trust your topics?

A corpus that meets every rule of thumb can still give topics that do not hold. Two checks take minutes:

1. **Run it twice.** LDA starts from a random point. If the same topics come back with the same words, they belong to your corpus. If they move around, they belong to that run, and no interpretation will fix that. This is the most useful check and the one most often skipped.
2. **Vary the number of topics.** Twenty is a starting point, not a finding. Try 10, 20 and 40 and keep the topics that survive every setting. If most documents end up in a few topics, the number is too low. If the same words appear in several topics, it is too high.

If the topics are unstable, more documents help more than more text: split long documents.

# What the tools write

## MALLET

**NLP-MALLET_Output_Keys.csv** has one row per topic: its number, its weight across the corpus, and its top words. On the five sample book reviews, with five topics:

| Topic | Weight | Keywords |
|---|---|---|
| 0 | 0.00361 | chef tess it’s danler back york book restaurant kitchen young waiters written … |
| 1 | 0.00345 | forest barkskins proulx duke duquet forests good micmac sel trees wife line … |
| 2 | 0.00328 | rowling robin strike career evil it’s book robin’s galbraith harry cedric death … |
| 3 | 0.00489 | rick finder money career father’s fixer number relieved found author suspicion finder’s … |
| 4 | 0.00329 | family abby denny red house tyler children son place it’s he’s i’m … |

The window charts the topic weights:

![](media/TIPS_NLP_Topic_modeling/04-topic_weights.png)

**NLP-MALLET_Output_Composition.csv** has one row per document and one column per topic: the share of the document’s words that came from that topic.

| Document | Topic 0 | Topic 1 | Topic 2 | Topic 3 | Topic 4 |
|---|---|---|---|---|---|
| A Spool of Blue Thread.txt | 0.001% | 0.001% | 0.001% | 0.001% | 99.997% |
| Sweetbitter.txt | 99.998% | 0.001% | 0.001% | 0.001% | 0.001% |
| The Fixer.txt | 0.001% | 0.001% | 0.001% | 99.995% | 0.001% |
| Career of Evil.txt | 0.001% | 0.001% | 99.997% | 0.001% | 0.001% |
| Barkskins.txt | 0.001% | 99.997% | 0.001% | 0.001% | 0.001% |

Here each review gets a topic of its own: with five documents, LDA mostly rediscovers the documents. On a real corpus, documents share topics in varying proportions, and the composition file shows which documents a topic connects.

MALLET also writes the pyLDAvis map described next (**NLP-MALLET_topics_pyLDAvis.html**).

## Gensim

Gensim writes **NLP_Gensim_topic_keywords.csv** and **NLP_Gensim_document_topics.csv** (the same two tables as MALLET’s) and **NLP_Gensim_topic_modeling.html**, the pyLDAvis map:

![](media/TIPS_NLP_Topic_modeling/03-ldavis.png)

On the **left**, each circle is a topic. Its size is how common the topic is; circles close together are topics with similar words. Large circles spread across the map are a good sign; small circles piled on each other suggest too many topics.

On the **right**, the bars are the words of the topic you select: blue is the word’s frequency in the whole corpus, red its frequency within the topic. Hover over a word to see which other topics use it.

![](media/TIPS_NLP_Topic_modeling/03-ldavis_topic1.png)

The **λ slider** changes how the words are ranked (Sievert and Shirley 2014). At λ = 1 they are ranked by how frequent they are in the topic, so common words such as *go*, *new* and *know* come first. Toward λ = 0 they are ranked by how particular they are to the topic. The same topic at λ = 0.2 brings up *finder*, *waiter* and *restaurant*:

![](media/TIPS_NLP_Topic_modeling/03-ldavis_topic1_lambda02.png)

## BERTopic

BERTopic writes **topic_info.csv** (each topic, its size and its words) and **topic_hierarchy.html**, a tree of how the topics merge into broader ones.

# Further reading

- Graham, Shawn, Scott Weingart and Ian Milligan. 2012. “[Getting Started with Topic Modeling and MALLET](https://programminghistorian.org/en/lessons/topic-modeling-and-mallet).” *The Programming Historian*.
- Saxton, Micah. “[Topic Modeling Best Practices](https://msaxton.github.io/topic-model-best-practices/).”

# References

- Blei, David M., Andrew Y. Ng and Michael I. Jordan. 2003. “Latent Dirichlet Allocation.” *Journal of Machine Learning Research* 3: 993–1022.
- Griffiths, Thomas L. and Mark Steyvers. 2004. “Finding Scientific Topics.” *Proceedings of the National Academy of Sciences* 101: 5228–5235.
- Grootendorst, Maarten. 2022. “BERTopic: Neural Topic Modeling with a Class-Based TF-IDF Procedure.” arXiv:2203.05794.
- Martin, Fiona and Mark Johnson. 2015. “More Efficient Topic Modelling Through a Noun Only Approach.” *Proceedings of the Australasian Language Technology Association Workshop*, 111–115.
- Sievert, Carson and Kenneth Shirley. 2014. “LDAvis: A Method for Visualizing and Interpreting Topics.” *Proceedings of the Workshop on Interactive Language Learning, Visualization, and Interfaces*, 63–70.
