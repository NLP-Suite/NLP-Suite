---
title: "File merger"
---

# Merging files in command prompt/terminal

Open command prompt/terminal

![](media/TIPS_NLP_File_merger/0001-05.png)

Type CD and path name to select the directory where the txt files you wish to merge are located, for example

`cd "C:\Users\rfranzo\Desktop\CORPUS DATA\CORPUS POTUS speeches\POTUS speeches\ina"`

A directory that contains the set of United States’ presidents’ inaugural speeches.

![](media/TIPS_NLP_File_merger/0002-00.png)

**_Mac_**

Type: `cat *.txt >> merged_files.txt`

**_Windows_**

Type: `type *.txt >> merged_files.txt`

![](media/TIPS_NLP_File_merger/0002-06.png)

The command will create a file merged_files.txt in the same directory that contains all the txt files in the input directory.

# Merging files in the NLP Suite: A file merger GUI

In the NLP Suite main menu, under GENERAL UTILITY, Pre-processing, select File merger (file content) to open the File merger GUI; or open File handler (all options), under Data & files or Pre-processing, and click File merger (Open GUI).

If you run the NLP Suite from source code, you can also open the same GUI with `python src/file_merger_main.py`. Once active, the file merger GUI provides several options for merging files.

![](media/TIPS_NLP_File_merger/0003-02.png)

# What does a files merger do?

It takes a set of text files in input, as found in the INPUT files directory and merges them together in a single output file.

## Merge options

The GUI provides several options for merging.

1. You can process the files in the input directory and all its subdirectories.

2. In the output file, along with the text of each file, you can also include the filename.

   a. When Embed filename in separators is also ticked, the filename is embedded in special symbols (default `<@#` and `#@>`). This makes it easy to find where each file starts by searching for `<@#`. Otherwise the filename is written on a line of its own.

   b. You can save in output, along with the filename, the name of the subdirectory of the file; filename and subdirectory are separated by a special symbol (default `__`).

   c. The filename is saved with its full path (`<@#C:\Users\Myself\Desktop\CORPUS DATA\Sample text\Atlanta Constitution_02-09-1888_2.txt#@>`).

   d. When the subdirectory name is saved, it is appended to the filename after the separator (`<@#C:\Users\Myself\Desktop\CORPUS DATA\Sample text\1\Atlanta Constitution_02-09-1888_2__1.txt#@>`).

## What does a merged file look like?

When saving files with their filenames embedded in the default strings, this is what the output will look like using two of the sample newspaper articles.

```
Root directory processed C:\Users\Myself\Sample text.

<@#C:\Users\Myself\Sample text\Atlanta Constitution_02-09-1888_2.txt#@>.
(text of the first article)
<@#C:\Users\Myself\Sample text\Atlanta Constitution_02-09-1888_3.txt#@>.
(text of the second article)
```

# Why would you merge files?

The answer to that question depends upon the NLP tools you are planning to use to analyze your corpus.

1. Some NLP algorithms require in input a set of files, rather than an individual file. Such are Gensim or Mallet topic modelling tools, the NGrams_CoOccurrences tool, or the Shape of Stories tool. **Merging a set of files into a single file will not do you any good if you are planning to use one of these algorithms.** But most tools in the NLP Suite can process indifferently a single file or a set of files.

2. Some NLP tools when processing a set of files in an input directory produce a single output file with clearly marked document ID and document names for each document. Such are, for instance, the Stanford CoreNLP parser or the Python wordcloud tool that will produce images for individual files and the merged file. **Again, no point merging files in these cases.**

3. When processing a set of files in an input directory most algorithms produce results separate for each individual input file. Yet, it may be beneficial to know the results for the corpus as a whole. Such are, for instance, WordNet, the DBpedia/dictionary Annotator, or any other tool where synthetic results are meaningful. **In these cases, merge, by all means!**

# Input

In INPUT the routine expects a set of text files in an input directory.

# Output

In OUTPUT, the script produces one text file, `merged_Dir_<input folder name>.txt`, in the output folder, with all the text files processed in the input directory.

# References

[File splitter](<TIPS_NLP_File splitter.pdf>)
