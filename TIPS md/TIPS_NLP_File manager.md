---
title: "File manager"
---

# File Manager

![](media/TIPS_NLP_File_manager/0001-02.png)

Related file tools: File classifier, File matcher, File merger, File splitter, File type converter, File utf-8 encoding checker. Filename well-formedness is checked in this GUI, with the By number of embedded items and Filename embeds date filters (see [File name checker](<TIPS_NLP_Filename checker.pdf>)).

Please, click to select a csv file containing a list of filenames to be handled by a selected file operation: Rename, Copy, Delete, Count, Split. The csv file can contain several columns; once it has been selected, use the dropdown menu to select the field containing the filenames. When that field contains a full path, the selected input file directory is ignored.

Such csv file can be obtained, for instance, by using the List option.

The two checkboxes ‘Check input filename(s) for utf-8 encoding’ and ‘Convert non-ASCII apostrophes & quotes in filename(s)’ are not available yet and are greyed out. To check or convert the content of your files, use the File checker & converter & cleaner.

Please, tick the appropriate checkbox for the file operation you wish to run.

Not all filter options (By_...) are available for all operations (e.g., the filter option ‘Filename embeds date’ is only available when listing files).

Please, using the dropdown menu, select the file type to restrict the selected file handling option.

The ‘By file type’ option can be used in conjunction with the options ‘By prefix value’ or ‘By sub-string value’.

Please, tick the checkbox to restrict by file creation/modification date and by author the selected file handling option.

The ‘By author’ option is available for Windows Office files only (doc, docx, xls, xlsx, xlsm).

Please, tick the checkbox to restrict the selected file handling option by prefix value (e.g., all filenames starting with ._) or sub-string value (e.g., all filenames that contain the string `_NLP_SSR_`).

Appropriate prefix and sub-string values will need to be entered.

When renaming files, the ‘New value’ will also need to be entered (the prefix or sub-string goes in ‘Old value’).

The options ‘By prefix value’ or ‘By sub-string value’ can be used in conjunction with the ‘By file type’ option.

Please, tick the ‘By subfolder name (renaming only)’ checkbox to rename files in a folder by embedding the directory name in the renamed filename (e.g., The Boston Globe_19-19-1919 found in the folder John Willis will be renamed as The Boston Globe_19-19-1919__John Willis if __ is selected as the separator character(s)).

The option is available only when renaming files.

Please, tick the checkbox to list, copy, move files in a folder by filtering files by the number of items embedded in a filename and separated by specific character(s).

The user can choose to exclude or include the selected items.

Thus, for instance, given the file The Chicago Tribune_17-22-1922_4_3__Ben Treppard, and the options Separator character(s) __, Number of items 1, and Exclude would result in the filename The Chicago Tribune_17-22-1922_4_3.

The option is available only when listing, copying, or moving files.

The ‘By number of embedded character(s)’ checkbox is available only when listing files in a folder.

When available, tick the checkbox to provide a list of files with a count of characters embedded in the filename (e.g., the character _ counted).

Once ticked, you must enter appropriate character value(s) (e.g. _).

The ‘Filename embeds date’ checkbox is available only when listing files in a folder.

When available, tick the checkbox if filenames contain a date (e.g., The New York Time_2-18-1872). Once the checkbox is ticked, date options will become available. The date in the filename will then be exported, along with filename and path, to the output csv file that lists all files in a folder.

Please, tick the checkbox to process all files found in the input directory and all its subdirectories.

The Python 3 scripts provide several ways of handling files in a directory:

LIST, RENAME, COPY, MOVE, DELETE, COUNT, SPLIT files in a directory (and subdirectories), by a variety of filename filters.

More specialized file management options based on the filename are available as separate tools (e.g., File matcher, File classifier).

All these tools deal with the name of a file, rather than its content. A number of other tools deal with file content (e.g., File merger, File splitter, File type converter, File utf-8 encoding checker).
