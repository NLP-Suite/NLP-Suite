---
title: "NLP Suite Package description"
---

# NLP Suite

# Mission statement & target audience

In an age of BIG DATA, the purpose of the suite is rather to provide humanists and social scientists a wide range of **computational tools for the analysis and visualization of smaller datasets**, the more typical datasets humanists and social scientists use (e.g., the works of one Nobel Prize winner, a handful of in-depth interviews, a few thousand newspaper articles).

Furthermore, the NLP suite is designed for non-specialists, for scholars with **no knowledge or little knowledge of Natural Language Processing**.

# GNU license agreement

The suite of Python NLP (Natural Language Processing) tools made available here have been developed by Roberto Franzosi and a team of collaborators at Emory University. The Suite is distributed freely under a **GNU License Agreement** (https://www.gnu.org/licenses/gpl-3.0.en.html).

# Introduction to the suite of NLP tools

**The Suite is expanding in functions and help files on a weekly basis.** The current release consists of

1. some 210 Python 3 files with several functions in each,

2. some 170 TIPS (help) files.

The TIPS complement, with far more extensive explanations, the online HELP, ReadMe, and reminder messages available for each script.

# _Suite architecture_

The Python scripts in the NLP Suite have filenames that clearly identify the Suite architecture. Filename suffixes designate two types of files: main and util. Each tool is a pair: X_main.py lays out its GUI and starts the run, and X_util.py does the work.

__main files: the GUIs_

_main files are the only ones that you can run in command line independently of others; they will call both GUI and util files.

The NLP suite provides a set of user-friendly GUIs (Graphical User Interface) scripts to make complex tasks available to non-specialists. Each GUI comes with a set of ?HELP buttons that provide minimal help for a specific line in the GUI, a ReadMe button for overall help on the tools available for the GUI, a set of pdf TIPS files for detailed help, and reminders for the novice. Some 170 (and growing) TIPS files accompany the NLP suite.

__util files_

The _util files do all the computational heavy lifting behind each _main script.

_Filename suffixes and prefixes_

All scripts suffixed by main can be run independently of NLP_menu_main.py. Thus on command line you can type, for instance, python src/html_annotator_main.py and it will open the annotator GUI without the menu. Filename prefixes cluster together scripts used for the same purpose. Thus annotator identifies all files dealing with html annotation.

# What the NLP GUI can do: An overview

When you start the NLP Suite (or type python src/NLP_menu_main.py in command line), this is what you see. A GUI (Graphical User Interface) that provides access to all tools available in the NLP Suite.

![](media/TIPS_NLP_NLP_Suite_Package_description/0004-08.png)

The screenshot above shows an older version of the menu, with dropdown lists. In the current menu, click a category on the left (for example, Data & files) to list its tools, or type in the search box (e.g., topic, sentiment), then select a tool and click Open.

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

You can run the tools in the NLP Suite via the menu (NLP_menu_main.py), or you can also run each separately, for as long as it is a _main type file. One of the core tools is parsers_annotators_main (Parsers & annotators). It runs the parser selected in the setup (Stanford CoreNLP, Stanza or spaCy), and many other tools rely on its output, the CoNLL table.

**_Language tools_**

![Stanford CoreNLP](media/TIPS_NLP_NLP_Suite_Package_description/0009-00.png)

_Stanford CoreNLP_

The Stanford CoreNLP (https://stanfordnlp.github.io/CoreNLP/) provides a wide range of open source, freeware natural language processing tools (originally in Java and more recently also in Python). The parser is at the core of their tools; it produces the CoNLL table used for many subsequent analyses.

![CoNLL Table search](media/TIPS_NLP_NLP_Suite_Package_description/0010-00.png)

_CoNLL Table search_

![CoNLL table & clausal analysis](media/TIPS_NLP_NLP_Suite_Package_description/0010-02.png)

_CoNLL table & clausal analysis_

![CoNLL table & noun/verb analysis](media/TIPS_NLP_NLP_Suite_Package_description/0011-00.png)

_CoNLL table & noun/verb analysis_

![CoNLL table & function words](media/TIPS_NLP_NLP_Suite_Package_description/0011-02.png)

_CoNLL table & function words_

![N-grams and co-occurrence viewer](media/TIPS_NLP_NLP_Suite_Package_description/0012-00.png)

_N-grams and co-occurrence viewer_

![Nominalization](media/TIPS_NLP_NLP_Suite_Package_description/0012-02.png)

_Nominalization_

![Extracting and visualizing 4 of the 5 Ws of journalism: Who, What, When, Where](media/TIPS_NLP_NLP_Suite_Package_description/0013-00.png)

_Extracting and visualizing 4 of the 5 Ws of journalism: Who, What, When, Where_

![The “shape of stories”](media/TIPS_NLP_NLP_Suite_Package_description/0013-02.png)

_The “shape of stories”_

![Sentiment and concreteness analysis](media/TIPS_NLP_NLP_Suite_Package_description/0014-00.png)

_Sentiment and concreteness analysis_

![Topic modeling (BERTopic, MALLET & Gensim)](media/TIPS_NLP_NLP_Suite_Package_description/0014-01.png)

_Topic modeling (BERTopic, MALLET & Gensim)_

![](media/TIPS_NLP_NLP_Suite_Package_description/0015-00.png)

![Word similarity](media/TIPS_NLP_NLP_Suite_Package_description/0015-02.png)

_Word similarity_

![WordNet](media/TIPS_NLP_NLP_Suite_Package_description/0016-00.png)

_WordNet_

![Style measures: A summary GUI](media/TIPS_NLP_NLP_Suite_Package_description/0016-02.png)

_Style measures: A summary GUI_

# _Visualization tools_

![Word clouds](media/TIPS_NLP_NLP_Suite_Package_description/0017-00.png)

_Word clouds_

![Excel charts](media/TIPS_NLP_NLP_Suite_Package_description/0017-02.png)

_Excel charts_

![Geocoding and visualizing spatial data in Google Earth Pro](media/TIPS_NLP_NLP_Suite_Package_description/0018-00.png)

_Geocoding and visualizing spatial data in Google Earth Pro_

**_Statistical tools_**

![](media/TIPS_NLP_NLP_Suite_Package_description/0018-02.png)

![A set of comprehensive tools for social science research](media/TIPS_NLP_NLP_Suite_Package_description/0019-00.png)

_A set of comprehensive tools for social science research_

**_File and data management tools_**

![Filename checker](media/TIPS_NLP_NLP_Suite_Package_description/0020-00.png)

_Filename checker_

![File content checker & converter](media/TIPS_NLP_NLP_Suite_Package_description/0020-02.png)

_File content checker & converter_

![File merger & splitter](media/TIPS_NLP_NLP_Suite_Package_description/0021-00.png)

_File merger & splitter_

![File classifier (dumb classifier)](media/TIPS_NLP_NLP_Suite_Package_description/0021-02.png)

_File classifier (dumb classifier)_

![File manager](media/TIPS_NLP_NLP_Suite_Package_description/0022-00.png)

_File manager_

![Data manager](media/TIPS_NLP_NLP_Suite_Package_description/0022-02.png)

_Data manager_

**_Knowledge bases and annotator tools (DBpedia & YAGO, dictionaries)_**

![](media/TIPS_NLP_NLP_Suite_Package_description/0023-00.png)

# Work ahead: What needs to be done

We continue to develop new tools. In particular, we want to develop the following set of tools:

1. Fix and generalize the use of the Query CoNLL tool

2. Generalize the use of WordNet to allow for more fine-grained WordNet searches

3. Generalize the use of the PyTesseract pdf converter

4. Expand the algorithms for sentence complexity

5. Update our Java spelling checker

6. Topic segmentation

7. Automatic classification of various aspects of a story: description, action, emotions/feelings, dialogue, evaluation.

More generally, we want to improve the overall organizational structure of NLP suite.

- The cumbersome design of config_util.py, containing references to all scripts should be streamlined by passing a parameter for the number of lines to be rewritten in the output config filename.

# How to run the NLP suite

There are two ways: the zip, which most users want, and the source code.

**From the zip.** Download the NLP Suite for your computer (Windows or Mac) from the release page on GitHub and unzip it. It includes Python with every library the tools use, and Java. Start it with `NLP_Suite.exe` on Windows, or `Launch NLP Suite (Mac).command` on a Mac. Of the external software (Stanford CoreNLP, MALLET, Gephi, Google Earth Pro), you install only what your tools need; skip the Python, Java and libraries sections below. The NLP Suite checks for new releases and updates itself.

**From source code.** Clone or download the GitHub repository, then install Python, Java and the Python libraries as described below, and start the NLP Suite from the command line with `python src/NLP_menu_main.py`. The rest of this section is mostly for this way.

# _The NLP Suite folder_

Wherever you unzip or clone it, your NLP Suite folder will look like this (the zip adds `python-env` and `jre`).

![](media/TIPS_NLP_NLP_Suite_Package_description/0024-06.png)

The **config subdirectory** contains csv files with your settings, e.g., NLP_default_IO_config.csv (the default input and output options) and NLP_default_package_language_config.csv (the parser and corpus language chosen in the setup). The screenshot below shows an older release, whose config files were txt files, one per tool.

![](media/TIPS_NLP_NLP_Suite_Package_description/0025-00.png)

The **lib subdirectory** will contain a set of files used by various scripts.

![](media/TIPS_NLP_NLP_Suite_Package_description/0025-02.png)

The **TIPS subdirectory** contains some 170 pdf help files for the various NLP tools.

![](media/TIPS_NLP_NLP_Suite_Package_description/0026-00.png)

# _Download and install Python and Java (from source code only)_

From source code, to run the Python and Java NLP tools you will also need to install both Python and Java. Read the TIPS files

_TIPS_NLP_Python download install run.pdf_

_TIPS_NLP_Java download install run.pdf_

# _Install Python libraries (from source code only)_

There is an important file inside your NLP directory: requirements.txt (on the function of a requirements.txt file, see TIPS_NLP_Python download install run.pdf). The file contains all the Python libraries used by the various scripts of the NLP suite. Run it, to install automatically all the libraries once and for all.

```
pip install -r requirements.txt
pip install -r requirements-windows.txt   # on a Mac: requirements-mac.txt
```

# _Download and install Stanford CoreNLP: A language parser and more_

Depending upon which tools you use you will also need to install various other **freeware** tools. One such fundamental tool is the suite of NLP tools by Stanford CoreNLP (https://stanfordnlp.github.io/CoreNLP/download.html). Read the TIPS file

_TIPS_NLP_Stanford CoreNLP download install run.pdf_

# _Download and install Gephi: A network software_

You will also want to download and install Gephi, a freeware network software (https://gephi.org/users/download/).

# _Download and install Google Earth Pro: A Geographic Information System (GIS) software_

The NLP Suite draws maps with Python folium by default, which needs nothing installed. If you want maps in Google Earth Pro, a freeware Geographic Information System (GIS) software, download and install it (https://www.google.com/earth/versions/).

# _Run the NLP Suite from source code_

Go to command line

![](media/TIPS_NLP_NLP_Suite_Package_description/0028-00.png)

change directory to your NLP Suite folder and type

```
python src/NLP_menu_main.py
```

hit return and the NLP Suite menu opens (shown here in an older version, with dropdown lists):

![](media/TIPS_NLP_NLP_Suite_Package_description/0028-06.png)

This GUI (Graphical User Interface) will give you access to all NLP tools available in the NLP suite (see all sections below). You can run any of the scripts that have an embedded GUI directly, without accessing first the NLP GUI. Just type, for instance,

```
python src/parsers_annotators_main.py
```

Or

```
python src/GIS_main.py
```

and their GUIs will open up.
