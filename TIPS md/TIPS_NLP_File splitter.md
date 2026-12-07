---
title: "File splitter"
---

# A file splitter GUI

In the NLP Suite main menu, under GENERAL UTILITY, Pre-processing, select File splitter (file content) to open the File splitter GUI; or open File handler (all options), under Data & files or Pre-processing, and click File splitter (Open GUI).

![](media/TIPS_NLP_File_splitter/0001-05.png)

When running from source code, you can also open the same GUI with `python src/file_splitter_main.py`. Once active, the file splitter GUI provides several options for splitting files.

![](media/TIPS_NLP_File_splitter/0002-00.png)

# What does a file splitter do?

It takes a text file and splits it into a set of smaller subfiles using a variety of criteria.

## Split options

The GUI provides several options for splitting.

### Split a merged file with filename embedded in separator strings

You can split a previously merged file with filenames embedded in start/end strings (e.g., \<@#The New York Times_11-02-1992_4_1#@>). **You can only split a merged file if the merged file contains special start/end strings. The algorithm uses these strings to split the file.**

_Split using Table of Contents (TOC)_

You can split a text file into separate files using a Table of Contents as the criterion for splitting. **The tool will work well for books or any document that has a Table of Contents.**

In INPUT the splitter script expects two types of txt-type files

1. a main txt file (e.g., The Philosopher’s Stone.txt) with the body of a text and section headings (e.g., chapter titles of the Harry Potter book);

2. a TOC (Table of Content) file that contains all the section headings of the main document.

In OUTPUT, the script will split the main file into sub-documents, one document for each of the headings listed in the TOC file.

### Split by number of words

You can split a txt file into separate files using a maximum number of words as the criterion for splitting.

Enter the maximum number of words in each split file in the first box next to the option; the second box, always disabled, shows the number of words in the selected file.

_Split by word(s)_

You can split a text file into separate files using single words or collocations, i.e., combinations of words such as “coming out,” “standing in line,” as the criterion for splitting.

You have the option to **lemmatize** the expression you entered (thus, the expression “coming out”, when the “Lemmatize” checkbox is ticked, would be checked for “coming out”, “come out”, “came out”, “comes out”).

You also have the option to split a file by the **First occurrence** of the expression entered (which would always result in two txt output files) or of splitting the file at every occurrence of the expression entered (thus leading to multiple output txt files, one for each occurrence of the expression).

THE SCRIPT CAN EITHER SEARCH IN A CoNLL TABLE OR IN TEXT FILE.

### Split by string

You can split a text file into separate files using special string values as the criterion for splitting. **The option is currently under generalizing and testing.**

### Split by an empty blank line

Splits a txt file at every blank line.

_Split by a line that starts with a number (like a bullet point)_

Splits a txt file at every line that begins with a number followed by the characters you enter (e.g., . ).

_Split by Beginning-Middle-End K-sentences and Split by word(s) (extract sentences)_

Extract sentences rather than split the whole file.

### Split csv merged file into separate files by Document ID

Splits a csv file into one csv per Document ID.

# Why would you split files?

There are scripts that can only deal with a maximum number of characters (more than words). Thus, Stanford CoreNLP can process up to 100,000 characters. DBpedia also fails on long files. The NLP Suite splits long texts automatically before sending them to Stanford CoreNLP or DBpedia.

But there may be also analytical reasons for splitting a text. Thus, if you are analyzing novels, you may wish to investigate what changes in the different chapters: scenes, characters, linguistic features. Splitting by TOC would help you approach these differences. If you are investigating gay men autobiographical short stories, you may wish to see what changes before and after the “coming out”: does sentiment analysis highlight more or less happiness in the two chunks of text? Do social relations (family, friends) change? Splitting the stories at the first occurrence of “coming out” would allow you answer these questions.

# Input

In INPUT the different split scripts expect either a single file or a set of text files in an input directory.

The option “Split using Table of Contents (TOC)” has different arguments (see above).

# Output

In OUTPUT, the script writes the split files to a subdirectory whose name starts with split_files and names the option and the input file (e.g., split_files_9000_\<file name> for a split by 9,000 words); the TOC option writes them to \<file name>_sections.

# References

[File merger](<TIPS_NLP_File merger.pdf>)
