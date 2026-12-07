---
title: "Data reduction: parameters and formulae"
---

# Shape of Stories Parameters

## Parameters of the Shape of Stories Tool

Once the selected Shape of Story algorithm starts running, it will ask you for parameter preferences in order to have maximized results depending on your corpus characteristics (Size & Type). Each one of the 3 parameters will give you recommended values computed by the NLP Suite that best suits your corpus. However, you are free to adjust parameters to your convenience if you wish to experiment.

## Window Size

First, it will ask you for the “Window Size” which is the number of sentences the algorithm will use to output a Sentiment Score of a point in the story arc. This has a huge impact on precision but at the same time it can drastically increase running time when too large. A lower Window Size means more points generated for each text but also fewer sentences incorporated in a single point, meaning that each point will be highly sensitive to the sentiment score of a single sentence.

A window with a slider asks you to select the window size, the number of sentences averaged to obtain one point of the story arc. The slider starts at the recommended value, which the message gives; click OK to accept it or move the slider first.

## Sentiment Vector Size

Second, it will ask you for the “Sentiment Vector Size” which is the number of points or “length” of the vector that is computed for each text. A large vector size can lead to overfitting and bad results.

A window with a slider asks you to select the sentiment vector size, the number of values each document will be represented with, again starting at the recommended value.

## Number of Clusters

Finally, it will ask for the number of clusters created by the algorithm. The more clusters you get the more precise your clusters. Too much precision will prevent you from highlighting common trends in your corpus while not enough will only give you superficial results. If you would like to experiment with the number of clusters k, please tick the Best topic estimation checkbox.

To learn more about Best topic estimation, read [Shape of stories: choosing the number of topics](<TIPS_NLP_Shape of stories_Best topic estimation.pdf>).

A window with a slider asks you to select the number of clusters (modes), starting at the recommended value.

**References**

Burrows, J.F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” _Literary and Linguistic Computing_, Vol. 2, No. 2, pp. 61-70.

Franzosi, Roberto. 2004. _From Words to Numbers_. Cambridge, UK: Cambridge University Press.

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.

Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes.” _EPJ Data Science_, Vol. 5, No. 31, pp. 1-12.

Vonnegut, Kurt. [Shape of Stories (YouTube)](https://www.youtube.com/watch?v=oP3c1h8v2ZQ)

Vonnegut, Kurt. [Shape of Stories lecture (YouTube)](https://www.youtube.com/watch?v=GOGru_4z1Vc)

Vonnegut, Kurt. 2005. “Here is a Lesson in Creative Writing.” In: pp. 23-28, Kurt Vonnegut, _A Man Without a Country_, edited by Daniel Simon. New York: Seven Stories Press.
