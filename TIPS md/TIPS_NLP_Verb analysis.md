---
title: "Verb analysis"
---

Verbs carry the action of a sentence, and four things about them can be read from the CoNLL table: their **tense** (when), their **voice** (whether the subject acts or is acted upon), their **modality** (whether something must, will or may happen) and their **mood**. Each says something about a text: whether it tells a story in the past or argues in the present, whether it names who acted, how certain it is. The share of verbs itself is a mark of style: writing with more verbs, especially auxiliaries, has been associated with women, writing with more nouns with men, and older writers use more future and fewer past tenses (Chung and Pennebaker 2007; see [Style analysis](<TIPS_NLP_Style analysis.pdf>)).

# Running it

In the **CoNLL table analyzer**, choose the table, tick **Basic CoNLL analyses** and choose **Verb analysis** (or **All analyses**). It writes, with a chart for each, the frequency of the verbs as written and as lemmas, of their POS tags, of their tense, of their voice, of the modal verbs, and of modality by class and by value.

# Tense

Tense refers to a measure of **time:** past, present, and future, although not all actions fit precisely into those three categories.  Some actions start in the past and go on into the present.

In the CoNLL table, tense is in the POS tags: VB the base form (*go*), VBD the past (*went*), VBG the gerund or present participle (*going*), VBN the past participle (*gone*), VBP and VBZ the present (*go*, *goes*). English marks the future with a modal (*will go*), counted under modality.

How does a text use verb tense? Is there a consistent use of time, i.e., does a text start in one time and stays in it or does it jump back and forth between tenses?

# Voice

A verb voice tells us whether the subject of a sentence is the actor (agent or sender) or is acted upon (patient or receiver). While agency (who does something) is _always_ present in a sentence constructed with an active verb, with passive verbs agency can be denied. For example, in the sentence “the police attacked the demonstrators” the syntactical subject and semantic role coincide (police); in the passive form of the sentence, “the demonstrators were attacked by the police”, subject (the demonstrators) and the semantic role of agent (the police) are different. In a passive voice, agency can be altogether omitted and still have a syntactically correct sentence (“the demonstrators were attacked”).

Active voice example:  John ate the apple.

Passive voice example:  The apple was eaten by John.

In the CoNLL table verb voice is found in the DEPREL (Dependency Relation) and HEAD columns. A verb is counted as passive when one of its own auxiliaries, the words whose HEAD is that verb, has the DEPREL “aux:pass” (passive auxiliary, e.g., “was” in “was eaten” and “been” in “has been eaten”; spaCy writes “auxpass”). A past participle (POSTAG “VBN”) with no auxiliary of its own that is joined by “and” or “or” to a passive one is passive too: in “was caught and eaten” both verbs are. All other verbs (POSTAG values starting with VB) are counted as active, including a past participle with no auxiliary (“the man called Ishmael”): nothing in the table marks it as passive. The auxiliaries themselves are not counted.

Until version 1.6.60 a single passive auxiliary made every later past participle passive, into the following sentences, and spaCy's tables counted no passive verbs at all.

## Passive voice and agency

Together with nominalization (i.e., the turning of a verb into a noun, e.g., the lynching, the attack, the rape), passive voices can be taken as a sign of **denial of agency**. In an active sentence, syntactic subject and semantic role of agent overlap and the agent is marked (“the police charged the demonstrators”, the police is both subject and agent); in a passive voice (“the demonstrators were charged by the police”), the subject is now the demonstrators and the agent is unmarked. Furthermore, the agent can be omitted altogether in a passive sentence and still produce a grammatically correct sentence (“the demonstrators were charged”). You may also run noun analysis on the use of passive nouns. Which nouns, particularly social actors, are used in the passive form?

See Franzosi et al. (2012).

# Modality

Modality refers to verbs expressing ability, possibility, permission and obligation. Examples of modal verbs in English are: can/could, may/might, must/need, will/would and shall/should/ought. Modality is about a speaker's or a writer's attitude towards the world. A speaker or writer can express certainty, possibility, willingness, obligation, necessity and ability by using modal words and expressions.

In the CoNLL table verb modality is found in the POSTAG (Part of Speech Tags) field with value: MD. We look at these FORM values to further classify modality in specific categories:

- Obligation: FORM = must, need, should, ought, shall
- Will/Would: FORM = will, ’ll, would, ’d
- Can/May: FORM = can, could, may, might

Each modal is counted in one class only. Can/May groups possibility, ability and permission, which only context can tell apart.

## Modality values

Halliday (1985, pp. 358, 362) classified modals into three degrees of _value_: high, median and low. High-value modal verbs are “must”, “ought to”, and “have to;” median-value modal verbs are “will”, “shall”, and “should;” low-value modal verbs are “can”, “could”, “may”, and “might”. The verb analysis counts as high-value the modals (POSTAG MD) must, ought and need, plus have to and be to followed by a verb (“have to go”, “is to leave”); as median-value will, would, shall, should, ’ll and ’d; and as low-value can, could, may and might. Upper and lower case count the same (Must, must). The three sets of modality values are associated with different levels of probability of an action (certain, probable, possible), of usuality (always, usually, sometimes), obligation (required, supposed, allowed), and inclination (determined, keen, willing).

# Mood

Verbs have several moods:

_Indicative_: used for statements of fact and for asking questions

_Subjunctive_: makes a statement contrary to fact (e.g., “If I were twenty, I would definitely go to college.” Unfortunately, the speaker happens to be sixty, so this is contrary to fact).

_Imperative_: expresses a request or command

_Conditional_: used for statements that are dependent on each other; one statement is true only if another statement is true.

Verb mood is not currently computed by the verb analysis; with Stanza, the feats column of the CoNLL table records each verb’s mood (e.g., Mood=Ind).

# Parsing errors

It should be noted that CoreNLP sometimes parses sentences wrongly which may lead to wrong counts. For instance, the sentence found in the sample database newspaper article, Atlanta Constitution_2-10-1888_2, “The negro was carried in to woods, and it is supposed he was hung or burned.” Is parsed in the following way:

![](media/TIPS_NLP_Verb_analysis/0003-11.png)

The word “hung” is parsed with POSTAG value “JJ”, i.e., adjective. Although, indeed “hung” can be an adjective (e.g., “a hung jury”), in this case it is a verb (past participle) like the word “burned”, correctly parsed. Parsers tag about 97% of words correctly on modern news, less on nineteenth-century prose: read the sentences behind your counts.

# References

- Argamon, Shlomo, Moshe Koppel, Jonathan Fine, and Anat Rachel Shimoni. 2003a. “Gender, Genre, and Writing Style in Formal Written Texts,” _Text_, Vol. 23, No. 3, pp. 321–346.

- Chung, Cindy and James Pennebaker. 2007. “The Psychological Functions of Function Words.” In: pp. 343-359, Klaus Fiedler (Ed.), _Social Communication_, New York: Psychology Press.

- Franzosi, Roberto, Gianluca De Fazio, and Stefania Vicari. 2012. “Ways of Measuring Agency and Action: An Application of Quantitative Narrative Analysis to Lynchings in Georgia (1875–1930).” In: pp. 1-41, Tim Liao (ed.), _Sociological Methodology_, Vol. 42.

- Halliday MAK (1994[1985]) _An Introduction to Functional Grammar. Second Edition_. London: Arnold.
