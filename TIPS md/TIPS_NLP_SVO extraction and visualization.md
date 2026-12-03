---
title: "SVO extraction and visualization"
---

# Automatic Extraction and Visualization of Subject-Verb-Object (SVO) Triplets

# The 5 Ws of narrative: Who, What, Where, When, and Why

The SVO extraction and visualization pipeline is fundamentally about extraction at least some of the 5Ws of narrative: Who, What, Where, When. The SVO are about **Who-What-Whom** , visualized in network graphs (via Gephi). The **Where** is about the locations mentioned in the text and visualized as points on a map (via Google Earth Pro). The **When** is about the times and dates mentioned in the text and visualized as Excel charts.

As for the **Why** … it is beyond the scope of the current pipeline or, more generally, of automatic computational tools.

# A convenient GUI for SVO extraction and visualization

The front-end Python 3 scripts provide a convenient and easy-to-use Graphical User Interface (GUI) where the steps required to extract and visualize SVO triplets are clearly laid out.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0002-00.png)

The GUI offers a pipeline for extracting and visualizing SVO triplets conveniently stringing together of a set of Python scripts.

# _utf-8 compliance_

Most CoreNLP algorithms require in input text files that are utf-8 compliant, i.e., texts encoded in utf-8 format (on text encoding, see TIPS_NLP_Text encoding.pdf). Make sure to test your input file(s).

# _Stanford CoreNLP coreference resolution_

SVO triplets can represent meaningful sentences in a simplified 3-term structure. In order to improve the quality of SVOs, users can choose to run the pronominal coreference resolution, based on Stanford CoreNLP, before SVO extraction. Basically, coreference would replace pronouns such as _he, she, they, us_ , … to their respective nouns. “President Obama said that he would…” would be _resolved_ as “President Obama said that Obama would…”.  To learn more about coreference resolution read TIPS_NLP_Stanford CoreNLP coreference resolution.pdf

# _Dealing with an imperfect tool: Manual coreference_

Automatic coreference is far from a perfect tool with only about 65% accuracy. You can always manually edit the coreference text. **Unfortunately, this option requires a large memory since it brings in memory both files, original and coreferenced side-by-side. A memory hog! You may not have enough memory on your computer for this option.**

# _Stanford CoreNLP date extractor_

The CoreNLP date extractor extracts any temporal expression mentioned in the text in standardized, uniform ways (“normalized dates”) that can be compared, sorted, and analyzed to bring out a text’s narrative strategy (to learn more about CoreNLP date extractor, normalized dates, and story vs plot narrative strategies, read TIPS_NLP_Stanford CoreNLP date extractor.pdf).

# _The SVO extractors_

At the heart of the pipeline are three different approaches to SVO extraction:

1. Stanford CoreNLP enhanced dependencies parser

2. SENNA

3. Stanford CoreNLP OpenIE (Open Information Extraction)

_Stanford CoreNLP Enhanced Dependencies Parser_

Please, see the TIPS file **TIPS_NLP_SVO Stanford CoreNLP enhanced dependencies parser.pdf** .

_SENNA (Semantic/syntactic Extraction using a Neural Network Architecture)_

Please, see the TIPS file **TIPS_NLP_SVO SENNA.pdf** .

_Stanford CoreNLP OpenIE (Open Information Extraction)_

Please, see the TIPS file **TIPS_NLP_Stanford CoreNLP OpenIE.pdf** .

_Filtering SVOs via dictionary files_

The SVO extractors produce in output triplets of various types. As a social scientist you may be interested in Who Does What, in social actors and social action. No point, perhaps, knowing that a door is blue or made of wood. The SVO GUI provides a way for you to filter each of the three elements of the SVO triplet, keeping only those values for each contained in a supplied dictionary file.

_Where do these dictionary files come from?_

The NLP Suite comes with three default dictionary files in csv format and stored in the lib subdirectory: the social-actor-list.csv and social-action-list.csv. These files have been constructed using the WordNet tool (Zoom IN/DOWN option with ‘Person’ as the keyword (synset) starting point. These produce exhausting lists of over 18,000 social actors and 10,000 social actions. For restricted domains these lists may provide both too few and too many entries. For instance, suppose you are working with folk tales. You will find there many talking foxes, flying horses, and many other anthropomorphized animals (e.g., _The Three Little Pigs_ English folk tale in our default sample texts). None of the animals will be in the default social-actor-list.csv. You may wish to build your own list.

_How do you build your own filter dictionary lists?_

You can build your lists, based on your specific corpus, by running the Stanford CoreNLP to produce the CoNLL table, run an SQL query to obtain a frequency distribution of all tokens (found in the field FORM) that have specific POSTAG labels (e.g., nsubj (nominal subject) or specific NER values (e.g., PERSON), then manually inspect the query results keeping social actors only. You can also use the results of these queries in conjunction with the WordNet tool to see which nouns are animals, for instance.

# Input

In INPUT the routine expects a text file or a set of text files in an input directory.

# _Using a merged file in input_

Another analysis strategy for many files, instead of the input directory option where all the text files present in the directory are processed one at a time, is to merge the files into a single file and then process the merged file as a single file.

_How do you merge files?_

When you run in command line python NLP_main.py, under General tools, Data & File Handling Tools, select the option File manager (Merge, Split) to open the File manager GUI.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0004-06.png)

You can also run directly in command line python file_manager_merger_splitter_main.py to open that same GUI.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0004-08.png)

The _Merge files_ widget, when ticked, provides many options.

**Please, read the TIPS file TIPS_NLP_Files merger.pdf to learn more about this important topic.**

# Output

In output, the SVO script produces several different files, a csv file, a gexf Gephi file, a kml Google Earth Pro file.

# _csv files_

The main csv file (characterized by the substring _svo in the filename) contains the basic information produced by the SVO extract scripts, perhaps with filtered values. All three SVO extractor scrits produce very similarly formatted output. Here is what that file looks like.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0005-00.png)

Other csv files provide various information produced, for instance, by the GIS scripts.

# _SVO relations: Network graphs in Gephi_

Relations between S and O via V can be visualized as network graphs using the freeware Gephi tool. The NLP Suite wrapper for Gephi will automatically construct a dynamic network graph, i.e., a graph that changes overtime and where the sentence index of each SVO is taken as proxy for time. This way, you can see the movement of SVOs across the document.

This is what Gephi looks like when it opens up on the SVO output generated using one of the default documents, Murphy’s _Six miracles_ story.

If you press OK, this is what you get.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0006-00.png)

You click OK and you get this

![](media/TIPS_NLP_SVO_extraction_and_visualization/0006-02.png)

**What is that blob? Not a helpful visual!** Don’t be turned off. Easy to bring to life this blob, including visualizing the network as a dynamic graph by enabling the timeline… please, read all the TIPS files on how to get going with Gephi.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0007-00.png)

**_SVO relations: A wordcloud of Subjects, Verbs, and Objects_**

Another way to visualize relations between SVOs is to map S, V, and O values in different colors in a wordcloud.

_Word size and color_

The combination of word sizes and colors may hopefully give you a visual sense of what is going on, where **word size** is related to word frequency; and the **colors** indicate S, or V, or O: yellow for S, red for V, blue for O.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0008-00.png)

**_Mapping the WHERE: GIS maps in Google Earth Pro_**

When the Visualize Where option is ticked, the SVO script will automatically geocode any location found in the text and map in using Google Earth Pro. When running SVO using one of the default documents, Murphy’s _Six miracles_ story, this is what the map will look like.

![](media/TIPS_NLP_SVO_extraction_and_visualization/0009-00.png)

# _Excel charts_

The SVO pipeline also produces several kinds of Excel bar and line charts to help the user to make sense of the data.

# References

TIPS_NLP_Java download install run.pdf TIPS_NLP_Stanford CoreNLP parser.pdf TIPS_NLP_Stanford CoNLL table.pdf TIPS_NLP_Text encoding.pdf TIPS_NLP_Files merger.pdf TIPS_NLP_Stanford CoreNLP coreference resolution.pdf TIPS_NLP_Stanford CoreNLP date extractor.pdf TIPS_NLP_SVO Stanford CoreNLP enhanced dependencies parser.pdf TIPS_NLP_SVO SENNA.pdf TIPS_NLP_Stanford CoreNLP OpenIE.pdf TIPS_NLP_Geocoding.pdf TIPS_NLP_Google Earth Pro.pdf TIPS_NLP_Google Earth Pro From KML to Excel.pdf
