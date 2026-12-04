---
title: "Find the intruder"
---

# Find the Intruder

## _The Problem_

The 1,300 newspaper articles on Georgia lynchings were manually entered into a database<sup>i</sup>, cross-referencing each of the 392 Georgia lynching events to the appropriate newspaper articles. A further 4,000 newspaper articles published across America were added to the database. Upon close inspection of the cross-references between newspaper articles and lynching events, several errors were discovered, with some newspaper articles “intruding” into the wrong story (i.e., lynching event). As different lists of errors were compiled, the question was raised: Is there a way to check automatically for cross-referencing errors? A way to obtain a list of newspaper articles that have nothing to do with the event to which they were cross-referenced as data sources for the event?

## _The Computational Solution_

**_Find the intruder_** (Corpus checker (PC-ACE data) GUI) – To understand that question, suppose that you have n documents in a cluster (e.g., a lynching event). You want to search through all n documents to see whether they talk about the same event on the basis of social actors and NER values for Location, Date, Person, Organization. The logic is similar to the summary checker (file_summary_checker_util.py), but contrary to the summary checker, the script does not check each document against a standard document (the “compilation”). Rather, to identify the intruder, the script checks each of the n documents in an event against each of all other n-1 documents in the event. And for each document it builds an index of relativity to be used comparatively with all the documents in the cluster. The relativity index is the cosine similarity between the counts of social actors and NER values in the current document and those in the other documents of the folder. Documents whose index falls below the ‘Relativity index threshold’ set in the GUI (default 0.2; the recommended range is below 0.4, since higher values flag too many documents) are signaled as not likely to belong to the cluster.

The script, also written in Python 3, takes the list of social actors in lib/wordLists/social-actor-list.csv and checks the values in the list against the nouns found in all the documents in the cluster. Nouns for each document are tagged using the parser you selected in the NLP Suite setup (Stanford CoreNLP, Stanza, or spaCy) (POSTAG, Part Of Speech Tag, NN, noun singular, and NNS, noun plural). These nouns are then checked to see if they are in the WordNet social actor list. The script also extracts NER values (Named Entity Recognition). For each document, the script builds an index of relativity based on the social actors and NER values of Location, Date, Person, Organization mentioned in the document. The index, a cosine similarity, is used comparatively with all the documents in the cluster; documents with low index of relativity are not likely to belong to the cluster.

Two csv files are generated. The first (labelled SSR_INTRD) lists every intruder document: the group (folder) name, the documents in the group, the intruder document, the group and document paths, and its similarity index. The second (labelled SSR_Intrud_freq) holds one row with the similarity cutoff, the number and percentage of intruder documents, the number and percentage of intruded groups, and the lists of intruded groups and documents. No charts are produced, since the frequency file has a single row.

# Input

The tool expects in input a directory containing several subfolders, each holding a set of related plain-text documents (e.g., all the articles on one lynching event). Output files are saved in the output directory selected in the I/O setup.

# Output

The output is two csv files: the list of intruder documents with their similarity index, and a summary of how many documents and groups were found to contain intruders.

<sup>i</sup> We used Franzosi’s PC-ACE program as described in Franzosi (2010) and available at www.pc-ace.com.
