---
title: "Topic modeling Mallet installation"
---

# Topic Modeling: Mallet Installation

**From the zip (the NLP Suite downloaded for Windows or Mac), MALLET needs no Java of its own:** the NLP Suite comes with Java and runs MALLET with it. You only download MALLET, unpack it in a folder whose path has no blanks (see below), and select that folder in the menu's Setup for external software. The Java steps below are for running the NLP Suite from source code.

## Windows Instructions

Download MALLET 2.0.8 from <http://mallet.cs.umass.edu/download.php> (Windows: the .zip file; Mac: the .tar.gz file). Unpack it and select the unpacked folder (it contains `bin` and `class`) in Setup external software.

**Use 2.0.8, not MALLET 2.1** (<https://github.com/mimno/Mallet/releases>): 2.1 needs a full Java Development Kit (its `jdk.jshell` module), and the Java that comes with the NLP Suite is the smaller runtime, so MALLET 2.1 stops at once with "NoClassDefFoundError: jdk/jshell/JShellException".

## _JAVA installation (from source code only)_

From source code, you will also need to install the Java Development Kit.

## _Environment variable_

MALLET installation also requires modifying an environment variable (essentially, setting up a short-cut so that your computer always knows where to find the MALLET program).

## THE NLP SUITE SCRIPT topic_modeling_mallet_main.py automatically sets up the required MALLET_HOME environment variable.

So… no need for you to setup the environment variable. But, if you really want, below is a description of how to setup manually the required MALLET_HOME environment variable.

To modify environment variable, goto Start and enter environment in the search bar.

![](media/TIPS_NLP_Topic_modeling_Mallet_installation/0001-12.png)

Click on the first entry and click on NEW.

![](media/TIPS_NLP_Topic_modeling_Mallet_installation/0002-01.png)

Enter MALLET_HOME under Variable name and the full Mallet installation directory path (e.g., C:\Installation_path\Mallet) under Variable value. Then click OK. And OK again in the previous form.

![](media/TIPS_NLP_Topic_modeling_Mallet_installation/0002-03.png)

_Reboot_

## REBOOT THE MACHINE FOR THE ENVIRONMENTAL VARIABLES TO TAKE EFFECT

## Mac Instructions

Comparing to Windows, the installation of MALLET on MacOS is similar yet easier.

Download and unpack MALLET 2.0.8 as for Windows (above). From source code, you will also need to install the Java Development Kit.

## _JAVA installation (from source code only)_

From source code, you will also need to install the Java Development Kit.

## File path with blanks

**Wherever you install Mallet, remember that Mallet will bomb if the full installation file path contains blanks. Thus, C:\Program files\Mallet will cause Mallet to fail. But not C:\Mallet_Installation\Mallet.**

The same is true for the directory where the TXT corpus files are stored. You do not need to have these files under the Mallet subdirectory. But wherever you store your TXT files, do not leave any blanks in the full directory path of your corpus files. Thus, C:\My Text Corpus\ will cause Mallet to fail. But not C:\MyTextCorpus\ or C:\My_Text_Corpus\

## References

Blei, David M., Andrew Y. Ng, and Michael I. Jordan. 2002. “Latent Dirichlet Allocation.” _Advances in Neural Information Processing Systems_ , 14.

Griffiths, T. L. and M. Steyvers. 2004. “Finding scientific topics”. _Proceedings of the National Academy of Science_ , 101, 5228-5235.

Sievert, Carson and Kenneth Shirley. 2014. “LDAvis: A Method for Visualizing and Interpreting Topics.” Pp. 63–70 in Proceedings of the Workshop on Interactive Language Learning, Visualization, and Interfaces. Baltimore, Maryland, USA: Association for Computational Linguistics.

TIPS_NLP_Topic modeling Mallet.pdf TIPS_NLP_Topic modeling Gensim.pdf TIPS_NLP_Java download install run.pdf
