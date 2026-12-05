---
title: "Dictionary annotator"
---

# Annotation via Dictionary

## Dictionary file: What is it?

A dictionary file is perhaps just a fancy name for any csv file that contains a list of terms to be used as the terms to be annotated in an input txt file. So… this is a one-column csv dictionary file

![](media/TIPS_NLP_Annotator_dictionary/0001-04.png)

When used as an annotation dictionary, if the input txt file contains any of the words in column 1 (the header Word), they will be annotated.

And this is another csv dictionary file, this time a two-column file.

![](media/TIPS_NLP_Annotator_dictionary/0002-00.png)

In this case, you could use the values in the second column (header WordNet Category) to annotate terms in the input txt file for any term appearing in column 1 (header Word).

## Dictionary file: Where do I get one?

There are several ways of building a dictionary file.

1. The **CoNLL table** is a good start. You may extract from a CoNLL table all tokens/words that have NER values PERSON or LOCATION, or a POSTAG value NN, or a DEPREL value nsubj depending upon your research questions. **If you build the dictionary from the CoNLL table, do not use lemma values: you would miss a great deal of annotations. For instance, be, the lemma of is, was, were and being, would annotate only be and miss all the other forms.**

2. You could use the **WordNet** Zoom OUT/UP option in the NLP Suite Semantic aggregation (WordNet, VerbNet, FrameNet) GUI to obtain the two-column dictionary file displayed above.

3. You could use the **WordNet** Zoom IN/DOWN option (Semantic aggregation GUI) to obtain, for instance, a list of countries, or ethnic/racial groups and then use the list as a dictionary.

4. If you are annotating a book that contains **book index entries**, you could extract the index as a dictionary to be then used to annotate the book.

5. As an extension of the index approach, suppose that you are investigating New York Times best seller book reviews. You are interested in whether reviewers use any terms borrowed from literary criticism. You can use an actual **dictionary of literary terms** (using its index) to construct a dictionary to be used to annotate the reviews. The same would be true if you are investigating newspaper reports on health for which you could use a **dictionary of health and medicine** for ailments and symptoms, or a **list of prescription drugs**.

6. For a restricted domain (e.g., you are investigating a collection of gay people blogs), you may start from a frequency list of terms used (via **n-grams** algorithm for unigrams including or excluding stopwords) and manipulate the output list for your purposes.

The sky is the limit… Use your creativity!

## How does it work?  A look at the GUI

The annotator GUI provides a set of widgets designed to make easy the annotation via dictionary of a txt file (or even of a previously annotated file in html format).

![](media/TIPS_NLP_Annotator_dictionary/0003-01.png)

Using the GUI widgets you can select the csv file to use as annotation dictionary, then select the combination of columns and colors to be used for annotating (e.g., the values in column 4 of a multi-column csv file).

1. This way, you can choose to annotate the values in the _Select csv field 1_ (let’s say Words of love) in red, then in another _Select csv field 1_ (let’s say Words of work) in blue, then in yet another _Select csv field 1_ (let’s say Words of leisure) in yellow, …

2. You can choose to annotate the values in _Select csv field 1_ by selecting specific values in that field using the _Select csv field value_ dropdown menu and associating those selected values to a specific color. You can do that repeatedly, annotating different sets of words in different colors.

3. You can also annotate the values in _Select csv field 1_ by selecting specific values (_Select csv field value_) in _Select csv field 2_ rather than in _Select csv field 1_. You can associate the selected values to selected colors. When using a second csv column, the actual annotation is carried out using the terms in _Select csv field 1_.

**Dictionary annotation is both case sensitive and exact (the dictionary entry ‘remember’ would miss ‘remembered’ in the text).**

## Multiple annotations?  Another look at the GUI

You can use the GUI option “Add annotations to a previously annotated HTML file using csv dictionary” to annotate a previously annotated html file, whether annotated via DBpedia or via dictionary. Using different dictionaries repeatedly using different colors each time on the same annotated file, you can achieve the same result as using the _Select csv field 1_ and _Select csv field 2_ widgets described above. The advantage of this option is that you can annotate a DBpedia annotated html file a second time around (or third, or fourth…) using dictionary values.

## _What you cannot do…_

1. You cannot use the _Select csv field 1_ and _Select csv field 2_ widgets on an html file.

2. By the same token, you cannot annotate a previously annotated html file, whether via DBpedia or dictionary, via DBpedia. You will need to do it the other way around, starting from DBpedia.

## Output filenames

You can recognize a file that has been dictionary annotated multiple times by specific tags:

1. `NLP_DBpedia_annotated_dict_annotated_Faulkner_Dry September.html`
2. `NLP_DBpedia_annotated_multiDict_annotated_Faulkner_Dry September.html`
3. `NLP_multiDict_annotated_Faulkner_Dry September.html`

In the first case, the filename tells me that the html DBpedia annotated Faulkner’s Dry September has been re-annotated via a dictionary.

In the second case, that same html file has been re-annotated multiple times via a dictionary.

In the third case, Faulkner’s _Dry September_ originally annotated via a dictionary has then been re-annotated multiple times via a dictionary.

## Further reading: more TIPS files

- [HTML annotators](<TIPS_NLP_Annotator.pdf>)
- [DBpedia annotator](<TIPS_NLP_Annotator DBpedia.pdf>)
- [Annotation extractor](<TIPS_NLP_Annotator extractor.pdf>)
