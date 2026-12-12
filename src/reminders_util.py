# Written by Cynthia Dong April 2020
# Edited by Roberto Franzosi
import csv
import json

# if IO_util.install_all_Python_packages(window,"reminders_util",['os','tkinter','pandas'])==False:
#     sys.exit(0)
import os
import tkinter.messagebox as mb

import GUI_IO_util

# reminders content for specific GUIs are set in the csv file reminders
# check if the user wants tadded the release_version.txt fio see the message again
# reminders are typically called from GUIs (at the bottom)
#   but can also be called from main or util scripts
#       e.g., file_splitter_util
#       e.g., GIS_geocoder_util

# below is a lit of most reminders called from various scripts with their title_options and message


title_options_English_language_WordNet = ["English language & WordNet"]
message_English_language_WordNet = "WordNet is available for English texts and, through the Open Multilingual WordNet, for about 30 other languages (Italian, French, Spanish, Portuguese, Japanese, Chinese and others; not German or Russian). The corpus language set in the Parser & language setup has no wordnet."

title_options_English_language_Gensim = ["English language & Gensim topic modeling"]
message_English_language_Gensim = "Gensim topic modeling is only available for texts in the English language."


# The core text analyses of the NLP Suite are based on the FREEWARE Stanford CoreNLP. You can download Stanford CoreNLP at https://stanfordnlp.github.io/CoreNLP/download.html.\n\n   3. GEPHI. The visualization of network graphs requires the installation of the FREEWARE software Gephi. You can download and install Gephi at https://gephi.org/users/download/\n\n   4. GOOGLE EARTH PRO. The visualization of geographic maps requires the installation of the FREEWARE software Google Earth Pro. You can download and install Google Earth Pro at https://www.google.com/earth/versions/#download-pro.\n\n   5. MALLET. MALLET topic modelling requires the installation of the FREEWARE MALLET. You can download and install MALLET at http://mallet.cs.umass.edu/download.php.
# message_NLP_Suite_welcome = 'Welcome to the NLP Suite a package of Python 3 and Java tools designed for text processing and visualization. The Suite requires several FREWARE software components in order to run. You will need to download and install them or some functionality will be lost for some of the scripts (e.g., you cannot do any textual analysis of any kind without Stanford CoreNLP or produce any geographic maps without Google Earth Pro).'


title_options_narrative_analysis_ALL = ["Narrative analysis: every option opens its own GUI"]
message_narrative_analysis_ALL = 'Every checkbox in this Narrative analysis GUI is an "Open GUI" option: ticking one and clicking RUN opens a separate, dedicated GUI (NER, gender, sentiment arcs, coreference, GIS, SVO, shape of stories, ...) where you carry out that specific task with its own options.\n\nThis GUI does not run the analyses itself; it is a launcher that takes you to the right tool.'

title_options_NLP_Suite_architecture = ["NLP Suite architecture & filenames"]
message_NLP_Suite_architecture = "The Python scripts in the NLP Suite have filenames that clearly identify the Suite architecture.\n\nThe filename suffix designates two different types of files: _main and _util.\n\nThe _main files, with their GUI options, lay out on the screen the widgets of a tool; you open them from the NLP Suite menu. They may call _util files, which hold the algorithms.\n\nThe filename prefix clusters together scripts used for the same purpose. Thus GIS_ identifies all files dealing with maps and html_annotator_ all files dealing with HTML annotation.\n\nIf you run the NLP Suite from source code, every _main script can also be started on its own, e.g., python src/knowledge_graphs_main.py."

title_options_NLP_Suite_reminders = ["NLP Suite reminders"]
message_NLP_Suite_reminders = "Several NLP Suite scripts will fire up reminders for the user. You can turn them off once you are familiar with a script. You can always turn any reminder back ON (or OFF for that matter) if you select the reminders dropdown menu at the bottom of each GUI and then select a specific reminder (if reminders are available for that GUI)."

title_options_SVO_system_requirements = ["SVO system requirements"]
message_SVO_system_requirements = "The extraction and visualization of SVOs requires several software components.\n\n1. The extraction of SVOs requires the Stanford CoreNLP set of NLP tools. You can download the FREEWARE Stanford CoreNLP at https://stanfordnlp.github.io/CoreNLP/download.html.\n\n2. CoreNLP requires Java 17 or later. The downloaded NLP Suite includes it; if you run the NLP Suite from its source code, install Java 17 or later from https://adoptium.net/temurin/releases/?version=17\n\n3. The visualization of the SVO output as GIS maps and network graphs further requires the installation of the FREEWARE software Gephi and Google Earth Pro.\n\n3a. You can download and install the FREEWARE GEPHI at https://gephi.org/users/download/\n\n3b. You can download and install the FREEWARE GOOGLE EARTH PRO at https://www.google.com/earth/versions/#download-pro"


title_options_SVO_corpus = ["SVO with corpus data"]
message_SVO_corpus = "You have selected to work with a set of txt files in a directory (your corpus).\n\nBeware that SVO extraction with Stanford CoreNLP is computationally demanding. Furthermore, depending upon the options you choose (manual coreference editing, GIS maps), it may require manual input on each input file processed.\n\nDepending upon corpus size, manual coreference is also not possible, due to memory requirements."

title_options_SVO_output = ["SVO output"]
message_SVO_output = "The SVO pipeline will create in output an SVO subdirectory inside the main output directory.\n\nDepending upon the options you select it will also create different subdirectories (e.g., GIS, WordNet) inside the SVO subdirectory. Contrary to this, the creference resolution option will create a subdirectory inside the main output directory rather than the SVO subdirectory, since coreferenced files can then be used as input to any NLP algorithms.\n\nDepending upon the options you select, the SVO pipeline will produce different types of files: cvf files, wordcloud image, Google Earth Pro map, and Gephi network graph.\n\nWhile cvf and png files are easy to read, less so are Google Earth Pro kml files and, particularly, Gephi gexf files.\n\nPLEASE, read the Gephi TIPS file before you run the SVO pipeline."

title_options_SVO_default = ["SVO default visualization options"]
message_SVO_default = "The SVO algorithms use default settings for visualizing results in Python Wordclouds and Google Earth Pro. If you want to customize the visualization options, please, use the Wordclouds GUI and the GIS Google Earth GUI with the csv files produced by SVO in input."

title_options_no_SVO_records = ["No SVO records extracted"]
message_no_SVO_records = "The SVO algorithms have not extracted any SVOs. If you have selected to filter Subject and/or Verb, the filtering algorithms may have excluded available records.\n\nYou may want to untick either/both checkboxes and try again."

title_options_SVO_Inferred_Subject_Passive = ["SVO Inferred_Subject_Passive"]
message_SVO_Inferred_Subject_Passive = 'The SVO algorithms convert passive sentences into active ones. When no subject is present (e.g., "A beautiful car was bought"), a subject is automatically added as Inferred_Subject_Passive (e.g., Subject (S): Inferred_Subject_Passive Verb (V): bought Object (O): car).'

title_options_CoreNLP_pronouns = ["CoreNLP pronouns detected"]
message_CoreNLP_pronouns = "The CoreNLP algorithms have detected the presence of pronouns (e.g., he, she). You should run the coreference annotator to resolve the coreferences."


title_options_Stanza_languages = ["Stanza languages"]
message_Stanza_languages = 'Pressing + with the default language option "English" displayed in the dropdown menu, will add "English" to the list of languages processed by Stanza. If you do not wish to include "English," please, click the Reset button first then add the languages to be processed one at a time.'


# MWL Multi word locations and multi names locations
title_options_GIS_MWL = ["GIS Multi-name Locations"]
message_GIS_MWL = (
    "Locations known under different names (e.g., 'United States', 'US', 'USA'), can be all geocoded under a single name (e.g., 'United States'). The multiple name locations are listed in the csv file multi_name_locations.csv."
    "You can edit that file to your specific needs and improve geocoding."
)


title_options_WordNet_verb_aggregation = ["WordNet VERB aggregation"]
message_WordNet_verb_aggregation = "CAVEAT!\n\nFor VERBS, the aggregated 'stative' category includes the auxiliary 'be' probably making up the vast majority of stative verbs. Similarly, the category 'possession' include the auxiliary 'have' (and 'get'). You may wish to exclude these auxiliary verbs from frequencies.\n\nThe WordNet_UP function will automatically compute VERB frequencies with/without auxiliaries and display both Excel charts."

title_options_spaCy_parameters = ["spaCy annotators"]
message_spaCy_parameters = "Contrary to Stanford CoreNLP and Stanza, spaCy does not process specific annotators (e.g., POS, NER). Regardless of selected annotator, spaCy will also process the corpus with its full parser."


title_options_topic_modelling_number_of_topics = ["Topic modelling: Number of topics"]
message_topic_modelling_number_of_topics = "You are running the topic modelling algorithm with the default value of 20 topics.\n\nYOU ARE STRONGLY ADVISED to run the algorithm repeatedly with different number of topics (e.g., 50, 40 30, 20, 10). You should then select the number of topics that gives you the best set of topics with no or minimum word overlap across topics. When running Gensim, the topic circles displayed in the Intertopic Distance Map (via multidimensional scaling) should be scattered throughout the four quadrants and should not be overlapping."

title_options_Word2Vec = ["Word2Vec HTML visual"]
message_Word2Vec = "The Word2Vec HTML visual may be very messy.\n\nDepending upon the number of words displayed, it will be impossible to see anything but a black blotch.\n\nIf that happens, with your mouse, draw an area you want to focus on in the Cartesian plane where the image is displayed. It will re-displayed with a much clearer focus. You can repeat that operation in the new display to further zoom in.\n\nYOU CAN GO BACK TO THE ORIGINAL DISPLAY BY CLICKING THE REFRESH BUTTON IN YOUR BROWSER."

title_options_Word2Vec_eucledian_distance = ["Word2Vec Eucledian distance"]
message_Word2Vec_eucledian_distance = "The Word2Vec algorithms compute the Eucledian distance of every word with every other word for the 10 most frequent words. You can use this csv file to locate the most significant words in the Cartesian space."


title_options_CoreNLP_coref = ["Stanford CoreNLP coref merged files"]
message_CoreNLP_coref = "The Stanford CoreNLP coref annotator with a corpus of files in a directory in input will create a merged corefed file (with filenames embedded in <@# #@>) in output.\n\nManual coreference resolution will not be available; depending upon the number of files merged, bringing the files into memory for manual editing may exceed memory capacity. You can always\n   1. manually edit the merged file anyway using the 'coreference_main' GUI;\n   2. split the merged file and then edit the individual coreferenced files, again, using the 'coreference_main' GUI."

title_options_only_CoreNLP_coref = ["Stanford CoreNLP coreference"]
message_only_CoreNLP_coref = "The coreference algorithms in this GUI are available for three NLP packages: Stanford CoreNLP (it requires the external software Stanford CoreNLP), Stanza, and BERT (fastcoref, English only).\n\nSelect the package in this GUI."


title_options_only_CoreNLP_CoNLL_repetition_finder = ["K sentences repetition finder in CoNLL table"]
message_only_CoreNLP_CoNLL_repetition_finder = "In the CoNLL table analyzer GUI there is another K-sentences repetition finder algorithm. It provides data based based on the CoNLL table POS tags on counts and proportions of nouns, verbs, adjectives, and proper nouns in the first and last K sentences of a document."

lemma_frequencies = ["Lemma frequency"]
message_lemma_frequencies = "A blank is likely to be a frequent lemma in your corpus. It is likely to 'mask' all other values. If that is the case, when the chart is displayed you may want to delete rows containing a blank lemma to have a better view of all other values."

NER_frequencies = ["NER tags frequency"]
message_NER_frequencies = "O is likely to be the most frequent NER tag in your corpus. It is likely to 'mask' all other tags. If that is the case, when the chart is displayed you may want to delete the row containing the O tag in the Data worksheet of the Excel chart file to have a better view of all other tags."

DepRel_frequencies = ["DepRel tags frequency"]
message_DepRel_frequencies = "punct (punctuation) and det (determiner/article) are likely to be the most frequent DepRel tags in your corpus. It is likely to 'mask' all other tags. If that is the case, when the chart is displayed you may want to delete in the Data worksheet of the Excel chart file the rows containing the 'punct' and 'det' tags to have a better view of all other tags."

title_options_CoreNLP_version = ["CoreNLP version"]
message_CoreNLP_version = "The CoreNLP version you are using is behind the latest Stanford CoreNLP version available on GitHub (https://stanfordnlp.github.io/CoreNLP/download.html).\n\nYour current version of Stanford CoreNLP will run anyway, but you should update to the latest release."


title_options_CoreNLP_NER_tags = ["CoreNLP NER tags"]
message_CoreNLP_NER_tags = "The CoNLL table produced by the CoreNLP parser has a record for each token in the document(s) processed.\n\nIf you are planning to produce frequency distributions of NER tags directly from the CoNLL table, you need to remember that tags such as 'Date' or 'City' may be grossly overestimated. For instance, in the expression 'the day before Christmas' each word 'the,' 'day,' 'before,' 'Christmas' will be tagged as NER date. The same is true for NER CITY tags such as 'New York City.'\n\nA better way to obtain frequency distributions of NER values is to run the NER annotators from the 'NER_main.py.'"

title_options_CoreNLP_website = ["CoreNLP language/annotator options website"]
message_CoreNLP_website = "You will be asked next if you want to open the Stanford CoreNLP language website to get a list of available annotators for each supported language.\n\nIf you do not want to be asked again to open the website, just hit 'No' below."

title_options_TIPS_file = ["Open TIPS file"]
message_TIPS_file = "You will be asked next if you want to open a TIPS file for help.\n\nIf you do not want to be asked again to open the TIPS file, just hit 'No' below."

title_options_CoreNLP_POS_NER_maxlen = ["CoreNLP POS/NER max sentence length"]
message_CoreNLP_POS_NER_maxlen = "The CoreNLP POS/NER annotators set a maximum sentence length for processing.\n\nSentences longer than your selected max length will be cut and some POS/NER tags in those long sentences may be lost."

title_options_CoreNLP_nn_parser = ["Clause tags with CoreNLP neural network parser"]
message_CoreNLP_nn_parser = "The CoreNLP neural network parser does not produce clause tags in output. The column 'Clause Tag' in the output csv CoNLL table would contain all blank values."

title_options_CoreNLP_quote_annotator = ["CoreNLP quote annotator"]
message_CoreNLP_quote_annotator = "The CoreNLP quote annotator works with double quotes as default \" rather than with single quotes '. If your document(s) use single quotes for dialogue, make sure to tick the checkbox 'Include single quotes'. The Stanford CoreNLP annotator will then process BOTH single AND double quotes, otherwise single quotes for dialogues would be missed (e.g., The user said: 'This NLP Suite sucks.')."

title_options_memory = ["Available memory"]
message_memory = "Your computer may not have enough memory to run some of the more resource-intensive algorithms of Stanford CoreNLP (e.g., coreference or some neural network models)\n\nStill, there are several options you may take (e.g., splitting up long documents into shorter parts and feeding tem to CoreNLP; checking your sentence length statistics - anything above 70 will most likely give you troubles, cnsidering that the average sentence length in modern English is 20 words). On Stanford Core NLP and memory issues, please, read carefully the TIPS_NLP_Stanford CoreNLP.pdf."

title_options_CoreNLP_percent = ["% sign in file"]
message_CoreNLP_percent = 'The file contains % sign. This will break Stanford CoreNLP annotators. The % sign was temporarily replaced with "percent" for processing. But... you should run the script "Convert non-ASCII apostrophes & quotes and % to percent" to change the sign permanently.'


title_options_CoNLL_analyzer = ["CoNLL table analyzer"]
message_CoNLL_analyzer = "The Stanford CoreNLP GUI will now open the 'CoNLL table analyzer' GUI. When the GUI opens, you will need to select theGUI-specific I/O configuration.\n\nIn the 'CoNLL table analyzer' GUI you can:\n\n  1. search the words contained in the CoNLL table (the one just created or a different one) by their syntactical properties and the type of relations to other words;\n  2. compute frequency distributions of various types of linguistic objects: clauses, nouns, verbs, function words ('junk/stop' words)."

title_options_CoNLL_table_verb_modality = ["CoNLL table - Verb modality"]
message_CoNLL_table_verb_modality = "The categories of Verb modality (Obligation, Will/would, Can/may) computed from the CoNLL table are NOT mutually exclusive. The same verb may appear in several categories."

title_options_CoreNLP_split_files = ["CoreNLP split files"]
message_CoreNLP_split_files = 'Stanford CoreNLP has a limit of 100,000 characters maximum text size.\n\nThe input file was automatically split into chunks smaller than 100K characters size, fed to Stanford CoreNLP and the output recomposed into a single file.\n\nSplit files are created in a sub-folder named "split_files" inside the directory where the input txt files are located, regardless of the choice of output directory.\n\nIf you are processing files in a directory, other files may similarly need to be split and the message display may become annoying.'

title_options_CoreNLP_sentence_length = ["CoreNLP sentence length"]
message_CoreNLP_sentence_length = "The length of the current sentence exceeds 100 words. The average sentence length in modern English is 20 words.\n\nMore to the point, Stanford CoreNLP's performance deteriorates with sentences with more that 70/100 words.\n\nYou should run the algorithm that extracts all sentences from a corpus and computes sentence length. This will allow you to either edit the sentence manually or perhaps run the algorithm that will add full stops (.) to sentences without end-of-sentence markers (too many sentences of this kind, one after the other, can create unduly long sentences).\n\nOn Stanford CoreNLP and memory and performance issues and what to do about them, please, read carefully the TIPS_NLP_Stanford CoreNLP.pdf.\n\nIf you are processing files in a directory, other files may similarly need to be split and the message display may become annoying."

title_options_Output_directory_of_split_files = ["Output directory of split files"]
message_Output_directory_of_split_files = "This is a reminder that all file splitter scripts save the split files inside a subdirectory by the name of split_files of the directory where the input txt files are located, regardless of the choice of output directory."

title_options_line_length = ["Line length"]
message_line_length = "Line length only makes sense for poetry or song lyrics (or perhaps for newspaper articles to gauge the importance of the article by the column width).\n\nFor your typical document line length depends on the vaguaries of typesetting and sentence length may provide a better measure of style."


title_csv_files = ["csv files"]
message_weird_characters = "If csv ouput files open displaying weird characters in a Windows OS (e.g., a€), most likely the cause is due to non utf-8 compliant input text. Apostrophes and quotes are the typical culprits, but also other punctuation characters.\n\nPlease, run the tool to check documents for utf-8 compliance and, if necessary, run the tool for automatic apostrophe and quote conversion from non utf-8 to utf-8.\n\nTo learm more on utf-8 compliance, read the TIPS on utf-8 compliance."


title_options_IO_configuration = ["Input/Output configurations"]
message_IO_configuration = "Most GUIs in the NLP Suite provide two types of Input/Output (I/O) configurations that specify your selection for your input file or directory (these are MUTUALLY EXCLUSIVE. YOU CAN ONLY HAVE ONE OR THE OTHER BUT NOT BOTH) and output directory:\n\n  Default I/O configuration\n GUI-specific I/O configuration\n\nThe Default I/O configuration applies to ALL GUIs in the NLP Suite. This is an ideal option if you work exclusively, or mostly, with the same input file(s) regardless of GUI (i.e., NLP algorithms); you would not need to select these options for every GUI.\n\nIf you occasionally need to run a script using a different set of I/O options, setup theGUI-specific I/O configuration. This will not affect your I/O selections for all GUIs and will only apply to a specific GUI if you chose the menu optionGUI-specific I/O configuration."

title_options_IO_setup = ["Input/Output options"]
message_IO_setup = "The two widgets for INPUT FILE and INPUT DIRECTORY are mutually exclusive. You can select one OR the other but not both. Click on either button to make your selection.\n\nTo change an already selected option from FILE to DIRECTORY or from DIRECTORY to FILE, simply click on the button you want to select, make your selection, and the I/O configuration will automatically update."

title_options_IO_setup_date_options = ["Date options"]
message_IO_setup_date_options = (
    "Some of the algorithms in the NLP Suite (e.g., GIS models and network models) can build dynamic models (i.e., models that vary with tiime) when time/date is known.\n\n"
    "Tick the checkbox, if the filenames in the selected INPUT option embed a date (e.g., The New York Times_12-19-1899), the NLP Suite can use that metadata information to build dynamic models. If that is the case, using the dropdown menu, select the date format of the date embedded in the filename (default mm-dd-yyyy).\n\nPlease, enter the character used to separate the date field embedded in the filenames from the other fields (e.g., _ in the filename The New York Times_12-23-1992) (default _).\n\nPlease, using the dropdown menu, select the position of the date field in the filename (e.g., 2 in the filename The New York Times_12-23-1992; 4 in the filename The New York Times_1_3_12-23-1992 where perhaps fields 2 and 3 refer respectively to the page and column numbers) (default 2)"
)

title_options_shape_of_stories_CoreNLP = ["Stanford CoreNLP Neural Network"]
message_shape_of_stories_CoreNLP = "The Stanford CoreNLP Neural Network approach to Sentiment analysis, like all neural network algorithms, is VERY slow. On a few hundred stories it may take hours to run.\n\nAlso, neural network algorithms are memory hogs. MAKE SURE TO ALLOCATE AS MUCH MEMORY AS YOU CAN AFFORD ON YOUR MACHINE."

title_options_shape_of_stories = ["Shape of stories"]
message_shape_of_stories = "The Sentiment Analysis GUI will now open the 'Shape of stories' GUI. When the GUI opens, you will need to select theGUI-specific I/O configuration."

title_options_shape_of_stories_best_topic = ["Best topic estimation"]
message_shape_of_stories_best_topic = "The function that estimates the best number of topics is no longer slow: since 1.6.45 it compares all the documents at once (it took hours on large corpora)."

title_options_language_detection = ["Language detection"]
message_language_detection = "Language detection algorithms are very slow. The NLP Suite runs three different types of algorithms: LANGDETECT, SPACY, and LANGID.\n\nPlease, arm yourself with patience, depending upon the number and size of documents processed.\n\nStanza, contrary to the other algorithms, does not compute the probability of language detection."

title_options_SSdata = ["Time to download new US SS data"]
message_SSdata = "It has been more than two years since the US Social Security gender data have been downloaded to your machine.\n\nCheck on the US Social Security website whether more current data are available at US Social Security website\n\nhttps://www.ssa.gov/oact/babynames/limits.html"

reminder_options_GUIfrontend = ["GUI front end"]
message_GUIfrontend = "The current GUI is a convenient front end that displays all the options available for the GUI.\n\nNo Input/Output options are displayed in this GUI since any selected option, when RUN, will open a specialized GUI with its own Input/Output requirements."

title_options_DBpedia_YAGO = ["DBpedia/YAGO options"]
message_DBpedia_YAGO = "You have several options available. You can\n   1. select an ontology class, using the dropdown menu;\n   2. enter a sub-class in the 'Sub-class' widget taking the value from the TIPS files on ontology classes;\n   3. you can enter both class and sub-class if needed.\n\nAfter selecting/entering a class, several widgets will become available. You can select a color to be associated to the selected class; blue will be the default color if none is selected; you can select the same color for different classes.\n\nAfter selecting class (and perhaps sub-class and color), press\n   1. 'Reset ' to start all over;\n   2. 'Show' to display the choices made thuus far;\n   3. + to approve the choices made and possibly add new choices.\n\nThen press RUN.\n\nCompared to DBpedia, YAGO can be much slower (10 seconds vs. 1 minute for a short document)."

title_options_SA_CoreNLP_system_requirements = ["Stanford CoreNLP Sentiment Analysis system requirements"]
message_SA_CoreNLP_system_requirements = "The Stanford CoreNLP Sentiment Analysis tool requires two components.\n\n1. A copy of the FREEWARE Stanford CoreNLP suite installed on your machine. You can download the FREEWARE Stanford CoreNLP at https://stanfordnlp.github.io/CoreNLP/download.html.\n\n2. CoreNLP, in turn, requires Java 17 or later. The downloaded NLP Suite includes it; if you run the NLP Suite from its source code, install Java 17 or later from https://adoptium.net/temurin/releases/?version=17"

title_options_SA_VADER = ["VADER Sentiment Analysis system requirements"]
message_SA_VADER = "VADER relies on the NLTK resource vader_lexicon, which the NLP Suite downloads automatically the first time you run VADER (you must be connected to the internet).\n\nIf VADER fails to run, check your internet connection and run it again."

title_options_VADER_MeanMedian = ["VADER Mean/Median"]
message_VADER_MeanMedian = "VADER cannot compute sentence mean and median values because VADER computes a single compound value for the entire sentence.\n\nUse the hedonometer algorithm to compute separate values and word list of words found."

title_options_SA_SentiWordNet = ["SentiWordNet"]
message_SA_SentiWordNet = "SentiWordNet does not compute sentence mean and median values nor does it display a list of the individual words found."

title_options_NGrams = ["subprocess.call(cmd) error"]
message_NGrams = "subprocess.call(cmd) error\n\nIf the VIEWER you are running exits with an error code about a file not found, most likely your selected INPUT & OUTPUT directory options are too long for Windows to handle.\n\nYou may need to move your input and output folders so as to have a shorter path (e.g., desktop)."

title_options_GIS_GUI = ["GIS default GUI options"]
message_GIS_GUI = "The options available on the GUI have been automatically set for you depending upon the type of input file selected: txt or csv.\n\nWith a txt file, locations are first extracted by the NER annotator of your NLP package (Stanza, BERT, spaCy or Stanford CoreNLP).\n\nWith a csv file, the script checks whether the file is a CoNLL table, a geocoded file containing latitude and longitude values, or a file containing a list of locations that need to be geocoded."

title_options_GIS_default = ["GIS default visualization options"]
message_GIS_default = "The Google Earth Pro visualization options in the GIS GUI are set by default. If you want to customize Google Earth Pro, please, use the GIS Google Earth GUI with the list of locations or of geocoded locations produced by the GIS pipeline as csv files."


title_options_geocoder = ["GIS geocoder"]
message_geocoder = "After the geocoding and mapping is done, please, check carefully the results. If you are geocoding locations such as Athens or Rome in Georgia, most likely they will be geocoded in Greece and Italy. If you specify the United States as the country bias, the geocoder may select Rome, New York, or Indiana, or Illinois, rather than Georgia. To make sure the geocoded Rome is in Georgia, you may need to edit the geocoded csv file, adding Georgia as the state, e.g., Rome, Georgia."

title_options_Google_Earth = ["Open Google Earth GUI"]
message_Google_Earth = "You should tick the Open GUI checkbox ONLY if you wish to open the Google Earth Pro GUI.\n\nThe Google Earth Pro GUI will provide a number of options to personalize a Google Earth Pro map. Press Run if you wish to open the Google Earth Pro GUI."

title_options_Google_Earth_CoNLL = ["GIS/Google Earth Pro with CoNLL input"]
message_Google_Earth_CoNLL = "You are using a GIS visualization tool with a CoNLL table in input. The algorithm will geocode every instance of NER location tags (CITY, STATE_OR_PROVINCE, COUNTRY). But... The CoNLL table produced by the CoreNLP parser has a record for each token in the document(s) processed.\n\nThus, each word in 'New York City' would have a separate NER CITY tag.\n\nAs input, you should use the csv file of NER values produced by 'NER_main.py.'"

title_options_Google_API = ["Google Maps API"]
message_Google_API = 'If the heatmap produced by Google Maps is displayed correctly for a split second and then displays "Oops! Something went wrong" you probably:\n\n   1. pasted incorrectly into the API key popup widget the Google API key;\n   2. you may not have entered billing information when applying for an API key; billing information is required although it is VERY unlikely you will be charged since you are not producing maps on a massive scale;\n   3. you may not have enabled the Maps JavaScript API (and if you use Google for geocoding, you also need to enable the Geocoding API).\n\nPlease, check the API key, your billing information, and the API enabled and try again.\n\nPLEASE, read the TIPS_NLP_GIS_Google API Key.pdf for help.'

title_options_Excel_Charts = ["Excel Charts"]
message_Excel_Charts = "The Excel chart to be displayed has hover-over effects (i.e., when you hover the mouse over chart points some information will be displayed).\n\nFirst, hover-over charts are based on Excel macros. You need to enable macros in Excel to view the chart (read the TIPS file on how to do this).\n\nSecond, if the Excel chart has nothing in it or chart titles are not displayed, you need to hover the mouse over the chart area to display the chart properly. That is how hover-over charts work.\n\nThird, if the chart is displayed but the bars of a bar chart, for instance, have the same height, contrary to expectations, click on Data then on Chart to display the chart properly."

title_options_input_csv_file = ["Input csv file"]
message_input_csv_file = "You have a csv file in the 'Select INPUT csv file' widget. The RUN command would process this file in input rather than the file stored in the I/O configuration.\n\nPress ESC if you want to clear the 'Select INPUT csv file' widget."

title_options_python_wordclouds_horizontal = ["Python wordclouds"]
message_python_wordclouds_horizontal = "You have selected to visualize words only horizontally in the wordclouds image. Some of the lower-frequency words may need to be dropped from the wordclouds image since there may not be enough room for their display.\n\nCombining horizontal and vertical displays maximizes the number of words visualized in the wordclouds image."


title_options_Gensim_Word2Vec_timing = ["Gensim Word2Vec timing"]
message_Gensim_Word2Vec_timing = "Beware that Gensim Word2Vec on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, with the tokenizing, lemmatzing, and Eucledian distance options, takes approximately 2 hours on a standard laptop. Eucledian distance is the item taking the longest."

title_options_BERT_Word2Vec_timing = ["BERT Word2Vec timing"]
message_BERT_Word2Vec_timing = "Beware that BERT Word2Vec on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, with the tokenizing, lemmatzing, and Eucledian distance options, takes approximately 2 hours on a standard laptop. Eucledian distance is the item taking the longest."

title_options_CoreNLP_coref_timing = ["CoreNLP coreference timing"]
message_CoreNLP_coref_timing = "Beware that CoreNLP coreference resolution on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, takes approximately 3 hours on a standard laptop."

title_options_CoreNLP_SVO_timing = ["CoreNLP SVO timing"]
message_CoreNLP_SVO_timing = "Beware that the CoreNLP SVO algorithms on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, takes approximately 1 hour and 20 minutes on a standard laptop."

title_options_CoreNLP_SVO_gender_quote_timing = ["CoreNLP SVO + gender + quote timing"]
message_CoreNLP_SVO_gender_quote_timing = "Beware that the CoreNLP SVO + gender + quote algorithms on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, takes approximately 4 hours on a standard laptop."

title_options_CoreNLP_gender_timing = ["CoreNLP gender timing"]
message_CoreNLP_gender_timing = "Beware that the CoreNLP gender algortithm on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, takes approximately 3 hours on a standard laptop."

title_options_CoreNLP_quote_timing = ["CoreNLP quote timing"]
message_CoreNLP_quote_timing = "Beware that the CoreNLP quote annotator on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, takes approximately 3 hours on a standard laptop."

title_options_CoreNLP_normalized_date_timing = ["CoreNLP normalized date timing"]
message_CoreNLP_normalized_date_timing = "Beware that the CoreNLP normalized date algortithm on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, takes approximately 50 minutes on a standard laptop."


title_options_CoreNLP_nn_parser_timing = ["CoreNLP neural network parser timing"]
message_CoreNLP_nn_parser_timing = "Beware that the CoreNLP neural network parser algortithm on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, takes approximately 1 hour and 40 minutes on a standard laptop."

title_options_CoreNLP_PCFG_parser_timing = ["CoreNLP PCFG parser timing"]
message_CoreNLP_PCFG_parser_timing = "Beware that the CoreNLP PCFG parser on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, takes approximately 1 hour and 40 minutes on a standard laptop."

title_options_CoreNLP_NER_timing = ["CoreNLP NER annotator timing"]
message_CoreNLP_NER_timing = "Beware that the CoreNLP NER annotator on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, takes approximately 50 minutes on a standard laptop."

title_options_CoreNLP_POS_timing = ["CoreNLP POS annotator timing"]
message_CoreNLP_POS_timing = "Beware that the CoreNLP POS annotator on the 296 files (2042312 words total) of the President of the United States Inaugural and State of the Union speeches, takes approximately 2 minutes on a standard laptop."

title_options_date_embedded = ["Date embedded in filename"]
message_date_embedded = "The function that extracts the date embedded in a filename always returns the date in the format yyyy-mm-dd or yyyy-mm or yyyy, regardless of the date format.\n\nThis is done so that a date string returned by gthe function can be sorted properly in Excel, if necessary"

title_options_GIS_timing = ["GIS timing"]
message_GIS_timing = "Beware that geocoding some 30,000 locations via Nominatim and preparing the kml file for map visualization in Goodgle Earth Pro takes approximately 15 minutes on a standard laptop."

title_options_data_manager_merge = ["Merge option"]
message_data_manager_merge1 = "Please, select next the field to be used as KEY for merging files."
message_data_manager_merge2 = "Please, click next the + sign on this line to select another KEY to be used for merging files or click OK to accept current selection."
# after clicking + to select another field as KEY
message_data_manager_merge3 = "Please, select next the field to be used as secondary KEY for merging files."
# after clicking OK with only one file selected
message_data_manager_merge4 = (
    "Please, click next the + sign next to File at the top of the GUI to select another csv file to merge."
)
# after selecting a new file
message_data_manager_merge5 = "Please, select next the field from the newly selected file to be used as KEY for merging the new file with the previous one(s)."
# after clicking OK with at least two files selected
message_data_manager_merge7 = (
    "Please, click next the + sign next to File at the top of the GUI to select another csv file to merge or click RUN."
)


# Two files since 1.6.58 (future-work, UI overhaul, step 0):
#   lib/reminders.csv                 the texts (Routine, Title, Message, Default), which the code owns; replaced by
#                                     every release, so a changed or new reminder reaches existing installs
#   reminders/reminders_choices.json  the user's on/off choices, {title: "ON" | "OFF"}, only what the user chose;
#                                     the updater keeps reminders/
# Until 1.6.57 one reminders/reminders.csv held both, so a changed text never reached an existing install, and a
# release shipped its developers' choices: 143 of its 147 rows OFF. The first read after updating carries over the
# choices a user made in that file (_migrate) and leaves the file itself alone.

_TEXT_COLUMNS = ["Routine", "Title", "Message", "Default"]
_ON_VALUES = ("ON", "Yes")  # 'Yes'/'No' the old way of saving reminders


def _texts_file():
    return os.path.join(GUI_IO_util.libPath, "reminders.csv")


def _choices_file():
    return os.path.join(GUI_IO_util.remindersPath, "reminders_choices.json")


def _old_file():
    return os.path.join(GUI_IO_util.remindersPath, "reminders.csv")


def _read_reminders(remindersFile):
    """A reminders csv as a list of rows (dicts by column name), read with the csv module (no pandas at GUI open).

    As pandas did (on_bad_lines="skip"), a row with more fields than the header is skipped and a short row is
    padded; padded and empty fields are "". Raises FileNotFoundError, or ValueError when the file has no header.
    """
    with open(remindersFile, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, restkey=None, restval="")
        if not reader.fieldnames:
            raise ValueError("No columns to parse from file")
        rows = []
        for row in reader:
            if None in row:  # more fields than the header
                continue
            rows.append({k: ("" if v is None else v) for k, v in row.items()})
    return rows


def _find_reminder(rows, routine, title):
    """The index of the reminder titled title for routine, else for all routines (*), else None."""
    for wanted in (routine, "*"):
        for i, row in enumerate(rows):
            if row.get("Routine") == wanted and row.get("Title") == title:
                return i
    return None


def _find_text(rows, routine, title):
    """The row whose text and default a reminder uses: the routine's, else *'s, else any row with that title (choices
    are by title; a call from a _main.py looks under * only, and some reminders exist only under their GUI)."""
    i = _find_reminder(rows, routine, title)
    if i is None:
        i = next((j for j, row in enumerate(rows) if row.get("Title") == title), None)
    return i


def _on_off(value):
    return "ON" if value in _ON_VALUES else "OFF"


def old_choices(old_rows, shipped):
    """The choices a user made in a reminders.csv of 1.6.57 or earlier: the titles whose status differs from the
    status that release shipped (shipped: {title: status}; a title it did not ship was added ON when first shown).
    A title listed more than once is OFF if any copy is OFF: the popups and the dropdown read different copies."""
    status = {}
    for row in old_rows:
        title = row.get("Title", "")
        if not title or title.startswith("Reset to "):
            continue
        value = _on_off(row.get("Status", ""))
        status[title] = "OFF" if status.get(title) == "OFF" else value
    return {t: v for t, v in status.items() if v != shipped.get(t, "ON")}


def _migrate():
    old = _old_file()
    if not os.path.isfile(old):
        return {}
    try:
        with open(os.path.join(GUI_IO_util.libPath, "reminders_shipped_1.6.56.json"), encoding="utf-8") as f:
            shipped = json.load(f)
        return old_choices(_read_reminders(old), shipped)
    except (OSError, ValueError) as e:
        mb.showwarning(
            title="Reminders",
            message="Your reminder choices of an earlier release could not be read (" + str(e) + "), so every"
            " reminder starts from its default. You can turn any of them off again when it shows.",
        )
        return {}


def _read_choices():
    """{title: "ON"/"OFF"}: the user's own choices; created on first use, carrying over an older reminders.csv."""
    path = _choices_file()
    try:
        with open(path, encoding="utf-8") as f:
            choices = json.load(f)
        if isinstance(choices, dict):
            return {str(k): _on_off(v) for k, v in choices.items()}
        raise ValueError("not a {title: ON/OFF} object")
    except FileNotFoundError:
        choices = _migrate()
        _write_choices(choices)
        return choices
    except (OSError, ValueError) as e:
        mb.showwarning(
            title="Reminders",
            message="The file of your reminder choices, " + path + ", could not be read (" + str(e) + "). Every"
            " reminder starts from its default, and the file will be written again when you change one.",
        )
        return {}


def _write_choices(choices):
    os.makedirs(GUI_IO_util.remindersPath, exist_ok=True)
    path = _choices_file()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(choices.items())), f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def _set_choice(title, status):
    choices = _read_choices()
    choices[title] = status
    _write_choices(choices)


def reminder_status(title, rows=None, routine="*", choices=None):
    """ON or OFF: the user's choice, else the reminder's default in lib/reminders.csv, else OFF.

    A reminder the code shows with no row in lib/reminders.csv is OFF until its row says ON (1.6.58): a popup is an
    interruption, so each one on by default is chosen there, not by adding a call."""
    if choices is None:
        choices = _read_choices()
    if title in choices:
        return choices[title]
    if rows is None:
        rows = _read_texts()
    i = _find_text(rows, routine, title)
    if i is not None and rows[i].get("Default") in ("ON", "OFF"):
        return rows[i]["Default"]
    return "OFF"


def _read_texts():
    return _read_reminders(_texts_file())


def get_routine_from_scriptName(scriptName):
    if "_main.py" in scriptName:
        routine = scriptName.replace("_main.py", "")
    elif "_util.py" in scriptName:
        routine = scriptName.replace("_util.py", "")
    elif "*" in scriptName:
        routine = "*"  # * denotes messages that apply to ALL scripts
    else:
        routine = scriptName  # passed already as routine, e.g., in parsers_annotators_visualization
    return routine


def _texts_error(e, silent):
    if not silent:
        import IO_user_interface_util

        IO_user_interface_util.timed_alert(
            "",
            2000,
            "Reminders error",
            "Error encountered: " + str(e) + ".\n\nThe reminder texts (" + _texts_file() + ") could not be read."
            "\n\nPlease, let the NLP Suite development team know the problem so it can be fixed.",
            False,
            "",
            True,
            "",
            False,
        )


def getReminders_list(scriptName, silent=False):
    """The reminder titles for the GUI's dropdown: those for every GUI (*), then the GUI's own, each once."""
    routine = get_routine_from_scriptName(scriptName)
    try:
        rows = _read_texts()
    except (OSError, ValueError) as e:
        _texts_error(e, silent)
        return None
    title_options = [row["Title"] for row in rows if row.get("Routine") == "*"]
    title_options += [row["Title"] for row in rows if row.get("Routine") == routine]
    title_options = list(dict.fromkeys(title_options))
    if len(title_options) == 0:
        title_options = ["Open reminders"]
    return title_options


def displayReminder(title, message, currentStatus, question, seeMsgAgain=False):
    """Show the reminder; its Yes/No answer turns it ON or OFF in the user's choices."""
    if message == "":  # there is no message to be displayed
        return
    # the question "Do you want to see this message again?" is asked in GUI_IO_util.message_box_widget, in red
    answer = GUI_IO_util.message_box_widget(1, title, message, buttonType="Yes-No", timeout=30000)
    answer = answer.capitalize()  # Yes/No
    if seeMsgAgain:
        status = "OFF" if answer == "No" else "ON"
    elif answer == "Yes":
        status = "ON" if currentStatus == "OFF" else "OFF"
    else:
        status = currentStatus
    if currentStatus != status:
        _set_choice(title, status)


# title_options: the reminders to check (a list of titles); message: the text to show, when the code builds it
#   (with the current language, a date...), else the text in lib/reminders.csv
# silent: only return the status, show nothing
def checkReminder(scriptName, title_options=None, message="", triggered_by_GUI_event=False, silent=False):
    # unattended/silent mode (NLP_SILENT): mute reminder popups so a sweep doesn't pause
    if not silent and os.environ.get("NLP_SILENT", "").strip().lower() not in ("", "0", "false", "no", "off"):
        return ""
    # some functions that call checkReminder (getDateFromFileName) do not pass a config file but a txt filename
    routine = get_routine_from_scriptName(scriptName) if "config" in scriptName else "*"
    if not title_options:
        title_options = getReminders_list(scriptName, silent) or []
    try:
        rows = _read_texts()
    except (OSError, ValueError) as e:
        _texts_error(e, silent)
        return None
    choices = _read_choices()
    status = ""
    for title in title_options:
        i = _find_text(rows, routine, title)
        status = reminder_status(title, rows, routine, choices)
        text = message if message != "" else (rows[i]["Message"] if i is not None else "")
        if status == "ON" and not silent:
            displayReminder(
                title, text.replace("\\n", os.linesep), status, "\n\nDo you want to see this message again?", True
            )
    return status  # ON/OFF


def resetAllReminders(title):
    status = "ON" if "ON" in title else "OFF"
    if not mb.askyesno("Warning", "Are you sure you want to turn " + status + " all reminders for all GUIs?"):
        return
    try:
        titles = {row["Title"] for row in _read_texts() if not row["Title"].startswith("Reset to ")}
    except (OSError, ValueError) as e:
        _texts_error(e, False)
        return
    choices = _read_choices()
    choices.update(dict.fromkeys(titles | set(choices), status))
    _write_choices(choices)
    mb.showwarning("Warning", "All reminders for all GUIs have been turned " + status + ".")


# called from a GUI when a reminder is selected from the reminder dropdown menu
# title is a string, the reminders option selected in the GUI dropdown menu
def resetReminder(scriptName, title):
    if "all reminders" in title:
        resetAllReminders(title)
        return
    if title in ("Open reminders", ""):
        return
    if title == "No Reminders available":
        mb.showwarning(title="Reminders warning", message="There are no reminders available for this script.")
        return
    try:
        rows = _read_texts()
    except (OSError, ValueError) as e:
        _texts_error(e, False)
        return
    i = _find_reminder(rows, get_routine_from_scriptName(scriptName), title)
    if i is None:
        return
    status = reminder_status(title, rows, rows[i]["Routine"])
    if status == "OFF":
        question = "\n\nNow this reminder is turned OFF. Do you want to turn it ON?"
    else:
        question = "\n\nNow this reminder is turned ON. Do you want to turn it OFF?"
    displayReminder(title, rows[i]["Message"].replace("\\n", os.linesep), status, question, False)
