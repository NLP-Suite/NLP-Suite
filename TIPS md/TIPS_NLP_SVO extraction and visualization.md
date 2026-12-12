---
title: "Subject-verb-object (SVO) extraction"
---

A story can be read as who did what to whom, where and when. Subject-verb-object (SVO) extraction reduces each sentence to that skeleton: “My wife, Kathleen, held my hand and tried to look calm” becomes *wife – hold – hand*. Across a corpus, the triplets show which actors act, on whom, with what kinds of action: the basis of quantitative narrative analysis (Franzosi 2010). The **Where** is the places the sentences name, put on maps, and the **When** their dates; the **Why** is beyond what a parser can extract.

# Running it

In the **SVO** window, choose a txt file or a folder of them, then:

- **SVO package**: spaCy, Stanford CoreNLP (the default), Stanza, or **All three parsers (and compare them)**, which runs the three and compares their triplets pair by pair (slow on a large corpus). **OpenIE (Stanford CoreNLP)** extracts looser relations, several per sentence (see [Open information extraction](<TIPS_NLP_Stanford CoreNLP annotators.pdf>)). The extraction follows English grammar: use it with caution on other languages.
- **Coreference resolution first** replaces the pronouns with the names they refer to before extracting, so that *He introduce himself* becomes a triplet about a person (see [Coreference resolution](<TIPS_NLP_Coreference resolution.pdf>)). For a single file, **Manually edit the coreferenced document** lets you correct it first.
- **S & O gender (CoreNLP)** and **S & O quote/speaker (CoreNLP)** add the gender of each subject and object, and who speaks in quoted speech (English, Stanford CoreNLP).
- **Subjects**, **Verbs**, **Objects**: one row each. **Lemmatize** writes *held* as *hold* and *miracles* as *miracle*, so the counts add up. **Filter with** keeps only the triplets whose subject, verb or object is in a word list (below). By default subjects and verbs are lemmatized and filtered, objects lemmatized only.
- **Visualize SVO relations (networks, charts and a wordcloud)**, **Visualize Where (maps of the locations)** and **Map S(ubjects) moving in time and space**: the outputs below.
- **Compare the SVO results of two parsers (two csv files)** compares two SVO csv files you already have.

![](media/TIPS_NLP_SVO_extraction_and_visualization/svo-window-1.6.58.png)

## Filtering by word lists

A parser extracts every triplet, *door – be – blue* as readily as *mob – lynch – negro*. If you study social actors and social action, keep only those: the default lists, in `lib/wordLists`, are `social-actor-list.csv` (people and groups: over 30,000 words, built from WordNet's person, group and act categories) and `social-action-list.csv` (over 12,000 verbs). Choose another list with the button beside each row.

For a narrow corpus the lists hold both too much and too little: in folk tales, the fox and the wolf are actors. Build your own list from your corpus: count the subjects in its CoNLL table (DepRel nsubj, see [The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>)), keep the actors by hand, and check animals and the like with WordNet (see [Lexical databases](<TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf>)).

# What it writes

The main csv file (`_svo` in its name) has a row per triplet, with its sentence, its date expression and the date normalized, and the places, people and organizations of the sentence. A few rows from Murphy's *Six miracles* (Stanford CoreNLP):

| Subject (S) | Verb (V) | Object (O) | Date expression | Normalized date | Sentence ID | Sentence |
|---|---|---|---|---|---|---|
| it | be_ | day | the day after Christmas | XXXX-12-26 | 2 | It was the day after Christmas. |
| miracle | come_after | Christmas | Christmas | XXXX-12-25 | 4 | The miracles that had come just after Christmas so long ago. |
| He | introduce | himself | | | 6 | He came to introduce himself to me in the little cubicle … |
| wife | hold | hand | | | 7 | My wife, Kathleen, held my hand and tried to look calm. |
| tumor | nestle_against | side | Tuesday morning | XXXX-WXX-2TMO | 12 | I remembered the lucky accident that brought me to this rolling gurney … |

Read it beside the sentences: *it – be – day* is a triplet but not an action, and some sentences give none.

**Visualize SVO relations** makes a network of subjects and objects linked by verbs, as a Gephi file whose timeline follows the sentence order, and Sankey, sunburst and treemap charts. Gephi opens on a blob; laid out and colored, it shows who acts on whom (see [Gephi network graphs](<TIPS_NLP_Gephi network graphs.pdf>)). Here, the CoreNLP SVOs of a hundred documents:

![](media/TIPS_NLP_SVO_extraction_and_visualization/0007-00.png)

It also draws a wordcloud of subjects (red), verbs (blue) and objects (green), sized by frequency; here, the lemmatized SVOs of *Six miracles*:

![](media/TIPS_NLP_SVO_extraction_and_visualization/0008-00.png)

**Visualize Where** geocodes the places the sentences name and maps them, with Google Earth Pro and Google Maps when you have a Google API key and with Python folium otherwise (see [Maps (GIS)](<TIPS_NLP_GIS (Geographic Information System).pdf>)). Here, a hundred documents in Google Earth Pro, zoomed in on Europe:

![](media/TIPS_NLP_SVO_extraction_and_visualization/0009-00.png)

**Map S(ubjects) moving in time and space** follows each subject from place to place along the narrative. Unlike the GIS window's map of characters, which follows names, it follows any subject, *the mob* or *soldiers* included.

# Many files or one

With a folder in INPUT each file is processed in turn. To treat a corpus as one text instead, merge it first (see [File merger](<TIPS_NLP_File merger.pdf>)). The texts must be utf-8 (see [Text encoding (utf-8)](<TIPS_NLP_Text encoding (utf-8).pdf>)).

# References

- Franzosi, Roberto. 2010. *Quantitative Narrative Analysis*. Thousand Oaks, CA: Sage.
- Franzosi, Roberto, Gianluca De Fazio and Stefania Vicari. 2012. “Ways of Measuring Agency: An Application of Quantitative Narrative Analysis to Lynchings in Georgia (1875–1930).” *Sociological Methodology* 42: 1–42.

See also [Enhanced dependencies and SVO (CoreNLP)](<TIPS_NLP_Stanford CoreNLP enhanced dependencies parser (SVO).pdf>), on how Stanford CoreNLP finds the triplets.
