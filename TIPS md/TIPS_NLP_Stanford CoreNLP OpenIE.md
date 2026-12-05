---
title: "Open information extraction (CoreNLP OpenIE)"
---

# What is OpenIE?

From the Stanford CoreNLP website ([nlp.stanford.edu/software/openie.html](https://nlp.stanford.edu/software/openie.html)) we read:

Open information extraction (open IE) refers to the **extraction of relation tuples**, typically binary relations, from plain text, such as (Mark Zuckerberg; founded; Facebook). The central difference from other information extraction is that the schema for these relations does not need to be specified in advance; typically the relation name is just the text linking two arguments. For example, Barack Obama was born in Hawaii would create a triple (Barack Obama; was born in; Hawaii), corresponding to the open domain relation was-born-in (Barack-Obama, Hawaii). This software is a Java implementation of an open IE system described in the paper:

Gabor Angeli, Melvin Johnson Premkumar, and Christopher D. Manning. Leveraging Linguistic Structure For Open Domain Information Extraction. In Proceedings of the Association of Computational Linguistics (ACL), 2015.

The system first splits each sentence into a set of entailed clauses. Each clause is then maximally shortened, producing a set of entailed shorter sentence fragments. These fragments are then segmented into OpenIE triples, and output by the system. An illustration of the process is given for an example sentence below:

![](media/TIPS_NLP_Stanford_CoreNLP_OpenIE/0001-07.png)

## System requirements

OpenIE requires Java 8+ to be installed, and generally requires around 50MB of memory in addition to the memory used by the part of speech tagger and dependency parser (and optional named entity recognizer). Stanford CoreNLP recommends running java with around 1gb of memory (2gb if using NER) to be safe (i.e., java -mx1g).

The downloaded NLP Suite brings its own Java. Only if you run the NLP Suite from source code do you need to download and install Java yourself; see [Installing Java](<TIPS_NLP_Java download install run.pdf>).

# Input

The Stanford CoreNLP OpenIE takes in input a single text file or a set of text files in a directory.

## Passive sentences

When you pick Stanford CoreNLP (not OpenIE) in the SVO GUI, the SVO script converts passive sentences to active ones; OpenIE triples are kept as OpenIE produces them. When the passive subject (the agent) of the sentence is not available, the script will insert the default unknown subject as **Inferred_Subject_Passive** (e.g., “A beautiful car was bought” gives Subject: Inferred_Subject_Passive, Verb: bought, Object: car).

# Output

The NLP Suite uses Stanford CoreNLP OpenIE in the SVO script. Contrary to the NLP Suite Stanford CoreNLP parsers, the OpenIE script does not produce in output a CoNLL table. Just a csv file with the SVO triplets.

![](media/TIPS_NLP_Stanford_CoreNLP_OpenIE/0002-10.png)

# References

Klein, Dan and Christopher D. Manning. 2003. “Accurate Unlexicalized Parsing.” _Proceedings of the 41st Meeting of the Association for Computational Linguistics_, pp. 423–430.

Angeli, Gabor, Melvin Johnson Premkumar, and Christopher D. Manning. 2015. “Leveraging Linguistic Structure For Open Domain Information Extraction.” _Proceedings of the Association of Computational Linguistics (ACL)_.

See also [Installing Java](<TIPS_NLP_Java download install run.pdf>), [The Stanford CoreNLP parser](<TIPS_NLP_Stanford CoreNLP parser.pdf>) and [The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>).
