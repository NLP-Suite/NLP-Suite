---
title: "Searching your texts"
---

The NLP Suite searches a corpus in four ways, each in its own window:

| You want | Window | Reads |
|---|---|---|
| the sentences that contain a word or phrase | **Search by word** | txt files |
| a word in a given grammatical role, and the words around it | **CoNLL table analyzer** | a CoNLL table |
| how often words occur over time | **N-grams & co-occurrences**, N-grams viewer | txt files dated in their names |
| how many documents use words together, over time | **N-grams & co-occurrences**, Co-occurrences viewer | txt files |

# Search by word

Under **Search by**, choose **Word(s)** and type the words or phrases (*sheriff*, *coming out*), separated by commas, or **A dictionary's values (csv file)**, one word or phrase per line, chosen with **Select dictionary file**.

The **Search options** menu sets how words match. By default the search is case-sensitive and exact, and looks within each sentence: *sheriff* finds neither *Sheriff* nor *sheriffs*. **Case insensitive** finds both cases; **Partial match** finds *king* in *kingdom*; **Lemmatize** finds every form (*come out*, *came out*, *coming out*), using Stanza; **Search within document** finds the words of a phrase anywhere in the same document rather than the same sentence.

For context, **-K words** and **+K words** extract the words before and after each find, and a word cloud of them. **Extract -K +K sentences** writes the sentences around each find as txt files. **Words must co-occur** keeps only sentences (or documents) with all the words. **Create a subcorpus of the files found** copies the files that contain the words to a `subcorpus_search` folder, a quick way to build a corpus about one subject.

The csv file written lists each find with its sentence, its document, and where in the document it falls.

# Searching the CoNLL table

A word search cannot tell *the mob attacked* from *the mob was attacked*; the parser can. In the **CoNLL table analyzer**, choose the table with its button, tick **Search a token/word**, and type one word (or `*` for any) searched in the **FORM** (the word as written) or the **LEMMA** (its dictionary form, so *brother* finds *brothers*). Then narrow it by part of speech and dependency relation: *mob* as **NN** with **nsubj** finds the mob as the subject of an active verb, with **nsubj:pass** the subject of a passive one. A second pair of menus filters the words in the same sentence: say, the verbs (**VB\***) of which *mob* is the subject.

It writes each find with the words it co-occurs with, their tags and the sentence, charts, and a Gephi network of the searched word and its partners. See [The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>), [POSTAG](<TIPS_NLP_POSTAG (Part of Speech Tags) Stanford CoreNLP.pdf>) and [DEPREL](<TIPS_NLP_DEPREL (Dependency Relations) Stanford CoreNLP.pdf>) for the tags.

# Words over time

The **N-grams viewer** charts how often words occur in each year, quarter or month, for a corpus whose filenames carry a date (see [Date embedded in filename](<TIPS_NLP_Date embedded in filename.pdf>)), per 10,000 words so that busy periods do not dominate. The **Co-occurrences viewer** charts how many documents contain the words together. Both are in **N-grams & co-occurrences**: see [N-gram and co-occurrence viewer](<TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf>).

Both count words, not events. A lynching reported in fifty articles is fifty occurrences of *lynching*, and one long article that repeats the word counts more than ten short ones that each mention a different lynching. Read the documents behind a peak before you call it a trend.

Each of these makes little sense on a single file.
