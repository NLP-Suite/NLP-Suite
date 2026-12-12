---
title: "The CoNLL table"
---

A parser reads each sentence and writes down, for every word, what it is and how it attaches to the rest of the sentence. The NLP Suite stores that as a **CoNLL table**, a csv file with one row per word. It is the table most of the suite's analyses read: searches by part of speech, nouns and verbs, clauses, who did what to whom, places to map.

The name comes from the shared tasks of the Conference on Computational Natural Language Learning (CoNLL), whose tab-separated format, now CoNLL-U (Nivre et al. 2020), is the standard for parsed text. The suite's table keeps the core of that format in a csv file you can open in Excel.

# One sentence

From the sample newspaper article on the Hinesville lynching, “Last night a band of armed men overpowered the deputy sheriff,” as Stanza parses it (the document columns left out):

| ID | Form | Lemma | POS | NER | Head | DepRel |
|---|---|---|---|---|---|---|
| 1 | Last | last | JJ | B-TIME | 2 | amod |
| 2 | night | night | NN | E-TIME | 8 | obl:unmarked |
| 3 | a | a | DT | O | 4 | det |
| 4 | band | band | NN | O | 8 | nsubj |
| 5 | of | of | IN | O | 7 | case |
| 6 | armed | armed | JJ | O | 7 | amod |
| 7 | men | man | NNS | O | 4 | nmod |
| 8 | overpowered | overpower | VBD | O | 0 | root |
| 9 | the | the | DT | O | 11 | det |
| 10 | deputy | deputy | NN | O | 11 | compound |
| 11 | sheriff | sheriff | NN | O | 8 | obj |
| 12 | . | . | . | O | 8 | punct |

Read it through the **Head** column. *Overpowered* has head 0: it is the root of the sentence. *Band* points to 8 as its **nsubj**, the subject of *overpowered*; *sheriff* points to 8 as its **obj**, the object. So the table says, in a form a program can search, that a band of men overpowered a sheriff. *Men* attaches to *band*, *armed* to *men*, and *last night* is the time, both by its relation to the verb and by its NER tag.

# The columns

- **ID**: the word's position in its sentence, from 1.
- **Form**: the word as written. **Lemma**: its dictionary form (*men* → *man*, *overpowered* → *overpower*).
- **POS**: the part of speech, as a Penn Treebank tag: NN a noun, NNS a plural noun, VBD a verb in the past, JJ an adjective, DT a determiner (see [POSTAG](<TIPS_NLP_POSTAG (Part of Speech Tags) Stanford CoreNLP.pdf>)).
- **NER**: the kind of named entity the word belongs to (PERSON, CITY, DATE…), or O for none. Stanza marks the words of an entity B- (beginning), I- (inside), E- (end) or S- (a single word), so *Last night* is B-TIME, E-TIME; Stanford CoreNLP writes TIME on both (see [NER tags across packages](<TIPS_NLP_NER tags across packages.pdf>)).
- **Head**: the ID of the word this one depends on; 0 for the root, one per sentence.
- **DepRel**: the dependency relation to the head: nsubj the subject, obj the object, amod an adjective modifying a noun, and so on (see [DEPREL](<TIPS_NLP_DEPREL (Dependency Relations) Stanford CoreNLP.pdf>)).
- **Deps**: secondary dependencies (Stanford CoreNLP only).
- **Clause Tag**: the type of clause or phrase the word heads (S, SBAR, NP, VP…), from a constituency parse: Stanford CoreNLP's PCFG parser and Stanza fill it, CoreNLP's neural parser and spaCy do not (see [Clause analysis](<TIPS_NLP_Clause analysis.pdf>)).
- **Record ID**, **Sentence ID**, **Document ID** and **Document**: where the word is in the corpus. The Document column links to the file.

Stanza adds a column of morphological features and one for multi-word expressions; spaCy adds the sentence itself. The **CoNLL table analyzer** brings every table to the same columns when it reads it.

# Making and using the table

Make the table with **Parsers & annotators**: choose **Parser** in its **Task** menu and Run. The parser is the one set in **Setup › Setup NLP package (parsers & annotators) and corpus language** (Stanford CoreNLP, Stanza or spaCy); see [Stanford CoreNLP](<TIPS_NLP_Stanford CoreNLP.pdf>). On a corpus of any size, parsing is the slow step, so do it once and point the tools that need a table at the file it wrote, `NLP_CoreNLP_…_CoNLL.csv` or its Stanza or spaCy equivalent.

The **CoNLL table analyzer** searches the table and counts its nouns, verbs, clauses and function words (see [NLP searches](<TIPS_NLP_NLP searches.pdf>)). Other tools read it too: word sense disambiguation, the WordNet categories, word clouds colored by part of speech.

A parser is a statistical model and makes mistakes, more of them in old or unusual prose, in headlines, and in long sentences. Before you count a column, read the rows behind a few of your counts.

# References

- Klein, Dan and Christopher D. Manning. 2003. “Accurate Unlexicalized Parsing.” In *Proceedings of the 41st Annual Meeting of the Association for Computational Linguistics*, 423–430.
- Nivre, Joakim, Marie-Catherine de Marneffe, Filip Ginter, et al. 2020. “Universal Dependencies v2: An Evergrowing Multilingual Treebank Collection.” In *Proceedings of LREC 2020*, 4034–4043.
- Qi, Peng, Yuhao Zhang, Yuhui Zhang, Jason Bolton and Christopher D. Manning. 2020. “Stanza: A Python Natural Language Processing Toolkit for Many Human Languages.” In *Proceedings of ACL 2020: System Demonstrations*, 101–108.
