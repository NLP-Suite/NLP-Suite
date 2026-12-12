---
title: "Sentiment analysis with BERT"
---

The BERT models label each sentence negative, neutral or positive. Unlike the dictionary methods (ANEW, VADER, NRC), which add up the scores of the words a list knows, they read the sentence as a whole, so “not bad at all” is not counted as two negative words. Both are RoBERTa models (a variant of BERT) from Cardiff NLP, trained on tweets and fine-tuned to label sentiment:

- **BERT (English model)**: `cardiffnlp/twitter-roberta-base-sentiment-latest`, trained on about 124 million English tweets of 2018–2021 (Loureiro et al. 2022).
- **BERT (Multilingual model)**: `cardiffnlp/twitter-xlm-roberta-base-sentiment`, trained on about 198 million tweets in more than 30 languages and fine-tuned on eight (Arabic, English, French, German, Hindi, Italian, Portuguese, Spanish) (Barbieri et al. 2022). It needs no language setting.

Each is downloaded the first time it runs (about 500 MB for the English model, 1 GB for the multilingual one), so the first run needs the internet.

# Running it

Open **Sentiment analysis with neural models** from the menu (or **Sentiment analysis** under **Sentiments & emotions (all options)**), choose a txt file or a folder of them, select **BERT (English model)** or **BERT (Multilingual model)** under **Large language models (LLM)** in the algorithm menu, and click **Run**.

# What it writes

A csv file with a row per sentence: its **Sentiment label** and **Sentiment score**, the sentence, and its document; a chart of the score sentence by sentence; and a chart of how many sentences carry each label.

The score is the model's confidence in the label it chose, from 0 to 1: it says how sure the model is, not how positive or negative the sentence is. A negative sentence with a score of 0.9 is not more negative than one with 0.6; the model is surer of it. For a curve of sentiment across a story, the dictionary methods and the older models give a scale from negative to positive (see [Sentiment analysis](<TIPS_NLP_Sentiment analysis.pdf>)).

The first sentences of *The Three Little Pigs*, in the sample data:

| Sentence | English model | Multilingual model |
|---|---|---|
| THERE was an old sow with three little pigs, and as she had not enough to keep them, she sent them out to seek their fortune. | neutral, 0.785 | negative, 0.539 |
| Which the man did, and the little pig built a house with it. | neutral, 0.736 | neutral, 0.466 |
| The wolf then answered to that: “Then I'll huff, and I'll puff, and I'll blow your house in.” | neutral, 0.646 | neutral, 0.473 |

Over the 48 sentences of the story, the English model labels 35 neutral, 10 negative and 3 positive; the multilingual model 28 neutral, 16 negative and 4 positive. It is less sure of its labels, and finds the mother's poverty in the first sentence negative.

![Labels of the 48 sentences, multilingual model.](media/TIPS_NLP_BERT_Sentiment_Analysis/labels_multi.png)

![Labels of the 48 sentences, English model.](media/TIPS_NLP_BERT_Sentiment_Analysis/labels_en.png)

# Reading the labels

- The models learned sentiment from tweets: short, informal, often about products, politics and celebrities. A nineteenth-century tale, a court record or a newspaper article is far from that, and narrative sentences that report events (“the wolf blew the house in”) often come out neutral although a reader feels them.
- The two models disagree, and neither is right by definition. Read a sample of sentences in the csv file and judge which labels you would defend before choosing one for a paper.
- A sentence longer than the model reads (512 tokens, a few hundred words) is cut, and labeled by its beginning.
- To compare languages with the multilingual model, use original texts: a machine translation changes the labels as much as the language does.

# References

- Barbieri, Francesco, Luis Espinosa Anke and Jose Camacho-Collados. 2022. “XLM-T: Multilingual Language Models in Twitter for Sentiment Analysis and Beyond.” In *Proceedings of the Thirteenth Language Resources and Evaluation Conference*, 258–266. Marseille: European Language Resources Association.
- Loureiro, Daniel, Francesco Barbieri, Leonardo Neves, Luis Espinosa Anke and Jose Camacho-Collados. 2022. “TimeLMs: Diachronic Language Models from Twitter.” In *Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics: System Demonstrations*, 251–260. Dublin: Association for Computational Linguistics.
