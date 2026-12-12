---
title: "csv files: problems and solutions"
---

# csv (Comma Separated Value) Files

## What is a csv file?

A csv file is a plain text formatted file in which values are separated by commas (Comma Separated Values or csv).

## How can I open a csv file?

As a plain text file, you can open a csv file with any text editor (e.g., Notepad, Notepad++, TextEdit, VScode). But… the opened file will look a little messy, quite unreadable with the information in the various (comma separated) fields all bunched together.

The CoNLL table of a sample newspaper article will look like this when opened in a text editor such as Notepad++ (the first lines):

```
ID,Form,Lemma,POS,NER,Head,DepRel,Deps,Clause Tag,Record ID,Sentence ID,Document ID,Document,Date,Multi-Word Expression
1,Picture,picture,VB,O,0,ROOT,0:ROOT,,1,1,1,"=hyperlink(""C:/Users/you/NLP-Suite/lib/sampleData/newspaperArticles/A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt"")",02-13-2015,
2,a,a,DT,O,7,det,7:det,,2,1,1,"=hyperlink(""C:/Users/you/NLP-Suite/lib/sampleData/newspaperArticles/A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt"")",02-13-2015,
3,middle,middle,NN,IDEOLOGY,5,compound,5:compound,,3,1,1,"=hyperlink(""C:/Users/you/NLP-Suite/lib/sampleData/newspaperArticles/A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt"")",02-13-2015,middle - class
4,-,-,HYPH,IDEOLOGY,5,punct,5:punct,,4,1,1,"=hyperlink(""C:/Users/you/NLP-Suite/lib/sampleData/newspaperArticles/A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt"")",02-13-2015,
5,class,class,NN,IDEOLOGY,7,compound,7:compound,,5,1,1,"=hyperlink(""C:/Users/you/NLP-Suite/lib/sampleData/newspaperArticles/A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt"")",02-13-2015,
```

The same file opened in Excel is far more readable.

| ID | Form | Lemma | POS | NER | Head | DepRel | Record ID | Sentence ID | Document ID | Document |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Picture | picture | VB | O | 0 | ROOT | 1 | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| 2 | a | a | DT | O | 7 | det | 2 | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| 3 | middle | middle | NN | IDEOLOGY | 5 | compound | 3 | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| 4 | - | - | HYPH | IDEOLOGY | 5 | punct | 4 | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| 5 | class | class | NN | IDEOLOGY | 7 | compound | 5 | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |

## Opening a csv file in Excel (recommended) or Numbers

### Windows

1. Right-click a csv file and choose Open with > Choose another app.
2. Select Excel, tick Always use this app to open .csv files, and click OK.

### Mac

1. Right-click a csv file and choose Get Info.
2. Click Open with if the section is not already expanded.
3. Choose Microsoft Excel from the dropdown menu.
4. Click Change All…, then Continue when the Finder asks if you are sure.

## What is the difference between a csv file and an Excel file?

The difference between csv and Excel (XLSX) file formats is that csv is a plain text format in which values are separated by commas (Comma Separated Values), while XLSX is an Excel workbook format which holds information about all the worksheets in a file, including both content and formatting.

## Hyperlinks: What are they?

A hyperlink is a word, phrase, or image that you can click on to jump to a new document or a new section within the current document, or to a webpage for that matter. Hyperlinks are found in nearly all Web pages, allowing users to click their way from page to page.

![](media/TIPS_NLP_csv_files_Problems_solutions/0003-00.png)

In a csv file opened in Excel, when you select a cell with a hyperlinked item, first, the hyperlink will be displayed on top with the value =HYPERLINK… If you click on cell A1, the hyperlink will open the Google page.

## Hyperlinks blocked in Mac Numbers: Why?

The default spreadsheet used in Mac is Numbers. But… Mac blocks hyperlinks. If the hyperlink looks like a red warning triangle… You have opened the csv file with Mac Numbers and hyperlinks have been blocked.

![](media/TIPS_NLP_csv_files_Problems_solutions/0003-04.png)

**_You should really use Excel to open the NLP Suite csv files_**

Many NLP Suite csv output files contain hyperlinks to the documents processed and their location on your computer. In Excel, by clicking on them, you will be able to read the file immediately for accuracy of results, saving you much grief. You would be prevented from doing this in Mac Numbers.

## Strange characters in Excel: why?

On Windows, a csv file double-clicked into Excel can show *â€œ* where the text has a curly quote (“), and similar pairs for other accented or special characters. The file is fine; Excel has read it in the wrong encoding. See [Text encoding (utf-8)](<TIPS_NLP_Text encoding (utf-8).pdf>) for why and what to do.
