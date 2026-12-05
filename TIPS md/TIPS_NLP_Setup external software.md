---
title: "Setting up external software"
---

# Setup External Software Options

Some tools in the NLP Suite rely on external software packages: Stanford CoreNLP, a parser and annotator ([stanfordnlp.github.io/CoreNLP](https://stanfordnlp.github.io/CoreNLP/); optional, since Stanza and spaCy come with the NLP Suite, but needed for a few options such as the CoreNLP gender annotator, quote extraction and normalized dates); Gephi, for network graphs ([gephi.org](https://gephi.org)); Google Earth Pro, for maps; MALLET, a topic modeling tool ([mallet.cs.umass.edu](http://mallet.cs.umass.edu/)); WordNet, a lexical database for the English language ([wordnet.princeton.edu](https://wordnet.princeton.edu/)); and Java (JDK), which CoreNLP, Gephi and MALLET need. The downloaded NLP Suite brings its own Java, so Java is listed only when you run the NLP Suite from source code.

When using these tools, the NLP Suite needs to know where to find them on your computer. In the NLP Suite menu, the Setup panel’s ‘External software’ row has a ‘Set up’ button that opens the setup GUI where you save these locations.

![](media/TIPS_NLP_Setup_external_software/0001-06.png)

Select the software from the **Software DOWNLOAD from web** dropdown to open its download page, or from the **Software INSTALL on your machine** dropdown to point the NLP Suite to the folder where you installed it. The locations are saved in NLP_setup_external_software_config.csv when you close the GUI.

Thus, suppose you have downloaded WordNet. You now need to select the directory where you installed it.

![](media/TIPS_NLP_Setup_external_software/0002-00.png)

If, after installation, you move the WordNet directory, the NLP-Suite will give you the following warning, asking you to reselect the WordNet directory (or any of the external software for that matter).

![](media/TIPS_NLP_Setup_external_software/0002-02.png)

(The config file is now called NLP_setup_external_software_config.csv.)

# Potential problems unzipping zip files in Windows

Suppose that you have downloaded the Stanford CoreNLP package in Windows system. Unless you are careful, when unzipping the archive,

![](media/TIPS_NLP_Setup_external_software/0002-05.png)

you may end up with a folder inside a folder: stanford-corenlp-4.2.2/stanford-corenlp-4.2.2.

![](media/TIPS_NLP_Setup_external_software/0002-07.png)

![](media/TIPS_NLP_Setup_external_software/0002-08.png)

The software installation algorithm, however, checks that the appropriate files are under the top directory.

![](media/TIPS_NLP_Setup_external_software/0003-00.png)

Make sure you do not end up with the same folder name twice, one inside the other.
