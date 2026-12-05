---
title: "About the NLP Suite package"
---

# NLP Suite

# Mission statement & target audience

In an age of BIG DATA, the purpose of the suite is rather to provide humanists and social scientists a wide range of **computational tools for the analysis and visualization of smaller datasets**, the more typical datasets humanists and social scientists use (e.g., the works of one Nobel Prize winner, a handful of in-depth interviews, a few thousand newspaper articles).

Furthermore, the NLP suite is designed for non-specialists, for scholars with **no knowledge or little knowledge of Natural Language Processing**.

# GNU license agreement

The suite of Python NLP (Natural Language Processing) tools made available here have been developed by Roberto Franzosi and a team of collaborators at Emory University. The Suite is distributed freely under a **GNU License Agreement** ([gnu.org/licenses/gpl-3.0.en.html](https://www.gnu.org/licenses/gpl-3.0.en.html)).

# Introduction to the suite of NLP tools

**The Suite is expanding in functions and help files on a weekly basis.** The current release consists of

1. some 210 Python 3 files with several functions in each,

2. some 170 TIPS (help) files.

The TIPS complement, with far more extensive explanations, the online HELP, ReadMe, and reminder messages available for each script.

## Suite architecture

The Python scripts in the NLP Suite have filenames that clearly identify the Suite architecture. Filename suffixes designate two types of files: main and util. Each tool is a pair: X_main.py lays out its GUI and starts the run, and X_util.py does the work.

__main files: the GUIs_

_main files are the only ones that you can run in command line independently of others; they will call both GUI and util files.

The NLP suite provides a set of user-friendly GUIs (Graphical User Interface) scripts to make complex tasks available to non-specialists. Each GUI comes with a set of ?HELP buttons that provide minimal help for a specific line in the GUI, a ReadMe button for overall help on the tools available for the GUI, a set of pdf TIPS files for detailed help, and reminders for the novice. Some 170 (and growing) TIPS files accompany the NLP suite.

__util files_

The _util files do all the computational heavy lifting behind each _main script.

### Filename suffixes and prefixes

All scripts suffixed by main can be run independently of NLP_menu_main.py. Thus on command line you can type, for instance, python src/html_annotator_main.py and it will open the annotator GUI without the menu. Filename prefixes cluster together scripts used for the same purpose. Thus annotator identifies all files dealing with html annotation.

# What the NLP GUI can do: An overview

When you start the NLP Suite (or type python src/NLP_menu_main.py in command line), this is what you see. A GUI (Graphical User Interface) that provides access to all tools available in the NLP Suite.

![](media/TIPS_NLP_NLP_Suite_Package_description/0004-08.png)

In the menu, click a category on the left (for example, Data & files) to list its tools, or type in the search box (e.g., topic, sentiment), then select a tool and click Open.

## TIPS files

And here is a sample of a TIPS file, opened directly from the NLP Suite.

![](media/TIPS_NLP_NLP_Suite_Package_description/0006-03.png)

Some TIPS have more elaborate structures complete with Table of Contents.

![](media/TIPS_NLP_NLP_Suite_Package_description/0007-00.png)

## ? HELP and ReadMe messages

This is a typical help message for a ? HELP button.

![](media/TIPS_NLP_NLP_Suite_Package_description/0007-03.png)

## Reminder messages

And here is a typical reminder you get when you fire up the Stanford CoreNLP scripts.

![](media/TIPS_NLP_NLP_Suite_Package_description/0008-02.png)

# Specialized GUIs

You can run the tools in the NLP Suite via the menu (NLP_menu_main.py), or you can also run each separately, for as long as it is a _main type file. One of the core tools is parsers_annotators_main (Parsers & annotators). It runs the parser selected in the setup (Stanford CoreNLP, Stanza or spaCy), and many other tools rely on its output, the CoNLL table.

The Stanford CoreNLP ([stanfordnlp.github.io/CoreNLP](https://stanfordnlp.github.io/CoreNLP/)) provides a wide range of open source, freeware natural language processing tools (originally in Java and more recently also in Python). The parser is at the core of their tools; it produces the CoNLL table used for many subsequent analyses.

# How to run the NLP suite

There are two ways: the zip, which most users want, and the source code.

**From the zip.** Download the NLP Suite for your computer (Windows or Mac) from the release page on GitHub and unzip it. It includes Python with every library the tools use, and Java. Start it with `NLP_Suite.exe` on Windows, or `Launch NLP Suite (Mac).command` on a Mac. Of the external software (Stanford CoreNLP, MALLET, Gephi, Google Earth Pro), you install only what your tools need; skip the Python, Java and libraries sections below. The NLP Suite checks for new releases and updates itself.

**From source code.** Clone or download the GitHub repository, then install Python, Java and the Python libraries as described below, and start the NLP Suite from the command line with `python src/NLP_menu_main.py`. The rest of this section is mostly for this way.

## The NLP Suite folder

Wherever you unzip or clone it, your NLP Suite folder will look like this (the zip adds `python-env` and `jre`).

![](media/TIPS_NLP_NLP_Suite_Package_description/0024-06.png)

The **config subdirectory** contains csv files with your settings, e.g., NLP_default_IO_config.csv (the default input and output options) and NLP_default_package_language_config.csv (the parser and corpus language chosen in the setup). The screenshot below shows an older release, whose config files were txt files, one per tool.

![](media/TIPS_NLP_NLP_Suite_Package_description/0025-00.png)

The **lib subdirectory** will contain a set of files used by various scripts.

![](media/TIPS_NLP_NLP_Suite_Package_description/0025-02.png)

The **TIPS subdirectory** contains some 170 pdf help files for the various NLP tools.

![](media/TIPS_NLP_NLP_Suite_Package_description/0026-00.png)

## Download and install Python and Java (from source code only)

From source code, to run the Python and Java NLP tools you will also need to install both Python and Java. Read the TIPS files

_TIPS_NLP_Python download install run.pdf_

_TIPS_NLP_Java download install run.pdf_

## Install Python libraries (from source code only)

There is an important file inside your NLP directory: requirements.txt (on the function of a requirements.txt file, see TIPS_NLP_Python download install run.pdf). The file contains all the Python libraries used by the various scripts of the NLP suite. Run it, to install automatically all the libraries once and for all.

```bash
pip install -r requirements.txt
pip install -r requirements-windows.txt   # on a Mac: requirements-mac.txt
```

## Download and install Stanford CoreNLP: A language parser and more

Depending upon which tools you use you will also need to install various other **freeware** tools. One such fundamental tool is the suite of NLP tools by Stanford CoreNLP ([stanfordnlp.github.io/…/download.html](https://stanfordnlp.github.io/CoreNLP/download.html)). Read the TIPS file

_TIPS_NLP_Stanford CoreNLP download install run.pdf_

## Download and install Gephi: A network software

You will also want to download and install Gephi, a freeware network software ([gephi.org/users/download](https://gephi.org/users/download/)).

## Download and install Google Earth Pro: A Geographic Information System (GIS) software

The NLP Suite draws maps with Python folium by default, which needs nothing installed. If you want maps in Google Earth Pro, a freeware Geographic Information System (GIS) software, download and install it ([google.com/earth/versions](https://www.google.com/earth/versions/)).

## Run the NLP Suite from source code

Go to command line

![](media/TIPS_NLP_NLP_Suite_Package_description/0028-00.png)

change directory to your NLP Suite folder and type

```bash
python src/NLP_menu_main.py
```

hit return and the NLP Suite menu opens:

![](media/TIPS_NLP_NLP_Suite_Package_description/0028-06.png)

This GUI (Graphical User Interface) will give you access to all NLP tools available in the NLP suite (see all sections below). You can run any of the scripts that have an embedded GUI directly, without accessing first the NLP GUI. Just type, for instance,

```bash
python src/parsers_annotators_main.py
```

Or

```bash
python src/GIS_main.py
```

and their GUIs will open up.
