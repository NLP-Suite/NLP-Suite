---
title: "Statistical measures: centrality, spread and shape"
---

# Brief Explanation of Statistical Descriptive Measures: _Centrality_, _Spread_, and _Shape_

# Centrality

There are 3 types of **_measures of central tendency_**: the mean (or average), median, and mode.

The **MEAN** (or **AVERAGE**) is a measure of central tendency that returns the value obtained from adding all values and dividing the result by the number of values.

The **MEDIAN** is a measure of central tendency that returns the middle value in an ordered set of data. If there is an odd number of elements in the data set, then the median is that value for which the number of items preceding that value is equal to the number of items following that value. In symmetrical distributions, the mean and the median are typically close in value. In asymmetrical (skewed) distributions, or in samples with extreme outliers, the difference between the mean and the median can be significant.

The mean, contrary to the median, is very sensitive to outliers.

The **MODE** is a measure of central tendency that returns the value(s) in the data set that appear most frequently. In case more than one value is tied for the greatest frequency, the mode is considered the set of all such values.

# Spread

There are several types of **_measures of spread_**: range, variance, standard deviation. The routine reports the standard deviation, together with the minimum and maximum (whose difference is the range) and the 25%, 50% and 75% quantiles.

The **STANDARD DEVIATION** measures how spread out numbers are in relation to the mean/average of the numbers.

# Shape

There are 2 types of **_measures of shape_**: skewness and kurtosis.

**SKEWNESS** indicates how symmetrical the data set is. In perfectly symmetrical distributions, skewness will be zero. In asymmetrical distributions:

1. When the skewness is negative, the data are left-skewed and the mean is lower than the median.

2. When the skewness is positive, the data are right-skewed and the mean is greater than the median.

**KURTOSIS** indicates how heavy your data set is about its mean compared to its tails. The NLP Suite reports excess kurtosis, which is 0 for a normal distribution.

1. When kurtosis is high (> 0), the distribution has heavier tails and a sharper peak than a normal distribution: more of its values are extreme outliers.

2. When kurtosis is low (< 0), the distribution has lighter tails and a flatter peak than a normal distribution.
