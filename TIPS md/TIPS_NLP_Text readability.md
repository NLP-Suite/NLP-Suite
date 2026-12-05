---
title: "Text readability"
---

# Text Readability

## Readability: Definition

Readability is a measure of how easy a text is to read, based on complexity, familiarity, legibility, typography. Readability formulas usually consider factors such as sentence length, syllable density, word familiarity.

## textstat Python library

The readability scores of the NLP Suite are based on the textstat Python library ([pypi.org/project/textstat](https://pypi.org/project/textstat/#files)).

**The NLP Suite implementation of textstat provides separate readability scores for an entire document and for each sentence in the document.**

## Readability formulas

textstat provides 8 different measures of readability, based on different formulas: Flesch Reading Ease formula, Flesch-Kincaid Grade Level, Fog Scale (Gunning FOG Formula), SMOG (Simple Measure of Gobbledygook), Automated Readability Index, Coleman-Liau Index, Linsear Write Formula, Dale-Chall Readability Score. In addition, the algorithm provides an overall readability consensus score based on all these formulas.

These different measures of readability map on the U.S. grade level (1 through 12 – 12 being the last year of high school); they refer to the level of education, in number of years, needed to comprehend a text. Thus,

a 12 readability score requires HIGHSCHOOL education;

a 16 readability score requires COLLEGE education;

an 18 readability score requires MASTER education;

a 24 readability score requires DOCTORAL education;

a readability score above 24 requires POSTDOC education.

**Coleman-Liau** Index, **Linsear Write** Formula, **Flesch-Kincaid** Grade, **SMOG** index, **Fog Scale** (**Gunning FOG** Formula) are grade formula in that a score of 9.3 means that a ninth grader would be able to read the document. **Automated Readability Index** (ARI) outputs a number that approximates the grade level needed to comprehend the text; for example, if the ARI is 6.5, then the grade level to comprehend the text is 6th to 7th grade.

The **Flesch Reading Ease** formula has the following range of values (the maximum score is 121.22; there is no limit on how low the score can be, with a negative score being valid):

- 90–100: fourth grade
- 50–60: high school
- 0–30: college

The **Dale-Chall** index uses a list of the 3,000 most common English words (the New Dale-Chall formula), so it differs from the other tests:

- 4.9 or lower: easily understood by an average 4th-grade student or lower
- 5.0–5.9: an average 5th- or 6th-grade student
- 6.0–6.9: an average 7th- or 8th-grade student
- 7.0–7.9: an average 9th- or 10th-grade student
- 8.0–8.9: an average 11th- or 12th-grade student
- 9.0–9.9: an average 13th- to 15th-grade (college) student

## The formulas

The standard formulas, as textstat computes them (textstat decides what counts as a word, a sentence and a syllable, which can move a score):

- **Flesch Reading Ease** (Flesch 1948): 206.835 − 1.015 × (words / sentences) − 84.6 × (syllables / words). Higher is easier.
- **Flesch-Kincaid Grade Level** (Kincaid et al. 1975): 0.39 × (words / sentences) + 11.8 × (syllables / words) − 15.59.
- **Gunning Fog** (Gunning 1952): 0.4 × [(words / sentences) + 100 × (words of three or more syllables / words)].
- **Coleman-Liau** (Coleman and Liau 1975): 0.0588 × L − 0.296 × S − 15.8, where L is the average number of letters per 100 words and S the average number of sentences per 100 words.
- **Automated Readability Index** (Senter and Smith 1967): 4.71 × (characters / words) + 0.5 × (words / sentences) − 21.43.

Coleman-Liau and the Automated Readability Index count characters, not syllables. For the others, textstat counts syllables from a pronunciation dictionary (CMUdict) and, for words not in it (names, abbreviations, words in other languages), from hyphenation rules, which can miscount.

## Why scores can be extreme

These formulas were calibrated between the 1940s and the 1970s on ordinary English prose (newspapers, textbooks, government documents), and the NLP Suite reports what they give, without capping them:

- **Negative grade levels.** Very short, simple sentences give a grade below zero: “Stop. Go. Run.” has a Flesch-Kincaid grade of −2.6. A negative grade means “easier than first grade,” not an error.
- **Negative Reading Ease.** Long sentences full of long words (academic, legal or scientific writing) push Flesch Reading Ease below zero.
- **Very high Fog scores.** Gunning Fog counts every word of three or more syllables as hard, so technical vocabulary (“electromagnetic,” “photosynthesis”) gives scores above 20 even in clear prose.
- **Sentence scores.** A single sentence is a very small sample; expect a wider spread in the sentence-by-sentence csv than in the document scores.

## Comparing documents

Readability scores are most useful for comparing documents within a corpus, not as absolute judgments. If document A has a Flesch-Kincaid grade of 12 and document B a grade of 8, B is simpler, even if neither number is a reader’s true grade. Across a corpus, look at the range of scores, the trend when the documents are in chronological order, and the documents far from the others, which are worth reading closely.

## Input

The NLP Suite text readability algorithm can process a single txt file or all the txt files in a directory.

## Output

The script produces three types of output:

1. A txt file with the results for an entire document

2. A csv file with sentence by sentence results

3. A set of charts (Excel or Plotly, as selected in the GUI)

## _Example of csv file results_

| Sentence ID | Sentence | Flesch Reading Ease | Flesch-Kincaid | Fog | SMOG | Consensus |
|---|---|---|---|---|---|---|
| 1 | Miracles thicker than fog on flight No 10607. | 82.4 | 3.8 | 8.2 | 8.8 | 3rd and 4th grade |
| 2 | It was the day after Christmas. | 87.9 | 2.5 | 2.4 | 3.1 | 1st and 2nd grade |
| 3 | As I was wheeled backward through the glaring hospital … | 42.7 | 18.5 | 19.8 | 15.9 | 9th and 10th grade |
| 4 | The miracles that had come just after Christmas so … | 72.6 | 5.9 | 8.0 | 8.8 | 5th and 6th grade |
| 5 | The anesthetist had warned me that the operating room … | 67.8 | 6.8 | 11.5 | 11.2 | 6th and 7th grade |
| 6 | He came to introduce himself to me in the little … | 70.1 | 7.7 | 11.5 | 11.2 | 6th and 7th grade |
| 7 | My wife, Kathleen, held my hand and tried to look calm. | 103.4 | 1.6 | 4.4 | 3.1 | 3rd and 4th grade |

The first sentences of Murphy - Miracles thicker than fog.txt, with some of the columns (the csv file also has the Automated Readability, Coleman-Liau, Linsear Write and Dale-Chall scores, the grade level, and the Document ID and Document).

## _Example of txt file results_

```
Syllable count 1029
Lexicon count 936
Sentence count 34
Flesch Reading Ease formula 85.86
Flesch-Kincaid Grade Level 8.1
Fog Scale (Gunning FOG Formula) 11.0
SMOG (Simple Measure of Gobbledygook) Index 6.1
Automated Readability Index 11.1
Coleman-Liau Index 4.48
Linsear Write Formula 9.0
Dale-Chall Readability Score 1.6
```

Readability Consensus Level based upon all the above tests: 8th and 9th grade.

## _Example of Excel charts_

The script produces three charts, in Excel or Plotly as selected in the GUI:

1. A line chart by sentence index for the main readability formulas;

2. A line chart by sentence index for the readability consensus score;

3. A bar chart with the frequency distribution of sentences by their readability consensus grade.

![](media/TIPS_NLP_Text_readability/0003-00.png)

![](media/TIPS_NLP_Text_readability/0003-01.png)

![](media/TIPS_NLP_Text_readability/0004-00.png)

## References

Coleman, Meri, and T. L. Liau. 1975. “A Computer Readability Formula Designed for Machine Scoring.” _Journal of Applied Psychology_ 60 (2): 283–84.

Flesch, Rudolf. 1948. “A New Readability Yardstick.” _Journal of Applied Psychology_ 32 (3): 221–33.

Gunning, Robert. 1952. _The Technique of Clear Writing_. New York: McGraw-Hill.

Kincaid, J. Peter, Robert P. Fishburne, Richard L. Rogers, and Brad S. Chissom. 1975. _Derivation of New Readability Formulas for Navy Enlisted Personnel_. Research Branch Report 8-75. Millington, TN: Naval Technical Training Command.

Senter, R. J., and E. A. Smith. 1967. _Automated Readability Index_. AMRL-TR-66-220. Wright-Patterson Air Force Base, OH: Aerospace Medical Research Laboratories.
