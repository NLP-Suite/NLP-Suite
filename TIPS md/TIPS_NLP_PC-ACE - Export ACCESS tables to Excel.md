---
title: "PC-ACE - Export ACCESS tables to Excel"
---

# Export PC-ACE ACCESS Tables to Excel

## PC-ACE relational database

PC-ACE (Program for Computer-Assisted Coding of Events) was developed by Roberto Franzosi (see References at the end) to carry out “quantitative narrative analysis,” i.e., the analysis of narrative data in quantitative ways, exploiting the invariant structure of narrative best captured by the 5Ws + H (who, what, when, where, why, and how), already known in ancient rhetoric.

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0001-05.png)

PC-ACE is built on Microsoft Access as a relational database. In fact, it includes two different databases: data and userlog.

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0002-00.png)

The _data_ database is composed of several tables, related to one another (see chart below):

1. 6 setup tables that allow the user to set up the structure and names of the objects to be used in a specific study, e.g., event, semantic triplet, individual actor;

2. 18 data tables where the information taken from document sources (e.g., newspapers) is stored;

3. 4 utility tables that store various types of information necessary for the database to run.

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0002-05.png)

The _userlog_ database is composed of 2 tables.

## Exporting the tables: How to do it?

## _Data database_

Click on data.mdb database to open it.

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0003-00.png)

Click on Open holding the Shift key down. When prompted for the **data database password** enter **pcacenarrativedataba**

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0003-02.png)

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0004-00.png)

Select the table to be exported (e.g., data:Complex) and select the Excel option for export. **You will need to repeat this operation for every table in the data database.**

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0004-02.png)

Click OK to save the export to the Excel file.

If you open the Excel file for the data:Complex table it will look something like this (with your data, instead of Franzosi’s Georgia lynching project data).

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0005-00.png)

**You will need to export to Excel all 18 data tables and 6 setup tables. Of the 4 utility tables you will need to export the utility:Security table.** Save all the exported files in one folder, keeping the names Access proposes (data:Complex becomes data_Complex.xlsx), and select that folder as the INPUT directory in the NLP Suite’s PC-ACE data analysis GUI.

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0005-02.png)

## _Userlog database_

To open the _Userlog_ database, repeat the same operations as for the data database. The Userlog database password is **pcaceuserlogbackend**.

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0005-05.png)

The UserLog database contains 2 tables. The utility:UserLog table stores information on login/logout time for each database user with the types of objects and operations performed.

![](media/TIPS_NLP_PC_ACE_Export_ACCESS_tables_to_Excel/0006-00.png)

## Why bother converting? Three good reasons…

There are three reasons for converting the PC-ACE data to Excel files the NLP Suite can read.

1. PC-ACE is based on a database developed in Microsoft Access. As a result PC-ACE cannot run in a Mac OS environment. The data stored in a PC-ACE database cannot be analyzed in a Mac OS environment. **If you are a Mac user and have a PC-ACE database to analyze, you would not be able to do it.**

2. PC-ACE has not been supported by Franzosi for some years.

3. Most importantly, **once the PC-ACE database tables are converted to Pandas dataframes in the NLP Suite, a large set of data analysis and data visualization tools available in the NLP Suite can be used**.

## References

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.
