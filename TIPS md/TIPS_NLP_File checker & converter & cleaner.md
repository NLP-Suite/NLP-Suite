---
title: "File checker, converter and cleaner"
---

# A file checker & converter & cleaner GUI

In the NLP Suite main menu you will find, under GENERAL UTILITY, Pre-processing, two options – Check file content and Convert csv, docx, pdf and rtf files to txt – that open the GUI with several options to check the content of files and convert the type of files.

![](media/TIPS_NLP_File_checker_converter_cleaner/0001-05.png)

If you run the NLP Suite from source, you can also open that same GUI with `python file_checker_converter_cleaner_main.py`. Once active, the file checker & converter GUI provides several options for each task.

![](media/TIPS_NLP_File_checker_converter_cleaner/0002-00.png)

# Check Files option

The Check Files dropdown menu provides several options. Please, refer to the following TIPS for more information on these options.

- [Text encoding (utf-8)](<TIPS_NLP_Text encoding (utf-8).pdf>)
- [Spelling checker](<TIPS_NLP_Spelling checker.pdf>)

![](media/TIPS_NLP_File_checker_converter_cleaner/0002-04.png)

# Convert Files option

![](media/TIPS_NLP_File_checker_converter_cleaner/0003-00.png)

Please, using the dropdown menu, select one of the options available for converting the file type: docx (NOT doc) to txt, pdf to txt, scanned pdf to txt (via pytesseract OCR), pdf to docx, and rtf to txt.

**_pdf to txt converter_**. The NLP Suite relies on the Python package pdfminer to convert pdf files into txt files ([pdfminer.six](https://pypi.org/project/pdfminer.six/)). Pdfminer can convert 2-column texts, such, for instance, as journal articles.

In INPUT, when a directory is selected, all files in a directory and its subdirectories can be converted. The script will ask users whether they want to convert files in subdirectories.

**_docx to txt converter_**. The NLP Suite relies on the Python package [Python-docx](https://python-docx.readthedocs.io/en/latest/) to convert docx (not doc!) files into txt files ([a python-docx tutorial](https://www.geeksforgeeks.org/python-working-with-docx-module/)).

**_rtf to txt converter_**. The NLP Suite relies on the Python package striprtf to convert rtf files into txt files, on Windows and Mac.

# Clean Files option

The script provides several options for cleaning the content of a file. Two options are particularly helpful.

## Change to ASCII non-ASCII apostrophes & quotes and % to percent

The option provides a solution to a nagging display format in csv files on Windows machines (see also [Text encoding (utf-8)](<TIPS_NLP_Text encoding (utf-8).pdf>)).

When you open a csv file created by an NLP Suite Python script (e.g., n-grams) on a Windows laptop (not on a Mac), you may see some weird characters, such as â€œ. Such characters are not in the text file processed by the script in input.

![](media/TIPS_NLP_File_checker_converter_cleaner/0004-01.png)

![](media/TIPS_NLP_File_checker_converter_cleaner/0004-02.png)

And the weird character is not in the input text file either.

![](media/TIPS_NLP_File_checker_converter_cleaner/0004-04.png)

The weird character â€œ seems to be a csv display of the character “.

While quotation marks and apostrophes seem innocuous, they can cause problems when the csv is opened, as opposed to imported into Excel, partly because quotation marks or other symbols such as apostrophes come in different forms. Some are curly “, some are straight ". It can depend on what application generated the characters to begin with. It can be hard to explain exactly why Excel has an issue with some characters but read on for some solutions.

A **solution** is to replace all curly quote marks to straight ones before saving a csv file (see [why Excel shows odd characters](http://web.archive.org/web/20201022090759/https://help.shotfarm.com/hc/en-us/articles/115004652968-Why-are-there-odd-characters-when-I-open-a-CSV-in-Excel-), archived).

### Find & Replace string

The option will allow you to automatically replace any string in a file or set of files. With “Find & Replace string (via csv file)” you can replace many strings at once, listed in a csv file with two columns: old string, new string.

# Input

In INPUT the two scripts expect either a single file or a set of text files in an input directory.

# Output

In OUTPUT, the scripts will generate the converted files.

# References

- [How the NLP Suite handles files](<TIPS_NLP_File handling in NLP Suite.pdf>)
- [Text encoding (utf-8)](<TIPS_NLP_Text encoding (utf-8).pdf>)
