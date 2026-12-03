---
title: "Things to do with words NLP approach"
---

## Things to Do with Word NLP Approach

Table of Content

|Then… Let’s move on to the questions: What do you want to know via_Distant Reading_? ...... 2|
|Are there people in your corpus and who are they, male or female? Gender annotator ....... 14|

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0002-00.png)

### Let’s start with a corpus: What is it?

A corpus (from the latin _corpus,_ body; plural _corpora_ ) is a collection of texts that you wish to analyze via NLP (e.g., the corpus of J.K. Rowling’s Harry Potter novels).

### _Corpus of txt type files_

In order to be processed by NLP tools, the **documents of your corpus must be in txt format** (not doc, docx, rtf, pdf…). If they are not txt, you can use one of the document type converters that the NLP Suite offers to convert the documents.

**Then… Let’s move on to the questions: What do you want to know via** **_Distant Reading_ ?**

Let’s start with a definition first, then move to a list of questions for a corpus.

### _What is “Distant reading?”_

The idea of a “distant reading” goes back to Franco Moretti in his 2013 seminal work. It basically means, let the computer, rather than you (via “close reading”) do the reading; let computer algorithms figure out what is going in in your corpus, particularly useful when dealing with very large corpora. Although…

_My recommendation would be: Try a combination of close and distant reading!_

### _A list of questions_

And here is a list of questions you may wish to pose to your corpus.

1. How big is my corpus?

2. What is the average size of each document in the corpus?

3. Is the average document size evenly distributed or are there outliers that may affect analyses?

4. Which are the most frequent words in the corpus?

5. Which words tend to come together (collocations, such as “sit down” or “coming out”)

more often? And where in a text do tthey show up? At the beginning? In the middle? In the end? Everywhere?

6. Is there a way to grasp visually these statistics?

7. Are the documents about emotions, dialogues, movement?

8. Do the most frequent words change overtime at specific time points? For instance, do the most frequent words change with every new party leader in official Chinese government annual reports? Do they change with new chapters/books of Harry Potter?

9. Do certain events, as expressed in the words used by a document, fundamentally alter what we can expect the _before_ and _after_ in the text to be? For example, in people’s health cancer narratives, what will be the fundamental differences between the words in the before and after the word “cancer” is used in the text? Similarly, in gay men stories, do documents split before and after “coming out” fundamentally talk about different things or in different ways?

10. What does the corpus talk about? What topics? Do different sets of documents talk about different topics?

11. Who is mentioned in a document? Men? Women? Organizations? Places? Times?

12. Do documents use direct speech, i.e., quotes? And who does the talking?

13. Are there specific locations mentioned in the documents, locations that can be placed on a geographic map?

14. If you think of a _scene_ as place & time where characters act, how many scenes are there? How do they change?

15. And Who does What, When and Where?

16. And how can you analyze stories? Find the characters of a story? Its settings, as place and time?

17. And if the documents tell stories (e.g., novels or short stories), do these stories fundamentally fall into predictable “shapes”? (e.g., from rags to riches, from riches to rags, man in a hole)

18. Are the documents in the corpus easy to read? What level of education does it take to read them? How complex are the sentences? Does sentence complexity vary along a text?

19. How concrete/abstract is the language used?

20. What emotions do the texts try to evoke?

21. How are nouns, verbs, pronouns used? For instance, are verbs used in the present tense or past, or future? Or gerundive? In the active or passive voice? Are passive verbs more consistently used with specific (explicit or implicit) syntactic subjects?

22. Is there a tempo, a movement to the writing? Can such movement be visualized?

23. If the corpus consists of texts by different authors, are there differences in their use of language (by gender, race, nationality)?

### A recommended sequence of analyses

### _Check the quality of input documents first!_

Run the script file_checker_converter_cleaner_main.py

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0004-00.png)

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0004-01.png)

_Check utf-8 compliance_

Check your corpus for utf-8 compliance. To understand why this is important read the TIPS files TIPS_NLP_Text encoding.pdf, TIPS_NLP_Text encoding (utf-8).pdf, and TIPS_NLP_File checker & converter & cleaner.pdf.

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0004-04.png)

_Change to utf-8 non-utf-8 apostrophes & quotes_

These types of apostrophes and quotes ‘ “ can give visualization problems in a csv file under Windows. Convert them to standard utf-8 ' ".

The TIPS will explain how/why these Windows symbols can be problematic.

_Find & Replace String_

If there are some weird characters or words dispersed through your corpus, the Find & Replace function will change them in all the files in our corpus.

_Run spell checking_

Open the spell check GUI spell_checker_main.py

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0005-00.png)

Run any of the many available options for spell checking and automatically correct your input.

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0005-02.png)

### _Get the lay of the land_

Let’s look at the tools that can provide a general overview of the corpus.

_What’s in your corpus?_

The whats_in_your_corpus_main.py will display the GUI _A Sweeping View of Your Corpus._ This will give you several options to get a snapshot of the main characteristics of your corpus.

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0006-00.png)

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0006-01.png)

The _Compute corpus statistics_ widget will give you basic corpus statistics: number of documents, sentences, and words per document, and frequency of top 20 words, and all visualized in Excel charts. Documents in the output csv file have hyperlinks that can open each document directly from the csv file.

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0006-03.png)

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0006-04.png)

For each document, the algorithm also computes basic statistical measures for all computed frequencies and for each document (e.g., count, median, skeweness, kurtosis).

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0007-00.png)

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0007-01.png)

The _What are the topics_ widget will run LDA topic modeling via Gensim. The output will give you a basic idea of the main topics dealt in your corpus. At a later point, you will want to run both Mallet and Gensim using their GUIs because you will have a much richer set of data in output.

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0007-03.png)

Gensim topic modeling visualization of several hundred gay men stories

Try out the NLP Suite tools **topic_modeling_Gensim_main.py** and **topic_modeling_mallet_main.py** .

TIPS_NLP_Topic modeling Gensim.pdf TIPS_NLP_Topic modeling Mallet.pdf TIPS_NLP_Topic modeling and corpus size.pdf

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0007-07.png)

The _What else is in your corpus_ widget will answer by default a series of questions about your corpus using Stanford CoreNLP annotators and WordNet:

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0008-00.png)

1. Is there dialogue? And which documents in your corpus contain dialogues?

2. What are the noun and verb classes of your corpus (e.g, nouns of feeling, food, location, or verbs of communation, emotion, motion)

3. Are there people and organizations and are people males or females?

4. Are there standard references to date and time?

5. Are there references to geographical locations that be geocoded and mapped using the GIS_main GUI?

6. Are there references to nature? Animals, plants, weather, celestial bodies?

### All of these questions

_Visualizing word frequencies (word clouds)_

One appealing way of visualizing word frequency is through word clouds where word colors and size can be used to express frequency. Some of the word clouds can be very artistic!

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0008-10.png)

Word cloud of Subject-Verb-Object (SVOs, S in red, V in blue, O in green) from Murphy’s _Six Miracles_ sample story

Try out the many word cloud options in the NLP Suite tool **wordclouds_main.py.**

**There are also other powerful ways of visualizing words in douments via HTML. Take a look at the later section on DBpedia, YAGO, dictionary annotators!**

TIPS_NLP_Wordclouds Visualizing word clouds.pdf

_n-grams, co-occurrenes and the Viewer_

You can compute the frequency of words (or even characters in words) that occur alone (1gram or unigram), in pairs (2-gram or bigram), it sets of 3 (3-gram or trigram), 4… and so on. These will be visualized in Excel charts. You may even visualize them by sentence ID, i.e., plotting them in relation to where each type of n-gram occurs in the text. Some authors claim that n-grams, both characters and words, can be good indicators of an author’s style.

The NLP Suite also comes with another way of visualizing n-grams, a tool very similar to the Google Ngram Viewer, https://books.google.com/ngrams. If your filenames embed a date (e.g., The New York Times_9-12-191_3_1), the NLP Suite n-gram viewer plots the _frequency of the user-selected sets of words over time_ (via Excel line plots). May be some combination of words have gone up or down in their use overtime in the corpus. The n-gram viewer would tell you that.

Try out the NLP Suite tool **�Grams_CoOccurrences_Viewer_main.py** .

TIPS_NLP_Ngrams and Word co-occurrences VIEWER.pdf TIPS_NLP_Google Ngram Viewer.pdf TIPS_NLP_Ngrams (word & character).pdf TIPS_NLP_Style analysis.pdf

### Taking a closer look

### _Parse your corpus via Stanford CoreNLP_

Natural language **parsers** are computer programs that work out the grammatical structure of sentences: which words in a text are nouns, verbs, adjectives? Which words are the subject or object of a verb? The Stanford CoreNP is one of the best freeware, open source parsers. Try out what it can do for you **Stanford_Core�LP_main.py** .

TIPS_NLP_Stanford CoreNLP download install run.pdf TIPS_NLP_Stanford CoreNLP parser.pdf TIPS_NLP_Stanford CoreNLP OpenIE.pdf

### _Become familiar with the CoNLL table: What is it?_

Parsers produce in output a file called CoNLL table that, for each word, registers its synstactical role and much more. The NLP Suite provides various tools for inspecting the information available in the CoNLL table.

TIPS_NLP_Stanford CoreNLP CoNLL table.pdf TIPS_NLP_POSTAG (Part of Speech Tags) Stanford CoreNLP.pdf TIPS_NLP_DEPREL (Dependency Relations) Stanford CoreNLP.pdf TIPS_NLP_NER (Named Entity Recognition).pdf

_Search the CoNLL table_

Try the **Co�LL_table_analyyzer_main.py** to explore relationships between words by their syntactical roles.

For instance, “development” is one of the most frequent nouns in the annual Chinese government reports (2009-2019). But development about what? Linking adjectives to nouns gives us the following visual display.

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0010-03.png)

Frequency of adjectives linked to the noun “development” in the annual Chinese government reports (2009-2019)

TIPS_NLP_NLP searches.pdf

_Clausal analysis_

What type of clauses are used in your corpus? Find an answer by using the NLP Suite tool **Co�LL_table_analyyzer_main.py.**

TIPS_NLP_Clausal analysis.pdf

_Noun analysis_

What types of nouns are used in your corpus? Proper nouns, like Chicago, or improper nouns, like city? How many such different nouns are used? Find the answers with **Co�LL_table_analyyzer_main.py** .

TIPS_NLP_Noun Analysis.pdf

_Verb analysis_

Verbs are even more complicated than nouns. They have _voice_ (active or passive), they express _modality_ (e.g., can, will, must), _tense_ (e.g., present or past). Find ut how verbs behave in your corpus running **Co�LL_table_analyyzer_main.py** .

The interesting questions about verbs is: do they change with specific authors, specific historical events? Interestingly, verb voice changes with every new Chinese leadership as reflected in the annual government reports (2009-2019).

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0011-01.png)

TIPS_NLP_Verb Analysis.pdf

_Function words analysis_

Function words are pretty amazing little guys, such as articles (e.g., the, a), pronouns (e.g., she, they), auxiliaries (e.g., have, be). They constitute the vast majority of words in a text. Typically, they are called “stop words,” because normally they are “stopped” from being processed. They are simply thrown out from the analyses of texts. Yet, some scholars believe that these function words provide important clues about authors’ style, their gender, their mental state. Definitely worth exploring what these guys have to offer via **Co�LL_table_analyyzer_main.py** .

TIPS_NLP_Function Words Analysis.pdf

### Dealing with time (Core�LP normalized date)

If your corpus is about scientific papers, time may not matter. But if your corpus is about stories, then time and space are fundamental categories of narrative. The Stanford CoreNLP normalized time annotator will standardize any temporal reference found in the text in a way that these can be plotted for their frequency, sorted from past to future. The use of time across a story will allow you to address the narrative typology of story and plot, of the chronological order of events (story) and their temporal re-ordering for rhetorical purposes to grab the reader (plot), were, like in a Hithcock’s movie, you start from the end (the murder) and then reconstruct the story.

You will find the NER normalized date extractor in **Stanford_Core�LP_main.py** . Check it out!

TIPS_NLP_Stanford CoreNLP date extractor.pdf

### Dealing with space

The NLP Suite comes with a set of tools that allow you 1. to extract any reference to a special location found in the text (e.g., London) and 2. geocode this location, i.e., find its latitude and longitude; and 3. put these locations on a map, perhaps even a dynamic map if your locations are connected to specific dates/times so that the display of locations on the map moves interactively with time.

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0012-04.png)

Google Earth map of geographic locations in Murphy’s _Six Miracles_ sample story The NLP Suite tool that makes possible the seamless flow from texts to maps is **GIS_main.py** . By all means, try it out!

TIPS_NLP_Geocoding.pdf TIPS_NLP_Google Earth Pro From KML to Excel.pdf TIPS_NLP_Google Earth Pro.pdf

### Annotate your corpus

Annotators of various kind are available in the NLP Suite to give you further visual tools to aid you figure out what’s going on in your corpus. An annotator will tag specific words or expressions in different colors or weight e.g., bold). You can annotate using DBpedia, basically Wikipedia or using a dictionary list of some kind (e.g., aggregate values taken from Wordnet or location names or by sentiment analysis values). You can also annotate the first names of people in the corpus by the gender, male or female, of the name.

### _What’s in your corpus? Try DBpedia & YAGO for answers_

You can use such knowledge-based databases as DBpedia or YAGO to annotate anything of general value expressed in the corpus. Most likely, DBpedia or YAGO will use Wikipedia entries to figure out if there is anything worthwhile annotating in your corpus. William Faulkner’s short story _Dry September_ annotated using the default classes will look like this:

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0013-02.png)

Clicking on any of the annotated entries, for example on WILLIAM FAULKNER, will take us to the DBpedia website

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0013-04.png)

TIPS_NLP_Annotator DBpedia.pdf TIPS_NLP_Annotator DBpedia ontology classes.pdf TIPS_NLP_Annotator YAGO (schema.org) ontology classes.pdf TIPS_NLP_Annotator.pdf TIPS_NLP_Annotator extractor.pdf TIPS_NLP_Gender annotator.pdf

### _Using a dictionary file_

Suppose that you have a listing of people in a University department of computer science. That is your dictionary. Now, you have a corpus of scholarly articles and you want to see who gets cited in those articles using your list. Or, you have a list of cities, of students, of prime ministers in a country. Or you simply have your corpus, you extract all the locations mentioned in the corpus (NER location values) and then you use these values to tag your corpus.

TIPS_NLP_Annotator.pdf TIPS_NLP_Annotator dictionary.pdf

TIPS_NLP_Annotator extractor.pdf

### _Are there people in your corpus and who are they, male or female? Gender annotator_

The NLP Suite provides two different approaches to gender annotation, that is, to annotating text based on the mentions  of people by their gender: 1. The Stanford CoreNLP gender annotator; 2. A dictionary-based annotator using several different kind of lists (e.g., US census names, US Social Security, or Carnegie Mellon lists). The tool further allows you to visualize where names are used: do all male names cluster together on one part of the document and female names in another or do they mix together? Do certain names come up at different points in the text?

# FORM Values (Filtered by NER Value PERSON)

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0014-04.png)

Line plots of frequency of personal nouns by sentence index (blue/red/yellow for male/female/neutral first names) in Murphy’s _Six miracles_ sample story

TIPS_NLP_Gender annotator.pdf

### _Where exactly do annotations occur? At what point in each document?_

You can annotate (tag) a text and then display it to see what is going on. But you can then extract the tags to provide both raw statistics and visual charts of their use.

### _WordNet_

WordNet is a huge lexical database developed at Princeton University of over 100,000 words (nuns, verbs, adjectives, and adverbs) and widely used in NLP projects. You can use WordNet verb categories, for instance, to find out how the verbs in a document broadly classify. For instance, most verbs in the Murphy _Six Miracles_ sample text distributed with the NLP Suite come under the heading of verbs of motion.

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0015-02.png)

Bar chart of frequency distribution of WordNet verb classes in Murphy’s _Six Miracles_ sample story

What is of interest is not just the distribution of word classes but _where_ certain classes of verbs appear in a text. Do those verbs of motion cluster at specific points in the text or are they more or less evenly distributed throughout the text? Find the answers t these questions using the NLP Suite tool **Word�et_main.py** .

TIPS_NLP_WordNet.pdf

### The web and flow, the tempo of writing: Sentence dynamic

Writing, particularly good writing, is not as flat as a billiard table. It has a tempo that comes and goes, sentence after sentence, reflected in each sentence properties, from sentence length, sentence complexity, its sentiment, concreteness, characters, time and locations. Every aspect of a sentence contributes to the overall tempo of writing. Zoom in at that level and visualize each sentence in the dynamic context of other sentences. In the NLP  GUI under SENTENCE Analysis Tools you will find the many available options to visualize the tempo of writing. Try out **�LP_main.py** or **sentence_analysis_main.py** .

![](media/TIPS_NLP_Things_to_do_with_words_NLP_approach/0016-00.png)
