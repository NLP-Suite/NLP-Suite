---
title: "Find the intruder, the missing character, the plagiarist"
---

## Find the Intruder

### The Problem

The 1,300 newspaper articles on Georgia lynchings were manually entered into a database<sup>i</sup>, cross-referencing each of the 392 Georgia lynching events to the appropriate newspaper articles. A further 4,000 newspaper articles published across America were added to the database. Upon close inspection of the cross-references between newspaper articles and lynching events, several errors were discovered, with some newspaper articles “intruding” into the wrong story (i.e., lynching event). As different lists of errors were compiled, the question was raised: Is there a way to check automatically for cross-referencing errors? A way to obtain a list of newspaper articles that have nothing to do with the event to which they were cross-referenced as data sources for the event?

### The Computational Solution

**_Find the intruder_** (Corpus checker (PC-ACE data) GUI) – To understand that question, suppose that you have n documents in a cluster (e.g., a lynching event). You want to search through all n documents to see whether they talk about the same event on the basis of social actors and NER values for Location, Date, Person, Organization. The logic is similar to the summary checker (file_summary_checker_util.py), but contrary to the summary checker, the script does not check each document against a standard document (the “compilation”). Rather, to identify the intruder, the script checks each of the n documents in an event against each of all other n-1 documents in the event. And for each document it builds an index of relativity to be used comparatively with all the documents in the cluster. The relativity index is the cosine similarity between the counts of social actors and NER values in the current document and those in the other documents of the folder. Documents whose index falls below the ‘Relativity index threshold’ set in the GUI (default 0.2; the recommended range is below 0.4, since higher values flag too many documents) are signaled as not likely to belong to the cluster.

The script, also written in Python 3, takes the list of social actors in lib/wordLists/social-actor-list.csv and checks the values in the list against the nouns found in all the documents in the cluster. Nouns for each document are tagged using the parser you selected in the NLP Suite setup (Stanford CoreNLP, Stanza, or spaCy) (POSTAG, Part Of Speech Tag, NN, noun singular, and NNS, noun plural). These nouns are then checked to see if they are in the WordNet social actor list. The script also extracts NER values (Named Entity Recognition). For each document, the script builds an index of relativity based on the social actors and NER values of Location, Date, Person, Organization mentioned in the document. The index, a cosine similarity, is used comparatively with all the documents in the cluster; documents with low index of relativity are not likely to belong to the cluster.

Two csv files are generated. The first (labelled SSR_INTRD) lists every intruder document: the group (folder) name, the documents in the group, the intruder document, the group and document paths, and its similarity index. The second (labelled SSR_Intrud_freq) holds one row with the similarity cutoff, the number and percentage of intruder documents, the number and percentage of intruded groups, and the lists of intruded groups and documents. No charts are produced, since the frequency file has a single row.

## Input

The tool expects in input a directory containing several subfolders, each holding a set of related plain-text documents (e.g., all the articles on one lynching event). Output files are saved in the output directory selected in the I/O setup.

## Output

The output is two csv files: the list of intruder documents with their similarity index, and a summary of how many documents and groups were found to contain intruders.

<sup>i</sup> We used Franzosi’s PC-ACE program as described in Franzosi (2010).

## Find the Missing Character

#### The Problem

In our collection, each lynching event is typically described in multiple newspaper sources. The different sources often provide different details, different spellings of names, etc. It would be useful to rely on a single summary of an event that takes into account contradictory details; this would allow us to grasp a story in a single reading, and in all its different nuances. We used the collection of newspaper articles on each event to compile by hand<sup>i</sup> often contradictory narratives into a single narrative “compilation”.<sup>ii</sup> Different spellings of names of individuals and locations, different dates and times, different actors and actions were weaved into a single narrative with attribution to the specific source. Thus, for Event ID 261 (the lynching of Grant Welley), all five available newspaper articles (e.g., _The Atlanta Constitution_ of 9-4-1900) contain the person’s name as Fleming but the compilation has the name Flemming (2 _m_’s); the _Thomasville Weekly Times-Enterprise_ of 9-8-1900 reports the person’s name as Welly, contrary to all newspaper articles and to the compilation; the same newspaper article of the _Thomasville Weekly Times-Enterprise_ reports the location Coolidge, contrary to the location Cooledge found in the other four articles and in the compilation.

The same problem arises for compilers of folk stories, as many different versions of the same traditional folk tale (e.g., Jacobs’ compilation of English folk tales, 1890 or the Grimm brothers’ collection of German folktales, 2014 [1812, 1857]). Which characters, which characters’ attributes or actions are spurious? The Grimm brothers agonized over these questions for years about each of the stories. But, returning to our corpus of newspaper articles, we used a basic rule in manually compiling event narratives: all different social actors (individuals, groups, organizations), and all their different actions mentioned in any of the available newspaper sources must be inserted into the compilation. Upon close inspection, though, compilations typically missed some actors and the role they played because of their infrequent occurrence (e.g., church ministers, souvenir hunters, a judge or a white friend of the negro, using the newspaper language of the time, who would address the mob). The problem persisted even after all compilations were inspected and edited by different researchers, multiple times. It became clear that with a few hundred events and several thousand newspaper articles an automatic strategy for checking the reliability of compiled stories was required.

#### The Computational Solution

This Python 3 script takes the list of social actors obtained from WordNet (the _Find the character & the ancestor_ option) and checks the values in the list against a list of words found in both summaries and original sources. To obtain the latter list, we use the parser you selected in the NLP Suite setup: Stanford CoreNLP (Manning et al. 2014; [Stanford CoreNLP](https://stanfordnlp.github.io/CoreNLP/)), Stanza (Qi et al. 2020), or spaCy (Honnibal et al. 2020). The parser tags each word (token) in both source document and compilation for its Part of Speech value (POSTAG, for nouns, verbs, adjectives, adverbs, etc.). We focus on POSTAG values for common nouns: NN, noun singular, and NNS, noun plural (proper nouns are covered by the NER values below). We then check each of these nouns to see if they are in the WordNet social actor list. Any social actor in a newspaper source not detected in the compilation’s social actor list, is flagged as “missing.”

With the NER (Named Entity Recognition) checkbox ticked, the parser also tags each word for its NER value. Of particular interest here are the NER values of Location, Date, Person, Organization (other values, such as Numbers, Percentages, etc. are also recognized, but they are not of interest to us in this context). We then check each of these NER values in the different sources for each event against the NER values of the compilation. Again, any NER value in a newspaper source not detected in the compilation, is flagged as “missing.” The output in csv format lists all cases of error, organized in five rows (one for each type of error: social actor, NER person, organization, date, and location) and six columns: Type of Error, Frequency of Summaries in Error, Percentage of Summaries in Error, Frequency of Error, List of Summary Filenames for Type of Error, List of Documents for Type of Error.<sup>iii</sup>

The frequencies of missing social actors and missing NER values are also plotted as bar charts (Excel or Plotly, as set in the GUI); hovering over each bar displays the list of compilation filenames for that type of error.

i Current computational technology makes it possible to create such summaries automatically, generated by a computer algorithm rather than by hand. On automatic text summarization more generally, see Gambhir and Gupta 2017; Lloret and Palomar 2012; Nenkova and McKeown 2012.

ii We use the word “compilation”, rather than “summary”, since, by and large, we maintained the original newspaper language (e.g., the word “negro”, rather than “African American”) and original story line, however contrived the story may have appeared to be.

iii The column “List of Documents for Type of Error” may be split in several columns depending upon the number of documents found in error.

## Find the Plagiarist

#### The plagiarism problem

Suppose that you have downloaded hundreds or thousands of newspaper articles on a topic. How many of these newspaper articles are basic copies of each other? Is one newspaper typically more involved than others in providing the basic story line to the others? And when newspaper articles are “plagiarized,” is the copy exactly the same as the original, or is only a part of the original plagiarized in the copy?

#### The computational solution: TF-IDF and cosine similarity

The tool answers these questions by measuring how similar the documents in a folder are to one another. It is written in Python and uses **scikit-learn**.

Each document is first turned into a numeric vector using **TF-IDF (Term Frequency – Inverse Document Frequency)**. TF-IDF gives a high weight to words that occur often in a document but rarely across the whole collection, since these are the words that best characterize and distinguish that document, and a low weight to words that are common everywhere (e.g., function words). Each document therefore becomes a list of weighted terms.

The similarity between any two documents is then the **cosine similarity** of their TF-IDF vectors, the cosine of the angle between them. A value of 0 means the two documents share nothing of note; a value of 1 (100%) means they point in the same direction and are, in effect, copies. Because cosine similarity looks at the direction of the vectors rather than their length, a short article and a long one that tell the same story still score as highly similar.

For each document the tool lists every other document whose similarity to it is at or above the threshold, with the similarity score.

#### Similarity index

The default threshold for similarity is set at **80%**. Two documents that score at or above this value are considered duplicates. This level was arrived at by running several different thresholds on different corpora: lowering it gives too many false positives (documents wrongly classified as similar); raising it may exclude too many genuine duplicates. You can change the threshold (from 40% to 90%) with the Similarity index menu in the GUI.

#### Input

The tool takes in input a folder containing the documents to be compared, in plain-text (.txt) format.

#### Output

The tool produces:

1. a text file, `document_duplicates.txt`, giving how many documents have copies at or above the threshold and which has the most, then, for each file that has duplicates, the name of each duplicate and its similarity score;

2. three or four frequency csv files (`document_similarity_classes_time_freq.csv` only when the filenames embed dates):

    - `document_similarity_classes_freq.csv`
    - `document_similarity_classes_time_freq.csv`
    - `document_similarity_document_instance_classes_freq.csv`
    - `document_similarity_Document_classes_freq.csv`

   giving the frequency of “plagiarism” by class of involvement (0–10%, 10–20%, 20–30%, …), by class over time (aggregated by year), by document, and by source, taken from the part of the filename before the first underscore (e.g., “The Atlanta Constitution”).

These frequencies are displayed as bar and line charts.

#### References

Salton, G., & McGill, M. J. (1983). Introduction to Modern Information Retrieval. McGraw-Hill. (TF-IDF term weighting.)

Pedregosa, F., et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825–2830.
