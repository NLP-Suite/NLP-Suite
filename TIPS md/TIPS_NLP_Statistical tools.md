---
title: "Statistics tools"
---

# Text Statistics Tool

The NLP Suite computes statistics through two dedicated GUIs — Statistics (txt files) for raw corpora and Statistics (csv files) for tabular data (including the csv tables produced by other NLP Suite tools) — plus association statistics for n-grams and collocations. All options produce csv output and charts.

## Statistics on text corpora — “Compute corpus statistics”

- Frequencies of sentences, words, syllables, and top-20 words — basic corpus counts and the 20 most frequent words.

- Sentence length — distribution of words per sentence.

- Line length — distribution of words per line (useful for verse, transcripts, structured text).

- TF-IDF (most distinctive words per document) — term frequency–inverse document frequency: surfaces the words that most characterize each document relative to the rest of the corpus (common words are down-weighted).

- **_Lexical diversity_** — how varied the vocabulary is:

   - TTR (Type-Token Ratio) — types ÷ tokens; simple but sensitive to text length.

   - MTLD (Measure of Textual Lexical Diversity) — length-robust alternative to TTR.

   - vocd-D — diversity estimated by curve-fitting; also length-robust.

- **_Readability scores_** — how hard the text is to read:

   - Flesch Reading Ease — higher = easier.

   - Gunning Fog — approximate years of schooling needed.

   - Coleman-Liau — grade level from characters (not syllables).

- **_Word frequency distribution (Zipf’s Law)_** — tests whether word frequencies follow the expected rank–frequency (Zipfian) pattern.

Text options: _Lemmatize words_ (count lemmas rather than surface forms); _Exclude stopwords & punctuation_.

Also: _Compute corpus statistics by POS (Part-of-Speech) tag value_ — the above, broken down per POS category.

## Statistics on csv / tabular data

- **_Compute statistics on all csv-file fields (numeric fields only)_**: Mean, Median, Mode, Sum, Minimum, Maximum, Count, Standard deviation, Variance — with an optional Group-by field (e.g. mean value per country/year).

- **_Compute frequencies of csv-file field(s)_**: value counts for one or more columns.

- **_Hypothesis tests_** (non-parametric — they do not assume a normal distribution):

   - Group comparison — pick a numeric _value_ column and a _group_ column. The Suite chooses automatically:

      - Mann-Whitney U test for two groups (effect size: Cliff’s delta).

      - Kruskal-Wallis H test for three or more groups (effect size: epsilon-squared), with Dunn’s post-hoc pairwise comparisons (Bonferroni-corrected) to show _which_ groups differ.

   - **_Log-likelihood (corpus comparison / keyness) — Dunning’s G-test_**: identifies words statistically over- or under-represented in one corpus versus another. Requires a _word_ column plus either two _frequency_ columns or a _corpus-ID_ column.

   - **Chi-square test of independence** — tests whether two categorical columns are associated (pick two category columns); reports the Chi-square statistic, p-value, Cramér’s V effect size and standardized residuals.

   - **Correlation (Spearman / Kendall)** — tests monotonic association between two numeric columns; reports the coefficient, p-value, confidence interval and a fitted regression line.

   - **Mann-Kendall trend test** — tests for a significant increasing or decreasing trend in a numeric series over time (a date column); reports Kendall’s tau and Sen’s slope.

   - **Change-point detection (Pettitt’s test)** — finds a single abrupt shift in a time-ordered numeric series (e.g. topic prevalence or sentiment) and reports where it occurs and the mean before and after the change.

   - **Permutation test (two groups)** — a distribution-free test of the difference in means between two groups, obtained by repeatedly shuffling the group labels; reports the observed difference, p-value and Cohen’s d effect size.

   - **Inter-annotator agreement (Cohen’s / Fleiss’ kappa)** — measures how well two or more annotators or tools agree on labels (e.g. Stanza vs spaCy POS or NER tags); Cohen’s kappa for two annotators (with a confusion matrix), Fleiss’ kappa for three or more, with a Landis-Koch interpretation of the score.

   - **Cross-tabulation (contingency table)**, **Bayes factor (two groups)**, **Adjusted Rand index (clustering agreement)** and **Silhouette (cluster cohesion)** are also in the menu; the * entry runs both Mann-Whitney/Kruskal-Wallis and Log-likelihood.

## Collocation / co-occurrence association statistics (N-grams & Co-occurrences)

For each candidate word pair, the strength of association is measured by:

- **_PMI (Pointwise Mutual Information)_** — how much more often the pair co-occurs than chance; favors rarer, tightly-bound pairs.

- **_Log-Likelihood_** — significance of the association; robust for low frequencies.

- **_Chi-Squared_** — significance via observed vs expected co-occurrence.

- **_T-Score_** — confidence in the association; favors more frequent pairs.

- **_Dice Coefficient_** — overlap-based association, independent of corpus size.

## Input and output

The text options take a txt file or a folder of txt files; the csv options take a csv file (including the csv tables written by other NLP Suite tools). Every option writes csv files and charts to the output folder.

To count words or n-grams by date (by year, quarter, month or group of years, using the date embedded in the filename), use the N-grams VIEWER; see [N-gram and co-occurrence viewer](<TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf>).
