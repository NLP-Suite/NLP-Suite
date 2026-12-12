---
title: "Word embeddings with BERT"
---

Word2Vec gives a word one vector, whatever sentence it is in: the *bank* of a river and the *bank* that lends money share it. BERT (Devlin et al. 2019) reads a word together with its sentence, so the same word gets a different vector in each sentence it appears in. One vector of *bank* will be near *money* and *loan*, another near *shore* and *river*.

![The two banks, after Gupta (2020)](media/TIPS_NLP_BERT_word_embeddings/0002-00.png)

BERT is also trained in advance, on billions of words of general English, so it knows a great deal about a word before it reads your corpus. Word2Vec knows only what your corpus tells it.

# How the NLP Suite uses BERT

In the **Word embeddings (Word2Vec, BERT)** window, choose **BERT** in the **Method** menu. The window reads every sentence of your corpus with the **Embedding model** set in **Setup › Setup NLP package (parsers & annotators) and corpus language** (all-distilroberta-v1 unless you choose another). A word the model splits into pieces (*un-believ-ably*) gets the average of its pieces. Then each word gets the average of its vectors over all its occurrences: **one vector per word, built from how your corpus uses it**. In a corpus about rivers, *bank* lands near *shore*; in a corpus about loans, near *money*.

One vector per word still mixes a word's senses within the corpus. To tell apart the senses of a word that your corpus uses in several, use **Word sense induction** (see [Word Sense Induction (WSI)](<TIPS_NLP_Word Sense Induction (WSI).pdf>)), which keeps one vector per occurrence and groups them.

The default model is English only; for a corpus in another language, choose a multilingual model in the setup. Before version 1.6.53 each word was read on its own, without a sentence, so its vector was the same whatever the corpus: results from older versions are not comparable.

The window's other settings, the distances and the plots work as for Word2Vec: see [Word2Vec](<TIPS_NLP_Word2Vec.pdf>). Plotting is much slower with BERT; leave **Visualization** at **Do not plot word vectors** unless you need the map, and work from the cosine similarities.

![](media/TIPS_NLP_BERT_word_embeddings/vectors_words.png)

# References

- Devlin, Jacob, Ming-Wei Chang, Kenton Lee and Kristina Toutanova. 2019. “BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding.” In *Proceedings of NAACL-HLT 2019*, 4171–4186.
- Gupta, Lavanya. 2020. “[Differences Between Word2Vec and BERT](https://medium.com/swlh/differences-between-word2vec-and-bert-c08a3326b5d1).” *The Startup*, Medium.
- Reimers, Nils and Iryna Gurevych. 2019. “Sentence-BERT: Sentence Embeddings Using Siamese BERT-Networks.” In *Proceedings of EMNLP-IJCNLP 2019*, 3982–3992.
