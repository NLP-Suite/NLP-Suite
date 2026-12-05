---
title: "Dates (CoreNLP SUTime)"
---

# Stanford CoreNLP Date Extractor

## The Stanford CoreNLP normalized date extractor

![](media/TIPS_NLP_Stanford_CoreNLP_date_extractor/0001-03.png)

Stanford CoreNLP provides a way to extract a normalized date from a text (see Chang and Manning, 2012). In the NLP Suite, select “Normalized NER date annotator (via CoreNLP)” in the NLP parsers & annotators GUI.

## What does a normalized date look like?

Let’s take a look at what the temporal expressions used in Murphy’s _Miracles Thicker Than Fog_ look like.

|Date expression|Normalized date|
|---|---|
|29-Dec-44|12/29/1944|
|45 years ago|OFFSET P-45Y|
|a minute later|OFFSET PT1M|
|past|PAST_REF|
|now|PRESENT_REF|
|now|PRESENT_REF|
|Now|PRESENT_REF|
|now|PRESENT_REF|
|this day|THIS P1D|
|the day|THIS P1D|
|45 years since the day|THIS P1D OFFSET P45Y|
|Christmas|XXXX-12-25|
|Christmas|XXXX-12-25|
|Christmas Day|XXXX-12-25|
|the day after Christmas|XXXX-12-26|
|29-Dec|XXXX-12-29|
|winter|XXXX-WI|
|Tuesday|XXXX-WXX-2TMO|

Thus, expressions such as Christmas or Christmas days are converted to XXXX-12-25 where the XXXX indicates that the year is unknown. Similarly, the day after Christmas is converted to XXXX-12-26. Any unknown year is converted to XXXX. And so is any unknown month, similarly converted to XX.

## What can you use a normalized date for?

There are several things you can do with normalized dates.

## _Analyzing the subfiles separately with NLP tools_

If you split a text into subfiles by date (e.g., by hand, using the normalized dates as guides), you could analyze separately the different subfiles with any of the NLP tools to investigate, for instance, the appearance of different actors, actions, locations.

## _Studying narrative strategies: story and plot_

When properly parsed, these normalized dates can be used to study a story in terms of the narrative difference between story and plot. And what are these?

In _From Words to Numbers_ Franzosi (2004: 56) thus introduces the distinction between story and plot:

It is the Russian formalists who introduced the distinction between story versus plot in narrative (_fabula_ versus _sjužet_). Building upon Aristotle’s idea of plot-structure – mythos, in the master’s own words: “[B]y this term ‘plot-structure’ I mean the organisation of the events” – Tomashevski (1965, p. 67) wrote: “Plot is distinct from story. Both include the same events, but in the plot the events are arranged and connected according to the orderly sequence in which they were presented in the work. [Continued in a note; the story is] “the action itself, … [the plot] how the reader learns of the action.” A story, in other words, refers to a skeletal description of the fundamental events in their natural logical and chronological order (perhaps, with an equally skeletal listing of the roles of the characters in the story).

A _story_ then moves the events chronologically; a _plot_ scrambles them for rhetorical effect, to keep the audience interested, like Hitchcock starting his movies from the murder scene and then moving back to the antecedents.

Normalized dates may give us automatic clues on how an author organizes a narrative.

## Input

In INPUT the routine expects a text file or a set of text files in a directory.

## Output

## _csv file_

In output the script produces a csv file containing all normalized temporal expressions, with the columns Date expression, Normalized date, tid, Date type, Sentence ID, Sentence, Document ID and Document.

| Date expression | Normalized date | tid | Date type | Sentence ID | Sentence |
|---|---|---|---|---|---|
| the day after Christmas | XXXX-12-26 | t1 | DATE | 2 | It was the day after Christmas. |
| this day | THIS P1D | t2 | PRESENT | 3 | As I was wheeled backward through the glaring hospital corridor, rows … |
| 45 years since the day | THIS P1D OFFSET P45Y | t3 | FUTURE | 3 | As I was wheeled backward through the glaring hospital corridor, rows … |
| Christmas | XXXX-12-25 | t4 | DATE | 4 | The miracles that had come just after Christmas so |
| Tuesday | XXXX-WXX-2TMO | t6 | DAY | 12 | I remembered the lucky accident that brought me to this rolling … |
| Christmas | XXXX-12-25 | t7 | DATE | 15 | I recalled Kathleen 's marvelous calm as Christmas approached |
| Christmas Day | XXXX-12-25 | t8 | DATE | 19 | I remembered Christmas Day, |

The first rows of the csv file for Murphy - Miracles thicker than fog.txt (the Document ID and Document columns are left out here).

## _Excel charts_

Unless No charts is selected in the charts dropdown at the bottom of the GUI (the default is Excel; Plotly is also offered), the script will also produce in output two different types of charts:

1. a bar chart showing a frequency distribution of the temporal expressions used in a text;

![](media/TIPS_NLP_Stanford_CoreNLP_date_extractor/0004-06.png)

2. a line chart where temporal expressions are plotted as a function of sentence index; in other words, at what points in a text do certain temporal expressions appear?

![](media/TIPS_NLP_Stanford_CoreNLP_date_extractor/0005-01.png)

## References

- Chang, Angel and Christopher Manning. 2012. “SUTIME: A Library for Recognizing and Normalizing Time Expressions.” _Proceedings of the Eighth International Conference on Language Resources and Evaluation (LREC’12)_ Istanbul, Turkey.

- Franzosi, Roberto. 2004. _From Words to Numbers: Narrative, Data, and Social Science_. Cambridge, UK: Cambridge University Press.

See also [The Stanford CoreNLP parser](<TIPS_NLP_Stanford CoreNLP parser.pdf>)
