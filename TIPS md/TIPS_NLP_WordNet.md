---
title: "WordNet"
---

# WordNet

# WordNet: What is it?

According to the WordNet website (https://WordNet.princeton.edu/):

WordNet® is a large lexical database of English. Nouns, verbs, adjectives and adverbs are grouped into sets of cognitive synonyms ( **synsets** ), each expressing a distinct concept. Synsets are interlinked by means of conceptual-semantic and lexical relations. The resulting network of meaningfully related words and concepts can be navigated with the browser. WordNet is also freely and publicly available for download. WordNet's structure makes it a useful tool for computational linguistics and natural language processing.

WordNet superficially resembles a **thesaurus** , in that it groups words together based on their meanings. However, there are some important distinctions. First, WordNet interlinks not just word forms—strings of letters—but specific senses of words. As a result, words that are found in close proximity to one another in the network are semantically disambiguated. Second, WordNet labels the semantic relations among words, whereas the groupings of words in a thesaurus does not follow any explicit pattern other than meaning similarity.

# _Single words & collocations_

The WordNet databases comprises both single words or combinations of two or more words that typically come together with a specific meaning ( _collocations_ , e.g., coming out, shut down, thumbs up, stand in line, customs duty). Over 80% of terms in the WordNet database are collocations, at least at the time of Miller et al.’s _Introduction to WordNet_ manual (1993, p. 2). For the English language (but WordNet is available for some 200 languages) the database contains a very large set of terms. The most **up-to-date numbers of terms** are given in <https://WordNet.princeton.edu/documentation/wnstats7wn>

![](media/TIPS_NLP_WordNet/0002-03.png)

# _Limitations_

1. WordNet includes the lexical categories nouns, verbs, adjectives and adverbs but **WordNet ignores prepositions, determiners and other function words** .

2. **WordNet is better suited to account for concrete concepts than for abstract concepts.** It is much easier to create hyponyms/hypernym relationships between “conifer” as a type of “tree”, a “tree” as a type of “plant”, and a “plant” as a type of “organism”. Not so easy to classify emotions like “fear” or “happiness” into

hyponyms/hypernym relationships.

3. **The NLP Suite implementation of WordNet does not include adjectives and adverbs.**

# _WordNet API_

http://WordNetweb.princeton.edu/perl/webwn?s=&sub=Search+WordNet&o2=1&o0=1&o8= 1&o1=1&o7=1&o5=1&o9=&o6=1&o3=1&o4=1&h=0

![](media/TIPS_NLP_WordNet/0003-04.png)

# A WordNet GUI

When you run in command line python NLP_main.py, under General tools, Data & File Handling Tools, select the option File manager (Merge, Split) to open the File manager GUI.

![](media/TIPS_NLP_WordNet/0004-00.png)

You can also run directly in command line python WordNet_main.py to open that same GUI.

Once active, the WordNet GUI provides several options.

# WordNet: What can you use it for?

There are two main functions you can perform with the NLP Suite WordNet script: disaggregate and aggregate.

1. **Disaggregate.** You can get listings of individual entries of larger aggregate categories or synsets. Searching WordNet starting with the synset ‘person’ will export a list of some 19,000 proper and improper names of individuals, groups, and organizations. **You will find that list in the lib subdirectory of the NLP Suite with the name social-actor-list.csv.**

2. **Aggregate.** Conversely, given a list of words, nouns or verbs, you can find out how WordNet would aggregate them in larger categories (e.g., run, walk, amble classified as verbs of _motion_ ).

# _The MIT engine behind the GUI_

We developed a Java tool based on MIT JWI (Java WordNet Interface) - https://projects.csail.mit.edu/jwi/. We imported MIT JWI and implemented a depth-first search (DFS) in Java to construct comprehensive lists (e.g., of social actors). The ZOOM IN/DOWN and ZOOM OUT/UP connect to the MIT Java script by allowing users to search the WordNet database either by top synsets (25 Nouns and 15 Verbs) or by one or more words (or collocations, i.e., combinations of multiple words<sup>i</sup> ) of their choice. If the user selects a top synset, the Java algorithm uses the MIT JWI library to go through every word in the WordNet database and filter out all the words that are under a chosen category. Alternatively, if the user inputs several search words, the Java algorithm uses DFS to recursively find all hyponyms of the search words. In DFS, we first push into a stack all source words (i.e., we insert each source word at the top of the stack). We then pop a word for searching (i.e., we remove the word from the top of the stack) and add all its hyponyms into the stack. Since a word can have

multiple meanings in the WordNet database, including quite rare meanings, we include only the 3 most frequent meanings and the hyponyms under these frequent meanings. We repeat this process until there are no more words in the stack, i.e., we have searched all possible hyponyms. Thus, a search based on the top noun synset ‘person’ will export a list of some 19,000 proper and improper names of individuals, groups, and organizations. Searching for ‘animal’ will lead to a similar list of over 14,000 entries. Since proper nouns have an uppercase first letter and improper nouns have a lower-case first letter, we can use these features to export proper nouns or improper nouns selectively.

# GUI WordNet options

Let’s take a look in detail how these options can be implemented by focusing on the various GUI widgets.

# _WordNet category (synset): Nouns & Verbs_

The NLP Suite implementation of WordNet focuses on two of the four synset types (Noun and Verb, at the exclusion of adjectives and adverbs).

You will need to select the synset type to work with.

# There are 25 TOP NOUN synsets in WordNet and 15 TOP VERB synsets.

The 25 top noun synsets are: **act, animal, artifact, attribute, body, cognition, communication, event, feeling, food, group, location, motive, object, person, phenomenon, plant, possession, process, quantity, relation, shape, state, substance, time** .

The 15 top verb synsets are: **body, change, cognition, communication, competition, consumption, contact, creation, emotion, motion, perception, possession, social, stative, weather.**

Both IN/DOWN and OUT/UP scripts are written in Java and rely on the MIT JWI (Java WordNet Interface) to interface with WordNet (https://projects.csail.mit.edu/jwi/).

# _Zoom IN/DOWN option: Disaggregate_

This option allows you to find **disaggregated lists of values** , like using a microscope to zoom in on something.

# _Keyword (synset)_

The script uses the WordNet lexicon database to provide a list of terms associated to a starting keyword (synset) in a lexical hierarchy. From that starting point, the algorithm will navigate down into all the subcategories of a synset.

WordNet uses hyponymy and meronymy to go DOWN the hierarchy to find items in categories.

_Hyponym_

**Hyponym** is the specific term used to designate a member of a class. X is a hyponym of Y if X is a (kind of) Y.

_Meronym_

**Meronym** is the name of a constituent part of, the substance of, or a member of something. X is a meronym of Y if X is a part of Y.

Using the dropdown menu of the set of WordNet synsets for nouns and verbs, you will need to select the starting keyword(s) (synsets) that the script will use to traverse the database in order to provide the list. **Multiple starting synsets are allowed.**

Thus, you can construct a list of **social actors** (i.e., human characters, groups, or organizations) by selecting **person** as starting point. However, if your research deals with **fairy tales** or **folk tales** (e.g., the story of _The Three Little Pigs_ ), animals may also be characters (e.g., a talking fox), so the starting keyword can be **animal** , with both **person** and **animal** as your combined keywords.

# _+ RESET SHOW_

You will need to press the **+ button** for multiple selections and press the **RESET** button (or ESCape) to delete all values entered and start fresh. The button **SHOW** to display all selected values.

_YOUR keyword(s)_

You can also enter one or more, comma separated, terms into the **YOUR keyword(s)** field, ignoring the pre-selected keywords. This option is particularly helpful if you want to restrict your search at a lower level, e.g. **ethnic group** instead of **person** to obtain a much shorter list of terms. Press **OK** when finished entering YOUR own values.

_Input_

**No input** . All that is required for this option is the starting keywords that you will have selected or entered.

_Output_

In OUTPUT the script will create 2 csv files, one marked as _verbose_ , containing five columns: a list of terms found (column 1), the selected WordNet category (column 2), definitions of the category (column 3), frequency of senses of lemma that are ranked according to their frequency of occurrence in semantic concordance texts (column 4), examples of use (column 5). Each filename contains the synset used for searching the database, e.g., NLP_WordNet_DOWN_verb.social-list.csv when the verb synset _social_ is used.

![](media/TIPS_NLP_WordNet/0007-00.png)

The other csv file contains a one-column list of distinct terms in the searched synset.

![](media/TIPS_NLP_WordNet/0007-02.png)

# _Zoom OUT/UP option: Aggregate_

The Zoom OUT/UP option takes the opposite direction: the script uses the WordNet lexicon database to aggregate a list of terms (NOUNS or VERBS) contained in an input csv file into top-level synsets (e.g., run, flee, walk, ... aggregated as verbs of motion).

The algorithm uses both ypernymy and holonymy to go UP the hierarchy.

_Ypernymy_

**Hypernym** is the generic term used to designate a whole class of specific instances. Y is a hypernym of X if X is a (kind of) Y.

_Holonym_

Holonym is the name of the whole of which the meronym names is a part. Y is a holonym of X if X is a part of Y.

# _Caveats_

1. Unfortunately, there is no easy way to aggregate at levels lower than the top synsets. WordNet is a linked graph where each node is a synset and synsets are interlinked by means of conceptual-semantic and lexical relations. In other words, it is not a simple tree structure: there is no way to tell at which level the synset is located at. For example, the synset “anger” can be traced from top level synset “feeling” and follows the path: feeling -> emotion ->anger. But it can also be traced from top level synset “state” and follows the path: state -> condition -> physiological condition -> arousal -> emotional arousal -> anger. In the first case, “anger” is at level 3 (assuming “feeling” and or other top synsets are level 1). In the second case, “anger” is at level 6. Programmatically, if one gives users more freedom to control the level of aggregating up, it is hard to build a user-friendly communication protocol. If the user wants to aggregate up to level 3 (two levels below the top synset), then should “anger” be considered as a level 3 synset? Does the user want “anger” to be considered as a level 3 synset? Since there is no clear definition of how far away a synset is from the root (top synsets), our algorithm aggregates all the way up to root.

2. For VERBS, the “stative” category includes the auxiliary “be” probably making up the vast majority of stative verbs. Similarly, the category “possession” include the auxiliary “have” (and “get”). You may wish to exclude these auxiliary verbs from frequencies. The NLP Suite provides frequencies for WordNet verb aggregated with and without auxiliaries.

# _Input_

In **INPUT** , the script expects a **one-column csv file** containing a list of NOUNS or VERBS to be aggregated. The question is: where do you get a list of nouns and words that you wish to aggregate? A good start is your CoNLL table, obtained from running the parsers_annotators_main.py script, which builds the table with the NLP package you selected in the NLP Suite setup (Stanford CoreNLP, Stanza, or spaCy).

Nouns & verbs from the CoNLL table

NOUNS WOULD HAVE POSTAG VALUES NN* AND VERBS VB*. Below, is the list of verbs obtained this way from Murphy’s story of _Miracles Thicker than Fog._

![](media/TIPS_NLP_WordNet/0009-00.png)

What kind of verbs are they? Can we aggregate them into a smaller set of verb classes? Indeed. We can do that by using the Zoom UP/OUT option.

# _Output_

In **OUTPUT** the script will create a **two-columns csv file** that contains the original nouns/verbs and their aggregate WordNet values, as shown in the figure below.

![](media/TIPS_NLP_WordNet/0010-00.png)

_Limitations and further work_

The DPpedia ontology classes (http://mappings.dbpedia.org/server/ontology/classes/) or Schema ontology classes (https://schema.org/docs/full.html) may provide ways to aggregate the data in a way that it is more meaningful for your work.

# Verbs

Suppose you are working on a project of gay men personal stories. Many of the verbs may be verbs of violence, violence experienced by the narrators for their gender, verbs such as kick, punch, knife, push, slap. But, hopefully, more verbs will be verbs of caring such as hug, kiss, hold. All of these different types of verbs are classified in WordNet as **contact** . But you would probably want to distinguish between verbs of **violence** and verbs of **physical affection** . Similarly, verbs such as tell, say, mutter, write, telephone are all classified as **communication.** But your research needs may require a diction between **oral communication** and **written communication.**

# Nouns

The same is true for nouns. If you are studying stories and you are interested in changing scene (time and space) and the characters who act in the different scenes, such nouns as school, shop, restaurant, church are all classified as **artifact;** but what you need is to recognize these artifacts as locations (home and park are classified as both).

# Recommendation

So… do get a broad distribution of verbs and nouns by WordNet high-level synsets. But once you have your list, you may want to filter it further into lower-level categories better suited for your project. Unfortunately, you may have to do this work yourself.

**So… use WordNet by all means to get a first distribution**

# _Zoom OUT/UP by Sentence Index_

The option allows you to plot the aggregate WordNet categories for nouns or verbs by sentence index to give you a more in-grained linguistic view of your text.

_Input_

In INPUT, the script expects 2 csv files:

1. a csv CoNLL file; you select this file in the IO widgets at the top of the GUI;

2. a csv dictionary file containing the WordNet classification of words, in lemma form, into higher-level aggregates; you will be prompted to select this csv file when you tick the checkbox.

# The 2 csv files (CoNLL, WordNet dictionary) must have been computed from the same input txt file.

_Output_

In OUTPUT, the script produces a csv file and an Excel line plot of the aggregate WordNet categories by sentence index. Here is an example of the line plot based on Murphy’s text.

![](media/TIPS_NLP_WordNet/0012-00.png)

# _Proper/improper nouns_

WordNet will export values in lowercase or uppercase first letter depending upon they are proper or improper names. Thus, the list of some 19,000 terms you obtain from running the Zoom IN/DOWN option with ‘person’ as synset for nouns looks like this **(you will find that list in the lib subdirectory of the NLP Suite with the name social-actor-list.csv).**

![](media/TIPS_NLP_WordNet/0013-00.png)

The two checkboxes for proper and improper nouns allow you to filter out the two separately.

# _Input_

In INPUT the function expects a csv file of NOUNs generated by the ZOOM IN/DOWN function (whether simple or verbose).

# _Output_

In OUTPUT, the function saves a csv file with only either proper or improper nouns, as identified by a first letter upper/lower case.

The first column of the dictionary file, whether simple or verbose, will always be used for extracting values.

# References

Princeton University “About WordNet.” WordNet. Princeton University. 2010.

- Fellbaum, Christiane. 1998. _WordNet: An Electronic Lexical Database_ . Cambridge, MA: MIT Press.

- Fellbaum, Christiane. 2005. “WordNet and WordNets.” In: Brown, Keith et al. (eds.), _Encyclopedia of Language and Linguistics_ , Second Edition, Oxford: Elsevier, 665670.

- Miller, George Armitage, Richard Beckwith, Christiane Fellbaum, Derek Gross, Katherine J. Miller. 1990. “Introduction to WordNet: An On-line Lexical Database.” _International Journal of Lexicography_ , Vol. 3, pp. 235-244. Revised August 1993.

- Miller, George A. 1995. “WordNet: A Lexical Database for English.” _Communications of the ACM_ Vol. 38, No. 11: 39-41.

See also:

- Baccianella, Stefano, Andrea Esuli, and Fabrizio Sebastiani. 2010. “SentiWordNet 3.0: An Enhanced Lexical Resource for Sentiment Analysis and Opinion Mining.” In _Proceedings of the 7th Conference on Language Resources and Evaluation (LREC'10)_ , Valletta, MT, 2010, pp. 2200–2204.

i The WordNet databases comprises both single words or combinations of two or more words that typically come together with a specific meaning (collocations, e.g., coming out, shut down, thumbs up, stand in line, customs duty). Over 80% of terms in the WordNet database are collocations, at least at the time of Miller et al.’s Introduction to WordNet manual (1993, p. 2). For the English language (but WordNet is available for some 200 languages) the database contains a very large set of terms. The most up-to-date numbers of terms are given in <https://WordNet.princeton.edu/documentation/wnstats7wn.>
