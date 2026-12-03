---
title: "NER tags across packages"
---

# NER (Named Entity Recognition) Tags across Packages

# BERT, GLiNER, spaCy, Stanford CoreNLP, Stanza

## NER Approaches in the NLP Suite

## BERT

For Named Entity Recognition the NLP Suite uses the RoBERTa model djagatiya/nerroberta-base-ontonotesv5-englishv4, fine-tuned on the OntoNotes 5 corpus. This model processes the English language only.

Because it is trained on OntoNotes, BERT returns the same 18 entity types as spaCy and Stanza (English) — see the spaCy table below for a plain-language description of each: PERSON, NORP, ORG, GPE, LOC, FAC, PRODUCT, EVENT, WORK_OF_ART, LAW, LANGUAGE, DATE, TIME, PERCENT, MONEY, QUANTITY, ORDINAL, CARDINAL

_(An earlier BERT model used a smaller, coarser tag set — geo, org, per, gpe, tim, art, eve, nat. It has been replaced; those tags no longer apply.)_

## GLiNER

GLiNER (Zaratiana et al. 2024; model urchade/gliner_medium-v2.1, English) is a zero-shot model: it is not trained on a fixed list of entity types but told in plain words what to look for. The NLP Suite asks it for the same 18 OntoNotes types as BERT, spaCy and Stanza, each described in words (PERSON as "person name", GPE as "name of a country, city or state", FAC as "name of a building, airport, highway or bridge", and so on), and writes the OntoNotes tag in the output, so its results can be compared with the other packages' tag by tag. Left out: an entity GLiNER scores below 0.5, and, for the tags of proper names, an entity with no capitalised word ("his father") or that is only a pronoun ("She").

Expect it to do well on people, organizations, dates and events and less well on the finer spatial distinctions (GPE, LOC, FAC). The first run downloads the model (about 0.75 GB); "*" (all packages) does not run GLiNER, so it does not start that download.

## spaCy

spaCy includes a list of 18 entity types:

|**Entity Type **|**Type Description **|
|---|---|
|CARDINAL|Aplain number that isn't another type - e.g., 'three', '1,000'.|
|DATE|A date or timeperiod - e.g.,'June 2026','last summer'.|
|EVENT|A named event - wars, battles, hurricanes, sports events (e.g., 'World War II').|
|FAC|FAC = 'facility'. A man-made structure - buildings, airports, highways, bridges.|
|GPE|GPE = 'geo-political entity'. A place that has a government - a country, a state/region, or a city (e.g., 'Italy', 'Atlanta').|
|Entity Type |Type Description |
|LANGUAGE|A named language - e.g.,'English','Italian'.|
|LAW|A named law or legal document - e.g., 'the Constitution'.|
|LOC|A natural place that is NOT a country or city - mountains, rivers, lakes, oceans, regions(e.g., 'the Alps', 'the Nile').|
|MONEY|An amount of money- e.g.,'$5','ten euros'.|
|NORP|NORP = Nationalities, Religious, or Political groups - e.g., 'Italians', 'Catholics', 'Democrats'.|
|ORDINAL|Aposition word - 'first', 'second', 'third'.|
|ORG|An organization - a company, agency, school, or team (e.g., 'Emory University').|
|PERCENT|Apercentage - e.g., '20%'.|
|PERSON|Aperson, real or fictional - e.g., 'HarryPotter'.|
|PRODUCT|An object or thing- vehicles, foods,gadgets(not services).|
|QUANTITY|A measurement - weight or distance(e.g.,'5 km','twopounds').|
|TIME|A time shorter than a day- e.g., '3p.m.', 'two hours'.|
|WORK_OF_ART|The title of a creative work - a book, song, orpainting.|

## Stanford CoreNLP

PERSON ORGANIZATION MISC MONEY NUMBER ORDINAL PERCENT DATE TIME DURATION SETE MAIL URL CITY STATE_OR_PROVINCE COUNTRY LOCATION NATIONALITY RELIGION TITLE IDEOLOGY

CRIMINAL_CHARGE CAUSE_OF_DEATH

## Stanza

<https://stanfordnlp.github.io/stanza/ner_models.html>

Stanza's English model uses the same 18 OntoNotes entity types as spaCy - see the spaCy table above for a plain-language description of each (PERSON, GPE, LOC, FAC, NORP, ORG, DATE, and so on).

Important: Stanza tags cities, states, and countries all as GPE. Unlike Stanford CoreNLP, it does NOT separate CITY, STATE_OR_PROVINCE, and COUNTRY. Stanza's other (non-English) languages use a smaller set of tags. The most common ones mean:

PER / PERS / PERSON - a person.

LOC / LOCATION - a place (city, country, region, or natural feature). In languages such as Italian, French, German and Spanish, every place is tagged LOC.

ORG / ORGANIZATION - an organization (company, agency, institution). MISC / MISCELLANEOUS - a named thing that does not fit the other groups.

EVT / EVENT - a named event.   PRO / PRODUCT - a product or object.   DATE / TIME - a date / a time.

NE, NUM, PNAME, RACE (Burmese) - named entity, number, person name, and ethnic/national group. The full per-language tag lists follow: "fr": [ "LOC", "MISC", "ORG", "PER" ], "en": [ "CARDINAL", "DATE", "EVENT", "FAC", "GPE", "LANGUAGE", "LAW", "LOC", "MONEY", "NORP", "ORDINAL", "ORG", "PERCENT",

"PERSON", "PRODUCT", "QUANTITY", "TIME", "WORK_OF_ART" ], "zh-hans": [ "CARDINAL", "DATE", "EVENT", "FAC", "GPE", "LANGUAGE", "LAW", "LOC", "MONEY", "NORP", "ORDINAL", "ORG", "PERCENT", "PERSON", "PRODUCT", "QUANTITY", "TIME", "WORK_OF_ART" ], "ru": [ "LOC", "MISC", "ORG", "PER" ], "uk": [ "LOC", "MISC", "ORG", "PERS" ], "ar": [ "LOC", "MISC", "ORG", "PER" ],

"hu": [ "LOC", "MISC", "ORG", "PER" ], "af": [ "LOC", "MISC", "ORG", "PERS" ], "bg": [ "EVT", "LOC", "ORG", "PER", "PRO" ], "fi": [ "DATE", "EVENT", "LOC", "ORG", "PER", "PRO" ], "my": [ "LOC", "NE", "NUM", "ORG", "PNAME", "RACE", "TIME" ], "it": [ "LOC", "ORG", "PER" ], "de": [ "LOC", "MISC",

"ORG", "PER" ], "nl": [ "LOC", "MISC", "ORG", "PER" ], "vi": [ "LOCATION", "MISCELLANEOUS", "ORGANIZATION", "PERSON" ], "es": [ "LOC", "MISC", "ORG", "PER" ]

# References

- Zaratiana, Urchade, Nadi Tomeh, Pierre Holat, and Thierry Charnois. 2024. “GLiNER: Generalist Model for Named Entity Recognition Using Bidirectional Transformer.” In _Proceedings of the 2024 Conference of the North American Chapter of the Association for Computational Linguistics_, pp. 5364–5376.
