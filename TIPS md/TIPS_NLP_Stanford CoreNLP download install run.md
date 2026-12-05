---
title: "Installing Stanford CoreNLP"
---

The NLP Suite can use the freeware **Stanford CoreNLP** package for several of its NLP tasks (among others, parser, coreference, sentiment analysis), and some annotators (gender of nouns and pronouns, dialogue/quotes, normalized dates) run only with it. Stanza and spaCy, which need no download, can do most of the same tasks. To use CoreNLP, it needs to be downloaded and installed. Since CoreNLP is a Java program, it also needs **Java**: the NLP Suite downloaded as a zip (Windows or Mac) includes it, so the “Java download” section below is only for running the NLP Suite from source code.

# Stanford CoreNLP download

You can download the latest release of the Java CoreNLP at

[stanfordnlp.github.io/…/download.html](https://stanfordnlp.github.io/CoreNLP/download.html)

![](media/TIPS_NLP_Stanford_CoreNLP_download_install_run/0001-07.png)

The screenshots show version 4.1.0; download whatever release is current. Click the download link of the latest release. You will find a zip file in your Downloads folder; it takes several minutes to download, since it is very large.

## Stanford CoreNLP installation

Once download is complete, unzip CoreNLP.

![](media/TIPS_NLP_Stanford_CoreNLP_download_install_run/0002-02.png)

You can place the stanford-corenlp folder anywhere on your computer. Then tell the NLP Suite where it is: in the NLP Suite menu, in the Setup panel, click External software, choose Stanford CoreNLP in the Software INSTALL on your machine dropdown, and select the stanford-corenlp folder.

![](media/TIPS_NLP_Stanford_CoreNLP_download_install_run/0002-04.png)

**Warning.** On some machines, CoreNLP will not work unless the folder is placed inside the NLP Suite folder or even its src folder. This is very unusual.

# Java download (from source code only)

If you run the NLP Suite from source code, install **Java 17** from [adoptium.net/temurin/releases/](https://adoptium.net/temurin/releases/?version=17) (no account needed): download the JDK installer for your machine (Mac/Windows) and run it.

If Java cannot be started on your machine, the NLP Suite warns you when you run a tool that needs it (Stanford CoreNLP or MALLET).
