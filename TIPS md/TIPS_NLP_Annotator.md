---
title: "HTML annotators"
---

# Text Annotation

## Annotation: What is it?

Annotating a text typically involves highlighting or underlining key pieces of text and making notes in the margins of the text. In NLP, annotation is carried out automatically, rather than by hand with a highlighter or a pencil. Notes are found on the web, rather than in the margins, according to a knowledge base (e.g., DBpedia or YAGO).

## Why annotating?

You typically manually annotate a text (sometimes in different colors) to stress the most important points mentioned in the text, to facilitate a quick re-reading and recalling of the text. Furthermore, color highlighting may help to suggest relationships. NLP annotation has the same goals as manual annotation, except that it is all done automatically by a computer algorithm. If the former is perhaps an example of _close reading_, the latter is an example of _distant reading_.

## The Annotator GUI

The NLP Suite provides a number of Python 3 scripts for annotating a text in HTML format, with the DBpedia, YAGO and Wikipedia knowledge graphs, with WordNet, by gender, or with csv dictionaries, and for extracting annotations from an HTML file.

![](media/TIPS_NLP_Annotator/0002-00.png)

## HTML: What is it?

Both dictionary and DBpedia annotators create HTML files in output. Hypertext Markup Language (HTML) is the standard markup language for documents designed to be displayed in a web browser.

### HTML file: What does it look like in a web browser?

Depending upon the ontology classes you choose to annotate (e.g., Thing, the top DBpedia class) and the color you choose for the annotations (blue, the default), this is what the beginning of Faulkner’s short story _Dry September_ looks like (annotated with DBpedia option).

![](media/TIPS_NLP_Annotator/0002-05.png)

#### HTML file: What does it look like in a text editor?

You can open an html file in a text editor to reveal the code behind it. Here is what it looks like:

![](media/TIPS_NLP_Annotator/0003-00.png)

## DBpedia and dictionary annotation: What is the difference?

Just looking at a DBpedia or dictionary annotated html file, there will be little difference: a bunch of words in the text will be highlighted. But the words annotated with DBpedia will be underlined, they are hyperlinks to a web entry in the DBpedia knowledge base. Thus, if I click on WILLIAM FAULKNER I get the following entry:

![](media/TIPS_NLP_Annotator/0003-03.png)

The DBpedia entry is the NLP equivalent of a note in the margin.

The words annotated via a dictionary (e.g., annotating all NER PERSON in the text) would **not** be underlined. They would be highlighted but not underlined; there is no hyperlink to a knowledge base. Nothing will happen when you click on the highlighted word.

![](media/TIPS_NLP_Annotator/0003-06.png)

## Output filenames

You can recognize a file that has been annotated by specific tags:

- `NLP_DBpedia_annotated_Faulkner_Dry September.html`
- `NLP_dict_annotated_Faulkner_Dry September.html`

In the first case, the filename tells me that Faulkner’s _Dry September_ was annotated via DBpedia.

In the second case, the filename tells me that Faulkner’s _Dry September_ was annotated via a dictionary.

HTML files that have undergone multiple dictionary annotations are similarly marked.

- `NLP_DBpedia_annotated_dict_annotated_Faulkner_Dry September.html`
- `NLP_DBpedia_annotated_multiDict_annotated_Faulkner_Dry September.html`
- `NLP_multiDict_annotated_Faulkner_Dry September.html`

In the first case, the filename tells me that the DBpedia-annotated HTML file of Faulkner’s _Dry September_ has been re-annotated via a dictionary.

In the second case, that same html file has been re-annotated multiple times via a dictionary.

In the third case, Faulkner’s _Dry September_ originally annotated via a dictionary has then been re-annotated multiple times via a dictionary.

## Further readings: More TIPS files

- [DBpedia annotator](<TIPS_NLP_Annotator DBpedia.pdf>)
- [Dictionary annotator](<TIPS_NLP_Annotator dictionary.pdf>)
- [Annotation extractor](<TIPS_NLP_Annotator extractor.pdf>)
