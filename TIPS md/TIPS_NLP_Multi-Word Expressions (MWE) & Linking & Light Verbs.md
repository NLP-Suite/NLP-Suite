---
title: "Multi-word expressions, linking and light verbs"
---

# What are Multi-Word Expressions (MWE)?

Multi-word expressions are linguistic objects formed by two or more words that behave like a “unit” semantically. Their real meaning comes from considering the words together. Both nouns and verbs can come as MWEs (e.g., the noun “United States of America” or the verb “be in charge of” something, to “look tired”).

# Improving SVO Output Semantic Readability of Multi-Word Expressions (MWE)

To improve the readability of multi-word expressions (MWE), the SVO algorithm has several ways of dealing with MWEs, in order to capture the full meaning of these linguistics expressions.

1. For **nouns** (e.g., United States of America), the SVO algorithm relies on the **NER tags** “**entitymentions**” (“text”: “United States of America”), rather than the separate values in “word” or “originalText” (“United,” “States,” “of,” “America”) exported to the JSON file.

2. For **verbs**, in the absence of NER values which apply to nouns only, the SVO algorithm relies on functions to deal with **linking verbs** and **light verbs** (LV or LVC, Light Verb Construction), special cases of MWEs.

# What are Linking Verbs?

According to _The Oxford Learners’ Dictionary_ a linking verb is “a verb such as _be_ or _become_ that connects a subject with the adjective or noun (called the complement) that describes it.” According to the _Merriam-Webster Dictionary_, a linking verb is “an intransitive verb that connects a subject with a word or words in the predicate. The words ‘look’ in ‘you look tired’ and ‘are’ in ‘my favourite fruits are apples and oranges’ are linking verbs.” The _Cambridge Dictionary_ defines a linking verb as “a verb that connects the qualities of an object or person to that object or person.” Thus, in the sentence “My bags weigh 45 kg,” “weigh” is a linking verb.

## Examples of Linking Verbs

**Common linking verbs include “be,” “become,” “seem,” “appear,” “look,” “feel,” “smell,” “sound,” “taste,” “stay,” “grow,” “turn,” “prove,” and “remain.”**

# What are Light Verbs?

In linguistics, a **light verb is a verb that has little semantic content of its own** and forms a predicate with some additional expression, which is usually a noun. Common verbs in English that can function as light verbs are: _be, do, give, have, make, get,_ and _take_.

Light verbs are a subclass of multi-word expressions (MWE). Most light verb constructions in English include a noun and are sometimes called stretched verbs.

## Examples of LVCs

Some light verb constructions also include a preposition, e.g.

be happy for, be in charge of, be responsible for, be sick of, do the review of, do the cleaning, get support for, get support from, have a nap, have a smoke, have a conversation, give a presentation, give a hard time, give a hug, make a mistake, make a request, take a break, take a nap, take a picture, take a shower, take advantage of, take care of, take charge of, take into consideration.

# Editing LVCs & Linking files to improve CoreNLP output semantically

To improve the semantic readability of SVO from Stanford CoreNLP and Stanza, the NLP Suite provides three txt files that the user can edit for Linking verbs and LVCs. The files are stored in the lib/CoreNLP_enhanced_dependencies folder of the NLP Suite.

These files provide basic JSON templates to process special verb MWE.

**Notice**: while manually editing the JSON txt files, pay attention to the commas between each item in the dictionary and the indentation of “{}” and “[]” (indent = 4 when the json was created by code).

## Verb + preposition

File: lib/CoreNLP_enhanced_dependencies/verb_prep_json.txt

In the csv output of certain corpus, you may find that a verb’s object is not extracted, and there’s a preposition between the verb and the object.

For example, in the sentence “Then she put on her lynx jacket, almost <mark>stepped over me</mark> with a conventional excuse in pure Latin American Spanish, left without even saying good-bye or at least thanking me for all I had done to make our night together a happy one, and disappeared into the sun of today in the Amazon jungle of New York.”  (Strange Pilgrims, Gabriel Garcia Marquez, 1992), “me” is the object of the verb “step”, and there’s a preposition “over” between them. However, in the output, there’s no “step” in the verb column.

| S | V | O/A |
|---|---|---|
| she | put on | jacket |
| Someone? | saying | bye or thanking |
| Someone? | thanking | me |
| I | done | |
| I | make | night |
| I | disappeared | |

In this case, the verb-preposition collocation “step over” can be added in to the json file to help the algorithm extract certain verbs and objects:

1. Open the file, and check whether the preposition (“over” in this case) is among the keys of the json

```json
{
    "about": [
        "argue",
        "ask",
        "care",
        "complain",
        ...
    ],
    "at": [
        ...
```

2. If the preposition is in the keys, add “step” in the list, which is the content to each key.

3. If it’s not found, add the key and content (an empty list). It is better to add the key at the correct position in alphabetical order.

```json
    "on": [
        ...
        "play",
        "pride",
        "work"
    ],
    "over": [
    ],
    "to": [
        ...
```

4. add the verb.

```json
    "over": [
        "step"
    ],
```

## Verb + pseudo object + real object

File: lib/CoreNLP_enhanced_dependencies/LVC_verb_obj_obl_json.txt

In this sentence “The provisions of this MOU will not <mark>give rise to</mark> a <mark>right</mark> of any person to impede the execution of a request.”, “give rise to” should be considered as a **light verb construction** that plays the role of a verb, while “right” is its object. However, in the output, that light verb construction is not recognized:

| V | O/A |
|---|---|
| give | rise |

In this case, the light verb “give rise to” can be added in to the json file to help the algorithm extract certain verbs and objects:

1. Go to [corenlp.run](https://corenlp.run/) (or [stanfordnlp.github.io/CoreNLP/demo.html](https://stanfordnlp.github.io/CoreNLP/demo.html) and click the demo link), then paste the sentence containing that light verb and run it.

2. Check the dependencies:

![](media/TIPS_NLP_Multi_Word_Expressions_MWE_Linking_Light_Verbs/dep_give_rise.svg)

3. Open the txt file and find if the verb (“give” in this case) in the keys of the json. If it is, add an empty dictionary to its content, which is a list. If not, add the key and an empty list as its content.

```json
    "give": [
        {
        }
    ],
```

4. Check the dependencies:

i. since the dep of “rise” is obj and “give” is its syntactical head, add <mark>“obj”: “rise”</mark> to the dictionary

```json
    "give": [
        {
            "obj": "rise"
        }
    ],
```

ii. Find the dep of the object (“obl:to”), then split the deprel at “:”, use the first part as the key and second part as content, and add it to the dictionary (“obl”: “to”)

```json
    "give": [
        {
            "obj": "rise",
            "obl": "to"
        }
    ],
```

iii. In some cases, the verb is not the direct syntactical head of the object, such as in the LVC “take charge of”:

![](media/TIPS_NLP_Multi_Word_Expressions_MWE_Linking_Light_Verbs/dep_take_charge.svg)

In this case, the syntactical head of the real object “stage” is the pseudo object “charge”. If the real object is governed by a token whose syntactical head is the verb, add “downwards” as a key, and that token’s dep as the content (here the dep of “charge” is “obj”)

```json
    "take": [
        {
            "obj": "advantage",
            "obl": "of"
        },
        {
            "obj": "care",
            "obl": "of"
        },
        {
            "obj": "charge",
            "nmod": "of",
            "downwards": "obj"
        }
    ],
```

## LVCs that start with a linking verb

File: lib/CoreNLP_enhanced_dependencies/linking_verb_LVC_json.txt

Some LVCs start with a link verb, such as “be responsible for”, “be in charge of”. To recognize this LVCs:

1. Run Stanford CoreNLP online demo to visualize the dependency:

![](media/TIPS_NLP_Multi_Word_Expressions_MWE_Linking_Light_Verbs/dep_in_charge.svg)

![](media/TIPS_NLP_Multi_Word_Expressions_MWE_Linking_Light_Verbs/dep_responsible.svg)

2. Find the “ROOT” within this LVC, which is the token that is the syntactical head of all other tokens (except for the preposition) as well as the real object. For instance, in the LVC “in charge of”, “charge” is the syntactical head of “is”, “in”, “investigation”, but not the preposition “of”

3. Add root (“charge”, “responsible”) into the dictionary as a key, with a content of an empty list including an empty dictionary.

```json
    "charge": [
        {
        }
    ],
```

4. Add the other tokens of the LVC (except the preposition) to the empty dictionary, in the form token’s lemma: dep.

```json
    "charge": [
        {
            "be": "cop",
            "in": "case"
        }
    ],
```

5. Add the key “prep” in the dictionary, with the content of an empty list, then add the dep of the real object to the empty list.

```json
    "charge": [
        {
            "be": "cop",
            "in": "case",
            "prep": [
                "nmod:of"
            ]
        }
    ],
```

6. If sometimes an LVC whose information is stored into this file is not recognized, paste the original sentence to the online demo, and check the dep of the object:

![](media/TIPS_NLP_Multi_Word_Expressions_MWE_Linking_Light_Verbs/dep_responsible_gathering.svg)

For instance, in this sentence, the dep of the real object of the LVC “be responsible for” is “advcl:for” instead of “obl:for”, and the new dep “advcl:for” can be added to the content of the key “prep” in that LVC’s dictionary

```json
    "responsible": [
        {
            "be": "cop",
            "prep": [
                "obl:for",
                "advcl:for"
            ]
        }
    ]
```
