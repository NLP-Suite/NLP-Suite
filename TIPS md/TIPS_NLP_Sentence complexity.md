---
title: "Sentence complexity"
---

# Sentence Complexity

## Sentence complexity: Definition

Complexity generally refers to a sentence containing a subordinate clause or clauses. A complex sentence has one independent clause and at least one dependent clause. An independent clause (unlike a dependent clause) can stand alone as a sentence. Sentence complexity has been shown to vary with age (older people produce less complex sentences) while educational level does not appear to be related to complexity, only to vocabulary. Sentence complexity is linked to how easily sentences are understood (text readability) and how accurately they are recalled.

## Sentence complexity: Measures

The NLP Suite implementation of sentence complexity provides four different measures of complexity: _Yngve_ (score and sum) and _Frazier_ (score and sum). The Yngve and Frazier measures are two of the most commonly used measures of sentence complexity.

The script also provides the _sentence length_ in number of words as a measure. Needless to say more complex sentences result in longer sentences, characterized by more than one clause; but not necessarily longer sentences are more complex; think of a list of nouns followed by a verb and perhaps a direct object.

The computation of sentence complexity requires parsing the sentence to obtain its constituency (phrase-structure) tree. The current implementation relies on the constituency parse produced by Stanza (English model).

The way the Yngve and Frazier measures of sentence complexity are computed is well illustrated in Cheung and Kemper (1992) and we reproduce here both their figures and explanations.

“Two Yngve depth measures were determined for each sentence: (a) Maximal Yngve depth is the largest number associated with any word in the sentence, and (b) Total Yngve depth is the sum of all depth counts for each word in the sentence. Maximal Yngve depth was, therefore, a ‘local’ measure that was independent of sentence length, whereas Total Yngve depth was confounded with the number of words in the sentence.”

![](media/TIPS_NLP_Sentence_complexity/0002-01.png)

Yngve measures illustrated in Cheung and Kemper (1992).

![](media/TIPS_NLP_Sentence_complexity/0003-00.png)

Yngve measures illustrated in Cheung and Kemper (1992).

“Total Frazier node count, were derived from the rules given by Frazier (1985). Figures 3 and 4 illustrate the calculation of the Local Frazier and Total Frazier counts. The Frazier counts were based on a surface phrase structure analysis in which all (nonterminal) nodes in the phrase structure of the sentence were assigned a point value of 1 except for sentence nodes and sentence-complement nodes, which were assigned a point value of 1.5. Counts for each word were then determined by summing up the points assigned to all the nodes dominating each word in the sentence.”

![](media/TIPS_NLP_Sentence_complexity/0004-01.png)

Frazier measures illustrated in Cheung and Kemper (1992).

![](media/TIPS_NLP_Sentence_complexity/0005-00.png)

Frazier measures illustrated in Cheung and Kemper (1992).

The mean for example for the Frazier depth is calculated by summing the depths of each token in the parse tree and dividing the result by the number of tokens, where tokens are the words in each sentence and all the punctuation marks. For example, the total Frazier depth for the sentence “Miracles thicker than fog on flight of No 10607.” is 11.5: the sentence has 10 tokens (8 words, one number (10607) and one period). So, 11.5/10 = 1.15. For the sentence “We had taken off below take-off speed, we had survived a crashing bounce back to earth, we had smashed through trees, we had nearly rolled over on our back, and then we had survived a crash landing through fire.”, the total Frazier depth is 44; the sentence has 46 tokens (the word “take-off” is split into 3 tokens by the parser “take” “-” “off”). 44/46 = 0.9565, and so on.

## Comparing sentence complexity across documents

To compare syntactic complexity scores across different sets of documents (e.g., different books), Pakhomov et al. recommend using one-way ANOVA with subsequent pairwise post-hoc t-tests using Tukey’s Honestly Significant Differences (HSD) approach to adjust for multiple comparisons.

## Sentence complexity: Visualization

The NLP Suite sentence complexity algorithm writes a csv file with, for each sentence, its length (number of words), Yngve score, Yngve sum, Frazier score and Frazier sum, and a chart of the frequency distribution of the Yngve and Frazier scores.

## Other useful tools

We recommend several other useful tools for understanding how complex a text is.

### Visualizing the parse tree

Do try visualizing the parse tree with the checkbox “Visualize sentence structure (via dependency tree)” in the Sentence analysis GUI, which draws one tree per sentence.

![](media/TIPS_NLP_Sentence_complexity/0006-05.png)

#### Clausal analysis

Sentence complexity fundamentally depends upon how a sentence is structured in clauses. Run Clause analysis in the CoNLL table analyzer to see how a text organizes its sentences.

### Text readability

The option Sentence/text readability (via textstat) provides several measures of readability, in terms of how many years of formal education it takes to understand a text, starting from grade 1 (of the American education system).

### Unusual words

Unusual words (and not just because a word is misspelled) do not contribute to sentence complexity at the syntactical level but they do contribute to text readability at the semantic level. Run Unusual words (via NLTK) to get a list of unusual words in your documents.

## References

- Cheung, H. and S. Kemper (1992). “Competing complexity metrics and adults’ production of complex sentences.” _Applied Psycholinguistics_. 13:53-76.

- Frazier, L. (1985). “Syntactic complexity.” In D. R. Dowty, L. Karttunen, & A. M. Zwicky (Eds.), _Natural language parsing: Psychological, computation, and theoretical perspectives_ (pp.129-189). Cambridge: Cambridge University Press.

- Pakhomov, S., Chacon, D., Wicklund, M., Gundel, J. (2011). “Computerized Assessment of Syntactic Complexity in Alzheimer’s Disease: A Case Study of Iris Murdoch’s Writing.” _Behavior Research Methods_, 43(1):136-144.

- Yngve, V. (1960). “A model and a hypothesis for language structure.” _Proceedings of the American Philosophical Society_, 104, 444-466.
