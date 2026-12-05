---
title: "Objectivity and subjectivity"
---

# Objectivity/Subjectivity Using TextBlob & spaCy

spaCy makes use of the TextBlob package of Natural Language Processing tools in order to provide an objectivity/subjectivity score of a text. Objectivity/subjectivity is part of TextBlob’s **sentiment analysis** tool that returns two types of scores: **polarity** and **subjectivity**. Polarity measures positive or negative sentiment; **subjectivity refers to personal opinions and judgments**.

The subjectivity score is a float number lying in the range [0.0, 1.0], where 0.0 is very objective (or minimally subjective), and 1.0 is very subjective (or minimally objective). This sentiment analysis tool can be used directly from TextBlob. However, using it through a spaCy pipeline relies on spaCy’s tokenization rather than NLTK. In addition, spaCy is faster than NLTK.

## Objectivity/subjectivity in the NLP Suite

In the NLP Suite, the tool to calculate the subjectivity of sentences/documents is in the Style analysis GUI (main menu: Corpus / document, Style analysis (all options)) and in the Semantic analysis GUI (More semantic analyses).

![](media/TIPS_NLP_Objectivity_subjectivity_via_spaCy_and_TextBlob/0002-00.png)

Running this will open up the GUI for Style Analysis. Here, tick Vocabulary analysis, then select Objectivity/subjectivity (via spaCy) from the dropdown menu.

![](media/TIPS_NLP_Objectivity_subjectivity_via_spaCy_and_TextBlob/0002-02.png)

## Output

The output has charts showing frequency of subjectivity scores for the input, and a .csv file outlining the subjectivity scores per sentence for the input.

![](media/TIPS_NLP_Objectivity_subjectivity_via_spaCy_and_TextBlob/0003-00.png)

The first rows of the csv file for Murphy’s _Six miracles_ story (0 is fully objective, 1 fully subjective; the file also has the Document ID and Document columns):

| Subjectivity Score | Sentence ID | Sentence |
|---|---|---|
| 0.0 | 1 | Miracles thicker than fog on flight No 10607. |
| 0.0 | 2 | It was the day after Christmas. |
| 0.6 | 3 | As I was wheeled backward through the glaring hospital corridor, rows of overhead lights looming up behind me like little suns … |
| 0.4 | 4 | The miracles that had come just after Christmas so long ago. |
| 1.0 | 5 | The anesthetist had warned me that the operating room would feel cold. |
| 0.5 | 6 | He came to introduce himself to me in the little cubicle where I lay on the gurney. |
| 0.75 | 7 | My wife, Kathleen, held my hand and tried to look calm. |

## References

TextBlob Documentation: [textblob.readthedocs.io/…/quickstart.html](https://textblob.readthedocs.io/en/dev/quickstart.html)
