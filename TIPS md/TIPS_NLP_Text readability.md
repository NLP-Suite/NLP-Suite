---
title: "Text readability"
---

Readability formulas estimate how hard a text is to read from two things a computer can count: how long its sentences are, and how long its words are (in syllables or letters, or, for Dale-Chall, how many are not on a list of familiar words). Most of them give the result as a US school grade: 8 means an eighth grader should manage the text.

# Running it

In **Sentence analysis (all options)**, choose a txt file or a folder of them and tick **Sentence/text readability (textstat)**. The scores come from the textstat library: eight formulas, for each document and for each sentence, and textstat's consensus grade across them.

**Statistics: sentences, words, lines** also has a readability option (five formulas, document by document, with grades capped between 0 and 30; see [Corpus statistics](<TIPS_NLP_Statistical tools.pdf>)). It counts words and syllables its own way, so its numbers differ a little from these. Use one or the other throughout a project.

# The formulas

| Formula | Counts | Scale |
|---|---|---|
| **Flesch Reading Ease** (Flesch 1948) | words per sentence, syllables per word | 0–100 and beyond: higher is easier; 60–70 is plain English, below 30 academic prose |
| **Flesch-Kincaid Grade Level** (Kincaid et al. 1975) | the same, as a grade | US grade |
| **Gunning Fog** (Gunning 1952) | words per sentence, share of words of three or more syllables | US grade |
| **SMOG** (McLaughlin 1969) | words of three or more syllables per 30 sentences | US grade |
| **Automated Readability Index** (Senter and Smith 1967) | letters per word, words per sentence | US grade |
| **Coleman-Liau** (Coleman and Liau 1975) | letters and sentences per 100 words | US grade |
| **Linsear Write** | easy (one- and two-syllable) and hard words in a 100-word sample | US grade |
| **Dale-Chall** (Chall and Dale 1995) | words per sentence, share of words not on a list of 3,000 familiar words | 4.9 or below: grade 4; 5–5.9: grades 5–6; 6–6.9: grades 7–8; 7–7.9: grades 9–10; 8–8.9: grades 11–12; 9–9.9: college |

The Flesch formula, for one: 206.835 − 1.015 × (words / sentences) − 84.6 × (syllables / words). Coleman-Liau and the Automated Readability Index count letters; the others count syllables, which textstat takes from a pronunciation dictionary and, for words not in it (names, foreign words), guesses from hyphenation rules.

# What it writes

A folder `readability` in the output directory, with:

- a txt file with the document's scores. For Murphy's *Miracles thicker than fog* (in the sample data; rounded here):

| Measure | Score |
|---|---|
| Words, sentences, syllables | 3,360; 219; 4,525 |
| Flesch Reading Ease | 77.3 |
| Flesch-Kincaid Grade | 6.3 |
| Gunning Fog | 8.1 |
| SMOG | 8.8 |
| Automated Readability Index | 6.9 |
| Coleman-Liau | 6.9 |
| Linsear Write | 10.2 |
| Dale-Chall | 8.1 |
| Consensus | 6th and 7th grade |

- a csv file with the same scores for every sentence, the **Overall readability consensus**, the **Grade level**, and the sentence and its document:

| Sentence | Flesch Reading Ease | Flesch-Kincaid | Fog | Consensus |
|---|---|---|---|---|
| Miracles thicker than fog on flight No 10607. | 82.4 | 3.8 | 8.2 | 3rd and 4th grade |
| It was the day after Christmas. | 87.9 | 2.5 | 2.4 | 1st and 2nd grade |
| My wife, Kathleen, held my hand and tried to look calm. | 103.4 | 1.6 | 4.4 | 3rd and 4th grade |

- charts of how the sentences are spread across the scores of six of the formulas, and across the grade levels.

The formulas disagree. Murphy's story is grade 6 to 9 by most of them, and grade 11–12 by Dale-Chall, which counts *anesthetist* and *cubicle* as unfamiliar where the others see only their length.

# Reading the scores

The formulas were fitted between the 1940s and the 1970s to ordinary English prose (school texts, newspapers, Navy manuals), and they measure only the surface: Faulkner's *Dry September* scores nearly as easy as *The Three Little Pigs*. They say nothing about whether a text makes sense, how familiar its ideas are, or how it is laid out.

- **Single sentences** are a small sample: expect wide swings, and grades below zero (“Stop. Go. Run.” has a Flesch-Kincaid grade of −2.6, which means easier than first grade, not an error).
- **Technical words** push grades up: every word of three or more syllables counts as hard for Fog and SMOG, *photosynthesis* as much as an obscure one.
- **Other languages**: the formulas and the syllable counts are for English.

They are most useful for comparing documents of one corpus with each other: which are harder, whether texts got simpler over the years, which documents stand out and are worth a close reading.

# References

- Chall, Jeanne S. and Edgar Dale. 1995. *Readability Revisited: The New Dale-Chall Readability Formula*. Cambridge, MA: Brookline Books.
- Coleman, Meri and T. L. Liau. 1975. “A Computer Readability Formula Designed for Machine Scoring.” *Journal of Applied Psychology* 60 (2): 283–284.
- Flesch, Rudolf. 1948. “A New Readability Yardstick.” *Journal of Applied Psychology* 32 (3): 221–233.
- Gunning, Robert. 1952. *The Technique of Clear Writing*. New York: McGraw-Hill.
- Kincaid, J. Peter, Robert P. Fishburne, Richard L. Rogers and Brad S. Chissom. 1975. *Derivation of New Readability Formulas for Navy Enlisted Personnel*. Research Branch Report 8-75. Millington, TN: Naval Technical Training Command.
- McLaughlin, G. Harry. 1969. “SMOG Grading: A New Readability Formula.” *Journal of Reading* 12 (8): 639–646.
- Senter, R. J. and E. A. Smith. 1967. *Automated Readability Index*. AMRL-TR-66-220. Wright-Patterson Air Force Base, OH: Aerospace Medical Research Laboratories.
