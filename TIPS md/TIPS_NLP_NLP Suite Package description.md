---
title: "Roberto Franzosi** Emory University 6/14/2020"
---

# NLP Suite

# Table of Content

|Download and install Google Earth Pro: A Geographic Information System (GIS) software . 27|

# Mission statement & target audience

In an age of BIG DATA, the purpose of the suite is rather to provide humanists and social scientists a wide range of **computational tools for the analysis and visualization of smaller datasets** , the more typical datasets humanists and social scientists use (e.g., the works of one Nobel Prize winner, a handful of in-depth interviews, a few thousand newspaper articles).

Furthermore, the NLP suite is designed for non-specialists, for scholars with **no knowledge or little knowledge of Natural Language Processing** .

# GNU license agreement

The suite of Java and Python NLP (Natural Language Processing) tools made available here have been developed by Roberto Franzosi and a team of collaborators at Emory University. The Suite is distributed freely under a **GNU License Agreement** (https://www.gnu.org/licenses/gpl3.0.en.html).

# Introduction to the suite of NLP tools

**The Suite is expanding in functions and help files on a weekly basis.** The current release consists of

1. some 200 Python 3 files with several functions in each,

2. 10 Java files,

3. some 50 TIPS (help) files.

The TIPS complement, with far more extensive explanations, the online HELP, ReadMe, and reminder messages available for each script.

# _Suite architecture_

The Python scripts in the NLP Suite have filenames that clearly identify the Suite architecture. Filename suffixes designate three different types of files: main, GUI, and util.

__main files_

1. _main files are the only ones that you can run in command line independently of others; they will call both GUI and util files.

__GUI files_

The NLP suite provides a set of user-friendly GUIs (Graphical User Interface) scripts to make complex tasks available to non-specialists. Each GUI comes with a set of ?HELP buttons that provide minimal help for a specific line in the GUI, a ReadMe button for overall help on the tools available for the GUI, a set of pdf TIPS files for detailed help, and reminders for the novice. A total of some 50 (and growing) TIPS files accompany the NLP suite.

GUI files lay out on the screen the widgets of a specific script for easy Graphical User Interface (GUI).

__util files_

The _util files do all the computational heavy lifting behind each _main and _GUI script.

_Filename suffixes and prefixes_

ALL SCRIPTS SUFFIXED BY main CAN BE RUN INDIPENDENTLY OF THE

NLP_menu_main.py. Thus on command line you can type, for instance, python src/html_annotator_main.py and it will open the annotator GUI without the menu. Filename prefixes cluster together scripts used for the same purpose. Thus annotator identifies all files dealing with html annotation.

# What the NLP GUI can do: An overview

When you start the NLP Suite (or type python src/NLP_menu_main.py in command line), this is what you see. A GUI (Graphical User Interface) that provides access to all tools available in the NLP Suite.

![](media/TIPS_NLP_NLP_Suite_Package_description/0004-08.png)

Each menu widget opens a set of more specific tools (for example, for data and file handling).

![](media/TIPS_NLP_NLP_Suite_Package_description/0005-00.png)

Or for pre-processing documents.

![](media/TIPS_NLP_NLP_Suite_Package_description/0005-02.png)

Or for analyzing a corpus of documents or a single document.

![](media/TIPS_NLP_NLP_Suite_Package_description/0006-00.png)

# _TIPS files_

And here is a sample of a TIPS file, opened directly from the NLP Suite.

![](media/TIPS_NLP_NLP_Suite_Package_description/0006-03.png)

Some TIPS have more elaborate structures complete with Table of Contents.

![](media/TIPS_NLP_NLP_Suite_Package_description/0007-00.png)

# _? HELP and ReadMe messages_

This is a typical help message for a ? HELP button.

![](media/TIPS_NLP_NLP_Suite_Package_description/0007-03.png)

# _Reminder messages_

And here is a typical reminder you get when you fire up the Stanford CoreNLP scripts.

![](media/TIPS_NLP_NLP_Suite_Package_description/0008-02.png)

# Specialized GUIs

You can run the tools in the NLP Suite via the menu (NLP_menu_main.py), or you can also run each separately, for as long as it is a _main type file. And of the core tools is the

Stanford_CoreNLP_main. It is the engine upon whose output rely many of the other tools. Let’s take a closer look at the Stanford CoreNLP GUI.

**_Language tools_**

_Stanford CoreNLP_

![](media/TIPS_NLP_NLP_Suite_Package_description/0009-00.png)

The Stanford CoreNLP (https://stanfordnlp.github.io/CoreNLP/) provides a wide range of open source, freeware natural language processing tools (originally in Java and more recently also in Python). The parser is at the core of their tools; it produces the CoNLL table used for may subsequent analyses.

_CoNLL Table search_

![](media/TIPS_NLP_NLP_Suite_Package_description/0010-00.png)

_CoNLL table & clausal analysis_

![](media/TIPS_NLP_NLP_Suite_Package_description/0010-02.png)

_CoNLL table & noun/verb analysis_

![](media/TIPS_NLP_NLP_Suite_Package_description/0011-00.png)

_CoNLL table & function words_

![](media/TIPS_NLP_NLP_Suite_Package_description/0011-02.png)

_N-grams and co-occurrence viewer_

![](media/TIPS_NLP_NLP_Suite_Package_description/0012-00.png)

_Nominalization_

![](media/TIPS_NLP_NLP_Suite_Package_description/0012-02.png)

_Extracting and visualizing 4 of the 5 Ws of journalism: Who, What, When, Where_

![](media/TIPS_NLP_NLP_Suite_Package_description/0013-00.png)

_The “shape of stories”_

![](media/TIPS_NLP_NLP_Suite_Package_description/0013-02.png)

_Sentiment and concreteness analysis_

![](media/TIPS_NLP_NLP_Suite_Package_description/0014-00.png)

![](media/TIPS_NLP_NLP_Suite_Package_description/0014-01.png)

_Topic modeling (Gensim & Mallet)_

![](media/TIPS_NLP_NLP_Suite_Package_description/0015-00.png)

_Word similarity_

![](media/TIPS_NLP_NLP_Suite_Package_description/0015-02.png)

_WordNet_

![](media/TIPS_NLP_NLP_Suite_Package_description/0016-00.png)

_Style measures: A summary GUI_

![](media/TIPS_NLP_NLP_Suite_Package_description/0016-02.png)

# _Visualization tools_

_Word clouds_

![](media/TIPS_NLP_NLP_Suite_Package_description/0017-00.png)

_Excel charts_

![](media/TIPS_NLP_NLP_Suite_Package_description/0017-02.png)

_Geocoding and visualizing spatial data in Google Earth Pro_

![](media/TIPS_NLP_NLP_Suite_Package_description/0018-00.png)

**_Statistical tools_**

![](media/TIPS_NLP_NLP_Suite_Package_description/0018-02.png)

**_A set of comprehensive tools for social science research_**

![](media/TIPS_NLP_NLP_Suite_Package_description/0019-00.png)

**_File and data management tools_**

_Filename checker_

![](media/TIPS_NLP_NLP_Suite_Package_description/0020-00.png)

_File content checker & converter_

![](media/TIPS_NLP_NLP_Suite_Package_description/0020-02.png)

_File merger & splitter_

![](media/TIPS_NLP_NLP_Suite_Package_description/0021-00.png)

_File classifier (dumb classifier)_

![](media/TIPS_NLP_NLP_Suite_Package_description/0021-02.png)

_File manager_

![](media/TIPS_NLP_NLP_Suite_Package_description/0022-00.png)

_Data manager_

![](media/TIPS_NLP_NLP_Suite_Package_description/0022-02.png)

**_Knowledge bases and annotator tools (DBpedia & YAGO, dictionaries)_**

![](media/TIPS_NLP_NLP_Suite_Package_description/0023-00.png)

# Work ahead: What needs to be done

We continue to develop new tools. In particular, we want to develop the following set of tools:

1. Allow the use of different language packs in our implementation of Stanford CoreNLP

2. Fix and generalize the use of the Query CoNLL tool

3. Generalize the use of WordNet to allow for a more fine_grained WordNet searches

4. Quote extractor via Stanford CoreNLP

5. Date extractor via Stanford CoreNLP date annotator

6. Generalize the use of the PyTesseract pdf converter

7. Expand the algorithms for sentence complexity

8. All our Java scripts that are based on the Stanford CoreNLP contain inside them the current release of Stanford CoreNLP with 2 negative consequences:

   - a. The size of these Java scripts becomes enormous

   - b. These Java scripts become quickly obsolete as every new release of Stanford CoreNLP would require constant updates of our Java scripts.

We must try to make a call to CoreNLP downloaded on the hard drive rather than embedding it.

9. Implement Semantic Role Labeling (SRL)

10. Update our Java spelling checker

11. Connect the Python Word2Vec library to the NLP suite

12. Text annotator via dictionary, Dbpedia, YAGO

13. Topic segmentation

14. Automatic classification of various aspects of a story: description, action, emotions/feelings, dialogue, evaluation.

More generally, we want to improve the overall organizational structure of NLP suite.

- a. Currently, for reasons of haphazard growth of the scripts, each tool (e.g., geocoder_Google_Earth.py) has its own specialized GUI (e.g., geocoder_Google_Earth_GUI.py) but these GUIs depend upon a more general GUI script (GUI_util.py). GUI_util.py contains references to all available GUIs for all scripts. This is a cumbersome design. There should be no script containing references to all scripts.

- b. For similar reasons, the cumbersome design of config_util.py, containing references to all scripts should be streamlined by passing a parameter for the number of lines to be rewritten in the output config filename.

# How to run the NLP suite

There are two ways: the zip, which most users want, and the source code.

**From the zip.** Download the NLP Suite for your computer (Windows or Mac) from the release page on GitHub and unzip it. It includes Python with every library the tools use, and Java. Start it with `NLP_Suite.exe` on Windows, or `Launch NLP Suite (Mac).command` on a Mac. Of the external software below, you install only what your tools need (Stanford CoreNLP, MALLET, Gephi, Google Earth Pro); skip the Python, Java and libraries sections. The NLP Suite checks for new releases and updates itself.

**From source code.** Clone or download the GitHub repository, then install Python, Java and the Python libraries as described below, and start the NLP Suite from the command line with `python src/NLP_menu_main.py`. The rest of this section is mostly for this way.

# _The NLP Suite folder_

Wherever you unzip or clone it, your NLP Suite folder will look like this (the zip adds `python-env` and `jre`).

![](media/TIPS_NLP_NLP_Suite_Package_description/0024-06.png)

The **config subdirectory** will contain a bunch of config.txt files with the Input/Output options for each script (e.g., Stanford-CoreNLP-config.txt or geocoder-GoogleEarth-config.txt). Each config file will have as suffix the name of the script followed by -config.txt.

![](media/TIPS_NLP_NLP_Suite_Package_description/0025-00.png)

The **lib subdirectory** will contain a set of files used by various scripts.

![](media/TIPS_NLP_NLP_Suite_Package_description/0025-02.png)

The **TIPS subdirectory** will contain some 50 pdf files of help an available to the various NLP tools.

![](media/TIPS_NLP_NLP_Suite_Package_description/0026-00.png)

![](media/TIPS_NLP_NLP_Suite_Package_description/0026-01.png)

# _Download and install Python and Java (from source code only)_

From source code, to run the Python and Java NLP tools you will also need to install both Python and Java. Read the TIPS files

_TIPS_NLP_Python download install run.pdf_

_TIPS_NLP_Java download install run.pdf_

# _Install Python libraries (from source code only)_

There is an important file inside your NLP directory: requirements.txt (on the function of a requirements.txt file, see TIPS_NLP_Python download install run.pdf). The file contains all the Python libraries used by the various scripts of the NLP suite. Run it, to install automatically all the libraries once and for all.

pip install -r requirements.txt

# _Download and install Stanford CoreNLP: A language parser and more_

Depending upon which tools you use you will also need to install various other **freeware** tools. One such fundamental tool is the suite of NLP tools by Stanford CoreNLP (https://stanfordnlp.github.io/CoreNLP/download.html). Read the TIPS file

_TIPS_NLP_Stanford CoreNLP download install run.pdf_

# _Download and install Gephi: A network software_

You will also want to download and install Gephi, a freeware network software (https://gephi.org/users/download/).

# _Download and install Google Earth Pro: A Geographic Information System (GIS) software_

If you want to automatically visualize maps, you will need to download and install Google Earth Pro, a freeware Geographic Information System (GIS) software (https://www.google.com/earth/versions/).

# _Run the NLP Suite from source code_

Go to command line

![](media/TIPS_NLP_NLP_Suite_Package_description/0028-00.png)

change directory to your NLP Suite folder and type

python src/NLP_menu_main.py

hit return and you will see this:

![](media/TIPS_NLP_NLP_Suite_Package_description/0028-06.png)

This GUI (Graphical User Interface) will give you access to all NLP tools available in the NLP suite (see all sections below). You can run any of the scripts that have an embedded GUI directly, without accessing first the NLP GUI. Just type, for instance,

python src/parsers_annotators_main.py

Or

python src/GIS_main.py

and their GUIs will open up.
