---
title: "Sentiment analysis with BERT"
---

# Sentiment Analysis using BERT

Huggingface.co is a platform where any machine learning models can be deployed to help others with any ML tasks that they may have. Huggingface.co has a transformers library for Natural Language Processing problems, and thus, naturally, it provides us with many models that utilize BERT (a transformer-based technique) for a variety of NLP tasks. Some of these models use BERT to create a tool for sentiment analysis. The NLP Suite offers two such models: ‘BERT (Multilingual model)’ uses ‘cardiffnlp/twitter-xlm-roberta-base-sentiment’ and ‘BERT (English model)’ uses ‘cardiffnlp/twitter-roberta-base-sentiment-latest’ (described under Other BERT Models below). The multilingual model is <mark>a multilingual XLM-RoBERTa-base model trained on ~198M tweets and finetuned for sentiment analysis. The model was trained using 30+ languages. These languages can be seen in the graph below.</mark>

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0001-04.png)

<mark>The sentiment fine-tuning was done on 8 languages: Arabic, English, French, German, Hindi, Italian, Spanish, and Portuguese (but it can be used for 30+ languages as seen above). This roBERTa model, as the name suggests, uses BERT as its base.</mark>

## Running BERT sentiment analysis

Follow these steps to run sentiment analysis using BERT in the NLP Suite:

1. Pick an input text file or directory of text files, and a valid output directory

2. In the NLP Suite main menu, click the ‘Corpus / document’ category (or type ‘sentiment’ in the search box) and select ‘Sentiment analysis with neural models (BERT, spaCy, CoreNLP, Stanza)’

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0002-00.png)

3. Click ‘Open’, and the Sentiment analysis GUI will open

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0002-02.png)

4. In the ‘Select sentiment analysis algorithm’ dropdown menu, select ‘BERT (Multilingual model)’ (or ‘BERT (English model)’ for English texts) and click RUN

### Output

You will get three output files:

A .csv file with the sentiment scores and label per sentence:

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0003-00.png)

An Excel chart of the frequency of sentiment scores:

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0003-02.png)

And finally, an Excel chart of the frequency of the sentiment labels:

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0004-00.png)

## The multilingual nature of the model

The BERT model used in the NLP Suite can provide sentiment analysis for 30+ languages. The user is not required to specify the language of the corpus analyzed; the model does it automatically. To demonstrate this, shown are the results from the Three Little Pigs text file, translated into German using Google Translate.

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0005-00.png)

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0005-01.png)

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0006-00.png)

The results based on the German text differ slightly from the English text, but that is likely to be the result of translation from English to German through Google Translate.

# Other BERT Models

There are numerous more BERT models of sentiment analysis available on Huggingface.co. However, not all of them are as close to optimal as the ones used in the NLP Suite. For instance, there is a sentiment analysis model (‘nlptown/bert-base-multilingual-uncased-sentiment’) which has been trained on product reviews and provides sentiment scores in terms of stars ranging from 1 star to 5 stars (Ex. A sentence could be 0.787 5 stars and 0.002 1 star). In context of the types of corpora the NLP Suite is generally used for, a model with such reviews as its training set does not seem like it would provide the most accurate results. Thus, the NLP Suite instead uses models trained on tweets: the multilingual model on around 200 million, the English model on around 124 million.

Just as a point of comparison and for extra information, here is an example of another BERT model for sentiment analysis (‘cardiffnlp/twitter-roberta-base-sentiment-latest’). This model was <mark>trained on ~124M tweets from January 2018 to December 2021 and finetuned for sentiment analysis with the TweetEval benchmark. This model is not multilingual; the NLP Suite runs it when you select ‘BERT (English model)’. Here are its results on the Three Little Pigs text, for comparison with the multilingual model.</mark>

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0007-01.png)

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0008-00.png)

![](media/TIPS_NLP_BERT_Sentiment_Analysis/0009-00.png)

<mark>Again, these results are slightly different to the multilingual model’s results but close reading of the sentences in the .csv files suggest that the multilingual model is more accurate. In addition, it provides sentiment analysis in many languages other than English, so of course, it appears to be the better choice.</mark>

# References

<mark>These are the papers for the two models talked about in this file. Francesco Barbieri, Luis Espinosa Anke, Jose Camacho-Collados, 2022, “XLM-T: Multilingual Language Models in Twitter for Sentiment Analysis and Beyond.”</mark> arXiv:2104.12250v2 [cs.CL] 11 May 2022 (available at [arxiv.org/pdf/2104.12250.pdf](https://arxiv.org/pdf/2104.12250.pdf))

<mark>Daniel Loureiro, Francesco Barbieri, Leonardo Neves, Luis Espinosa Anke, Jose Camacho-Collados, 2022, “TimeLMs: Diachronic Language Models from Twitter.” arXiv:2202.03829v2 [cs.CL] 1 April 2022 (available at</mark> [arxiv.org/pdf/2202.03829.pdf](https://arxiv.org/pdf/2202.03829.pdf))

[en.wikipedia.org/wiki/BERT](https://en.wikipedia.org/wiki/BERT)_(language_model)
