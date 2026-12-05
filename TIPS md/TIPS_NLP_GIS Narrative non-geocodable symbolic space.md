---
title: "Maps: narrative and symbolic space"
---

# Narrative / Symbolic Space Analyzer

_Characters in non-geocodable space (the kitchen, the field, the threshold) and **who** is in each._

## What is non-geocodable (symbolic) space?

GIS_main maps geocodable space: real places that resolve to map coordinates (New York; Upson County, GA). But most of what happens in a narrative unfolds in nongeocodable space: kinds of place that carry social and symbolic meaning but have no latitude and longitude, such as the house, the field, the threshold of a door, the woods. “Kitchen versus field” is not a coordinate; it is a **kind** of space. This tool takes the failed geocode and treats it as the **signal**, not the noise.

## The ten space types

Every place word is classified into one of these. The names are what you will see on the axes of the charts and in the space_type column of the tables.

|**Space type**|**What it means**|**Words that classify to it**|
|---|---|---|
|domestic_interior|Inside a home. The room, the private, the domestic: where the household is.|house, home, cottage, hut, cabin|
|field_labor|Worked land. The field, the farm, the plantation: where labour happens.|field, farm, farmyard, meadow, pasture|
|wild_forest|Uncultivated land. Woods, swamp, mountain: outside the settlement.|forest, wood, woods, woodland, wildwood|
|threshold_liminal|The in-between. Door, gate, porch, bridge, crossroads: crossed rather than occupied.|door, doorway, gate, gateway, threshold|
|royal_court|Seats of rule. Castle, palace, court.|castle, palace, court, throne, keep|
|sacred|Places of worship and the dead. Church, temple, graveyard.|church, chapel, cathedral, temple, altar|
|market_public|Where strangers meet by arrangement. Market, shop, street, town square.|market, marketplace, square, town, village|
|water_passage|Water and the ways along it. River, sea, harbour, road, railway.|river, stream, brook, creek, sea|
|subterranean|Below ground. Cave, cellar, mine, tunnel, dungeon, grave: enclosure, concealment, burial.|cellar, dungeon, basement, crypt, vault|
|tower_height|Above the ground. Tower, attic, roof, hill, balcony: vantage, isolation, elevation.|tower, turret, belfry, spire, attic|

A place word the typology does not recognise is left unclassified and takes no part in the analyses.

## How a word is classified

1. An exact lookup in lib/symbolic_space_typology.csv, a curated list you can edit.

2. Failing that, a WordNet hypernym climb: the word’s ancestors are followed upwards, and if an anchor synset for a space type is on the path, that type is assigned. So “scullery” reaches domestic_interior without anybody listing it.

**Edit the csv to add your own domain’s words: jail, courthouse, porch, cotton field. It is a plain three-column file (term, category, source) and the tool reads it at every run.**

## The twelve social-actor types

The tool also classifies **who** is acting. This is the attribute the STATIC analysis crosses against space, and it is derived for you; it used to be something you were told to code by hand.

|**Actor type**|**What it means**|**Words that classify to it**|
|---|---|---|
|kin_family|Defined by family: mother, son, wife, widow.|mother, father, mom, dad, parent|
|child_youth|Defined by age: child, boy, pupil, orphan.|child, children, baby, infant, youth|
|laborer|Works with their hands, or for another: farmer, servant, sharecropper, slave.|farmer, laborer, labourer, worker, workman|
|professional|Trained occupation: doctor, lawyer, teacher, editor.|doctor, physician, surgeon, lawyer, attorney|
|authority_official|Holds civil office: judge, governor, mayor, coroner.|judge, governor, mayor, senator, congressman|
|military_police|Carries the state’s force: sheriff, deputy, soldier, guard.|sheriff, deputy, policeman, constable, officer|
|clergy|Religious office: minister, priest, preacher, bishop.|minister, priest, preacher, pastor, reverend|
|merchant_trade|Buys and sells: merchant, shopkeeper, banker.|merchant, trader, shopkeeper, grocer, banker|
|elite_landowner|Owns land or rank: planter, landlord, master, lord.|planter, landowner, landlord, master, squire|
|crowd_collective|A group acting as one: mob, crowd, posse, jury, gang.|mob, crowd, throng, posse, gang|
|criminal_accused|Defined by the law against them: prisoner, convict, defendant, victim.|prisoner, convict, criminal, thief, murderer|
|generic_person|A person, but no social type: man, woman, people, someone.||

Same two passes: the curated list lib/social_actor_typology.csv first, then a WordNet hypernym climb, so “weaver” reaches laborer and “admiral” reaches military_police without being listed.

A **proper name** is never classified. WordNet does not know that Harry is a schoolboy, and guessing a person’s social position from their name would be worse than saying nothing. For named characters, add the rows yourself (a corpus has few distinct characters however many documents it holds), or, for real historical people, see “A note on DBpedia and YAGO” below.

## The three steps

They run in order, and each one hands its output to the next.

- **1. BUILD: Extract characters in non-geocodable space.** Reads a CoNLL table of your parsed corpus and finds every “actor in a place” event: a place word in a locative phrase, and the subject of the verb that governs it. It writes NLP_GIS_symbolic_actor_space_events_\<corpus>.csv, one row per event, with the actor, the actor type, the space noun, the space type, the preposition and the sentence. That file is pushed straight into the INPUT box for the next two steps.

- **2. DYNAMIC: MAP characters moving.** Traces how characters move between **kinds** of space over the narrative (door → house → field → woods) and draws a directed movement graph. Set Location = space_noun and Sequence = Sentence ID; both are selected for you.

- **3. STATIC: Distribution of characters.** Crosses the actor type against the space type: which kinds of people appear in which kinds of space, with a chi-square, Cramer’s V and a heatmap of the over- and under-represented cells. Set Attribute = actor_type (selected for you), or your own column if you have coded one.

With a corpus of several documents, the movement is counted **within** each document: the end of one text is never joined to the start of the next.

## Pronouns are dropped, and why that matters

An actor that is a pronoun (“he”, “they”, “which”) is left out. A pronoun is a reference to a character, not a character: kept in, pronouns become the largest “actors” in every table while naming nobody.

**The BUILD step tells you how many events that cost. If the number is large, your corpus tells its story in pronouns, and the fix is COREFERENCE RESOLUTION: run it on the corpus (Parsers & annotators), parse the resolved text, and BUILD from that CoNLL table. The pronouns become the people they stand for and those events come back with a name on them.**

## Adding an attribute of your own

actor_type says what kind of person somebody is. It does not say their gender, race or class. To cross one of those against space instead, add a column to the BUILD output and pick it as the Attribute column:

- **Gender:** the gender annotator can tag it for you.

- **Race, class:** there is no annotator. Code the list of **distinct** actors once, which is a few hundred rows rather than a few hundred thousand, and join it on the actor column.

## A note on DBpedia and YAGO

For named **real** people, a knowledge graph can supply an occupation or a class. Measured against realistic corpora, though, the coverage is narrow. Famous figures resolve (Mussolini → Politician, Du Bois → Scientist), fictional characters resolve only as “FictionalCharacter”, and the local names that fill a historical newspaper corpus mostly do not resolve at all; a common name can also match the wrong entity entirely. Useful for a corpus of public figures; not a substitute for coding your own actors.

## The interactive timeline: reading movement, and who moves together

The DYNAMIC step writes a second file beside the transition diagram: symbolic_space_movement_timeline.html. In a Corpus Profiler run you will find it under GIS_\<corpus>/symbolic/. Open it in any browser. It needs no internet, no map service and no libraries: everything is inside the one file, so it can be emailed or committed as it is.

There is no map here, and that is the point. A kitchen has no latitude. Putting domestic_interior somewhere in the Atlantic in order to reuse a map would be a picture of nothing. The honest equivalent of a map for symbolic space is a TIMELINE.

### How to read it

- Up the side: the kinds of space, one row each.

- Across: narrative position, measured in sentences, from the start of the corpus to the end.

- One track per character. A mark on a row says that character is in that kind of space at that point; the line between marks is the move from one kind to another.

- Drag the slider or press Play to advance a cursor through the narrative.

- Click any mark to read the sentence it came from.

- With several documents, the Document dropdown narrows the view to one text. Movement is never joined across documents.

### Why each mark is a stretch, not a single event

A busy character in a long corpus produces thousands of events (Harry, across the seven Harry Potter books, produces 1,185), and thousands of marks on one row are a black smear, not a chart. Each character’s events are therefore grouped into 100 equal stretches of their own narrative, and each stretch draws **one** mark: the kind of space they are in for **most** of that stretch. The number of events behind a mark is on its tooltip, and clicking it gives a representative sentence from that stretch.

This is the same bargain as binning a histogram. The shape of the movement survives; the individual event does not. When you need the individual event, the events table written by the BUILD step has every one of them.

### Choosing characters, and seeing who moves together

Eight characters are drawn by default; the file carries forty. Add character puts one on the chart. It ADDS rather than replaces, so a second choice sets two characters side by side. Chosen names appear as chips: click the × on a chip to drop that character, or “show the usual 8” to start again.

When two or more characters are chosen, the stretches where ALL of them are in the **same** kind of space are shaded, and a line above the chart reports the share, for example “Harry + Hermione: in the same kind of space for 35% of the story so far”. The figure follows the cursor, so it is the share up to wherever you have scrubbed to, not a fixed total.

Measured across the seven Harry Potter books: Harry + Ron 52%, Harry + Dumbledore 46%, Hermione + Ron 39%, Harry + Hermione 35%.

### What co-presence does and does NOT mean

The shading says the characters are in the same **kind** of space. It does not say they are in the same place, and it certainly does not say they are together. Two characters both in domestic_interior may be in different houses, in different books. This is a claim about the symbolic geography of the narrative, not about proximity.

With ten space types, some agreement arises by chance, and characters who simply appear often will agree more often. A pair is interesting when it stands clearly above the other pairs you have looked at, not merely when it is above zero. The percentages above are worth comparing with each other; none of them is worth quoting alone.

Read the chart as a question generator. A pair that separates sharply at one point in the narrative is worth going back to the text for, and clicking the marks on either side of the split hands you the sentences to go and read.

### A caution about the character list

Actors come from the parse, not from a cast list, so the forty names can include things that are not characters (“Professor”, “voice”, “people”, “eyes”) wherever a common noun heads the phrase. Look at the list before quoting any figure from it.

See also “Pronouns are dropped, and why that matters” above. Coreference resolution both raises the event counts and improves who the actors are, and a corpus that tells its story in pronouns will produce a thinner timeline than it should.

## References

Lefebvre, H. (1974). The Production of Space.

Moretti, F. (1998). Atlas of the European Novel, 1800–1900.

Fellbaum, C., ed. (1998). WordNet: An Electronic Lexical Database. MIT Press.

_See also the NLP Suite TIPS on GIS (Geographic Information System), Characters moving in time and space, and Extracting locations (NER)._
