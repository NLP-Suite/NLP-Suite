---
title: "Shape of stories"
---

# The Shape of Stories

**Do stories have a shape?**

The question begets two further questions.

## What is a story?

In his _Quantitative Narrative Analysis_ (2010:11) Franzosi asks:

But what is a story? A story, according to the Oxford English Dictionary (OED, 1989) is

A narrative, true or presumed to be true, relating to important events and celebrated persons of a more or less remote past; a historical relation or anecdote.

A recital of events that have or are alleged to have happened; a series of events that are or might be narrated.

### And what is an event?

We seem to be facing here an infinite regress. Franzosi continues (2010:17): But what is an event? Despite the central role of this concept in any definition of narrative, story, and plot, you will be hard-pressed to find a rigorous definition of event in the vast body of literature on narrative. The event almost seems to be taken as a given, as a commonsensical element of the language that does not need to be defined.

… what narrative theorists have in mind when they talk about events is _human action_. Other types of events (and characters) can be part of narrative but only in a subordinate position (e.g., a heat wave and the effect that global warming may have on the probability of this type of event). They don’t play a leading role but only a supportive one (e.g., in a story of older people having to be hospitalized during the heat wave).

### 5 Ws + H

**A story, then, involves characters (typically, human) who act in time and space, the** **_scene_ of the action, a text structure that can be summed up in the Who, What, When, Where, Why, and How, or the 5 Ws of journalism + H.**

## So… What is a story shape?

A good answer would be: it’s complicated. So, let’s turn, once again, to the Oxford English Dictionary (OED) for help.

“External form or contour; that quality of a material object (or geometrical figure) which depends on constant relations of position and proportionate distance among all the points composing its outline or its external surface; a particular variety of this quality.”

### Visual and beautiful

Nearly all OED definitions of shape have this in common: a focus on the visual, perhaps on the beautiful. **So… however we define shape of a story, it must be visual, perhaps beautiful. We must be able to represent it.**

### Story & plot

There is another OED definition, albeit obsolete, that is of particular interest in this context: “Form, order and arrangement (of words, etc.); course, order (of a story). Obsolete.” The order of a story? There is an old distinction in narrative theory between story and plot. In his _From Words to Numbers,_ Franzosi (2004: 56) thus introduces the distinction between story and plot: It is the Russian formalists who introduced the distinction between story versus plot in narrative (_fabula_ versus _sjužet_). Building upon Aristotle’s idea of plot-structure – mythos, in the master’s own words: “[B]y this term ‘plot-structure’ I mean the organisation of the events” – Tomashevski (1965, p. 67) wrote: “Plot is distinct from story. Both include the same events, but in the plot the events are arranged and connected according to the orderly sequence in which they were presented in the work. [Continued in a note; the story is] “the action itself, … [the plot] how the reader learns of the action.” A story, in other words, refers to a skeletal description of the fundamental events in their natural logical and chronological order (perhaps, with an equally skeletal listing of the roles of the characters in the story).

A _story_ then moves the events chronologically; a _plot_ scrambles them for rhetorical effect, to keep the audience interested, like Hitchcock starting his movies from the murder scene and then moving back to the antecedents.

How would you visualize the differences between story and plot? A question for a different time… But, just to give you a hint on a possible answer, it would involve a focus on the changing scenes (time & space), on the changing actors.

## The consequences of action

For Aristotle, a story has a beginning, a middle, and an end. What happens in the middle determines whether the story is happy ending (a _comedy_) or unhappy ending (a _tragedy_). A tragedy no doubt is Oedipus’s story who, after much tribulations, ends up unwittingly killing his father and marrying his mother (only the Greeks can think of such horrible stories, with Oedipus’ mother ending up killing herself when she finds out the truth about her new relationship).

### Sentiment analysis

Killing your father is not a good thing. Neither is sleeping with your mother. And we frown upon suicide. That is how we react to these events, _negatively_. Modern computational tools allow us to measure these reactions, to put a number to them. We can use those numbers to plot the unfolding of events, the ups and downs of stories. The technique is called **sentiment analysis**. To learn more about sentiment analysis, read [Sentiment analysis](<TIPS_NLP_Sentiment analysis.pdf>).

Our “shape of stories” algorithm is fundamentally based on sentiment scores, computed via a variety of algorithms.

### Story shapes at last!

“There is no reason why the simple shape of stories can’t be fed into a computer. They are beautiful shapes.” says Kurt Vonnegut on a widely viewed video available on YouTube. Vonnegut draws three different types of curves that he calls: “man in a hole”, “boy gets girl”, “Cinderella”.

Reagan et al. (2016) took up Kurt Vonnegut’s challenge of drawing story shapes _automatically_ with a computer (a good example of Moretti’s “distant reading”). They ultimately settle on six fundamental shapes:

1. Rags to Riches (rise)

2. Riches to Rags (fall)

3. Man in a Hole (fall then rise)

4. Icarus (rise then fall)

5. Cinderella (rise then fall then rise)

6. Oedipus (fall then rise then fall)

# Running it

The **Shape of stories** window follows Reagan et al. (2016): it scores the sentiment of every sentence of every story, then groups the stories whose sentiment rises and falls alike. It needs a folder of stories, ideally a large one (Reagan et al. used 1,327 stories), each in its own txt file.

1. **Compute the sentiment scores first (from a folder of txt files)**, with the **Algorithm** BERT (English model), the default, or BERT (Multilingual model), or the older Stanford CoreNLP, Stanza or spaCy (see [Sentiment analysis](<TIPS_NLP_Sentiment analysis.pdf>)). The scores are written to csv files; on a later run, untick it and choose those csv files as input, and the window reuses them.
2. **Compute & visualize corpus statistics** charts the words and sentences of each story. A story much shorter or longer than the rest will bend the shapes: check before you cluster. Here, the five sample newspaper articles:

![](media/TIPS_NLP_Shape_of_stories/corpus_stats_chart.png)

3. **Data reduction**: tick one or more of **Hierarchical clustering (HC)**, **Singular value decomposition (SVD)** and **Non-negative matrix factorization (NMF)** (all three by default). Each groups the stories by the shape of their sentiment arcs: HC by how close the arcs are, SVD and NMF by the few basic shapes that the arcs combine. See [Data reduction algorithms](<TIPS_NLP_Data reduction algorithms.pdf>) for how each works and its parameters. The three parameters (window size, sentiment vector size, number of clusters) take their recommended values, computed from the corpus; tick **Choose the settings myself** to set each on a slider that starts at its recommended value.
4. **Best topic estimation** suggests how many shapes (*k*) to ask for (see [Shape of stories: choosing the number of topics](<TIPS_NLP_Shape of stories_Best topic estimation.pdf>)).

# What it writes

For each method, a csv file of the stories in each cluster and a chart of each cluster's arc, the mean sentiment along the story; SVD's shapes come in pairs, positive and negative (a rise and its mirror fall). A principal component analysis (PCA) plots every story as a point in two dimensions: stories close together have similar arcs.

![](media/TIPS_NLP_Shape_of_stories/pca.png)

## References

Burrows, J.F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” _Literary and Linguistic Computing_, Vol. 2, No. 2, pp. 61-70.

Franzosi, Roberto. 2004. _From Words to Numbers_. Cambridge, UK: Cambridge University Press.

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.

Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes”. _EPJ Data Science_, Vol. 5, No. 31, pp. 1-12.

Vonnegut, Kurt. [Shape of Stories (YouTube)](https://www.youtube.com/watch?v=oP3c1h8v2ZQ)

Vonnegut, Kurt. [Shape of Stories lecture (YouTube)](https://www.youtube.com/watch?v=GOGru_4z1Vc)

Vonnegut, Kurt. 2005. “Here is a Lesson in Creative Writing.” In: pp. 23-28, Kurt Vonnegut, _A Man Without a Country. Edited by Daniel Simon._ New York: Seven Stories Press.
