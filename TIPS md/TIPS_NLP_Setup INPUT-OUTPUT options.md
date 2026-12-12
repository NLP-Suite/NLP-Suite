---
title: "Setting up INPUT and OUTPUT"
---

Every tool reads an INPUT and writes to an OUTPUT folder. The INPUT is usually your corpus: one txt file, or a folder of them. Some tools read something else: a csv file (charts, maps from a list of places), a CoNLL table (the CoNLL table analyzer), pdf files (the pdf converter). The OUTPUT folder receives what the tools write: csv files, charts, maps, html and txt files.

# One setup for every tool

You will run most tools on the same corpus, so you set it up once. In the NLP Suite menu, click **Set up** beside **Input & output**, and in the window that opens:

- **Select INPUT txt file**, for one document, or **Select INPUT files directory**, for a folder of them. They exclude each other: choosing one clears the other.
- **Select OUTPUT files directory**, for where the results go.
- If your file names hold a date (*The New York Times_12-01-1992.txt*), tick **Filename embeds date** and give its **Date format** and **Date item position**, so that tools can chart results over time (see [Dates embedded in file names](<TIPS_NLP_Date embedded in filename.pdf>)). **Filename embeds multiple items** describes names with several parts (newspaper, date, page) and their **Separator**.

![](media/TIPS_NLP_Setup_INPUT-OUTPUT_options/setup-window-1.6.58.png)

Click **Save** to keep the choices, in `config/NLP_default_IO_config.csv`, and close the window; it is red while there is something to save. **Close** asks first if there are changes you have not saved. Every tool then opens on them, shown at the top of its window. Until there is an INPUT and an OUTPUT, a tool's **RUN** stays greyed.

# A different INPUT for one tool

At the top of every tool, a menu shows **Default I/O configuration**. To give that tool its own INPUT, for instance a csv file for the maps, or a sample file to test on, choose **Select any I/O csv config file** in the menu: pick a configuration saved earlier, or cancel to make a new one with **Setup INPUT/OUTPUT configuration**. When you close the setup window, the NLP Suite asks whether to save your choices as the default or in the tool's own configuration, which the tool opens on next time; the other tools keep the default. Choose **Default I/O configuration** again to go back.

![](media/TIPS_NLP_Setup_INPUT-OUTPUT_options/io-row-1.6.58.png)

The tool's own window offers the INPUT it accepts: **Select INPUT csv file**, **Select INPUT CoNLL table**, **Select INPUT file (txt, csv)** and so on.

# A quick test

**Paste text…**, beside the INPUT at the top of a tool, takes a few sentences typed or pasted, saves them as `_test_text.txt` in the OUTPUT folder, and makes that the INPUT: a quick way to see what a tool does before running it on a corpus.
