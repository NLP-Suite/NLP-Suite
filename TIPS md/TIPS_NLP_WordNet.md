---
title: "WordNet"
---

# WordNet: What is it?

According to the WordNet website ([WordNet.princeton.edu](https://WordNet.princeton.edu/)):

WordNet® is a large lexical database of English. Nouns, verbs, adjectives and adverbs are grouped into sets of cognitive synonyms (**synsets**), each expressing a distinct concept. Synsets are interlinked by means of conceptual-semantic and lexical relations. The resulting network of meaningfully related words and concepts can be navigated with the browser. WordNet is also freely and publicly available for download. WordNet’s structure makes it a useful tool for computational linguistics and natural language processing.

WordNet superficially resembles a **thesaurus**, in that it groups words together based on their meanings. However, there are some important distinctions. First, WordNet interlinks not just word forms—strings of letters—but specific senses of words. As a result, words that are found in close proximity to one another in the network are semantically disambiguated. Second, WordNet labels the semantic relations among words, whereas the groupings of words in a thesaurus does not follow any explicit pattern other than meaning similarity.

## Single words & collocations

The WordNet database comprises both single words and combinations of two or more words that typically come together with a specific meaning (_collocations_, e.g., coming out, shut down, thumbs up, stand in line, customs duty). Over 80% of terms in the WordNet database are collocations, at least at the time of Miller et al.’s _Introduction to WordNet_ manual (1993, p. 2). For the English language (but WordNet is available for some 200 languages) the database contains a very large set of terms. The most **up-to-date numbers of terms** are given in [WordNet.princeton.edu/…/wnstats7wn](https://WordNet.princeton.edu/documentation/wnstats7wn)

| POS | Unique strings | Synsets | Total word-sense pairs |
|---|---|---|---|
| Noun | 117,798 | 82,115 | 146,312 |
| Verb | 11,529 | 13,767 | 25,047 |
| Adjective | 21,479 | 18,156 | 30,002 |
| Adverb | 4,481 | 3,621 | 5,580 |
| Totals | 155,287 | 117,659 | 206,941 |

## Limitations

1. WordNet includes the lexical categories nouns, verbs, adjectives and adverbs but **WordNet ignores prepositions, determiners and other function words**.

2. **WordNet is better suited to account for concrete concepts than for abstract concepts.** It is much easier to create hyponyms/hypernym relationships between “conifer” as a type of “tree”, a “tree” as a type of “plant”, and a “plant” as a type of “organism”. Not so easy to classify emotions like “fear” or “happiness” into hyponym/hypernym relationships.

3. **The NLP Suite implementation of WordNet does not include adjectives and adverbs.**

## WordNet online search

You can search WordNet online at [wordnetweb.princeton.edu/perl/webwn](http://wordnetweb.princeton.edu/perl/webwn).

![](media/TIPS_NLP_WordNet/0003-04.png)

# A WordNet GUI

In the NLP Suite main menu, select Semantic aggregation (WordNet, VerbNet, FrameNet) to open the GUI, and choose WordNet in its Knowledge base menu.

![](media/TIPS_NLP_WordNet/semantic_aggregation_gui.png)

When running from source code, you can also open it with `python src/semantic_aggregation_main.py`.

Once active, the WordNet GUI provides several options.

# WordNet: What can you use it for?

There are two main functions you can perform with the NLP Suite WordNet script: disaggregate and aggregate.

1. **Disaggregate.** You can get listings of individual entries of larger aggregate categories or synsets. Searching WordNet starting with the synset ‘person’ will export a list of over 30,000 proper and improper names of individuals, groups, and organizations. **You will find that list in the lib/wordLists subdirectory of the NLP Suite with the name social-actor-list.csv.**

2. **Aggregate.** Conversely, given a list of words, nouns or verbs, you can find out how WordNet would aggregate them in larger categories (e.g., run, walk, amble classified as verbs of _motion_).

## The engine behind the GUI

The NLP Suite searches WordNet with the NLTK WordNet interface in Python. The ZOOM IN/DOWN and ZOOM OUT/UP options let you search the WordNet database either by top synsets (25 Nouns and 15 Verbs) or by one or more words (or collocations) of your choice. For each search word, the NLP Suite takes its most frequent sense in WordNet and collects every hyponym below it, level by level, until there are none left. Thus, a search based on the noun ‘person’ exports a list of tens of thousands of proper and improper names of individuals, groups, and organizations.

# GUI WordNet options

Let’s take a look in detail how these options can be implemented by focusing on the various GUI widgets.

## WordNet category (synset): Nouns & Verbs

The NLP Suite implementation of WordNet focuses on two of the four synset types (Noun and Verb, at the exclusion of adjectives and adverbs).

You will need to select the synset type to work with.

There are 25 TOP NOUN synsets in WordNet and 15 TOP VERB synsets.

The 25 top noun synsets are: **act, animal, artifact, attribute, body, cognition, communication, event, feeling, food, group, location, motive, object, person, phenomenon, plant, possession, process, quantity, relation, shape, state, substance, time**.

The 15 top verb synsets are: **body, change, cognition, communication, competition, consumption, contact, creation, emotion, motion, perception, possession, social, stative, weather.**

Both IN/DOWN and OUT/UP use the NLTK WordNet interface in Python.

## Zoom IN/DOWN option: Disaggregate

This option allows you to find **disaggregated lists of values**, like using a microscope to zoom in on something.

## Keyword (synset)

The script uses the WordNet lexicon database to provide a list of terms associated to a starting keyword (synset) in a lexical hierarchy. From that starting point, the algorithm will navigate down into all the subcategories of a synset.

The NLP Suite uses hyponymy to go DOWN the hierarchy to find items in categories (WordNet also records meronymy, defined below for reference).

### Hyponym

**Hyponym** is the specific term used to designate a member of a class. X is a hyponym of Y if X is a (kind of) Y.

### Meronym

**Meronym** is the name of a constituent part of, the substance of, or a member of something. X is a meronym of Y if X is a part of Y.

Using the dropdown menu of the set of WordNet synsets for nouns and verbs, you will need to select the starting keyword(s) (synsets) that the script will use to traverse the database in order to provide the list. **Multiple starting synsets are allowed.**

Thus, you can construct a list of **social actors** (i.e., human characters, groups, or organizations) by selecting **person** as starting point. However, if your research deals with **fairy tales** or **folk tales** (e.g., the story of _The Three Little Pigs_), animals may also be characters (e.g., a talking fox), so the starting keyword can be **animal**, with both **person** and **animal** as your combined keywords.

## + Reset Show

Pick a category, or type your own, in **Pick or type a category**. Press the **+ button** for multiple selections, the **Reset** button (or ESCape) to delete all values entered and start fresh, and **Show** to display all selected values.

Typing your own terms is particularly helpful if you want to restrict your search at a lower level, e.g. **ethnic group** instead of **person** to obtain a much shorter list of terms. Press **OK** when finished entering YOUR own values.

### Input

**No input**. All that is required for this option is the starting keywords that you will have selected or entered.

### Output

In OUTPUT the script will create 2 csv files, one marked as _verbose_, containing five columns: a list of terms found (column 1), the selected WordNet category (column 2), the definition of each term’s sense (column 3), how often the term occurs with that sense in WordNet’s sense-tagged texts, the semantic concordance (column 4: _person_ 6833 times, _someone_ 17), examples of use (column 5). Each filename contains the synset used for searching the database, e.g., NLP_WordNet_DOWN_social-list.csv and NLP_WordNet_DOWN_social-list-verbose.csv when the synset _social_ is used.

| Term | WordNet Category | Definition | Frequency | Examples |
|---|---|---|---|---|
| person | person | a human being | 6833 | there was too much for one person to do |
| individual | person | a human being | 51 | there was too much for one person to do |
| someone | person | a human being | 17 | there was too much for one person to do |
| somebody | person | a human being | 0 | there was too much for one person to do |
| mortal | person | a human being | 2 | there was too much for one person to do |

The other csv file lists the terms found (Term) and the category searched (WordNet Category).

| Term | WordNet Category |
|---|---|
| person | person |
| individual | person |
| someone | person |
| somebody | person |
| mortal | person |
| soul | person |

## Zoom OUT/UP option: Aggregate

The Zoom OUT/UP option takes the opposite direction: the script uses the WordNet lexicon database to aggregate a list of terms (NOUNS or VERBS) contained in an input csv file into top-level synsets (e.g., run, flee, walk, ... aggregated as verbs of motion).

The algorithm uses hypernymy to go UP the hierarchy (WordNet also records holonymy, defined below for reference).

### Hypernymy

**Hypernym** is the generic term used to designate a whole class of specific instances. Y is a hypernym of X if X is a (kind of) Y.

### Holonym

Holonym is the name of the whole of which the meronym names is a part. Y is a holonym of X if X is a part of Y.

## Caveats

1. Unfortunately, there is no easy way to aggregate at levels lower than the top synsets. WordNet is a linked graph where each node is a synset and synsets are interlinked by means of conceptual-semantic and lexical relations. In other words, it is not a simple tree structure: there is no way to tell at which level the synset is located at. For example, the synset “anger” can be traced from top level synset “feeling” and follows the path: feeling -> emotion ->anger. But it can also be traced from top level synset “state” and follows the path: state -> condition -> physiological condition -> arousal -> emotional arousal -> anger. In the first case, “anger” is at level 3 (assuming “feeling” and or other top synsets are level 1). In the second case, “anger” is at level 6. Programmatically, if one gives users more freedom to control the level of aggregating up, it is hard to build a user-friendly communication protocol. If the user wants to aggregate up to level 3 (two levels below the top synset), then should “anger” be considered as a level 3 synset? Does the user want “anger” to be considered as a level 3 synset? Since there is no clear definition of how far away a synset is from the root (top synsets), our algorithm aggregates all the way up to root.

2. For VERBS, the “stative” category includes the auxiliary “be” probably making up the vast majority of stative verbs. Similarly, the category “possession” include the auxiliary “have” (and “get”). You may wish to exclude these auxiliary verbs from frequencies. The NLP Suite provides frequencies for WordNet verb aggregated with and without auxiliaries.

## Input

In **INPUT**, the Zoom OUT/UP (classify/aggregate lemmatized words in csv file) option expects a **csv file** whose first column lists the lemmatized NOUNS or VERBS to be aggregated; the Zoom OUT/UP (aggregate nouns & verbs from input text document(s) into WordNet, VerbNet, FrameNet categories) option takes your txt files directly. The question is: where do you get a list of nouns and words that you wish to aggregate? A good start is your CoNLL table, obtained from running the Parsers & annotators GUI, which builds the table with the NLP package you selected in the NLP Suite setup (Stanford CoreNLP, Stanza, or spaCy).

### Nouns & verbs from the CoNLL table

In a Stanford CoreNLP table nouns have POSTAG values NN* and verbs VB*; in a Stanza or spaCy table, which use the Universal tags, NOUN or PROPN and VERB or AUX. Below are the first verbs obtained this way from the five sample newspaper articles in lib/sampleData.

| Verbs |
|---|
| abandon |
| abduct |
| accompany |
| accord |
| accrue |
| achieve |
| acquire |
| adapt |
| adduce |
| allow |

What kind of verbs are they? Can we aggregate them into a smaller set of verb classes? Indeed. We can do that by using the Zoom OUT/UP option.

## Output

In **OUTPUT** the script will create a csv file (NLP_WordNet_UP_NOUN_… or NLP_WordNet_UP_VERB_…) with the original nouns/verbs, their aggregate WordNet category, and the intermediate synsets on the way up, as shown in the figure below (first two columns), plus a …_frequency.csv file with the number of words in each category.

| Word | WordNet Category | Intermediate synset 1 |
|---|---|---|
| 1750s | time | 1750s.n.01 |
| afghanistan | location | afghanistan.n.01 |
| alfred | person | alfred.n.01 |
| amsterdam | location | amsterdam.n.01 |
| anne | person | anne.n.01 |
| anthony | person | antony.n.01 |
| antichrist | person | antichrist.n.01 |
| baltimore | location | baltimore.n.01 |
| bar | artifact | barroom.n.01 |
| beethoven | person | beethoven.n.01 |

## Limitations and further work

The DBpedia ontology classes ([mappings.dbpedia.org/…/classes](http://mappings.dbpedia.org/server/ontology/classes/)) or Schema ontology classes ([schema.org/docs/full.html](https://schema.org/docs/full.html)) may provide ways to aggregate the data in a way that it is more meaningful for your work.

# Verbs

Suppose you are working on a project of gay men personal stories. Many of the verbs may be verbs of violence, violence experienced by the narrators for their gender, verbs such as kick, punch, knife, push, slap. But, hopefully, more verbs will be verbs of caring such as hug, kiss, hold. All of these different types of verbs are classified in WordNet as **contact**. But you would probably want to distinguish between verbs of **violence** and verbs of **physical affection**. Similarly, verbs such as tell, say, mutter, write, telephone are all classified as **communication.** But your research needs may require a distinction between **oral communication** and **written communication.**

# Nouns

The same is true for nouns. If you are studying stories and you are interested in changing scene (time and space) and the characters who act in the different scenes, such nouns as school, shop, restaurant, church are all classified as **artifact;** but what you need is to recognize these artifacts as locations (home and park are classified as both).

# Recommendation

So… do get a broad distribution of verbs and nouns by WordNet high-level synsets. But once you have your list, you may want to filter it further into lower-level categories better suited for your project. Unfortunately, you may have to do this work yourself.

**So… use WordNet by all means to get a first distribution**

## Zoom OUT/UP by Sentence Index

This option is in the CoNLL table analyzer GUI, under Advanced CoNLL analyses. It allows you to plot the aggregate WordNet categories for nouns or verbs by sentence index to give you a more fine-grained linguistic view of your text.

### Input

In INPUT, the script expects a csv CoNLL table, which you select in the IO widgets at the top of the GUI. It builds the WordNet classification of the table’s lemmas itself (a Zoom OUT/UP run for the selected Knowledge base and NOUN/VERB) and asks you for a dictionary csv only if that yields nothing.

### Output

In OUTPUT, the script produces a csv file and an Excel line plot of the aggregate WordNet categories by sentence index. Here is an example of the line plot (drawn with Plotly) for the four most frequent noun categories in the first sample article.

![](media/TIPS_NLP_WordNet/wordnet_by_sentence.png)

## Proper/improper nouns

WordNet exports values with a lowercase or uppercase first letter depending on whether they are improper or proper names. Thus, the list you obtain from running the Zoom IN/DOWN option with ‘person’ as synset for nouns looks like this (you will find that list in the lib/wordLists subdirectory of the NLP Suite with the name social-actor-list.csv). To keep only proper or only improper nouns, sort the csv file by its first column or filter it in the Data manipulation GUI.

| Term |
|---|
| 1st\_Baron\_Beaverbrook |
| 1st\_Baron\_Verulam |
| 1st\_Earl\_Attlee |
| 1st\_Earl\_Baldwin\_of\_Bewdley |
| 1st\_Earl\_of\_Balfour |
| 1st\_lieutenant |
| 1st\_Viscount\_Montgomery\_of\_Alamein |
| 2nd\_lieutenant |
| A.\_A.\_Michelson |
| A.\_A.\_Milne |

# References

- Princeton University. 2010. “About WordNet.” WordNet. Princeton University.

- Fellbaum, Christiane. 1998. _WordNet: An Electronic Lexical Database_. Cambridge, MA: MIT Press.

- Fellbaum, Christiane. 2005. “WordNet and WordNets.” In: Brown, Keith et al. (eds.), _Encyclopedia of Language and Linguistics_, Second Edition, Oxford: Elsevier, 665–670.

- Miller, George Armitage, Richard Beckwith, Christiane Fellbaum, Derek Gross, Katherine J. Miller. 1990. “Introduction to WordNet: An On-line Lexical Database.” _International Journal of Lexicography_, Vol. 3, pp. 235-244. Revised August 1993.

- Miller, George A. 1995. “WordNet: A Lexical Database for English.” _Communications of the ACM_ Vol. 38, No. 11: 39-41.

See also:

- Baccianella, Stefano, Andrea Esuli, and Fabrizio Sebastiani. 2010. “SentiWordNet 3.0: An Enhanced Lexical Resource for Sentiment Analysis and Opinion Mining.” In _Proceedings of the 7th Conference on Language Resources and Evaluation (LREC’10)_, Valletta, MT, 2010, pp. 2200–2204.
