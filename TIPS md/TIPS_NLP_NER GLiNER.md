---
title: "Named entities with GLiNER"
---

# NER with GLiNER

_A named-entity recognizer you describe in words instead of training: what it is, what the NLP Suite asks it for, and how to read its output._

## What GLiNER is

Every other NER package in the NLP Suite (BERT, spaCy, Stanza, Stanford CoreNLP) was trained on a fixed list of entity types, and can find only those. GLiNER (Zaratiana et al. 2024) is a zero-shot model: you give it the entity types as short descriptions in plain English (“person name”, “name of a building, airport, highway or bridge”) and it finds the spans of text that fit each description. It was trained on a very large and varied set of such descriptions, so it can look for types it never saw by that name.

The NLP Suite uses the English model urchade/gliner_medium-v2.1 (Apache 2.0 licence).

## What the NLP Suite asks it for

To keep GLiNER's results comparable with those of the other packages, the NLP Suite does not ask it for new types. It asks it for the 18 OntoNotes tags that BERT, spaCy and Stanza use, each written as a description, and writes the OntoNotes tag back in the output:

| Tag | Description GLiNER is given |
|---|---|
| PERSON | person name |
| NORP | name of a nationality, religious or political group |
| ORG | organization name |
| GPE | name of a country, city or state |
| LOC | location name |
| FAC | name of a building, airport, highway or bridge |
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

So GLiNER's csv file has the same columns and the same tags as BERT's, and every chart and tool that reads BERT's output reads it too. Select the tags you want in the NER GUI as for any other package; with none selected, all 18 are asked for.

## What is left out

- An entity GLiNER scores below 0.5 (GLiNER's own default).
- For the tags of proper names (PERSON, NORP, ORG, GPE, LOC, FAC, PRODUCT, EVENT, WORK_OF_ART, LAW, LANGUAGE): an entity with no capitalized word, such as “his father”, and an entity that is only a pronoun, such as “She” at the start of a sentence. GLiNER, asked for a “person name”, still returns these now and then. Dates and numbers keep their lowercase entities (“last week”, “three”).

## Running it

In the NER GUI, select **GLiNER (zero-shot, English)** in the package menu.

- **English only.** With another corpus language the GUI says so and stops.
- **The first run downloads the model** (about 0.75 GB); later runs use the downloaded copy.
- **“\*” (all packages) does not run GLiNER**, so running all packages does not start that download. Run GLiNER on its own.

## When to use it, and how to check it

Expect GLiNER to do well on people, organizations, dates and events, and less well on the finer spatial distinctions between GPE, LOC and FAC. The best way to judge it on your own corpus is to run BERT and GLiNER on the same documents and compare the two csv files tag by tag: where they agree you can be fairly confident; where they disagree, read the sentences. See the TIPS “NER tags across packages” for how the packages' tags compare.

# References

- Zaratiana, Urchade, Nadi Tomeh, Pierre Holat, and Thierry Charnois. 2024. “GLiNER: Generalist Model for Named Entity Recognition Using Bidirectional Transformer.” In _Proceedings of the 2024 Conference of the North American Chapter of the Association for Computational Linguistics_, pp. 5364–5376.
