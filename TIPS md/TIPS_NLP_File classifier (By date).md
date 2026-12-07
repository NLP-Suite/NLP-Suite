---
title: "File classifier: by date"
---

# The file structure expected by the algorithm

The algorithm provides a simple and relatively fast way of classifying unsorted files into groups that works well under certain assumptions:

1. all filenames embed a date (e.g., The New York Times_12-01-1949_2_1);

2. some of the files are already sorted into groups and into distinct subfolders within a folder;

3. topics in each subfolder Z are temporally spaced out (i.e., the dates of the filenames in each of the _m_ Zs are unlikely to be close together);

4. _n_ unsorted files are stored in a separate directory.

In sum, files are stored in the following way:

1. a folder Y containing _m_ subfolders (Z), each subfolder containing a variable set of documents that talk about topic Z;

2. a folder X containing a list of _n_ unsorted documents each one of which needs to be placed in one of the _m_ Z subfolders.

Graphically, this is what the file structure would look like:

![](media/TIPS_NLP_File_classifier_By_date/0001-13.png)

![](media/TIPS_NLP_File_classifier_By_date/0001-14.png)

Figure 1 – Different representations of folder Y containing _m_ subfolders (Z)

But whatever naming criteria one adopts, each subfolder contains the articles that describe a specific event. Folder X, instead, holds the articles not yet filed under any event, such as these:

![](media/TIPS_NLP_File_classifier_By_date/0002-01.png)

Figure 2 – Representation of folder X with _n_ unsorted files

# The way the algorithm works

For each of the _n_ files in X we extract the embedded date (let’s refer to this as the _source date_) and we then traverse each of the _m_ subfolders Z in Y, extract the date from each of the filenames contained in each subfolder (let’s refer to this as the _target date_), and check that source and target dates fall within a user-specified range (e.g., 5 days, 7 months). Every subfolder Z with a file within that range is listed as a match in the output csv. If you answer yes when asked “Would you like to copy the SOURCE files to the TARGET subdirectories?”, the file in X is copied (not moved) into each matching subfolder.

_Computing-intensive solution_ (the GUI option “By NER values”; see [File classifier: by named entities](<TIPS_NLP_File classifier (By NER).pdf>)). The solution is similar to the “Find the intruder” tool based on social actors list combined with NER values for Location, Date, Person, Organization obtained using the NLP package you selected in the NLP Suite setup (Stanford CoreNLP, Stanza, or spaCy). From the documents in each of the _m_ subfolders Z we construct a summary index of group values (based on social actors and NER values). For each of the _n_ documents in folder X, we construct a similar index based on social actors and NER values and then compare this value with the index of each Z subfolder to see if the currently processed document in X belongs to group Z.
