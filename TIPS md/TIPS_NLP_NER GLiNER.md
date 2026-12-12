---
title: "Named entities with GLiNER"
---

A named-entity recognizer you describe in words instead of training: what it is, what the NLP Suite asks it for, and how to read its output.

# What GLiNER is

Every other NER package in the NLP Suite (BERT, spaCy, Stanza, Stanford CoreNLP) was trained on a fixed list of entity types, and can find only those. GLiNER (Zaratiana et al. 2024) is a zero-shot model: you give it the entity types as short descriptions in plain English (“person name”, “name of a building, airport, highway or bridge”) and it finds the spans of text that fit each description. It was trained on a very large and varied set of such descriptions, so it can look for types it never saw by that name.

The NLP Suite uses the English model urchade/gliner_medium-v2.1 (Apache 2.0 licence).

# What the NLP Suite asks it for

To keep GLiNER's results comparable with those of the other packages, the NLP Suite asks it by default for the 18 OntoNotes tags that BERT, spaCy and Stanza use, each written in plain words, and writes the OntoNotes tag back in the output:

| Tag | What GLiNER is asked for |
|---|---|
| PERSON | person name |
| NORP | name of a nationality, religious or political group |
| ORG | organization name |
| GPE | country, city, town, county |
| LOC | region |
| FAC | building, street |
| PRODUCT | product name |
| EVENT | named event |
| WORK_OF_ART | title of a work of art |
| LAW | name of a law |
| LANGUAGE | language name |
| DATE | date |
| TIME | time |
| PERCENT | percentage |
| MONEY | money |
| QUANTITY | quantity or measurement |
| ORDINAL | ordinal number |
| CARDINAL | cardinal number |

Places are asked for in short words, several to a tag, because GLiNER was trained mostly on short type names. Tried on the novels of LitBank (100 English novels with hand-labelled entities), longer descriptions (“name of a country, city or state” beside “location name”) lost the places: GLiNER called nearly every one a location, so it got no country, city or building right. The short words fixed that.

So GLiNER's csv file has the same columns and the same tags as BERT's, and every chart and tool that reads BERT's output reads it too. Tick the tags you want in **NER tags** as for any other package; with none ticked, all 18 are asked for.

# Your own entity types

GLiNER can also look for kinds of entity no other package knows. In the **NER** window, with **GLiNER (zero-shot, English)** chosen as the **NER package**, type them in **Own entity types**, in plain words and separated by commas: for example *ship name, disease, political party, weapon*. Each is written in the output as a tag in capitals, spaces turned into underscores (SHIP_NAME, DISEASE), in the same csv as the OntoNotes tags.

- **Beside the listed tags, or alone.** Your types are searched beside the ticked tags. Tick **Only these** to search only your own types.
- **Describe them as you would to a person.** Specific, concrete words work best (“ship name” rather than “vessel”, “disease” rather than “medical”). Try a type on a few documents and read the results before running it on a whole corpus.
- **Nothing filters them.** The OntoNotes tags of proper names keep only entities with a capitalised word that are not a bare pronoun (see below); your own types are kept as GLiNER finds them, lowercase included (“the plague”).
- **All packages** asks for the OntoNotes tags only, so that the five packages can be compared.

# What is left out

- An entity GLiNER scores below 0.5 (GLiNER's own default).
- For the tags of proper names (PERSON, NORP, ORG, GPE, LOC, FAC, PRODUCT, EVENT, WORK_OF_ART, LAW, LANGUAGE): an entity with no capitalized word, such as “his father”, and an entity that is only a pronoun, such as “She” at the start of a sentence. GLiNER, asked for a “person name”, still returns these now and then. Dates and numbers keep their lowercase entities (“last week”, “three”).

# Running it

In the **NER** window, choose **GLiNER (zero-shot, English)** as the **NER package**.

- **English only.** With another corpus language it is greyed, and **All packages** runs the other packages without GLiNER and BERT.
- **The first run downloads the model** (about 0.75 GB); later runs use the downloaded copy.
- **All packages runs GLiNER too**, with every tag, beside BERT, spaCy, Stanford CoreNLP and Stanza, so all five can be compared tag by tag.

# When to use it, and how to check it

Expect GLiNER to do well on people, organizations, dates and events, and less well on the finer spatial distinctions between GPE, LOC and FAC. The best way to judge it on your own corpus is to run BERT and GLiNER on the same documents and compare the two csv files tag by tag: where they agree you can be fairly confident; where they disagree, read the sentences. See the TIPS “NER tags across packages” for how the packages' tags compare.

# References

- Zaratiana, Urchade, Nadi Tomeh, Pierre Holat, and Thierry Charnois. 2024. “GLiNER: Generalist Model for Named Entity Recognition Using Bidirectional Transformer.” In _Proceedings of the 2024 Conference of the North American Chapter of the Association for Computational Linguistics_, pp. 5364–5376.
