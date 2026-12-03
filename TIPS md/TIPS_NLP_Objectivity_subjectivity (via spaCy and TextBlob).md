---
title: "Objectivity_subjectivity (via spaCy and TextBlob)"
---

# Objectivity/Subjectivity Using TextBlob & spaCy

Objectivity/subjectivity via TextBlob & spaCy

spaCy makes use of the TextBlob package of Natural Language Processing tools in order to provide an objectivity/subjectivity score of a text <mark>. Objectivity/subjectivity is part of</mark> TextBlob’s **sentiment analysis** tool that returns two types of scores: **polarity** and **subjectivity** . Polarity measures positive or negative sentiment; **subjectivity refers to personal opinions and judgments** .

<mark>The subjectivity score is a float number lying in the range [0.0, 1.0], where 0.0 is very objective (or minimally subjective), and 1.0 is very subjective (or minimally objective). This sentiment analysis tool can be used directly from TextBlob. However, using it through a spaCy pipeline relies on spaCy’s tokenization rather than NLTK. In addition, spaCy is faster than NLTK.</mark>

Objectivity/subjectivity in the NLP Suite

In the NLP Suite, the tool to calculate the subjectivity of sentences/documents can be found in the Style Analysis GUI within CORPUS/Document Analysis Tools.

![](media/TIPS_NLP_Objectivity_subjectivity_via_spaCy_and_TextBlob/0002-00.png)

Running this will open up the GUI for Style Analysis. Here, the box for vocabulary analysis must be checked, and then the objectivity/subjectivity option can be selected from the dropdown menu.

![](media/TIPS_NLP_Objectivity_subjectivity_via_spaCy_and_TextBlob/0002-02.png)

Output

The output has charts showing frequency of subjectivity scores for the input, and a .csv file outlining the subjectivity scores per sentence for the input.

![](media/TIPS_NLP_Objectivity_subjectivity_via_spaCy_and_TextBlob/0003-00.png)

![](media/TIPS_NLP_Objectivity_subjectivity_via_spaCy_and_TextBlob/0003-01.png)

References

TextBlob Documentation: <https://textblob.readthedocs.io/en/dev/quickstart.html>
