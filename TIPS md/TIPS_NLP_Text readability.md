---
title: "Text readability"
---

# Text Readability

## Readability: Definition

Readability is a measure of how easy a text is to read, based on complexity, familiarity, legibility, typography. Readability formulas usually consider factors such as sentence length, syllable density, word familiarity.

## textstat Python library

The readability scores of the NLP Suite are based on the textstat Python library (https://pypi.org/project/textstat/#files).

**The NLP Suite implementation of textstat provides separate readability scores for an entire document and for each sentence in the document.**

## Readability formulas

textstat provides 8 different measures of readability, based on different formula: Flesch Reading Ease formula, FleschKincaid Grade Level, Fog Scale (Gunning FOG Formula), SMOG (Simple Measure of Gobbledygook), Automated Readability Index, Coleman-Liau Index, Linsear Write Formula, Dale-Chall Readability Score. In addition, the algorithm provides an overall readability consensus score based on all these formulas.

These different measures of readability map on the U.S grade level (1 through 12 – 12 being the last year of high school); they refer to the level of education, in number of years, needed to comprehend a text. Thus,

a 12 readability score requires HIGHSCHOOL education;

a 16 readability score requires COLLEGE education;

a 18 readability score requires MASTER education;

a 24 readability score requires DOCTORAL education;

>24 readability score requires POSTDOC education.

**Coleman-Liau** Index, **Linsear Write** Formula, **Flesch-Kincaid** Grade, **SMOG** index, **Fog Scale** ( **Gunning FOG** Formula) are grade formula in that a score of 9.3 means that a ninth grader would be able to read the document. **Automated Readability Index** (ARI) outputs a number that approximates the grade level needed to comprehend the text; for example, if the ARI is 6.5, then the grade level to comprehend the text is 6th to 7th grade.

The **Flesch Reading Ease** formula has the following range of values (the maximum score is 121.22; there is no limit on how low the score can be, with a negative score being valid):

0-30 College

50-60 High School 90-100 Fourth Grade

The **Dale-Chall** index has the following range of values (different from other tests, since it uses a lookup table of the

most commonly used 3000 English words and returns the grade level using the New Dale-Chall Formula):

4.9 or lower    easily understood by an average 4th-grade student or lower

5.0–5.9 easily understood by an average 5th or 6th-grade student 6.0–6.9 easily understood by an average 7th or 8th-grade student 7.0–7.9 easily understood by an average 9th or 10th-grade student 8.0–8.9 easily understood by an average 11th or 12th-grade student 9.0–9.9 easily understood by an average 13th to 15th-grade (college) student

## Input

The NLP Suite text readability algorithm can process a single txt file or all the txt files in a directory.

## Output

The script produces two types of output:

1. A txt file with the results for an entire document

2. A csv file with sentence by sentence results

3. A set of Excel charts

## _Example of csv file results_

![](media/TIPS_NLP_Text_readability/0002-11.png)

## _Example of txt file results_

RESULTS ----------------------------------------------------------------------------------------------------------

Syllable count 1029 Lexicon count 936 Sentence count 34

Flesch Reading Ease formula 85.86 Flesch-Kincaid Grade Level 8.1 Fog Scale (Gunning FOG Formula) 11.0 SMOG (Simple Measure of Gobbledygook) Index 6.1 Automated Readability Index 11.1 Coleman-Liau Index 4.48 Linsear Write Formula 9.0 Dale-Chall Readability Score 1.6

Readability Consensus Level based upon all the above tests: 8th and 9th grade.

## _Example of Excel charts_

The script produces three types of Excel charts with hover-over capability:

1. An Excel line chart by sentence index for the main readability formulas;

2. An Excel line chart by sentence index for the readability consensus score;

3. A bar chart with the frequency distribution of sentences by their readability consensus grade.

![](media/TIPS_NLP_Text_readability/0003-00.png)

![](media/TIPS_NLP_Text_readability/0003-01.png)

![](media/TIPS_NLP_Text_readability/0004-00.png)
