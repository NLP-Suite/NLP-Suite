---
title: "Stanford CoreNLP annotators: dates, gender, OpenIE"
---

## Stanford CoreNLP Date Extractor

### The Stanford CoreNLP normalized date extractor

Stanford CoreNLP provides a way to extract a normalized date from a text (see Chang and Manning, 2012). In the NLP Suite, open **Parsers & annotators**, choose **Annotator** in its **Task** menu and **Normalized NER date annotator (CoreNLP)** in its **Annotator** menu.

### What does a normalized date look like?

Let’s take a look at what the temporal expressions used in Murphy’s _Miracles Thicker Than Fog_ look like.

|Date expression|Normalized date|
|---|---|
|29-Dec-44|12/29/1944|
|45 years ago|OFFSET P-45Y|
|a minute later|OFFSET PT1M|
|past|PAST_REF|
|now|PRESENT_REF|
|now|PRESENT_REF|
|Now|PRESENT_REF|
|now|PRESENT_REF|
|this day|THIS P1D|
|the day|THIS P1D|
|45 years since the day|THIS P1D OFFSET P45Y|
|Christmas|XXXX-12-25|
|Christmas|XXXX-12-25|
|Christmas Day|XXXX-12-25|
|the day after Christmas|XXXX-12-26|
|29-Dec|XXXX-12-29|
|winter|XXXX-WI|
|Tuesday|XXXX-WXX-2TMO|

Thus, expressions such as Christmas or Christmas days are converted to XXXX-12-25 where the XXXX indicates that the year is unknown. Similarly, the day after Christmas is converted to XXXX-12-26. Any unknown year is converted to XXXX. And so is any unknown month, similarly converted to XX.

### What can you use a normalized date for?

There are several things you can do with normalized dates.

### Analyzing the subfiles separately with NLP tools

If you split a text into subfiles by date (e.g., by hand, using the normalized dates as guides), you could analyze separately the different subfiles with any of the NLP tools to investigate, for instance, the appearance of different actors, actions, locations.

### Studying narrative strategies: story and plot

When properly parsed, these normalized dates can be used to study a story in terms of the narrative difference between story and plot. And what are these?

In _From Words to Numbers_ Franzosi (2004: 56) thus introduces the distinction between story and plot:

It is the Russian formalists who introduced the distinction between story versus plot in narrative (_fabula_ versus _sjužet_). Building upon Aristotle’s idea of plot-structure – mythos, in the master’s own words: “[B]y this term ‘plot-structure’ I mean the organisation of the events” – Tomashevski (1965, p. 67) wrote: “Plot is distinct from story. Both include the same events, but in the plot the events are arranged and connected according to the orderly sequence in which they were presented in the work. [Continued in a note; the story is] “the action itself, … [the plot] how the reader learns of the action.” A story, in other words, refers to a skeletal description of the fundamental events in their natural logical and chronological order (perhaps, with an equally skeletal listing of the roles of the characters in the story).

A _story_ then moves the events chronologically; a _plot_ scrambles them for rhetorical effect, to keep the audience interested, like Hitchcock starting his movies from the murder scene and then moving back to the antecedents.

Normalized dates may give us automatic clues on how an author organizes a narrative.

### Input

In INPUT the routine expects a text file or a set of text files in a directory.

### Output

### csv file

In output the script produces a csv file containing all normalized temporal expressions, with the columns Date expression, Normalized date, tid, Date type, Sentence ID, Sentence, Document ID and Document.

| Date expression | Normalized date | tid | Date type | Sentence ID | Sentence |
|---|---|---|---|---|---|
| the day after Christmas | XXXX-12-26 | t1 | DATE | 2 | It was the day after Christmas. |
| this day | THIS P1D | t2 | PRESENT | 3 | As I was wheeled backward through the glaring hospital corridor, rows … |
| 45 years since the day | THIS P1D OFFSET P45Y | t3 | FUTURE | 3 | As I was wheeled backward through the glaring hospital corridor, rows … |
| Christmas | XXXX-12-25 | t4 | DATE | 4 | The miracles that had come just after Christmas so |
| Tuesday | XXXX-WXX-2TMO | t6 | DAY | 12 | I remembered the lucky accident that brought me to this rolling … |
| Christmas | XXXX-12-25 | t7 | DATE | 15 | I recalled Kathleen 's marvelous calm as Christmas approached |
| Christmas Day | XXXX-12-25 | t8 | DATE | 19 | I remembered Christmas Day, |

The first rows of the csv file for Murphy - Miracles thicker than fog.txt (the Document ID and Document columns are left out here).

### Excel charts

Unless charts are turned off (the **No charts** menu at the bottom of the window), it also writes two kinds of charts:

1. a bar chart showing a frequency distribution of the temporal expressions used in a text;

![](media/TIPS_NLP_Stanford_CoreNLP_annotators/01-0004-06.png)

2. a line chart where temporal expressions are plotted as a function of sentence index; in other words, at what points in a text do certain temporal expressions appear?

![](media/TIPS_NLP_Stanford_CoreNLP_annotators/01-0005-01.png)

### References

- Chang, Angel and Christopher Manning. 2012. “SUTIME: A Library for Recognizing and Normalizing Time Expressions.” _Proceedings of the Eighth International Conference on Language Resources and Evaluation (LREC’12)_ Istanbul, Turkey.

- Franzosi, Roberto. 2004. _From Words to Numbers: Narrative, Data, and Social Science_. Cambridge, UK: Cambridge University Press.

See also [The Stanford CoreNLP parser](<TIPS_NLP_Stanford CoreNLP.pdf>)

## Gender Annotator

Who are the people in a corpus, men or women? The **Gender Annotator: First Names and Pronouns** window guesses the gender of the people a text names, from their first names, and colors them in an HTML copy of the text: red for women, blue for men. In its **Annotate gender with** menu:

- **the CoreNLP gender annotator (names and pronouns)** tags first names and the pronouns *he*, *him*, *his*, *she*, *her*, *hers*. It needs Stanford CoreNLP and much memory, and is right about 60% of the time.
- **a dictionary of first names** looks up the names NER tags as PERSON in a list chosen with **Select dictionary file** (below).
- **US Social Security first names (by state or year)** charts how the names you type under **First names** were given to girls and boys, **By state or year**: **State**, **Year of birth**, or **State & Year of birth**.

A first name is evidence, not a fact. Some names serve both genders (*Jamie*, *Leslie*), and some change with country (*Andrea* is a man's name in Italy) or century (*Leslie* was mostly a boy's name in 1900). Women in nineteenth-century newspapers are often named only as *Mrs. John Smith*, which a first-name lookup calls a man. Read the colored text before you count it.

### How is this different from _Gender Guesser_?

_[Gender Guesser](http://www.hackerfactor.com/GenderGuesser.php)_ is an online tool that aims at identifying the gender of the author of a text (see Argamon et al. 2003). The tools described here aim at identifying the gender of an individual mentioned in a text by its proper name (e.g., John as a male name and Alice as a female name).

### Stanford CoreNLP gender annotator

The algorithm uses the Stanford CoreNLP gender annotator, part of the Stanford CoreNLP toolkit (Manning et al. 2014).

CoreNLP relies on its own name list file, `tmp-stanford-models-expanded/edu/stanford/nlp/models/gender/first_name_map_small`, contained in the models jar of your Stanford CoreNLP download (`stanford-corenlp-<version>-models.jar`, e.g., `stanford-corenlp-4.5.6-models.jar`). This file can be extracted for editing. You can extract the default gender file from that jar in this manner:

- mkdir tmp-stanford-models-expanded

- `cp /path/of/stanford-corenlp-<version>-models.jar tmp-stanford-models-expanded`

- cd tmp-stanford-models-expanded

- `jar xf stanford-corenlp-<version>-models.jar`

- there should now be tmp-stanford-models-expanded/edu

You can also make your own custom gender file. The file should be in this format: JOHN\MALE

With one NAME\GENDER entry per line.

### Dictionary-based approaches

The lib/namesGender subdirectory of the NLP Suite comes with four csv files (Census.csv, CMU.csv, NLTK.csv and SS_yearOfBirth.csv) that contain people’s first names (e.g., John) with their gender (e.g., male). Some of these files provide probabilistic measures about the gender attribution of a name (i.e., how likely is John to be male name? How about Jamie?).

For more name lists not explicitly used here (e.g., African American names), see [mbejda.github.io](http://mbejda.github.io/)

### US Census names

The 1990 United States Census provided data on the distribution of first names in America, with statistics about the likelihood of a first name being male or female.

[1990 Census names files](https://www.census.gov/topics/population/genealogy/data/1990_census/1990_census_namefiles.html)

The 1990 census distributed three files: dist.female.first, dist.male.first, and dist.all.last for last names.

For every name listed, the files provide four items of data:

A “Name” Frequency in percent Cumulative Frequency in percent Rank

For example, in the file (dist.all.last) one entry appears as:

MOORE 0.312  5.312 9

What do these values mean? Let’s unpack the information: the last name MOORE (Name) is possessed by 0.312 percent of our population sample (Frequency in percent);

5.312 percent of the sample population is covered by MOORE and the other 8 names occurring more frequently than MOORE (Cumulative Frequency in percent); the last name MOORE ranks 9th in terms of frequency (Rank).

For a methodological explanation of the US Census gender files, see [the Census Bureau's note](https://www2.census.gov/topics/genealogy/1990surnames/nam_meth.txt?#)

### US Social Security

The United States Social Security provides three different files with thousands of first names classified as F (Female), M (Male) and the frequency of occurrences of the name. The SS Readme file states: “Each file is sorted first on sex and then on number of occurrences in descending order. When there is a tie on the number of occurrences, names are listed in alphabetical order. This sorting makes it easy to determine a name’s rank. The first record for each sex has rank 1, the second record for each sex has rank 2, and so forth. To safeguard privacy, we restrict our list of names to those with at least 5 occurrences.”

[Social Security baby names](https://www.ssa.gov/oact/babynames/limits.html)

In the SS database, names are classified by year (year of birth, yob) giving users the ability to identify the popularity of certain names over time.

![](media/TIPS_NLP_Stanford_CoreNLP_annotators/02-0003-04.png)

The NLP Suite’s copy (lib/namesGender/SS_yearOfBirth.csv) covers the years of birth 1880 to 2021. To bring it up to date, open the **US Social Security website**, download its National and State-specific data, unzip them, and click **Make new Social Security files…**.

### Carnegie Mellon

Mark Kantrowitz, at Carnegie Mellon, developed a [list of first names by gender](https://www.cs.cmu.edu/Groups/AI/areas/nlp/corpora/names/0.html): 4987 female names and 2940 male names.

### Proper noun first names

The algorithm runs the NER (named entity recognition) of the NLP package selected in the setup (Stanford CoreNLP, Stanza or spaCy) and looks up only the words it tags **PERSON**, where they occur. Within each person’s name, the first word found in the selected list is taken as the first name: “Mr. Steve Jones” gives Steve. That word is colored red when the list gives it as female and blue when it gives it as male.

Words that are not tagged PERSON are never colored, even when they are in a list. This matters because the lists hold everyday words: “In”, “My” and “May” are women’s names in the Census list, “Will” a man’s name in Carnegie Mellon’s. “Will” is colored in “Will came home” and not in “it will rain”.

A name listed under both genders takes the gender with the larger frequency in the list (the Census percentages, the Social Security counts, the number of entries for Carnegie Mellon and NLTK). A name with equal frequency under both genders is not colored.

### Personal pronouns

Personal pronouns (“he”, “she” and so on) are not colored, even when NER tags them PERSON (Stanford CoreNLP does).

### INPUT

The algorithm can either process a single file or all the txt files in a directory.

### OUTPUT

- an html file with the text of every input file, the first names colored by gender;
- a csv file listing each first name colored, its gender and the document it is in;
- charts of how many first names of each gender were found and how often each name occurs.

With **US Social Security first names (by state or year)**, the output is a table and a chart of each name’s female and male frequencies by year of birth or by state (“State & Year of birth” gives the table only).

Because NER runs first, the dictionary option takes longer than a plain word lookup.

### References

- Argamon, Shlomo, Moshe Koppel, Jonathan Fine, and Anat Rachel Shimoni. 2003. “Gender, Genre, and Writing Style in Formal Written Texts.” _Text_, Vol. 23, No. 3, pp. 321–346.

- Manning, Christopher D., Mihai Surdeanu, John Bauer, Jenny Finkel, Steven J. Bethard, David McClosky. 2014. “The Stanford CoreNLP Natural Language Processing Toolkit.” _Proceedings of the 52nd Annual Meeting of the Association for Computational Linguistics: System Demonstrations_, pp. 55–60.

## What is OpenIE?

From the [Stanford CoreNLP website](https://stanfordnlp.github.io/CoreNLP/openie.html) we read:

Open information extraction (open IE) refers to the **extraction of relation tuples**, typically binary relations, from plain text, such as (Mark Zuckerberg; founded; Facebook). The central difference from other information extraction is that the schema for these relations does not need to be specified in advance; typically the relation name is just the text linking two arguments. For example, Barack Obama was born in Hawaii would create a triple (Barack Obama; was born in; Hawaii), corresponding to the open domain relation was-born-in (Barack-Obama, Hawaii). This software is a Java implementation of an open IE system described in the paper:

Gabor Angeli, Melvin Johnson Premkumar, and Christopher D. Manning. Leveraging Linguistic Structure For Open Domain Information Extraction. In Proceedings of the Association of Computational Linguistics (ACL), 2015.

The system first splits each sentence into a set of entailed clauses. Each clause is then maximally shortened, producing a set of entailed shorter sentence fragments. These fragments are then segmented into OpenIE triples, and output by the system. An illustration of the process is given for an example sentence below:

![](media/TIPS_NLP_Stanford_CoreNLP_annotators/03-0001-07.png)

### System requirements

OpenIE requires Java 8+ to be installed, and generally requires around 50MB of memory in addition to the memory used by the part of speech tagger and dependency parser (and optional named entity recognizer). Stanford CoreNLP recommends running Java with around 1gb of memory (2gb if using NER) to be safe (i.e., Java -mx1g).

The downloaded NLP Suite brings its own Java. Only if you run the NLP Suite from source code do you need to download and install Java yourself; see [Installing Java](<TIPS_NLP_Running from source.pdf>).

## Input

The Stanford CoreNLP OpenIE takes in input a single text file or a set of text files in a directory.

### Passive sentences

When you pick Stanford CoreNLP (not OpenIE) in the **SVO** window, the SVO script converts passive sentences to active ones; OpenIE triples are kept as OpenIE produces them. When the passive subject (the agent) of the sentence is not available, the script will insert the default unknown subject as **Inferred_Subject_Passive** (e.g., “A beautiful car was bought” gives Subject: Inferred_Subject_Passive, Verb: bought, Object: car).

## Output

The NLP Suite uses Stanford CoreNLP OpenIE in the SVO script. Contrary to the NLP Suite Stanford CoreNLP parsers, the OpenIE script does not produce in output a CoNLL table. Just a csv file with the SVO triplets.

![](media/TIPS_NLP_Stanford_CoreNLP_annotators/03-0002-10.png)

## References

Klein, Dan and Christopher D. Manning. 2003. “Accurate Unlexicalized Parsing.” _Proceedings of the 41st Meeting of the Association for Computational Linguistics_, pp. 423–430.

Angeli, Gabor, Melvin Johnson Premkumar, and Christopher D. Manning. 2015. “Leveraging Linguistic Structure For Open Domain Information Extraction.” _Proceedings of the Association of Computational Linguistics (ACL)_.

See also [Installing Java](<TIPS_NLP_Running from source.pdf>), [The Stanford CoreNLP parser](<TIPS_NLP_Stanford CoreNLP.pdf>) and [The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>).
