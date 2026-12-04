---
title: "NER (Named Entity Recognition) Annotator"
---

The CoNLL table, produced in output (in csv format) by the parser you select in the NLP Suite setup (Stanford CoreNLP, Klein and Manning 2003; Stanza or spaCy), contains a field NER (Named Entity Recognition). NER can also be obtained without running the full parser, from the NER GUI, which offers BERT (the default), GLiNER, spaCy, Stanford CoreNLP and Stanza. BERT, GLiNER, spaCy and Stanza use the 18 OntoNotes tags; Stanford CoreNLP uses the classes below. See the TIPS “NER tags across packages” for how the tags compare.

For English, the Stanford CoreNLP, by default through the NERClassifierCombiner annotator (Finkel, Grenager and Manning 2005), recognizes the following NER values: named (PERSON, LOCATION, ORGANIZATION, MISC), numerical (MONEY, NUMBER, ORDINAL, PERCENT), and temporal (DATE, TIME, DURATION, SET) entities (12 classes). Adding the regexner annotator and its supplied RegexNER pattern files adds support for the fine-grained and additional entity classes EMAIL, URL, CITY, STATE_OR_PROVINCE, COUNTRY, NATIONALITY, RELIGION, (job) TITLE, IDEOLOGY, CRIMINAL_CHARGE, CAUSE_OF_DEATH (11 classes) for a total of 23 classes. In the NER GUI, a run with a single package exports the tags you select; running all packages (`*`) exports every tag for BERT, spaCy and Stanza (GLiNER is not part of `*`).

# References

- Finkel, Jenny Rose, Trond Grenager, and Christopher D. Manning. 2005. “Incorporating Non-local Information into Information Extraction Systems by Gibbs Sampling.” In _Proceedings of the 43rd Annual Meeting of the Association for Computational Linguistics_, pp. 363–370. Association for Computational Linguistics.

- Klein, Dan and Christopher D. Manning. 2003. “Accurate Unlexicalized Parsing.” In _Proceedings of the 41st Annual Meeting of the Association for Computational Linguistics_, pp. 423–430. Association for Computational Linguistics.
