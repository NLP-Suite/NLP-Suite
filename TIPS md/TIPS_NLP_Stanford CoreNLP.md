---
title: "Stanford CoreNLP: the parser, languages, speed and accuracy, memory"
---

A parser works out the grammar of each sentence: which word is the subject of which verb, which phrase modifies which noun. In “Tom ate an apple”, *Tom* is the subject (nsubj) of *ate* and *apple* its object (obj). Almost every analysis in the Suite starts from that: subject-verb-object triplets, clauses, sentence complexity, the nouns and verbs that are counted. Stanford CoreNLP (Manning et al. 2014) is one of the three parser packages the Suite runs, with Stanza and spaCy (see [NLP packages](<TIPS_NLP_NLP software options.pdf>)).

# Choosing it

Choose **Stanford CoreNLP** as the package in the Parser & language setup. Stanza is the default for new users: it needs no Java and covers far more languages. Choose CoreNLP when you need what only it has: the gender, quote and normalized date annotators, OpenIE, and its coreference (see [Stanford CoreNLP annotators](<TIPS_NLP_Stanford CoreNLP annotators.pdf>)).

CoreNLP is a separate download: install it with **Set up…** beside **External software** in the menu’s Setup card (see [Setup external software](<TIPS_NLP_Setup external software.pdf>)). It is written in Java, which the NLP Suite zips for Windows and Mac include; running from source, install Java 17 (see [Running from source](<TIPS_NLP_Running from source.pdf>)).

The setup offers two CoreNLP parsers:

- **Probabilistic Context Free Grammar (PCFG)** (Klein and Manning 2003) builds the phrase-structure tree of each sentence and reads the dependencies off it. It also gives each clause its type (the **Clause Tag** column), which Clause analysis uses.
- **Neural Network** (Chen and Manning 2014) predicts the dependencies directly. It is faster, but writes no clause tags.

# Running it

In **Parsers & annotators** (from the menu), choose a txt file or a folder of them, select **Parser (CoNLL table)** and the parser, and click **Run**. **Export json file** keeps CoreNLP's own output as well.

The result is the CoNLL table, a csv file with a row per word: its form, lemma, part of speech, NER tag, the word it depends on and the relation, its clause tag, and the sentence and document it comes from (and the date, when the filenames carry one). See [The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>).

To check a sentence the parser seems to have got wrong, paste it into the [CoreNLP online demo](https://stanfordnlp.github.io/CoreNLP/demo.html).

# Languages

CoreNLP parses Arabic, Chinese, English, French, German, Hungarian, Italian and Spanish; the setup offers all but French. Not every annotator exists for every language (CoreNLP's [human languages page](https://stanfordnlp.github.io/CoreNLP/human-languages.html) has the table). For a language other than English, download its model jar, the one whose version matches your CoreNLP, from that page and put it in the CoreNLP folder; the Suite offers to open the page when the jar is missing. For other languages, use Stanza (66 languages; Qi et al. 2020).

# Speed and accuracy

No package is best at everything. Al Omran and Treude (2017) found that “the choice of the best NLP library depends on the task and the source”, and that most papers that used one never said why. In comparisons, CoreNLP is always among the contenders and usually among the best: for part-of-speech tags (Xue and Zhang 2020), for named entities, also in OCRed text (Rodriquez et al. 2012; Atdağ and Labatut 2013; Ruokolainen and Kettunen 2020), for dependency parsing (Choi et al. 2015) and for coreference (Beheshti et al. 2017). spaCy is much faster (Choi et al. 2015); Stanza is more accurate than both on many tasks but slower than spaCy (Qi et al. 2020).

Accuracy depends on the text more than on the package. CoreNLP's part-of-speech tagger is right about 97% of the time on the *Wall Street Journal* it was trained on (Toutanova et al. 2003), 86% on tweets (Gimpel et al. 2011) and 74% on African American Vernacular English (Jørgensen et al. 2016). Every parser does worse on long sentences, ill-formed sentences, OCR errors and text unlike its training data, and NER does worse on names that are not capitalized and on names from groups underrepresented in the training data (Mishra et al. 2020). Check a sample of your own corpus.

# Memory

CoreNLP can use a lot of memory, and when it runs out it stops. Three things decide how much (CoreNLP's [memory and time page](https://stanfordnlp.github.io/CoreNLP/memory-time.html)):

- **The annotators.** Tokenizing takes almost nothing; parsing and above all coreference take gigabytes. If a run fails, run fewer annotators, or the neural network parser instead of PCFG.
- **The document.** A whole document is held in memory. The setup's **Document length** (90,000 characters by default) splits longer documents into parts before parsing; splitting a novel into chapters yourself is better still (see [File splitter](<TIPS_NLP_File splitter.pdf>)).
- **The longest sentence.** The PCFG parser's memory grows with the square of the sentence length. **Sentence length** (100 words by default) leaves longer sentences unparsed. Texts without sentence punctuation (OCR, transcripts, lists) produce enormous “sentences”; clean them first.

**Memory** in the Parser & language setup is the most CoreNLP may use, in GB (4 by default; less than 4 counts as 4). Keep it at no more than half the memory of your computer. The Suite warns you when the computer has less than 10 GB. To see how much yours has: on a Mac, Apple menu › **About This Mac**; on Windows, **Settings** › **System** › **About**, *Installed RAM*.

# References

- Al Omran, Fouad Nasser A. and Christoph Treude. 2017. “Choosing an NLP Library for Analyzing Software Documentation: A Systematic Literature Review and a Series of Experiments.” In *Proceedings of the 14th International Conference on Mining Software Repositories*, 187–197. IEEE.
- Atdağ, Samet and Vincent Labatut. 2013. “A Comparison of Named Entity Recognition Tools Applied to Biographical Texts.” In *2nd International Conference on Systems and Computer Science*, 228–233. IEEE.
- Beheshti, Seyed-Mehdi-Reza, Boualem Benatallah, Srikumar Venugopal, Seung Hwan Ryu, Hamid Reza Motahari-Nezhad and Wei Wang. 2017. “A Systematic Review and Comparative Analysis of Cross-Document Coreference Resolution Methods and Tools.” *Computing* 99: 313–349.
- Chen, Danqi and Christopher D. Manning. 2014. “A Fast and Accurate Dependency Parser Using Neural Networks.” In *Proceedings of the 2014 Conference on Empirical Methods in Natural Language Processing*, 740–750.
- Choi, Jinho D., Joel Tetreault and Amanda Stent. 2015. “It Depends: Dependency Parser Comparison Using a Web-Based Evaluation Tool.” In *Proceedings of the 53rd Annual Meeting of the Association for Computational Linguistics*, 387–396.
- Gimpel, Kevin, et al. 2011. “Part-of-Speech Tagging for Twitter: Annotation, Features, and Experiments.” In *Proceedings of the 49th Annual Meeting of the Association for Computational Linguistics*, 42–47.
- Jørgensen, Anna, Dirk Hovy and Anders Søgaard. 2016. “Learning a POS Tagger for AAVE-like Language.” In *Proceedings of NAACL-HLT 2016*, 1115–1120.
- Klein, Dan and Christopher D. Manning. 2003. “Accurate Unlexicalized Parsing.” In *Proceedings of the 41st Annual Meeting of the Association for Computational Linguistics*, 423–430.
- Manning, Christopher D., Mihai Surdeanu, John Bauer, Jenny Finkel, Steven J. Bethard and David McClosky. 2014. “The Stanford CoreNLP Natural Language Processing Toolkit.” In *Proceedings of the 52nd Annual Meeting of the Association for Computational Linguistics: System Demonstrations*, 55–60.
- Mishra, Shubhanshu, Sijun He and Luca Belli. 2020. “Assessing Demographic Bias in Named Entity Recognition.” arXiv:2008.03415.
- Qi, Peng, Yuhao Zhang, Yuhui Zhang, Jason Bolton and Christopher D. Manning. 2020. “Stanza: A Python Natural Language Processing Toolkit for Many Human Languages.” In *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics: System Demonstrations*, 101–108.
- Rodriquez, Kepa Joseba, Mike Bryant, Tobias Blanke and Magdalena Luszczynska. 2012. “Comparison of Named Entity Recognition Tools for Raw OCR Text.” In *Proceedings of KONVENS 2012*, 410–414.
- Ruokolainen, Teemu and Kimmo Kettunen. 2020. “Name the Name: Named Entity Recognition in OCRed 19th and Early 20th Century Finnish Newspaper and Journal Collection Data.” In *Proceedings of the Digital Humanities in the Nordic Countries 5th Conference*, 137–156.
- Toutanova, Kristina, Dan Klein, Christopher D. Manning and Yoram Singer. 2003. “Feature-Rich Part-of-Speech Tagging with a Cyclic Dependency Network.” In *Proceedings of HLT-NAACL 2003*, 173–180.
- Xue, Xiaorui and Jiansong Zhang. 2020. “Evaluation of Seven Part-of-Speech Taggers in Tagging Building Codes: Identifying the Best Performing Tagger and Common Sources of Errors.” In *Construction Research Congress 2020*, 498–507. ASCE.
