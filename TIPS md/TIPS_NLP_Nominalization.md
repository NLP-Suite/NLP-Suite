---
title: "Nominalization"
---

# Nominalization

## Nominalization: Definition

Nominalization, from the Latin _nomen_, noun, is the process of transformation of verbs into nouns (e.g., the lynching, the attack, the rape, the development, the construction).

Words that end in

- _ment_ or _ent_ (argument from argue),
- _ion_ (decision from decide, action from act),
- _ing_ (training from train, lynching from lynch, ruling from rule),
- _ence_ (interference from interfere),
- _ance_ (appearance from appear, resistance from resist, performance from perform),
- _al_ (approval from approve, arrival from arrive),

are often nominalizations.

**Adjectives** can also be nominalized with _ity_ ending (complexity from complex, similarity from similar, ability from able).

Franzosi et al. (2012) write:

> Nominalization—the transformation of verbs into nouns—is another major linguistic tool used to deny agency in discourse (Fairclough 1992:179–82). Thus, sentences like “Sam Hose was lynched by the mob,” “the mob stormed the jail” or “the mob attacked the negro” are nominalized as “the lynching of Sam Hose,” “the storming of the jail,” and “the attack on a negro,” where the agent “mob” disappears. Nominalization is commonly used in newspaper headlines to remove the perpetrators of despicable acts (Fowler et al. 1979:14; Billig 2008:785). Besides passivization, the article on Sam Hose’s lynching (our nominalization!) also makes use of nominalization: “He pleaded pitifully for his life while the mutilation was going on,” where the verb “mutilate” is transformed into the noun “mutilation”; as a result, agency is once again eliminated: The reader is unaware of who was mutilating whom. Like passivization, nominalization is not an inconsequential linguistic choice; it reveals underlying ideological practices aimed at maintaining unequal power relations (Billig 2008:786).

About nominalization, Moretti and Pestre write (2015:89):

> Opacity is hard to understand, so we will break it down into smaller units, beginning with its movement ‘away from concreteness’. In the passage from 2008, the terms action and cooperation belong to a class of words usually known as ‘nominalizations’, or ‘derived abstract nouns’; derived, in this case, from verbs: to ‘act’, to ‘cooperate’. In English, such terms are recognizable by their typical ending in -tion, -sion and -ment (implementation, extension, development . . . ); so, we extracted from the Reports all the words with such an ending and hand-checked the top 600 (to eliminate ‘station’, ‘cement’, and the like). … According to corpus linguistics, in academic prose the average frequency of nominalizations derived from verbs is 1.3 per cent. In the World Bank Reports, the frequency is near 3 per cent from the start, with a higher peak around 1950, and it keeps growing, slowly but steadily, plateauing at 4 per cent between 1980 and 2005, and dropping slightly thereafter.

## _Nominalization, passive voice, and agency_

Together with verb passive voices nominalization can be taken as a sign of **denial of agency**. In an active sentence, syntactic subject and semantic role of agent overlap and the agent is marked (“the police charged the demonstrators”, the police is both subject and agent); in a passive voice (“the demonstrators were charged by the police”), the subject is now the demonstrators and the agent is unmarked. Furthermore, the agent can be omitted altogether in a passive sentence and still produce a grammatically correct sentence (“the demonstrators were charged”).

As Biber et al. write (1998: 61ff): “in nominalizations, actions and processes are ‘separated from human participants’”; nominalizations “take(s) ‘actions and processes’ and turn them into ‘abstract objects’”.

**Do your documents show a differential use of nominalization and verb passive voice? Who is hidden behind these linguistic practices?**

## How the NLP Suite detects nominalization

The NLP Suite flags deverbal nominalizations — nouns derived from a verb (e.g., destruction from destroy, the lynching from to lynch) — using WordNet's derivational morphology (Fellbaum 1998), the standard, reproducible lexical-resource method.

For each text the scripts:

1. Tag and lemmatize every word with the Suite's configuration-aware basic-NLP layer — spaCy or Stanza, following your NLP-package setup — so the same detection works regardless of the parser you selected.

2. For every noun, query WordNet for a derivationally related form whose part of speech is verb. When such a base verb exists, the noun is a candidate nominalization, and the base verb is recorded (e.g., destruction → destroy).

3. Apply a derivation-direction constraint: only nouns that are longer than their related verb are kept, so the tool captures nouns derived from verbs and not the reverse. This removes spurious matches that WordNet's symmetric links would otherwise produce.

4. Optionally (the checkbox “Check the nominalized verb ending”), additionally filter candidates by their typical nominalization endings (-ing, -ion, -ent, -ance, -ence) and check them against an editable list, lib/wordLists/nominalized-verbs-list.csv, which you can extend with nominalizations that do not follow the standard endings.

## References

- Biber, Douglas, Susan Conrad, and Randi Reppen, 1998. _Corpus Linguistics: Investigating Language Structure and Use_, Cambridge, p. 60ff.

- Biber, Douglas, Stig Johansson, Geoffrey Leech, Susan Conrad, and Edward Finegan. 1999. _Longman Grammar of Spoken and Written English_, London, p. 325ff.

- Billig, Michael. 2008. “The language of critical discourse analysis: the case of nominalization.” _Discourse & Society_, 19: 783, DOI: 10.1177/0957926508095894

- Fellbaum, Christiane (ed.). 1998. _WordNet: An Electronic Lexical Database_. Cambridge, MA: MIT Press.

- Franzosi, Roberto, Gianluca De Fazio, and Stefania Vicari. 2012. “Ways of Measuring Agency and Action: An Application of Quantitative Narrative Analysis to Lynchings in Georgia (1875–1930).” In: pp. 1-41, Tim Liao (ed.), _Sociological Methodology_, Vol. 42.

- Moretti, Franco and Dominique Pestre. 2015. “BANKSPEAK: The Language of World Bank Reports.” _New Left Review_, Vol. 92, pp. 75-99.
