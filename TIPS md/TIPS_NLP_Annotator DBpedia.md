---
title: "DBpedia annotator"
---

# Annotation via DBpedia

## DBpedia: What is it?

From the DBpedia homepage we read the following ([About DBpedia](https://wiki.dbpedia.org/about)):

DBpedia is a crowd-sourced community effort to extract structured content from the information created in various Wikimedia projects. This structured information resembles an open knowledge graph (OKG) which is available for everyone on the Web. A knowledge graph is a special kind of database which stores knowledge in a machine-readable form and provides a means for information to be collected, organised, shared, searched and utilised. Google uses a similar approach to create those knowledge cards during search. We hope that this work will make it easier for the huge amount of information in Wikimedia projects to be used in some new interesting ways.

## OWL: What is it?

![](media/TIPS_NLP_Annotator_DBpedia/0001-06.png)

## The DBpedia annotator GUI

The NLP Suite’s Knowledge graphs GUI annotates a text via DBpedia entries: select DBpedia in the “Knowledge bases (Knowledge graphs)” menu, set the “DBpedia confidence level” (0.5 by default) and pick one or more ontology classes.

![](media/TIPS_NLP_Annotator_DBpedia/0002-02.png)

## DBpedia demo

DBpedia Spotlight has an [online demo](https://www.dbpedia-spotlight.org/); its home page links to the demo when the demo is running. You can use the website to test any texts that you may wish. Just replace the demo text (“First documented in the 13th century, Berlin was the capital of the Kingdom of Prussia…”) with your text, select the DBpedia ontology class you wish to use then click Annotate to see the results.

![](media/TIPS_NLP_Annotator_DBpedia/0003-00.png)

## Confidence level & n-best candidates: What are they?

The DBpedia Spotlight demo offers 2 parameters: **confidence** and **n-best candidates**. What are they?

## Confidence

The slider widget allows you to choose a Confidence value between 0 and 1. Assigning the value 0 to this parameter means that DBpedia detects every possible mention of any word in the text, while the value 1 keeps only mentions for which DBpedia is sure of the correctness of the linked entity. To determine which mentions are retained, DBpedia Spotlight computes the difference between the score of the best candidate entity e1 and the second-best candidate entity e2 for the same mention m. If their scores are close, DBpedia Spotlight returns the annotation m → e1 only if the value assigned to the confidence parameter is low. Put simply, the bigger the confidence value, the greater the score difference must be in order to keep the best candidate. In practice, **the higher the Confidence value, the lower the probability that DBpedia will actually annotate your text. The recommended value is 0.5.**

## n-best candidates

If an item in your text can be found in more than one ontology class (e.g., Berlin being both in Germany and other locations). When DBpedia annotates Berlin with the n-best candidates ticked, Berlin will be annotated with a down arrow. When you click on the arrow DBpedia will display all the ontology classes that it found for Berlin (or any other annotated expression).

## Spotlight is VERY spotty…

**Don’t be surprised if you run the DBpedia Spotlight demo and you get nothing in return even when using their demo text and selecting all annotations with confidence value 0 and n-best candidates ticked.** That is unfortunately a common problem with DBpedia regardless of the browser you use.

## The output html annotated file

William Faulkner’s short story _Dry September_ annotated using the default classes will look like this:

![](media/TIPS_NLP_Annotator_DBpedia/0004-03.png)

Clicking on any of the annotated entries, for example on WILLIAM FAULKNER, will take us to the DBpedia website

![](media/TIPS_NLP_Annotator_DBpedia/0004-05.png)

## Why isn’t ‘moon’ annotated?

In the last sentence of Faulkner’s _Dry September_ “The dark world seemed to lie stricken beneath the cold moon and the lidless stars.” ‘moon’ is not annotated, regardless of confidence level. That is the case even when I just enter the class ‘Planet’. Why?

![](media/TIPS_NLP_Annotator_DBpedia/0005-00.png)

![](media/TIPS_NLP_Annotator_DBpedia/0005-01.png)

![](media/TIPS_NLP_Annotator_DBpedia/0005-02.png)

**Notice how ‘Moon’ is capitalized in the DBpedia database under the Entity of Type planet. If you capitalize moon it will be annotated.**

## Forbidden/Permission denied: Why do I get this?

If your output file only contains the following message, don’t worry. The DBpedia server was having a bad moment. This happens to the best of us, including DBpedia. Don’t get discouraged. Simply repeat your query.

```
Forbidden
You don't have permission to access this resource.
```

## Output filenames

You can recognize a file that has been annotated via DBpedia by a specific tag:

NLP_DBpedia_annotated_Faulkner_Dry September.html

## Further reading: more TIPS files

- [HTML annotators](<TIPS_NLP_Annotator.pdf>)
- [Dictionary annotator](<TIPS_NLP_Annotator dictionary.pdf>)
- [Annotation extractor](<TIPS_NLP_Annotator extractor.pdf>)
