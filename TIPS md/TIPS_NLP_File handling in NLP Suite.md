---
title: "How the NLP Suite handles files"
---

Before any analysis, a corpus has to become plain text, one document to a file, in utf-8, ideally with a date in each file name. The NLP Suite has tools for each step; this page says which. Every tool is in the menu (type *file* in **Search all tools**), and **File handler** gathers them all in one window.

# Getting to txt

The **File checker, converter & cleaner** turns pdf files (scanned ones too, with OCR), Word (docx) and rtf files into txt (see [Converting pdf files](<TIPS_NLP_pdf converters.pdf>)).

# Checking and cleaning the text

| To | Tool | Page |
|---|---|---|
| check utf-8, empty files, very long sentences, broken end-of-line hyphens, a text's language | File checker, converter & cleaner | [File checker, converter and cleaner](<TIPS_NLP_File checker & converter & cleaner.pdf>), [Text encoding](<TIPS_NLP_Text encoding (utf-8).pdf>) |
| run the checks and fixes in one pass, curly quotes to straight ones among them | Pre-processing pipeline | [File checker, converter and cleaner](<TIPS_NLP_File checker & converter & cleaner.pdf>) |
| find and correct misspellings, OCR errors among them | Spell checker | [Spelling checker](<TIPS_NLP_Spelling checker.pdf>) |
| end newspaper headlines with a period, so parsers do not run them into the first sentence | File checker, converter & cleaner | [Newspaper titles](<TIPS_NLP_Newspaper title.pdf>) |

# Arranging the files

| To | Tool | Page |
|---|---|---|
| list, rename, copy, move, delete or count files by their names; check that names follow a pattern | File manager | [File manager](<TIPS_NLP_File manager.pdf>), [File name checker](<TIPS_NLP_Filename checker.pdf>) |
| merge files into one, or split one into many (by table of contents, length or a marker) | File merger; File splitter | [File merger](<TIPS_NLP_File merger.pdf>), [File splitter](<TIPS_NLP_File splitter.pdf>) |
| sort files into folders by the date in their names, or into topic folders you started by the people and places they share | File classifier | [By date](<TIPS_NLP_File classifier (By date).pdf>), [By named entities](<TIPS_NLP_File classifier (By NER).pdf>) |
| find files with the same name and different extensions (a pdf and its txt) | File matcher | [File name matcher](<TIPS_NLP_Filename matcher.pdf>) |

Then set the folder as your INPUT, and say there how the dates in its file names are written (see [Setting up INPUT and OUTPUT](<TIPS_NLP_Setup INPUT-OUTPUT options.pdf>), [Dates embedded in file names](<TIPS_NLP_Date embedded in filename.pdf>)). On collecting texts from the web, see [Web scraping](<TIPS_NLP_Web scraping.pdf>).
