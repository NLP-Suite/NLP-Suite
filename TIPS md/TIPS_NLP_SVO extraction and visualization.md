---
title: "Subject-verb-object (SVO) extraction"
---

# The 5 Ws of narrative: Who, What, Where, When, and Why

The SVO extraction and visualization pipeline is fundamentally about extracting at least some of the 5Ws of narrative: Who, What, Where, When. The SVO are about **Who-What-Whom**, visualized in network graphs (via Gephi). The **Where** is about the locations mentioned in the text and visualized as points on a map (via Google Earth Pro). The **When** is about the times and dates mentioned in the text and visualized as Excel charts.

As for the **Why** … it is beyond the scope of the current pipeline or, more generally, of automatic computational tools.

# A convenient GUI for SVO extraction and visualization

The front-end Python 3 scripts provide a convenient and easy-to-use Graphical User Interface (GUI) where the steps required to extract and visualize SVO triplets are clearly laid out.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0002-00.png)

The GUI offers a pipeline for extracting and visualizing SVO triplets conveniently stringing together of a set of Python scripts.

## utf-8 compliance

Most CoreNLP algorithms require in input text files that are utf-8 compliant, i.e., texts encoded in utf-8 format (on text encoding, see [Text encoding (utf-8)](<TIPS_NLP_Text encoding (utf-8).pdf>)). Make sure to test your input file(s).

## Stanford CoreNLP coreference resolution

SVO triplets can represent meaningful sentences in a simplified 3-term structure. In order to improve the quality of SVOs, users can choose to run the pronominal coreference resolution, based on Stanford CoreNLP, before SVO extraction. Basically, coreference would replace pronouns such as _he, she, they, us_, … with their respective nouns. “President Obama said that he would…” would be _resolved_ as “President Obama said that Obama would…”.  To learn more about coreference resolution read [Coreference resolution](<TIPS_NLP_Coreference resolution.pdf>).

## Dealing with an imperfect tool: Manual coreference

Automatic coreference is far from a perfect tool with only about 65% accuracy. You can always manually edit the coreference text. **Unfortunately, this option requires a large memory since it brings in memory both files, original and coreferenced side-by-side. A memory hog! You may not have enough memory on your computer for this option.**

## Stanford CoreNLP date extractor

The CoreNLP date extractor extracts any temporal expression mentioned in the text in standardized, uniform ways (“normalized dates”) that can be compared, sorted, and analyzed to bring out a text’s narrative strategy (to learn more about CoreNLP date extractor, normalized dates, and story vs plot narrative strategies, read [Dates (CoreNLP SUTime)](<TIPS_NLP_Stanford CoreNLP date extractor.pdf>)).

## The SVO extractors

At the heart of the pipeline are four SVO extractors, chosen in the SVO package menu (* runs spaCy, Stanford CoreNLP and Stanza and compares their results; OpenIE runs only when selected on its own):

1. spaCy

2. Stanford CoreNLP enhanced dependencies parser

3. Stanza

4. Stanford CoreNLP OpenIE (Open Information Extraction)

### Stanford CoreNLP Enhanced Dependencies Parser

Please, see *[Enhanced dependencies and SVO (CoreNLP)](<TIPS_NLP_Stanford CoreNLP enhanced dependencies parser (SVO).pdf>)*.

### Stanford CoreNLP OpenIE (Open Information Extraction)

Please, see *[Open information extraction (CoreNLP OpenIE)](<TIPS_NLP_Stanford CoreNLP OpenIE.pdf>)*.

### Filtering SVOs via dictionary files

The SVO extractors produce in output triplets of various types. As a social scientist you may be interested in Who Does What, in social actors and social action. No point, perhaps, knowing that a door is blue or made of wood. The SVO GUI provides a way for you to filter each of the three elements of the SVO triplet, keeping only those values for each contained in a supplied dictionary file.

### Where do these dictionary files come from?

The NLP Suite comes with three default dictionary files in csv format, stored in the lib/wordLists subdirectory: social-actor-list.csv, animal-social-actor-list.csv and social-action-list.csv. These files have been constructed using the WordNet tool (Zoom IN/DOWN option with ‘Person’ as the keyword (synset) starting point). They produce exhaustive lists of over 30,000 social actors and 12,000 social actions. For restricted domains these lists may provide both too few and too many entries. For instance, suppose you are working with folk tales. You will find there many talking foxes, flying horses, and many other anthropomorphized animals (e.g., _The Three Little Pigs_ English folk tale in our default sample texts). None of the animals will be in the default social-actor-list.csv; use animal-social-actor-list.csv instead, or build your own list.

### How do you build your own filter dictionary lists?

You can build your lists, based on your specific corpus, by running the Stanford CoreNLP to produce the CoNLL table, run an SQL query to obtain a frequency distribution of all tokens (found in the field FORM) that have specific DEPREL labels (e.g., nsubj, nominal subject) or specific NER values (e.g., PERSON), then manually inspect the query results keeping social actors only. You can also use the results of these queries in conjunction with the WordNet tool to see which nouns are animals, for instance.

# Input

In INPUT the routine expects a text file or a set of text files in an input directory.

## Using a merged file in input

Another analysis strategy for many files, instead of the input directory option where all the text files present in the directory are processed one at a time, is to merge the files into a single file and then process the merged file as a single file.

### How do you merge files?

In the NLP Suite main menu, under GENERAL UTILITY, Pre-processing, select File merger (file content); or open File handler (all options) and click File merger (Open GUI). When running from source code, you can also open it with `python src/file_merger_main.py`.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0004-06.png)

The File merger GUI shows its options directly: Save filename in output, Embed filename in separators, Character separator, Process subdirectories.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0004-08.png)

**Please, read [File merger](<TIPS_NLP_File merger.pdf>) to learn more about this important topic.**

# Output

In output, the SVO script produces several different files: csv files, a gexf Gephi file, a wordcloud, Sankey, sunburst and treemap charts, and a KML Google Earth Pro file.

## csv files

The main csv file (characterized by the substring _svo in the filename) contains the basic information produced by the SVO extract scripts, perhaps with filtered values. All SVO extractors produce very similarly formatted output. Here are a few of its rows for Murphy’s _Six miracles_ story (Stanford CoreNLP; the file also has Negation, Location, Person, Organization, Date type and Document columns).

| Subject (S) | Verb (V) | Object (O) | Date expression | Normalized date | Sentence ID | Sentence |
|---|---|---|---|---|---|---|
| it | be_ | day | the day after Christmas | XXXX-12-26 | 2 | It was the day after Christmas. |
| miracle | come_after | Christmas | Christmas | XXXX-12-25 | 4 | The miracles that had come just after Christmas so long ago. |
| He | introduce | himself | | | 6 | He came to introduce himself to me in the little cubicle … |
| wife | hold | hand | | | 7 | My wife, Kathleen, held my hand and tried to look calm. |
| tumor | nestle_against | side | Tuesday morning | XXXX-WXX-2TMO | 12 | I remembered the lucky accident that brought me to this rolling gurney … |

Other csv files provide various information produced, for instance, by the GIS scripts.

## SVO relations: Network graphs in Gephi

Relations between S and O via V can be visualized as network graphs using the freeware Gephi tool. The NLP Suite wrapper for Gephi will automatically construct a dynamic network graph, i.e., a graph that changes over time and where the sentence index of each SVO is taken as proxy for time. This way, you can see the movement of SVOs across the document.

This is what Gephi looks like when it opens up on the SVO output generated using one of the default documents, Murphy’s _Six miracles_ story.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0006-02.png)

**What is that blob? Not a helpful visual!** Don’t be turned off. Easy to bring to life this blob, including visualizing the network as a dynamic graph by enabling the timeline… please, read all the TIPS files on how to get going with Gephi. Here is the same kind of network, from the CoreNLP SVOs of a corpus of a hundred documents, once laid out and coloured in Gephi.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0007-00.png)

## SVO relations: A wordcloud of Subjects, Verbs, and Objects

Another way to visualize relations between SVOs is to map S, V, and O values in different colors in a wordcloud.

### Word size and color

The combination of word sizes and colors may hopefully give you a visual sense of what is going on, where **word size** is related to word frequency; and the **colors** indicate S, or V, or O: red for S, blue for V, green for O. The wordcloud below is of the lemmatized SVOs of Murphy’s _Six miracles_ story (Stanford CoreNLP). The wordcloud is produced, with the Gephi network graphs, when Visualize SVO relations is ticked.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0008-00.png)

## Mapping the WHERE: GIS maps in Google Earth Pro

When the Visualize Where (via Google Earth Pro & Google Maps) option is ticked, the SVO script will automatically geocode any location found in the text and map it in Google Earth Pro and Google Maps. Here is the map for a corpus of a hundred documents, zoomed in on Europe.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0009-00.png)

## Excel charts

The SVO pipeline also produces several kinds of Excel bar and line charts to help the user to make sense of the data.

# References

[Installing Java](<TIPS_NLP_Java download install run.pdf>)

[The Stanford CoreNLP parser](<TIPS_NLP_Stanford CoreNLP parser.pdf>)

[The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>)

[Text encoding (utf-8)](<TIPS_NLP_Text encoding (utf-8).pdf>)

[File merger](<TIPS_NLP_File merger.pdf>)

[Coreference resolution](<TIPS_NLP_Coreference resolution.pdf>)

[Dates (CoreNLP SUTime)](<TIPS_NLP_Stanford CoreNLP date extractor.pdf>)

[Enhanced dependencies and SVO (CoreNLP)](<TIPS_NLP_Stanford CoreNLP enhanced dependencies parser (SVO).pdf>)

[Open information extraction (CoreNLP OpenIE)](<TIPS_NLP_Stanford CoreNLP OpenIE.pdf>)

[Geocoding: from place names to coordinates](<TIPS_NLP_GIS_Geocoding.pdf>)

[Google Earth Pro](<TIPS_NLP_GIS_Google Earth Pro.pdf>)

[Google Earth Pro: from KML to Excel](<TIPS_NLP_GIS_Google Earth Pro From KML to Excel.pdf>)
