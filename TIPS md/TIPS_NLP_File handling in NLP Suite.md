---
title: "How the NLP Suite handles files"
---

# File Handling in the NLP Suite

## File handling in the Suite by file name and file content

The NLP Suite provides several tools for handling files. These deal with both filenames and file content.

## File name

The NLP Suite allows a user to handle files by their filenames and with specialized GUIs and TIPS files. Users can:

**_List, Rename, Copy, Move, Delete, Count, Split files by filename properties_**. Use filename properties (e.g., extension type, embedded dates, number of embedded items) to filter files so as to **List, Rename, Copy, Move, Delete, Count, Split files**.

[File manager](<TIPS_NLP_File manager.pdf>)

![](media/TIPS_NLP_File_handling_in_NLP_Suite/0002-00.png)

**_Filename well-formedness_.** Check the **well-formedness of filenames** with embedded metadata, in the File manager GUI (By number of embedded items, Filename embeds date)

[File name checker](<TIPS_NLP_Filename checker.pdf>)

**_Dumb classifier by date embedded in filename_**. Use the date embedded in a filename to **classify documents by date range**

[File classifier: by date](<TIPS_NLP_File classifier (By date).pdf>)

![](media/TIPS_NLP_File_handling_in_NLP_Suite/0002-06.png)

**_Filename matcher_**. Search directories to **find files with same filename and different extensions**

[File name matcher](<TIPS_NLP_Filename matcher.pdf>)

![](media/TIPS_NLP_File_handling_in_NLP_Suite/0003-02.png)

## File content

A number of tools deal with file content rather than file name. Each tool has its own GUI, opened from the NLP Suite main menu.

These tools allow users to:

## _Convert & check file content_

[File checker, converter and cleaner](<TIPS_NLP_File checker & converter & cleaner.pdf>)

![](media/TIPS_NLP_File_handling_in_NLP_Suite/0003-08.png)

The **converter tools** convert docx, pdf (also scanned pdf, via OCR) and rtf files to txt so that the files can be analysed via NLP tools, and pdf files to docx when you want to keep their images (see [Converting pdf files (with OCR)](<TIPS_NLP_pdf converters.pdf>)). Txt type files are the only ones that these tools handle.

_pdf to txt converter_. The NLP Suite relies on the Python package pdfminer to convert pdf files into txt files ([pypi.org/project/pdfminer.six](https://pypi.org/project/pdfminer.six/)). Pdfminer can convert 2-column texts, such, for instance, as journal articles.

_docx to txt converter_. The NLP Suite relies on the Python package Python-docx ([python-docx.readthedocs.io/en/latest](https://python-docx.readthedocs.io/en/latest/)) to convert docx (not doc!) files into txt files ([geeksforgeeks.org](https://www.geeksforgeeks.org/python-working-with-docx-module/)).

The **checker tools** (the Check Files dropdown) check txt files for **utf-8 encoding**, **end-of-line typesetting hyphenation**, **empty files**, **sentence length**, the **language** of a text, the **predicted encoding** (via chardet), **unusual words** (via NLTK), and **spelling** (via SpellChecker).

![](media/TIPS_NLP_File_handling_in_NLP_Suite/0004-02.png)

_utf-8 encoding checker_. All text files are encoded in specific ways that computers across different platforms and languages can understand. utf-8 is the most widely used type of encoding and compatible with most human languages. All NLP Suite scripts read, process, and save data in utf-8 encoding standard. In particular, the Stanford CoreNLP algorithms which form the basis of many of the **NLP Suite algorithms will break with non utf-8 text data**.

The tool checks a file for utf-8 compliance. It is the Check utf-8 encoding compliance option of the File checker & converter & cleaner GUI.

[Text encoding (utf-8)](<TIPS_NLP_Text encoding (utf-8).pdf>)

_Spelling checker_. The NLP Suite provides several tools for checking the spelling of your corpus. They are in the Spelling checker GUI (main menu: Spelling checkers) and in the Check Files dropdown of the File checker & converter & cleaner GUI.

[Spelling checker](<TIPS_NLP_Spelling checker.pdf>)

**_File merger_**. The merge script allows users to merge several txt files into a single txt file with the option of including or excluding the input filename in the output.

[File merger](<TIPS_NLP_File merger.pdf>)

![](media/TIPS_NLP_File_handling_in_NLP_Suite/0004-10.png)

**_File splitter_**. The file splitter functions provide several ways of splitting txt files into subfiles, using a **previously merged file**, using a **Table of Contents (TOC)**, by **maximum number of words**, by **single words or collocations**, or by **special strings**.

[File splitter](<TIPS_NLP_File splitter.pdf>)

![](media/TIPS_NLP_File_handling_in_NLP_Suite/0005-02.png)
