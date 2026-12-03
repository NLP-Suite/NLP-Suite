---
title: "Setup external software"
---

# Setup External Software Options

Table of contents

The computational linguistic tools in the NLP-Suite rely on a number of external software packages: Stanford CoreNLP, the core parser and NLP tool of the Suite (https://stanfordnlp.github.io/CoreNLP/), SENNA, a general NLP package used in the Suite for its semantic role labeling (SRL) in SVO extraction (https://ronan.collobert.com/senna), Mallet, a topic modeling tool (http://mallet.cs.umass.edu/), WordNet, a lexical database for the English language (https://wordnet.princeton.edu/).

The NLP-Suite, when using these tools, will need to know where to find them in your computer. The NLP-menu-main GUI provides an easy way to save these configurations.

![](media/TIPS_NLP_Setup_external_software/0001-06.png)

Click on the dropdown menu next to the label **Setup external software** to setup the appropriate software.

![](media/TIPS_NLP_Setup_external_software/0001-08.png)

Thus, suppose you have downloaded WordNet. You now need to select the directory where you installed it.

![](media/TIPS_NLP_Setup_external_software/0002-00.png)

If, after installation, you move the WordNet directory, the NLP-Suite will give you the following warning, asking you to reselect the WordNet directory (or any of the external software for that matter).

![](media/TIPS_NLP_Setup_external_software/0002-02.png)

# Potential problems unzipping zip files in Windows

Suppose that you have downloaded the Stanford CoreNLP package in Windows system. Unless you are careful, when unzipping the archive,

![](media/TIPS_NLP_Setup_external_software/0002-05.png)

you may end up with a folder inside a folder stanford-corenlp-4.2.2/ stanford-corenlp-4.2.2

![](media/TIPS_NLP_Setup_external_software/0002-07.png)

![](media/TIPS_NLP_Setup_external_software/0002-08.png)

The software installation algorithm, however, checks that the appropriate files are under the top directory.

![](media/TIPS_NLP_Setup_external_software/0003-00.png)

DO MAKE SURE YOU DO NOT END UP WITH THE SAME FOLDER NAME TWICE, ONE INSIDE THE OTHER.
