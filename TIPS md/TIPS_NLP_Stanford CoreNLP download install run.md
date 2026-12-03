---
title: "Stanford CoreNLP: Download, Install, and Run"
---

Table of contents

The NLP Suite relies on the freeware **Stanford CoreNLP** package for several of its NLP tasks (among others, parser, coreference, sentiment analysis). CoreNLP needs to be downloaded and installed. Since CoreNLP is a Java program, it also needs **Java**: the NLP Suite downloaded as a zip (Windows or Mac) includes it, so the "Java download" section below is only for running the NLP Suite from source code.

# Stanford CoreNLP download

You can download the latest release of the Java CoreNLP at

<https://stanfordnlp.github.io/CoreNLP/download.html>

![](media/TIPS_NLP_Stanford_CoreNLP_download_install_run/0001-07.png)

Click the download link of the latest release. You will find a zip file in your Downloads folder; it takes several minutes to download, since it is very large.

# _Stanford CoreNLP installation_

Once download is complete, unzip CoreNLP.

![](media/TIPS_NLP_Stanford_CoreNLP_download_install_run/0002-02.png)

You can place the stanford-corenlp folder anywhere on your computer. Then tell the NLP Suite where it is: in the menu, open the Setup for external software and select the folder for Stanford CoreNLP.

![](media/TIPS_NLP_Stanford_CoreNLP_download_install_run/0002-04.png)

_Warning_

# On some machines, CoreNLP will not work unless the folder is placed INSIDE the NLP directory or even the src directory. But this is VERY unusual.

# Java download (from source code only)

**Java** can be downloaded from <https://www.oracle.com/java/technologies/downloads/archive/>

To download Java from the Oracle website, you will need to sign in in your Oracle account (you must create a FREE Oracle account if you do not have one).

If Java is not installed on your machine, the NLP Suite will ask you if you want to install it, then open the Java download website. You will need to select the most current Java SE version then download the JDK suited for your machine (Mac/Windows) and finally run the downloaded executable.
