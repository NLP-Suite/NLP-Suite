---
title: "File manager"
---

# File Manager UNDER CONSTRUCTION!!!!

## No table of contents entries found.

![](media/TIPS_NLP_File_manager/0001-02.png)

File classifier

Filename well-formedness checker

File merger File splitter File type converter File utf-8 encoding checker

Please, click to select a csv file containing a list of filenames to be handled by a selected file operation: Rename, Copy, Delete, Count.\n\nSuch csv file can be obtained, for instance, by using the List option.")

Please, tick the appropriate checkbox for the file operation you wish to run.\n\nNot all filter options (By_...) are available for all operations (e.g., the filter option 'Filename embeds date' is only available when listing files).")

Please, using the dropdown menu, select the file type to restrict the selected file handling option.\n\nThe 'By file type' option can be used in conjuction with the options 'By suffix value' or 'By sub-string value.")

Please, tick the checkbox to restrict by file creation/modification date and by author the selected file handling option.\n\nThe options are available for Windows Office files only.")

Please, tick the checkbox to restrict the selected file handling option by suffix value (e.g., all filenames starting with ._) or sub-string value (e.g., all filenames that contain the string _NLP_SSR_).\n\nAppropriate suffix and sub-string values will need to be entered.\n\nWhen renaming files, the 'New substring for renaming' will also need to be entered.\n\nThe options 'By suffix value' or 'By sub-string value can be used in conjuction with the 'By file type' option.")

Please, tick the checkbox to rename files in a folder by embedding the directory name in the renamed filename (e.g., The Boston Globe_19-19-1919 found in the folder John Willis will be remamed as The Boston Globe_19-19-1919__John Willis if __ is selected as the separator character(s).\n\nThe option is available only when renaming files.")

Please, tick the checkbox to list, copy, move files in a folder by filtering files by the number of items embedded in a filename and separated by specific character(s).\n\nThe user can choose to exclude or include the selected items.\n\nThus, for instance, given the file The Chicago Tribune_17-22-1922_4_3__Ben Treppard, and the options Separator character(s) __, Number of characters 1, and Exclude would result in th filename The Chicago Tribune_17-22-1922_4_3 items embedding the directory name in the renamed filename (e.g., The Boston Globe_19-191919 found in the folder John Willis will be remamed as The Boston Globe_19-19-1919__John Willis if __ is selected as the separator character(s).\n\nThe option is available only when listing, copying, or moving files.")

The 'By number of embedded character(s)' checkbox is available only when listing files in a folder.\n\nWhen available, tick the checkbox to provide a list of files with a count of characters embedded in the filename (e.g., the character _ counted).\n\nOnce ticked, you must enter appropriate character value(s) (e.g. _).")

The 'Filename embeds date' checkbox is available only when listing files in a folder.\n\nWhen available, tick the checkbox if filenames contain a date (e.g., The New York Time_2-18-1872). Once the checkbox is ticked, date options will become available. The date in the filename will then be exported, along with filename and path, to the output csv file that lists all files in a folder.")

Please, tick the checkbox to process all files found in the input directory and all its subdirectories.")

The Python 3 scripts provide several ways of handling files in a directory:\n\nLIST, RENAME, COPY, MOVE, DELETE, COUNT files in a directory (and subdirectories), by a variety of filename filters.\n\nMore specialized file managment options based on the filename are available as separate tools (e.g., Filename checker, File matcher, File classifier)\n\nAll these tools deal with the name of a file, rather than its content. A number of other tools deal with file content (e.g., File merger, File splitter, File type converter, File utf-encoding checker)."
