---
title: "Word similarity (Levenshtein edit distance)"
---

# Word Similarity (Levenshtein Distance)

## Proper noun spelling checker

The algorithm uses two different sets of tools (a NER, Named Entity Recognition, annotator and Levenshtein’s word/edit distance) to check for possible misspellings in proper names, i.e., names that would be tagged as NNP or NNPS in the POSTAG values of the CoNLL table.

![](media/TIPS_NLP_Word_similarity_Levenshtein_edit_distance/0001-05.png)

In the Spelling Checker GUI (the screenshot above shows an older version of it, with different labels and a word-length value), tick “Run Levensthein' distance algorithm” (so spelled in the GUI), then “Check words by their NER tag”, pick the tags under “Select NER tag for computing word similarity”, and set the similarity threshold in “Enter word length for computing similarity” (default 80, on a scale from 0 to 100, where 100 means identical).

## NER (Named Entity Recognition) annotator

The algorithm takes as input the NER values of POSTAG (Part of Speech tag) proper names (NNP and NNPS, proper noun singular and plural), i.e., City, Country, State-Or-Province, Location, Organization, Person, as computed by the NLP package you selected in the NLP Suite setup (Stanford CoreNLP, Stanza, or spaCy). You are asked for the Stanford CoreNLP directory only when CoreNLP is the package you selected.

Please, be aware that the three finest-grained location tags, City, Country and State-Or-Province, are computed by Stanford CoreNLP alone. Stanza and spaCy use a model in which a city, a state and a country are all a single Location entity. If you select one of those three tags while Stanza or spaCy is your configured package, the NLP Suite will tell you so and continue with the remaining tags, rather than return an empty result that might be mistaken for an absence of misspellings.

Named entity results differ between packages more generally, because each package uses a different model: a newspaper title such as The Atlanta Constitution is tagged Organization by Stanford CoreNLP but Law by Stanza. If you switch package in mid-project, re-check a few documents before comparing new results against old ones.

## Levenshtein’s word/edit distance

The Levenshtein’s word or edit distance is defined as the smallest number of insertions, deletions, and substitutions required to change one string into another (Levenshtein 1966). A Θ(m × n) algorithm computes the distance between two strings, where m and n are the lengths of the strings.

The NLP Suite computes the edit distance directly, in its string_similarity_util module, rather than through an external library (for a long list of implementations, in different programming languages, see the webpage at the US National Institute of Standards and Technology, NIST, https://xlinux.nist.gov/dads/HTML/Levenshtein.html). Earlier releases called the fuzzywuzzy package, which computes a true Levenshtein distance only when the optional python-Levenshtein C library is installed and otherwise falls back, with nothing more than a warning, to a different algorithm altogether (the Ratcliff/Obershelp matcher of the difflib library). The same corpus could therefore be scored differently on two installations, and on any machine without that C library the tool was not computing a Levenshtein distance at all. Computing the distance inside the Suite removes the dependency: results are now identical on every installation. The distance is scaled to a similarity score running from 0 to 100, where 100 means identical. The comparison ignores case and word order, so that COBB and Cobb, and Jim Cobb and Cobb, Jim, are recognized as the same name; when several candidate spellings pass the threshold, it is the closest one that is reported.

Be aware that a single similarity threshold behaves differently on short and on long words. On a short surname one edit already costs a large share of the score (Lee and Loe score 67), so a genuine typo may fall below the threshold; two genuinely distinct short names, meanwhile, may sit above it (Macon and Bacon score 80). On longer strings the opposite holds: Atlanta Constitution and Atlanta Constitutional score 95 in spite of two edits. Inspect the suggested variants, therefore, rather than accepting them wholesale.

## INPUT

The algorithm can either process all the txt files in a directory (Fig. 1), including its subdirectories, computing for each file the user-selected NER values and comparing values with the NER values of every other file.

![](media/TIPS_NLP_Word_similarity_Levenshtein_edit_distance/0003-00.png)

Figure 1 – Document list in a directory

The algorithm can also limit the computation and computing of user-selected NER values to the files _within_ subdirectories. Thus, if a user has organized the documents (e.g., newspaper articles) that describe specific events in subdirectories, each subdirectory bearing the ID of the event in a database, a specific name, or a combination of ID and/or name, the user can restrict the NER computations and comparisons to _within_ each subdirectory (see Fig. 2).

![](media/TIPS_NLP_Word_similarity_Levenshtein_edit_distance/0003-03.png)

![](media/TIPS_NLP_Word_similarity_Levenshtein_edit_distance/0003-04.png)

![](media/TIPS_NLP_Word_similarity_Levenshtein_edit_distance/0004-00.png)

Figure 2 – Event subdirectories structure

## OUTPUT

The algorithm writes two csv files whose names contain WordSimil, the threshold you entered and Edit_dist_algo: a Full-table with every occurrence and a Concise-table with each word once per document. Each row gives the word, its NER tag, its frequency, the similar word found and that word’s frequency, the similarity score and edit distance, and the sentence and document where the word occurs.

## References

- Levenshtein, Vladimir I. 1966. “Binary Codes Capable of Correcting Deletions, Insertions, and Reversals,” Doklady Akademii Nauk SSSR, 163(4):845-848, 1965 (Russian). English translation in _Soviet Physics Doklady_, 10(8):707-710, 1966. (Doklady is Russian for “Report”. Sometimes transliterated in English as Doclady or Dokladi.)
