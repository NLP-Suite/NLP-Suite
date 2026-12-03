---
title: "File classifier (By NER)"
---

# File Classifier (By NER)

# The file structure expected by the algorithm

The algorithm provides a computationally costly solution to the problem of classifying unsorted files into groups. **The algorithm does not require that filenames have embedded dates** . But, the algorithm does expect to find files in the following directory structure;

1. a folder Y containing _m_ subfolders (Z), each subfolder containing a variable set of documents that talk about the same topic Z;

2. a folder X containing a list of n unsorted documents each one of which needs to be placed in one of the _m_ Z subfolders.

Graphically, this is what the file structure would look like:

![](media/TIPS_NLP_File_classifier_By_NER/0001-08.png)

![](media/TIPS_NLP_File_classifier_By_NER/0001-09.png)

Figure 1 – Different representations of folder Y containing m subfolders (Z)

But whatever naming criteria one adopts, each subfolder contains the articles that describe a specific event.

![](media/TIPS_NLP_File_classifier_By_NER/0002-01.png)

Figure 2 –Representation of folder X with _n_ unsorted files

# The way the algorithm works

The tool runs the NLP package you selected in the NLP Suite setup (Stanford CoreNLP, Stanza, or spaCy) with the NER annotator on each of the n documentsin folder X and constructs an index of similarity based on social actors and NER values. It then computes a summary index of group values (based on social actors and NER values) for the files contained in each Z ( _m_ of them) we construct a summary index. Once the indices are computed, the algorithm compares the similarity value of each of the _n_ file in X with the index of each Z subfolder to see if the processed document in X belongs to group Z.
