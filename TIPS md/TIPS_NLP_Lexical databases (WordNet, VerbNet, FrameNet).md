---
title: "Lexical databases (WordNet, VerbNet, FrameNet)"
---

Lexical databases group words by meaning. With them you can climb from words to categories (*run*, *walk*, *flee* are all verbs of *motion*) and come down from a category to its words (*person*: *police*, *woman*, *senator*). Climbing up, **zoom out**, tells you what your corpus talks about in general terms: how many of its verbs are of motion, of contact, of communication. Coming down, **zoom in**, builds a word list to search for: every kind of person WordNet knows, as a list of social actors.

The **WordNet, VerbNet & FrameNet** window does both, with three resources that group words in different ways.

# The three lexical databases

## WordNet (Miller, Princeton)

WordNet is a large lexical database of English in which nouns, verbs, adjectives and adverbs are grouped into synsets (sets of cognitive synonyms, each expressing one concept) and interlinked in a hierarchy by conceptual and lexical relations. Unlike a thesaurus, WordNet links specific word senses (so neighbors are sense-disambiguated) and labels the relations between them.

Many WordNet entries are collocations (multi-word expressions such as coming out, stand in line, customs duty). The NLP Suite uses the noun and verb synsets only (it ignores adjectives, adverbs and function words).

Because WordNet is hierarchical, aggregation climbs up via hypernymy (X is a kind of Y) and holonymy (X is a part of Y), while disaggregation descends via hyponymy and meronymy. There are 25 top-level noun synsets and 15 top-level verb synsets.

25 top noun synsets: act, animal, artifact, attribute, body, cognition, communication, event, feeling, food, group, location, motive, object, person, phenomenon, plant, possession, process, quantity, relation, shape, state, substance, time.

15 top verb synsets: body, change, cognition, communication, competition, consumption, contact, creation, emotion, motion, perception, possession, social, stative, weather.

The NLP Suite reads WordNet through NLTK. A search from the noun synset ‘person’ yields some 19,000 proper and improper names of individuals, groups and organizations (saved as social-actor-list.csv in the lib/wordLists subdirectory); ‘animal’ yields over 14,000. Because proper nouns have an upper-case initial and improper nouns a lower-case initial, the two can be separated by case (see **Words with capital initial (proper nouns)** in [Style analysis](<TIPS_NLP_Style analysis.pdf>)).

**Aggregation levels.** WordNet is a linked graph, not a simple tree, so a synset can sit at different depths along different paths (e.g., ‘anger’ is reachable as feeling → emotion → anger, but also via state → ... → anger). Zoom out normally climbs all the way to the 25 noun and 15 verb top synsets. It can also stop at lower synsets you choose in the **Category** field: each word climbs to the nearest of them, so *person* and *artifact* give violence against people against violence against things. (The field shows only with **Zoom in/down** ticked, so for now both run.)

## VerbNet (based on Levin; built by Palmer group)

Beth Levin, in _English Verb Classes and Alternations_ (1993), made the foundational observation behind VerbNet: verbs that share the same set of syntactic *alternations* (the grammatical frames they can and cannot appear in) tend to share components of *meaning*. For instance, break, shatter and crack all allow the causative/inchoative alternation (‘John broke the vase’ / ‘the vase broke’) and form a coherent semantic class. Levin used this syntactic behaviour to sort about 3,000 English verbs into classes.

VerbNet (Kipper Schuler, Palmer et al., University of Colorado) turns Levin’s classes into a computational lexicon: each class (e.g., murder-42.1) lists its member verbs together with thematic roles (Agent, Patient, ...) and the syntactic frames in which they occur. VerbNet covers *verbs* only.

## FrameNet (Fillmore, Berkeley)

FrameNet is built on Charles Fillmore’s frame semantics: a word’s meaning can only be understood against a *frame*, a schematic situation with participant roles called frame elements. The verb buy evokes a Commerce frame with a Buyer, Seller, Goods and Money. FrameNet (Baker, Fillmore & Lowe, 1998) catalogues these frames and the lexical units (words) that evoke them. It covers *nouns* and *verbs*, including event nouns such as assassination.

|  | WordNet | VerbNet | FrameNet |
|----|----|----|----|
| organizing unit | synset | verb class | frame |
| how many | ~117,000 synsets (25/15 top) | 429 classes | 1,221 frames |
| parts of speech | noun, verb | verb only | noun, verb |
| grouping principle | conceptual synonymy / hierarchy | Levin syntactic alternations | Fillmore situational frames |

## Are these categories hierarchical? (can you zoom down to finer ones?)

The three are organized very differently, which matters when you want to drill from a broad category into more refined ones:

|  | Structure | Zoom down to finer categories? |
|----|----|----|
| WordNet | Deep is-a hierarchy (hypernym → hyponym) | Yes, many levels. For example, person is 7+ levels deep on the noun side, and you can keep descending to ever-finer synsets. This is WordNet’s defining structure and what zoom in uses. |
| VerbNet | Shallow: 237 top classes + 192 subclasses | One to two levels, e.g. admire-31.2 → subclass admire-31.2-1. Subclasses keep the parent’s core meaning but add syntactic/role restrictions. (The decimal numbering, e.g. 42.1/42.2, is sibling refinement; the -1 suffix is the actual subclass step.) |
| FrameNet | Network (DAG) of typed frame relations | Partly: the Inheritance relation gives narrower children (e.g. Killing → Execution), but a frame can have several parents and other relation types (Using, Causative_of, Subframe, Precedes), so it is a graph, not a clean tree. |

In short: WordNet is genuinely, deeply hierarchical; VerbNet has a thin class→subclass hierarchy; FrameNet is a relational network in which ‘inherits-from’ is only one of several links.

# Disambiguation: why the SRL route matters (Palmer / SemLink)

A bare verb is polysemous: hang belongs to several VerbNet classes, and lynch may be missing from a class entirely. Looking up a lemma in isolation therefore gives noisy results (the window's VerbNet and FrameNet look-ups take the first class or frame, and warn about it).

The accurate path starts from a disambiguated predicate *sense*, obtained through Semantic Role Labeling (SRL; it runs only when the NLP Suite runs from source code, not in the downloaded zip). This is made possible by Martha Palmer’s work:

- PropBank (Palmer, Gildea & Kingsbury, 2005) annotates each verb sense with its semantic roles, which is the layer an SRL system predicts.

- SemLink (Palmer, 2009) is the bridge mapping PropBank sense ↔ VerbNet class ↔ FrameNet frame.

So once SRL tags a predicate with its PropBank sense, SemLink resolves the *correct* VerbNet class and FrameNet frame for that occurrence (e.g., murder.01 → VerbNet 42.1 → FrameNet Killing) without guessing from the bare lemma. VerbNet/FrameNet aggregation is therefore most reliable when fed from SRL output rather than a raw word list.

# Using the window

- **Words**: **NOUN** or **VERB**. **Knowledge base**: **WordNet**, **VerbNet**, **FrameNet** or **All** (every resource that applies; VerbNet is skipped for nouns).
- **Zoom in/down to find related words**: choose or type a **Category** (several with commas, Return adds each; untick one in the menu beside it). WordNet gives a synset's kinds and parts (*person* → *police*, *woman*); VerbNet the verbs of a class (*murder-42.1*) or of a verb's class; FrameNet the words of a frame (*Killing*). It needs no corpus, and writes a csv word list (for WordNet, with each word's definition), which becomes the INPUT csv file. *person* and *animal* together suit fairy tales, where a talking fox is a social actor.
- **Annotate the corpus with the words of a zoom in/down csv** marks those words, and their inflected forms, in an HTML copy of your texts.
- **Zoom out/up: classify the nouns or verbs of the input texts** classifies the words of your corpus. It reads them from the newest CoNLL table of the corpus (it offers **Parsers & annotators** if there is none).
- **Zoom out/up: classify the lemmatized words of a csv** does the same for a list of lemmas you chose with **Select INPUT csv file**, for instance the nouns or verbs listed by the **CoNLL table analyzer** (open it with the **CoNLL table analyzer** button; tick **Parse the corpus first** to parse it with the package in the setup).

Zoom out writes each word with its category, the categories' frequencies, and a chart. In WordNet, *stative* holds *be* and *possession* holds *have* and *get*: you may want to leave them out before you compare frequencies. WordNet's zoom out gives every word its first, most common sense; to read each word in its sentence first, see [Word sense disambiguation](<TIPS_NLP_Word Sense Disambiguation (WSD).pdf>).

# When to use which

- WordNet: conceptual, hierarchical grouping of nouns or verbs (social actors from person; motion verbs).

- VerbNet: verb classes grounded in syntactic behaviour (Levin); good for argument-structure / role analysis.

- FrameNet: situational frames and their roles; good for ‘what kind of event/scene’ analysis, and the only one with rich event-noun coverage.

# References

- Fellbaum, C. (ed.) (1998). _WordNet: An Electronic Lexical Database_. MIT Press. / Miller, G. A. (1995). WordNet: A Lexical Database for English. _Communications of the ACM_ 38(11).

- Levin, B. (1993). _English Verb Classes and Alternations: A Preliminary Investigation_. University of Chicago Press.

- Kipper Schuler, K. (2005). VerbNet: A Broad-Coverage, Comprehensive Verb Lexicon. PhD thesis, University of Pennsylvania.

- Baker, C. F., Fillmore, C. J., & Lowe, J. B. (1998). The Berkeley FrameNet Project. COLING-ACL.

- Palmer, M., Gildea, D., & Kingsbury, P. (2005). The Proposition Bank: An Annotated Corpus of Semantic Roles. _Computational Linguistics_ 31(1).

- Palmer, M. (2009). SemLink: Linking PropBank, VerbNet and FrameNet. Proc. Generative Lexicon Conference.
