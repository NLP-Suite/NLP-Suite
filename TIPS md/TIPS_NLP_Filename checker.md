---
title: "File name checker"
---

# Filename Well-formedness Checker

## Why bother? Is this much ado about nothing?

Why would you want a filename checker? A filename is a filename. What’s there to check? True. Unless… Your filename contains certain expected information. Take this filename, for instance: TIPS_NLP_Filename checker.pdf. The filename contains three pieces of data, separated by the special character _. The first item, TIPS, indicates that the file is a Help file for a computer project called NLP. The third item gives us a clue about the actual content of the file: It is about checking filenames.

Nearly all scripts (through their GUIs) in the NLP Suite allow users to open specific TIPS files to familiarize themselves with a topic. But… Any error in the TIPS filename and the function that opens and displays a TIPS file in the NLP Suite would fail.

## Metadata embedded in filename

### What’s metadata?

Metadata are a set of data that provides information about other data. We can cleverly embed metadata in filenames.

Which metadata you want to embed in your filename depends upon the specific project you are using files for.

If you are using newspaper articles on **protest events**, you may wish to include the newspaper name (e.g., The New York Times), the date (e.g., 12-02-1982), the page and column numbers where the article was published (e.g., 4 and 1), the event described (e.g., Black lives matter). If you are using newspaper articles on **best-selling book reviews**, you may wish to embed the reviewer name, the book’s author name, and the book’s title besides all the other information on the newspaper.

In a project on **in-depth interviews**, you may wish to embed the interviewer’s and interviewee’s names or IDs, the location of interview, the date, the topic.

In a project on **scientific journal articles**, you may wish to embed the journal’s title (perhaps, year and volume), the article’s authors, the title.

If you place each item of information embedded in the filename in a standard expected sequence (e.g., newspaper name, followed by date, followed by page number, followed by column number) and separate each item of information by special, unique characters (e.g. an underscore _), you can then extract information for processing (e.g., to answer such questions as: in which month are protest events most likely to be published? In which page? Does this type of information vary by type of newspaper? Who are the most prolific best-selling review writers? Do they vary by newspaper?).

For a data-extraction algorithm to function properly, the information must be consistently and properly embedded in the filename. For instance, the author’s name must always be the first item in the filename. The functions behind the GUI allow precisely that: check the well-formedness of the filename.

## Checking filenames in the File manager

The filename checks are options of the File manager (Data & files tools). Tick List and one of the filters: By number of embedded items, By prefix value, By sub-string value, or Filename embeds date.

## A list of erroneous filenames

![](media/TIPS_NLP_Filename_checker/0003-01.png)

Figure 1 – List of newspaper articles with embedded metadata but… with a number of errors

Even a quick look at the files listed in Fig. 1 reveals the range of errors users can make when saving newspaper articles that embed metadata in the filename in formatted ways.

None of this is a problem if all you are going to do is to click on a file and read it. It is not even a problem if the filename is imported into a csv file, for instance, in its entirety. It does become a problem, however, if the filename is then processed to extract specific metadata information. Then, a computer algorithm will have precise expectations of where and how to find information.

The various filename check algorithms can check any of these errors automatically.

## Check filenames by number of embedded items

All filenames in Fig. 1 contain the article page number after the date (e.g., The State_05-23-1918_1.pdf), but not all of them contain the column number.

Some of the filenames in Fig. 1 include the column number (e.g., Atlanta Constitution_05-24-1918_2_1.pdf, Cordele Dispatch_05_23_1918_1_1.pdf), others do not (e.g., Chicago Defender_06-01-1918_9.pdf, Keowee Courier_05-29-1918_2.pdf).

The function behind the option “By number of embedded items” would allow us to list all the files that do not have a specified number of embedded items separated by specific character(s).

## Check a filename item against a dictionary value

Some of the filenames have newspaper names that are not 100% correct (e.g., Atlanta Constitution strictly speaking should be The Atlanta Constitution).

Given a csv dictionary file with a list of newspapers with their correct names, one could check filenames by the correspondence between an item in the filename and the value in the dictionary file. We need to pass several things to the algorithm that will check the data: 1. the csv dictionary file we want to use; 2. the character separator used to separate items in the filename (e.g., in New York Times_9-22-1918_4_3 the separator would be _); 3. the position in the filename of the item to be checked, for instance, position 1 for New York Times_9-22-1918_4_3 if you want to check New York Times.

Similarly, if you were checking filenames of literary fiction writers, you would need a dictionary with authors’ names.

The NLP Suite does not offer this check at present.

## Check filenames by prefix or sub-string value

If all your files **must** start with the prefix TIPS_NLP_, the File manager’s List option with By prefix value can list them, and By sub-string value finds a string anywhere in the filename.

## Check filenames by date value

Fig. 1 shows that some dates embedded in the filenames are formatted incorrectly (e.g., Cordele Dispatch_05_23_1918_1_1.pdf) where date items are separated by _ instead of -; and in other cases, the month, or day, or year are missing (e.g., The Quitman Free Press_05-1918_1_2.pdf). In the File manager, tick Filename embeds date and set the Date format, Date character separator and Date position.

## INPUT

In INPUT the scripts take a set of files in a directory (and subdirectories). No point in checking a single file. You can do that without an algorithm.

## OUTPUT

In OUTPUT the File manager’s List option writes a csv file (List_files_ followed by the input folder’s name) with one row per file listed: File_Name, Path_To_File, File_Name_With_Path and File_Type, plus a column for each filter used (e.g., Embedded items count, Date).
