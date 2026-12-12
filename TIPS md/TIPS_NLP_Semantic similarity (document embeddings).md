---
title: "Semantic similarity between documents"
---

Two book reviews can share almost no words and still be about the same kind of thing. Document embeddings measure that: each document becomes one vector, a list of a few hundred numbers placed so that texts with similar meanings lie close together, and the closeness of two vectors (their cosine similarity) is how alike the documents are. Word embeddings (see [Word2Vec](<TIPS_NLP_Word2Vec.pdf>)) do the same for single words.

# Running it

Open **Document embeddings (semantic similarity & clustering) (SBERT)** from the menu (it is also in **Semantic analysis**), choose a folder of at least two txt files, tick **Document embeddings: semantic similarity & clustering (SBERT)** and click **Run**.

The vectors come from a Sentence-BERT model (Reimers and Gurevych 2019), a BERT network trained so that one vector stands for a whole passage. The default is bge-small-en-v1.5 (English; about 130 MB, downloaded the first time, so the first run needs the internet); choose another, for another language, as the **Embedding model** in the Parser & language setup.

The model reads only the beginning of each document: 512 tokens, about 350 to 400 English words, for bge-small. A novel is compared by its first pages. To compare whole long documents, split them first with the **File splitter** (see [File splitter](<TIPS_NLP_File splitter.pdf>)) and compare the parts.

# What it writes

In a `semantic_similarity` folder in the output directory:

- `NLP_semantic_similarity_matrix.csv`: the cosine similarity of every pair of documents.
- `NLP_semantic_similarity_heatmap.html`: the same matrix as an interactive heatmap; the brightest cells are the most alike pairs.
- `NLP_semantic_clusters.csv`: the documents grouped by K-means into between 2 and 10 clusters, the number that gives the best silhouette score (how much closer the documents are to their own cluster than to the next one).

Part of the matrix for the sample texts (bge-small):

| | Faulkner | Murphy | *Three Little Pigs* | review of *Barkskins* | review of *Career of Evil* |
|---|---|---|---|---|---|
| Bunin, *Gentle breath* | 0.72 | 0.64 | 0.61 | 0.61 | 0.67 |
| Faulkner, *Dry September* | | 0.60 | 0.64 | 0.60 | 0.61 |
| review of *A Spool of Blue Thread* | 0.60 | 0.57 | 0.58 | 0.65 | 0.63 |

No pair is near 0: every pair of English prose texts has something in common, and with this model the sample's similarities all fall between 0.47 and 0.72. Read the numbers against each other, not against a fixed scale: the two short stories by Bunin and Faulkner are the closest pair, the book reviews are closer to each other than to the stories, and *Professor Dumbass* (a satire of a lecture tour) is the farthest from everything. Scores from different models do not compare.

# When to use it

- Find near-duplicates and reprints (the same wire story in several newspapers), and the documents unlike all the others.
- Group a corpus by theme without deciding the themes beforehand, beside topic modeling (see [Topic modeling](<TIPS_NLP_Topic modeling.pdf>)), which describes each theme by its words where this only measures distance.
- Find texts that say the same thing in different words, where counts of shared words or n-grams miss it. TF-IDF similarity, in **Statistics: sentences, words, lines**, is the word-count version (see [TF-IDF, lexical diversity and word frequency](<TIPS_NLP_Corpus text analysis tools.pdf>)).

Check what the model found by reading a few documents from each cluster. A model trained on today's web text may group documents by genre or register (reviews with reviews) before subject.

# References

- Reimers, Nils and Iryna Gurevych. 2019. “Sentence-BERT: Sentence Embeddings Using Siamese BERT-Networks.” In *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP-IJCNLP)*, 3982–3992. Hong Kong: Association for Computational Linguistics.
- Xiao, Shitao, Zheng Liu, Peitian Zhang and Niklas Muennighoff. 2023. “C-Pack: Packaged Resources to Advance General Chinese Embedding.” arXiv:2309.07597. (The BGE models.)
