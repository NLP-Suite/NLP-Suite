---
title: "Gender annotator (CoreNLP)"
---

# Gender Annotator

## Two approaches to gender annotation

The NLP Suite takes two different approaches to annotating the gender of proper names mentioned in a text. Thus, if “John” is mentioned, is “John” a male or female first name? One approach is based on the gender annotator of Stanford CoreNLP. The other uses different databases where first names are tagged as male or female first names.

## How is this different from _Gender Guesser_?

_Gender Guesser_ is an online tool ([hackerfactor.com/GenderGuesser.php](http://www.hackerfactor.com/GenderGuesser.php)) that aims at identifying the gender of the author of a text (see Argamon et al. 2003). The tools described here aim at identifying the gender of an individual mentioned in a text by its proper name (e.g., John as a male name and Alice as a female name).

## Stanford CoreNLP gender annotator

The algorithm uses the Stanford CoreNLP gender annotator, part of the Stanford CoreNLP toolkit (Manning et al. 2014).

CoreNLP relies on its own name list file, `tmp-stanford-models-expanded/edu/stanford/nlp/models/gender/first_name_map_small`, contained in the models jar of your Stanford CoreNLP download (`stanford-corenlp-<version>-models.jar`, e.g., `stanford-corenlp-4.5.6-models.jar`). This file can be extracted for editing. You can extract the default gender file from that jar in this manner:

- mkdir tmp-stanford-models-expanded

- `cp /path/of/stanford-corenlp-<version>-models.jar tmp-stanford-models-expanded`

- cd tmp-stanford-models-expanded

- `jar xf stanford-corenlp-<version>-models.jar`

- there should now be tmp-stanford-models-expanded/edu

You can also make your own custom gender file. The file should be in this format: JOHN\MALE

With one NAME\GENDER entry per line.

## Dictionary-based approaches

The lib/namesGender subdirectory of the NLP Suite comes with four csv files (Census.csv, CMU.csv, NLTK.csv and SS_yearOfBirth.csv) that contain people’s first names (e.g., John) with their gender (e.g., male). Some of these files provide probabilistic measures about the gender attribution of a name (i.e., how likely is John to be male name? How about Jamie?).

For more name lists not explicitly used here (e.g., African American names), see [mbejda.github.io](http://mbejda.github.io/)

## _US Census names_

The 1990 United States Census provided data on the distribution of first names in America, with statistics about the likelihood of a first name being male or female.

[census.gov/…/1990\_census\_namefiles.html](https://www.census.gov/topics/population/genealogy/data/1990_census/1990_census_namefiles.html)

The 1990 census distributed three files: dist.female.first, dist.male.first, and dist.all.last for last names.

For every name listed, the files provide four items of data:

A “Name” Frequency in percent Cumulative Frequency in percent Rank

For example, in the file (dist.all.last) one entry appears as:

MOORE 0.312  5.312 9

What do these values mean? Let’s unpack the information: the last name MOORE (Name) is possessed by 0.312 percent of our population sample (Frequency in percent);

5.312 percent of the sample population is covered by MOORE and the other 8 names occurring more frequently than MOORE (Cumulative Frequency in percent); the last name MOORE ranks 9th in terms of frequency (Rank).

For a methodological explanation of the US Census gender files, see [www2.census.gov/…/nam\_meth.txt](https://www2.census.gov/topics/genealogy/1990surnames/nam_meth.txt?#)

## _US Social Security_

The United States Social Security provides three different files with thousands of first names classified as F (Female), M (Male) and the frequency of occurrences of the name. The SS Readme file states: “Each file is sorted first on sex and then on number of occurrences in descending order. When there is a tie on the number of occurrences, names are listed in alphabetical order. This sorting makes it easy to determine a name’s rank. The first record for each sex has rank 1, the second record for each sex has rank 2, and so forth. To safeguard privacy, we restrict our list of names to those with at least 5 occurrences.”

[ssa.gov/oact/babynames/limits.html](https://www.ssa.gov/oact/babynames/limits.html)

In the SS database, names are classified by year (year of birth, yob) giving users the ability to identify the popularity of certain names over time.

![](media/TIPS_NLP_Stanford_CoreNLP_gender_annotator/0003-04.png)

The NLP Suite’s copy (lib/namesGender/SS_yearOfBirth.csv) covers the years of birth 1880 to 2021. To bring it up to date, download the latest files from the SSA and use “Generate new US Social Security files” in the gender annotator GUI.

## _Carnegie Mellon_

Mark Kantrowitz, at Carnegie Mellon, developed a list of first names by gender ([www-cgi.cs.cmu.edu/…/0.html](http://www-cgi.cs.cmu.edu/Groups/AI/util/areas/nlp/corpora/names/0.html)): 4987 female names and 2940 male names.

## _Proper noun first names_

The algorithm runs the NER (named entity recognition) of the NLP package selected in the setup (Stanford CoreNLP, Stanza or spaCy) and looks up only the words it tags **PERSON**, where they occur. Within each person’s name, the first word found in the selected list is taken as the first name: “Mr. Steve Jones” gives Steve. That word is coloured red when the list gives it as female and blue when it gives it as male.

Words that are not tagged PERSON are never coloured, even when they are in a list. This matters because the lists hold everyday words: “In”, “My” and “May” are women’s names in the Census list, “Will” a man’s name in Carnegie Mellon’s. “Will” is coloured in “Will came home” and not in “it will rain”.

A name listed under both genders takes the gender with the larger frequency in the list (the Census percentages, the Social Security counts, the number of entries for Carnegie Mellon and NLTK). A name with equal frequency under both genders is not coloured.

## _Personal pronouns_

Personal pronouns (“he”, “she” and so on) are not coloured, even when NER tags them PERSON (Stanford CoreNLP does).

## INPUT

The algorithm can either process a single file or all the txt files in a directory.

## OUTPUT

- an html file with the text of every input file, the first names coloured by gender;
- a csv file listing each first name coloured, its gender and the document it is in;
- charts of how many first names of each gender were found and how often each name occurs.

With “Process names via US SS”, the output is a table and a chart of each name’s female and male frequencies by year of birth or by state (“State & Year of birth” gives the table only).

Because NER runs first, the dictionary option takes longer than a plain word lookup.

## References

- Argamon, Shlomo, Moshe Koppel, Jonathan Fine, and Anat Rachel Shimoni. 2003. “Gender, Genre, and Writing Style in Formal Written Texts.” _Text_, Vol. 23, No. 3, pp. 321–346.

- Manning, Christopher D., Mihai Surdeanu, John Bauer, Jenny Finkel, Steven J. Bethard, David McClosky. 2014. “The Stanford CoreNLP Natural Language Processing Toolkit.” _Proceedings of the 52nd Annual Meeting of the Association for Computational Linguistics: System Demonstrations_, pp. 55–60.
