---
title: "NER tags across packages"
---

Named entity recognition (NER) finds the names in a text and says what kind of thing each names: *Sam Hose* a PERSON, *Hinesville* a city, *the Atlanta Constitution* an organization, *February 8* a DATE. It is how the NLP Suite finds the people of a corpus for its networks and the places for its maps.

# Running it

In the **NER** window, choose the **NER package**: **BERT (English language model)**, **GLiNER (zero-shot, English)**, **spaCy**, **Stanford CoreNLP** or **Stanza**, or **All packages** to run all five, each with all its tags, and compare them. In **NER tags**, tick the tags you want; with none ticked, all of the package's tags are extracted. Every package keeps multi-word names together (*United States of America* is one entity). With GLiNER you can also name your own entity types (see [Named entities with GLiNER](<TIPS_NLP_NER GLiNER.pdf>)).

Each package writes a csv file of the entities it found, with their sentence and document, and charts of their frequencies. **NER entity timeline** charts when people, places and organizations appear across each narrative, with Stanza.

No package is right every time. Packages disagree most on places (is *Georgia* a state or a person?) and on names in old or unusual prose; on your own corpus, run two packages on the same documents and read where they differ.

The packages use two tag schemes, below: the 18 types of OntoNotes (BERT, GLiNER, spaCy, Stanza) and Stanford CoreNLP's own, finer for places (CITY, STATE_OR_PROVINCE, COUNTRY where OntoNotes has GPE).

# The packages

## BERT

For Named Entity Recognition the NLP Suite uses the RoBERTa model djagatiya/ner-roberta-base-ontonotesv5-englishv4, fine-tuned on the OntoNotes 5 corpus. This model processes the English language only.

Because it is trained on OntoNotes, BERT returns the same 18 entity types as spaCy and Stanza (English); the spaCy table below describes each in plain language: PERSON, NORP, ORG, GPE, LOC, FAC, PRODUCT, EVENT, WORK_OF_ART, LAW, LANGUAGE, DATE, TIME, PERCENT, MONEY, QUANTITY, ORDINAL, CARDINAL

_(An earlier BERT model used a smaller, coarser tag set: geo, org, per, gpe, tim, art, eve, nat. It has been replaced; those tags no longer apply.)_

## GLiNER

GLiNER is told in plain words what to look for rather than trained on a fixed list. The NLP Suite asks it for the 18 OntoNotes types below, so its results compare tag by tag with BERT's, spaCy's and Stanza's; you can also name your own types. See [Named entities with GLiNER](<TIPS_NLP_NER GLiNER.pdf>).

## spaCy

spaCy includes a list of 18 entity types:

|Entity Type|Type Description|
|---|---|
|CARDINAL|A plain number that isn’t another type, e.g., ‘three’, ‘1,000’.|
|DATE|A date or time period, e.g., ‘June 2026’, ‘last summer’.|
|EVENT|A named event: wars, battles, hurricanes, sports events (e.g., ‘World War II’).|
|FAC|FAC = ‘facility’. A man-made structure: buildings, airports, highways, bridges.|
|GPE|GPE = ‘geo-political entity’. A place that has a government: a country, a state/region, or a city (e.g., ‘Italy’, ‘Atlanta’).|
|LANGUAGE|A named language, e.g., ‘English’, ‘Italian’.|
|LAW|A named law or legal document, e.g., ‘the Constitution’.|
|LOC|A natural place that is NOT a country or city: mountains, rivers, lakes, oceans, regions (e.g., ‘the Alps’, ‘the Nile’).|
|MONEY|An amount of money, e.g., ‘$5’, ‘ten euros’.|
|NORP|NORP = Nationalities, Religious, or Political groups, e.g., ‘Italians’, ‘Catholics’, ‘Democrats’.|
|ORDINAL|A position word: ‘first’, ‘second’, ‘third’.|
|ORG|An organization: a company, agency, school, or team (e.g., ‘Emory University’).|
|PERCENT|A percentage, e.g., ‘20%’.|
|PERSON|A person, real or fictional, e.g., ‘Harry Potter’.|
|PRODUCT|An object or thing: vehicles, foods, gadgets (not services).|
|QUANTITY|A measurement of weight or distance (e.g., ‘5 km’, ‘two pounds’).|
|TIME|A time shorter than a day, e.g., ‘3 p.m.’, ‘two hours’.|
|WORK_OF_ART|The title of a creative work, such as a book, song, or painting.|

## Stanford CoreNLP

PERSON, ORGANIZATION, MISC, MONEY, NUMBER, ORDINAL, PERCENT, DATE, TIME, DURATION, SET, EMAIL, URL, CITY, STATE_OR_PROVINCE, COUNTRY, LOCATION, NATIONALITY, RELIGION, TITLE, IDEOLOGY, CRIMINAL_CHARGE, CAUSE_OF_DEATH

## Stanza

[Stanza's NER models](https://stanfordnlp.github.io/stanza/ner_models.html)

Stanza's English model uses the same 18 OntoNotes entity types as spaCy: see the spaCy table above for a plain-language description of each (PERSON, GPE, LOC, FAC, NORP, ORG, DATE, and so on).

Important: Stanza tags cities, states, and countries all as GPE. Unlike Stanford CoreNLP, it does **not** separate CITY, STATE_OR_PROVINCE, and COUNTRY. Stanza's other (non-English) languages use a smaller set of tags. The most common ones mean:

PER / PERS / PERSON: a person.

LOC / LOCATION: a place (city, country, region, or natural feature). In languages such as Italian, French, German and Spanish, every place is tagged LOC.

ORG / ORGANIZATION: an organization (company, agency, institution).

MISC / MISCELLANEOUS: a named thing that does not fit the other groups.

EVT / EVENT: a named event.

PRO / PRODUCT: a product or object.

DATE / TIME: a date / a time.

NE, NUM, PNAME, RACE (Burmese): named entity, number, person name, and ethnic/national group. The full per-language tag lists:

|Language|Tags|
|---|---|
|English (en), Chinese (zh-hans)|the 18 OntoNotes types above|
|French (fr), Russian (ru), Arabic (ar), Hungarian (hu), German (de), Dutch (nl), Spanish (es)|LOC, MISC, ORG, PER|
|Ukrainian (uk), Afrikaans (af)|LOC, MISC, ORG, PERS|
|Bulgarian (bg)|EVT, LOC, ORG, PER, PRO|
|Finnish (fi)|DATE, EVENT, LOC, ORG, PER, PRO|
|Burmese (my)|LOC, NE, NUM, ORG, PNAME, RACE, TIME|
|Italian (it)|LOC, ORG, PER|
|Vietnamese (vi)|LOCATION, MISCELLANEOUS, ORGANIZATION, PERSON|
