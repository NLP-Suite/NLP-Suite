---
title: "Statistical measures: center, spread and shape"
---

**Compute statistics on all csv-file fields** in **Statistics for csv files**, and the other tools that summarize a column, describe its numbers three ways: where they center, how far they spread, and the shape of their distribution. Take the number of words in each sentence of a corpus as the example.

# Center

- **Mean**: the sum of the values divided by their number. A few very long sentences pull it up.
- **Median** (also the **50% quantile**): the middle value once they are sorted; half the sentences are shorter, half longer. A few very long sentences barely move it.
- **Mode**: the most frequent value. When several values tie, all of them are reported in one cell, as “12; 14”.

When the mean and the median are far apart, a few extreme values are pulling the mean: report the median, or both.

# Spread

- **Minimum** and **maximum**, whose difference is the range.
- **25% quantile** and **75% quantile**: a quarter of the values fall below the first, a quarter above the second. The middle half of the sentences lie between them.
- **Standard deviation**: roughly, how far a typical value lies from the mean, in the units of the data (words, here). It is pulled up by extreme values, as the mean is.

# Shape

- **Skewness**: 0 for a symmetric distribution. Positive when a long tail stretches to the right, as with sentence lengths (most are short, a few very long), and the mean usually lies above the median; negative when the tail is on the left.
- **Kurtosis**: how heavy the tails are. The Suite reports excess kurtosis, which is 0 for a normal distribution. Above 0, more of the values are extreme than in a normal distribution; below 0, fewer.

Skewness needs at least three values and kurtosis four; with fewer, the cell is empty.
