---
title: "Questions and the tools that answer them"
---

What questions can humanists and social scientists find answers to with the computational tools in the NLP Suite? Each question below, as humanists and social scientists ask it, is followed by the computer scientists’ answer: the NLP Suite tools that address it.

# Preparing your documents for NLP algorithms

## How many documents do I need?

Most NLP tools will allow you to work with one or several documents in a directory (your *corpus*). Some NLP tools, however, will only work with an input corpus of many documents (e.g., topic modeling or shape of stories).

## What kind of documents do I need?

NLP tools typically take .txt files in input. There are, however, several algorithms in the NLP Suite that will allow you to convert files from one type to the other (e.g., docx or rtf to txt).

**In the NLP Suite:** under the *Data & files* category select:

- File-type converter (csv, docx, pdf, rtf --> txt)

# What’s in your documents? A broad view

## Corpus statistics

Is there a way to get basic **statistics about my *corpus***, i.e., the set of documents you are studying? For example, the number of documents, the number of words per document, the sentence length per document?

**In the NLP Suite:** under the *Corpus / document* category select:

- Corpus/document(s) statistics (Sentences, words, lines)

## What do your documents (corpus) talk about? What are the topics?

**In the NLP Suite:** under the *Corpus* category select:

- Topic modeling (via MALLET & Gensim)

# What’s in your documents? A closer look

## Syntactic relations between words

Can computational tools tell me which words in a text are **nouns, verbs, or adjectives**?

Yes. There are basic tools called parsers that do precisely that, and more and with a high degree of accuracy (over 90%). They can even give the syntactical relation between words, whether verbs are in the infinitive form, gerundive, past, present, passive or active, whether nouns are singular or plural subjects or objects, and, again, active or passive.

**In the NLP Suite:** there are several different options for parsers: spaCy, Stanford CoreNLP, Stanza, each with slightly different characteristics of accuracy or speed. Under the *Corpus / document* category select:

- Parsers & annotators (CoreNLP, spaCy, Stanza)

## Grammatical analysis of text

Can they even tell me **which adjectives are used for which nouns**? Like in a study of folktales, which adjectives are used for princesses and princes?

Definitely. Parsers produce in output a CoNLL table that contains all the information required to answer those questions.

**In the NLP Suite:** the CoNLL table analyzer algorithms will allow you to explore these questions. Under the *Corpus / document* category select:

- CoNLL table analyzer - Search the CoNLL table

### Subject-Verb-Object (SVO) extraction and visualizations (the 5Ws of narrative)

**Who does what, where, when, and why?** Can NLP help to identify the 5Ws of stories?

**In the NLP Suite:** under the *Corpus / document* category select:

- SVO (Subject-Verb-Object) extractor & visualization

## Pronominal anaphora and coreference

There is a problem in linguistics known as pronominal anaphora where in such a sentence as “John hurried home. He said he was ill,” where both “he” pronouns (the anaphoric expression) refer to “John” (the antecedent). Can computational tools **link pronouns to their nouns** (anaphoric expressions to their antecedents)?

In NLP, this problem is known as coreference resolution. Unfortunately, the accuracy of these algorithms is not as high as for parsers, even for neural network approaches (around 70%?).

**In the NLP Suite:** there are two points of entry to coreference resolution, with several different options available. Under the *Corpus / document* category select:

- Coreference annotator (pronominal) (Stanza, BERT, CoreNLP)
- Parsers & annotators (CoreNLP, spaCy, Stanza)

## Semantic relations between words

**Which words come together in texts?** Are women/girls mostly associated with adjectives or nouns of physical beauty, family relations, and low-paying occupations in the care industry (waiters, teachers, nurses)? Is the opposite true for men and boys?

**In the NLP Suite:** under the *Corpus / document* category select:

- Word embeddings (Word2Vec) (via BERT & Gensim)

Do nouns and verbs **cluster together in specific groups** (e.g., verbs of movement or verbs of communication)?

**In the NLP Suite:** under the *Corpus / document* category select:

- WordNet

## Searching documents

Besides these powerful NLP tools of syntactic and semantic analysis, are there **simpler search tools** that would allow me to zoom into a text for specific words or combinations of words?

**In the NLP Suite:** under the *Corpus / document* category select:

- Search (all options)

### Search words in documents

The NLP Suite offers a number of options for searching documents with specific words in mind. Each of these options will allow you to extract the sentence (or a contour of sentences) that contain the search words. And if you work with a large corpus, you can even create a subsample of files that contain the search words for separate analyses.

### Search the CoNLL table

You can search the CoNLL table, finding, perhaps, all the adjectives used to characterize a specific noun (e.g., prince or princess).

### Search documents for n-grams and co-occurrences

The NLP Suite has an n-grams/co-occurrences viewer, similar to Google Ngram Viewer ([books.google.com/ngrams](https://books.google.com/ngrams/)) but applied to your own corpus, rather than Google books. The viewer can search for words or combinations of words (e.g., “love letter”) and plot them over time if filenames embed a date (e.g., The New York Times_12-01-1992).

### Search with knowledge-graph tools: DBpedia, YAGO, WordNet

You can search your corpus for words found in what are known as knowledge-graph tools: DBpedia or YAGO or WordNet, the Princeton University semantic database. Do the documents contain words in DBpedia or YAGO ontology classes (e.g., emotions, writer) or in WordNet word categories (“synsets”, e.g., verbs of movement, such as go, come, run)?

# Getting information from the web about organizations, people, locations

If documents in your corpus mention proper names (people, organizations, locations) can you **find information on the web automatically**? For instance, when and where someone was born or their occupation?

**In the NLP Suite:** under the *Corpus / document* category select:

- Knowledge graphs: DBpedia, YAGO & Wikipedia

# Sentiments and emotions

Which **sentiments and emotions** do writers express in their writing? Positive, negative? How do they express these emotions rhetorically and linguistically?

**In the NLP Suite:** there are several options to address these questions. To find all the options, under the *Corpus / document* category select:

- Sentiments & emotions (all options)

The GUI will give you access to all the various options available in the NLP Suite to find answers to those questions. You can also select:

- Style analysis (all options)

Then tick the Vocabulary analysis option and select: Punctuation as figures of pathos (? !), or the Repetition tools (repetition is also a figure of pathos).

Or open a sentiment analysis tool directly:

- Sentiment analysis (neural network/tensor options: BERT, spaCy, Stanford CoreNLP, Stanza)
- Sentiment analysis (dictionary options: ANEW, hedonometer, SentiWordNet, VADER)

You can also use YAGO’s emotion ontology class or WordNet (NOUN feeling, VERB emotion) to search for emotion words used in the texts.

And when a single story is viewed in the context of hundreds or thousands of other stories, do these stories **cluster together in specific story shapes**, as Kurt Vonnegut would have it? A man in a hole, from rags to riches or riches to rags? Happy ending or a bummer? Comedy or tragedy?

**In the NLP Suite:** under the *Corpus* category select:

- Shape of stories

# Writing style

Which **style** do different authors use in their writing? Can the NLP Suite help highlight general characteristics of an author’s style?

**In the NLP Suite:** there is a wide range of options to find answers to these questions. Under the *Corpus / document* category select:

- Style analysis (all options)

## N-grams, Co-occurrences, N-grams/co-occurrences viewer

Are there **words and combinations of words that appear more frequently** in texts? How do they differ across different authors?

Computationally, these objects are known as n-grams: unigram for single words, bigrams for combinations of two words, trigrams for three words, etc. (although it generally makes little sense to go beyond trigrams).

**In the NLP Suite:** under the *Corpus / document* category select:

- N-grams
- N-grams/Co-Occurrences VIEWER

## Verb modality, tense, voice, and nominalization

Is there a consistent use of **passive and active verb forms**, of present and past verb tenses, of some subjects always portrayed in active or passive forms, acknowledging or denying agency?

**In the NLP Suite:** under the *Corpus / document* category select:

- CoNLL table analyzer - Search the CoNLL table
- Nominalization

## Sentence complexity and text readability

How **readable** is a text? How **complex** are the sentences?

**In the NLP Suite:** under the *Corpus / document* category select:

- Sentence/text readability (via textstat)
- Sentence complexity

## Vocabulary

How is the text **vocabulary**? Are there unusual words, misspelled words? Are there clear patterns in the first and last few sentences of documents? More nouns, more verbs… Are there repetitions? How rich is an author’s vocabulary?

The Vocabulary analysis covers: unusual words/misspelled words; short/long words, vowel words; vocabulary richness; abstract/concrete vocabulary; objective/subjective writing; in which language are texts written?

**In the NLP Suite:** under the *Corpus / document* category select:

- Style analysis (all options)

Then tick the Vocabulary analysis option and explore the many options available.

## Who wrote the text? Man or woman?

**In the NLP Suite:** under the *Corpus / document* category select:

- Who wrote the text? Man or woman? (via Gender guesser)

## Is there dialogue in the text?

Is there **dialogue** in the text? And who does the talking?

**In the NLP Suite:** Stanford CoreNLP, uniquely, has a special quote annotator that provides answers to these questions. Under the *Corpus / document* category select:

- CoreNLP annotator - quote

# Visualizing words

## Wordclouds

How can I get those **pretty pictures of words** in different colors and sizes?

![](media/TIPS_NLP_Questions_answers/p09-1.png)

**In the NLP Suite:** this type of image is called a wordcloud, easily done in the NLP Suite and with a wide range of options. Under the *Corpus / document* category select:

- Word clouds (all options)

## Sankey plot

How can I **visualize relations** between people or words?

![](media/TIPS_NLP_Questions_answers/p09-2.png)

**In the NLP Suite:** this type of plot is called a Sankey plot. Under the *Visualization* category select:

- Sankey flowchart (Plotly)

## Network graphs

How can I visualize relations between people or words (e.g., Subject-Verb-Object)?

![](media/TIPS_NLP_Questions_answers/p10-1.png)

**In the NLP Suite:** this type of plot is called a network graph and you can display one easily in the NLP Suite (and some NLP tools, for instance SVO, export a network graph automatically). Under the *Visualization* category select:

- Network graphs (Gephi)

## HTML files

Is it possible to visualize **gendered names** (male or female) in different colors to have an immediate view of where male/female names occur in the text?

![](media/TIPS_NLP_Questions_answers/p10-2.png)

**In the NLP Suite:** under the *Visualization* category select:

- HTML annotator - dictionary, gender, DBpedia, YAGO, WordNet - (All options GUI)

## Pin maps and heat maps

Is there a way to visualize **locations** mentioned in texts as **geographic maps**?

![](media/TIPS_NLP_Questions_answers/p10-3.png)

![](media/TIPS_NLP_Questions_answers/p10-4.png)

**In the NLP Suite:** under the *Corpus / document* category select:

- Geographic maps: From texts to maps via Google Earth Pro and Google Maps

You can also map locations from a list of locations in a csv file (under the *Visualization* category):

- Geographic maps: From csv file to maps via Google Earth Pro and Google Maps

You will find the same GIS tools under the *Visualization* category.

## Sunburst pie charts

I have seen presentations with fancy charts like this that move around when you click different parts of the chart. Can it be done easily in the NLP Suite?

![](media/TIPS_NLP_Questions_answers/p11-1.png)

**In the NLP Suite:** this type of chart is called sunburst pie chart. It is a powerful interactive visualization tool that you can easily use in the NLP Suite. Under the *Visualization* category select:

- Sunburst pie chart (Plotly)

## Treemap

How can I show how categories nest inside one another, each sized by how often it occurs? (Below: positive, neutral and negative sentences in each document of the sample corpus.)

![](media/TIPS_NLP_Questions_answers/p11-2.png)

**In the NLP Suite:** this type of chart is called a treemap and you can easily create one in the NLP Suite. Under the *Visualization* category select:

- Treemap (Plotly)

## Animated time plot

**In the NLP Suite:** under the *Visualization* category select:

- Animated time-dependent bar plot (Plotly)

## Box plots

![](media/TIPS_NLP_Questions_answers/p11-3.png)

**In the NLP Suite:** under the *Visualization* category select:

- Boxplot

## Bar charts, pie charts, line charts

Can this type of chart be easily produced to visualize the frequency distribution of certain aspects of texts (e.g., verbs like in this case)?

![](media/TIPS_NLP_Questions_answers/p12-1.png)

**In the NLP Suite:** every tool in the NLP Suite routinely produces in output a range of plots in either Excel or Plotly, as bar charts or pie charts. You can also access the visualization tools. Under the *Visualization* category select:

- Excel charts
