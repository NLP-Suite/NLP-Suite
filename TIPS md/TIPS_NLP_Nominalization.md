---
title: "Nominalization"
---

Nominalization, from the Latin *nomen*, noun, turns a verb into a noun: *to lynch* becomes *the lynching*, *to decide* *a decision*, *to arrive* *the arrival*. English marks most nominalizations with an ending: *-ment* (*argument*), *-ion* (*action*), *-ing* (*ruling*), *-ence* and *-ance* (*interference*, *resistance*), *-al* (*approval*). Adjectives can be nominalized too, with *-ity* or *-ness* (*complexity*, *sadness*).

# Nominalization and agency

A verb needs someone to do it; a noun does not. “The mob lynched Sam Hose” names the mob; “the lynching of Sam Hose” does not, and the sentence is just as grammatical. Nominalization, like the passive voice (“Sam Hose was lynched”), lets a writer tell what happened without saying who did it (Fairclough 1992, 179–182; Billig 2008). Headlines use it to report violence without naming its perpetrators (Fowler et al. 1979, 14). In the Georgia newspapers' reports of lynchings, “he pleaded pitifully for his life while the mutilation was going on” leaves the reader unaware of who was mutilating whom (Franzosi, De Fazio and Vicari 2012). Such choices are not neutral; they can serve to keep unequal power relations out of view (Billig 2008, 786).

Nominalization also makes prose abstract: actions and processes are “separated from human participants” and turned into abstract objects (Biber, Conrad and Reppen 1998, 61). Moretti and Pestre (2015) counted nominalizations in *-tion*, *-sion* and *-ment* in the World Bank's annual reports: about 1.3 percent of the words of ordinary academic prose, nearly 3 percent of the Bank's from the start, rising to 4 percent between 1980 and 2005.

Ask of your corpus: do some documents, sources or periods nominalize more than others, and use the passive more? Who disappears when they do?

# How the NLP Suite finds them

The **Nominalization** window tags every word with the parser set in **Parser and language** (spaCy or Stanza), or reads the words and tags of a CoNLL table chosen with **Select INPUT csv file**. Then, for every noun:

1. It asks WordNet (Fellbaum 1998) for a verb the noun is derived from: *destruction* → *destroy*. A noun with such a verb is a candidate.
2. It keeps a candidate only when the noun is longer than its verb, so that nouns derived from verbs are kept and verbs derived from nouns (*to hammer* from *hammer*) are not.
3. With **Check the nominalized verb ending** ticked (the default), it also keeps only nouns ending in *-ing*, *-ion*, *-ent* (which covers *-ment*), *-ance* or *-ence*, or listed in `lib/wordLists/nominalized-verbs-list.csv`. That file holds nominalizations without the usual endings (*attack*, *assault*, *murder*, *rape*); add your own, one per line. Untick the box to keep every candidate WordNet finds, including *-al* nouns such as *arrival*.

The method is reproducible but not perfect. WordNet links some nouns to verbs they are not derived from in the sense your text uses, and *-ing* forms can be gerunds or nouns in *a building*, *the morning*. Read a sample of the flagged words before you count them.

# What the window writes

In your output folder: a csv file listing each nominalization with its base verb, document and sentence; the frequency of each nominalization in the corpus; the number of nominalizations by sentence; and bar charts of these frequencies. To compare nominalization with the passive voice, see the **Verb analysis** of the **CoNLL table analyzer** ([Verb analysis](<TIPS_NLP_Verb analysis.pdf>)); for both as part of a writer's style, see [Style analysis](<TIPS_NLP_Style analysis.pdf>).

# References

- Biber, Douglas, Susan Conrad and Randi Reppen. 1998. *Corpus Linguistics: Investigating Language Structure and Use*. Cambridge: Cambridge University Press.
- Billig, Michael. 2008. “The Language of Critical Discourse Analysis: The Case of Nominalization.” *Discourse & Society* 19 (6): 783–800.
- Fairclough, Norman. 1992. *Discourse and Social Change*. Cambridge: Polity Press.
- Fellbaum, Christiane, ed. 1998. *WordNet: An Electronic Lexical Database*. Cambridge, MA: MIT Press.
- Fowler, Roger, Bob Hodge, Gunther Kress and Tony Trew. 1979. *Language and Control*. London: Routledge and Kegan Paul.
- Franzosi, Roberto, Gianluca De Fazio and Stefania Vicari. 2012. “Ways of Measuring Agency: An Application of Quantitative Narrative Analysis to Lynchings in Georgia (1875–1930).” *Sociological Methodology* 42: 1–42.
- Moretti, Franco and Dominique Pestre. 2015. “Bankspeak: The Language of World Bank Reports.” *New Left Review* 92: 75–99.
