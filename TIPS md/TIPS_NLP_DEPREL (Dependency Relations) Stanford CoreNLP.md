---
title: "Dependency relations (DEPREL tags)"
---

# Stanford Dependency Relations (DEPREL)

**These notes provide a list of the Stanford Dependency Relations (DEPREL), with their acronym (as found in the DEPREL field of the CoNLL table), extended name, and longer definition.**

The notes are taken from the _Stanford typed dependencies manual_ by Marie-Catherine de Marneffe and Christopher D. Manning, September 2008, Revised for the Stanford Parser v. 3.5.2 in April 2015. Note that the CoNLL tables the NLP Suite produces today use the Universal Dependencies (UD) v2 labels, not the older Stanford Dependencies described here: dobj is now obj, nsubjpass is nsubj:pass, auxpass is aux:pass, csubjpass is csubj:pass, nn is compound, prep and pobj are replaced by obl, nmod and case, and vmod by acl or advcl. For the UD relations see the TIPS Universal dependencies and [universaldependencies.org/u/dep/all.html](https://universaldependencies.org/u/dep/all.html).

# 1. Introduction

The Stanford typed dependencies representation was designed to provide a simple description of the grammatical relationships in a sentence that can easily be understood and effectively used by people without linguistic expertise who want to extract textual relations. In particular, rather than the phrase structure representations that have long dominated in the computational linguistic community, it represents all sentence relationships uniformly as typed dependency relations. That is, as triples of a relation between pairs of words, such as “the subject of _distributes_ is _Bell_.” Our experience is that this simple, uniform representation is quite accessible to non-linguists thinking about tasks involving information extraction from text and is effective in relation extraction applications.

Here is an example sentence:

_Bell, based in Los Angeles, makes and distributes electronic, computer and building products._

For this sentence, the Stanford Dependencies (SD) representation is:

nsubj(makes-8, Bell-1) nsubj(distributes-10, Bell-1) vmod(Bell-1, based-3) nn(Angeles-6, Los-5) prep_in(based-3, Angeles-6) root(ROOT-0, makes-8) conj_and(makes-8, distributes-10) amod(products-16, electronic-11) conj_and(electronic-11, computer-13) amod(products-16, computer-13) conj_and(electronic-11, building-15) amod(products-16, building-15) dobj(makes-8, products-16) dobj(distributes-10, products-16)

These dependencies map straightforwardly onto a directed graph representation, in which words in the sentence are nodes in the graph and grammatical relations are edge labels.

**Document overview:** Section 2 defines the grammatical relations; section 3 shows the taxonomic hierarchy over them.

# 2. Definitions of the Stanford typed dependencies

The current representation contains approximately 50 grammatical relations (depending slightly on the parser options). The dependencies are all binary relations: a grammatical relation holds between a _governor_ (also known as a _regent_ or a _head_) and a _dependent_. The grammatical relations are defined below, in alphabetical order according to the dependency’s abbreviated name (which appears in the parser output). The definitions make use of the Penn Treebank part-of-speech tags and phrasal labels.

## _acomp_ : adjectival complement

An adjectival complement of a verb is an adjectival phrase which functions as the complement (like an object of the verb).

## _advcl_ : adverbial clause modifier

An adverbial clause modifier of a VP or S is a clause modifying the verb (temporal clause, consequence, conditional clause, purpose clause, etc.).

“The accident happened as the night was falling” _advcl_ (happened, falling)<br>“If you know who did it, you should tell the teacher” _advcl_ (tell, know)<br>“He talked to him in order to secure the account” _advcl_ (talked, secure)

## _advmod_ : adverb modifier

An adverb modifier of a word is a (non-clausal) adverb or adverb-headed phrase that serves to modify the meaning of the word.

“Genetically modified food” _advmod_ (modified, genetically)<br>“less often” _advmod_ (often, less)

## _agent_ : agent

An agent is the complement of a passive verb which is introduced by the preposition “by” and does the action. This relation only appears in the collapsed dependencies, where it can replace _prep\_by_, where appropriate. It does not appear in basic dependencies output.

“The man has been killed by the police” _agent_ (killed, police)<br>“Effects caused by the protein are important” _agent_ (caused, protein)

## _amod_ : adjectival modifier

An adjectival modifier of an NP is any adjectival phrase that serves to modify the meaning of the NP.

“Sam eats red meat” _amod_ (meat, red)<br>“Sam took out a 3 million dollar loan” _amod_ (loan, dollar)<br>“Sam took out a $ 3 million loan” _amod_ (loan, $)

## _appos_ : appositional modifier

An appositional modifier of an NP is an NP immediately to the right of the first NP that serves to define or modify that NP. It includes parenthesized examples, as well as defining abbreviations in one of these structures.

## _aux_ : auxiliary

An auxiliary of a clause is a non-main verb of the clause, e.g., a modal auxiliary, or a form of “be”, “do” or “have” in a periphrastic tense.

## _auxpass_ : passive auxiliary

A passive auxiliary of a clause is a non-main verb of the clause which contains the passive information.

“Kennedy has been killed” _auxpass_ (killed, been) _aux_ (killed, has)<br>“Kennedy was/got killed” _auxpass_ (killed, was/got)

## _cc_ : coordination

A coordination is the relation between an element of a conjunct and the coordinating conjunction word of the conjunct. (Note: different dependency grammars have different treatments of coordination. We take one conjunct of a conjunction (normally the first) as the head of the conjunction.) A conjunction may also appear at the beginning of a sentence. This is also called a cc, and dependent on the root predicate of the sentence.

“Bill is big and honest” _cc_ (big, and)<br>“They either ski or snowboard” _cc_ (ski, or)<br>“And then we left.” _cc_ (left, And)

## _ccomp_ : clausal complement

A clausal complement of a verb or adjective is a dependent clause with an internal subject which functions like an object of the verb, or adjective. Clausal complements for nouns are limited to complement clauses with a subset of nouns like “fact” or “report”. We analyze them the same (parallel to the analysis of this class as “content clauses” in Huddleston and Pullum 2002). Such clausal complements are usually finite (though there are occasional remnant English subjunctives).

“He says that you like to swim” _ccomp_ (says, like)<br>“I am certain that he did it” _ccomp_ (certain, did)<br>“I admire the fact that you are honest” _ccomp_ (fact, honest)

## _conj_ : conjunct

A conjunct is the relation between two elements connected by a coordinating conjunction, such as “and”, “or”, etc. We treat conjunctions asymmetrically: The head of the relation is the first conjunct and other conjunctions depend on it via the _conj_ relation.

“Bill is big and honest” _conj_ (big, honest)<br>“They either ski or snowboard” _conj_ (ski, snowboard)

## _cop_ : copula

A copula is the relation between the complement of a copular verb and the copular verb. (We normally take a copula as a dependent of its complement.)

“Bill is big” _cop_ (big, is)<br>“Bill is an honest man” _cop_ (man, is)

## _csubj_ : clausal subject

A clausal subject is a clausal syntactic subject of a clause, i.e., the subject is itself a clause. The governor of this relation might not always be a verb: when the verb is a copular verb, the root of the clause is the complement of the copular verb. In the two following examples, “what she said” is the subject.

“What she said makes sense” _csubj_ (makes, said)<br>“What she said is not true” _csubj_ (true, said)

## _csubjpass_ : clausal passive subject

A clausal passive subject is a clausal syntactic subject of a passive clause. In the example below, “that she lied” is the subject.

“That she lied was suspected by everyone” _csubjpass_ (suspected, lied)

## _dep_ : dependent

A dependency is labeled as _dep_ when the system is unable to determine a more precise dependency relation between two words. This may be because of a weird grammatical construction, a limitation in the Stanford Dependency conversion software, a parser error, or because of an unresolved long distance dependency.

![](media/TIPS_NLP_DEPREL_Dependency_Relations_Stanford_CoreNLP/0004-15.png)

## _det_ : determiner

A determiner is the relation between the head of an NP and its determiner.

“The man is here” _det_ (man, the)<br>“Which book do you prefer?” _det_ (book, which)

## _discourse_ : discourse element

This is used for interjections and other discourse particles and elements (which are not clearly linked to the structure of the sentence, except in an expressive way). We generally follow the guidelines of what the Penn Treebanks count as an INTJ. They define this to include: interjections (_oh_, _uh-huh_, _Welcome_), fillers (_um_, _ah_), and discourse markers (_well_, _like_, _actually_, but not _you know_).

## _dobj_ : direct object

The direct object of a VP is the noun phrase which is the (accusative) object of the verb.

“She gave me a raise” _dobj_ (gave, raise)<br>“They win the lottery” _dobj_ (win, lottery)

## _expl_ : expletive

This relation captures an existential “there”. The main verb of the clause is the governor.

“There is a ghost in the room” _expl_ (is, There)

## _goeswith_ : goes with

This relation links two parts of a word that are separated in text that is not well edited. We follow the treebank: The GW part is the dependent and the head is in some sense the “main” part, often the second part.

## _iobj_ : indirect object

The indirect object of a VP is the noun phrase which is the (dative) object of the verb.

“She gave me a raise” _iobj_ (gave, me)

## _mark_ : marker

A marker is the word introducing a finite clause subordinate to another clause. For a complement clause, this will typically be “that” or “whether”. For an adverbial clause, the marker is typically a preposition like “while” or “although”. The mark is a dependent of the subordinate clause head.

## _mwe_ : multi-word expression

The multi-word expression (modifier) relation is used for certain multi-word idioms that behave like a single function word. It is used for a closed set of dependencies between words in common multi-word expressions for which it seems difficult or unclear to assign any other relationships. At present, this relation is used inside the following expressions: _rather than, as well as, instead of, such as, because of, in addition to, all but, due to_. The boundaries of this class are unclear; it could grow or shrink a little over time.

“I like dogs as well as cats” _mwe_ (well, as) _mwe_ (well, as)<br>“He cried because of you” _mwe_ (of, because)

## _neg_ : negation modifier

The negation modifier is the relation between a negation word and the word it modifies.

“Bill is not a scientist” _neg_ (scientist, not)<br>“Bill doesn’t drive” _neg_ (drive, n’t)

## _nn_ : noun compound modifier

A noun compound modifier of an NP is any noun that serves to modify the head noun. (Note that in the current system for dependency extraction, all nouns modify the rightmost noun of the NP – there is no intelligent noun compound analysis. This is likely to be fixed once the Penn Treebank represents the branching structure of NPs.)

![](media/TIPS_NLP_DEPREL_Dependency_Relations_Stanford_CoreNLP/0006-07.png)

## _npadvmod_ : noun phrase as adverbial modifier

This relation captures various places where something syntactically a noun phrase (NP) is used as an adverbial modifier in a sentence. These usages include: (i) a measure phrase, which is the relation between the head of an ADJP/ADVP/PP and the head of a measure phrase modifying the ADJP/ADVP; (ii) noun phrases giving an extent inside a VP which are not objects; (iii) financial constructions involving an adverbial or PP-like NP, notably the following construction _$5 a share_, where the second NP means “per share”; (iv) floating reflexives; and (v) certain other absolutive NP constructions. A temporal modifier (tmod) is a subclass of npadvmod which is distinguished as a separate relation.

“The director is 65 years old” _npadvmod_ (old, years)<br>“6 feet long” _npadvmod_ (long, feet)<br>“Shares eased a fraction” _npadvmod_ (eased, fraction)<br>“IBM earned $ 5 a share” _npadvmod_ ($, share)<br>“The silence is itself significant” _npadvmod_ (significant, itself)<br>“90% of Australians like him, the most of any country” _npadvmod_ (like, most)

## _nsubj_ : nominal subject

A nominal subject is a noun phrase which is the syntactic subject of a clause. The governor of this relation might not always be a verb: when the verb is a copular verb, the root of the clause is the complement of the copular verb, which can be an adjective or noun.

“Clinton defeated Dole” _nsubj_ (defeated, Clinton)<br>“The baby is cute” _nsubj_ (cute, baby)

## _nsubjpass_ : passive nominal subject

A passive nominal subject is a noun phrase which is the syntactic subject of a passive clause.

“Dole was defeated by Clinton” _nsubjpass_ (defeated, Dole)

## _num_ : numeric modifier

A numeric modifier of a noun is any number phrase that serves to modify the meaning of the noun with a quantity.

“Sam ate 3 sheep” _num_ (sheep, 3)<br>“Sam spent forty dollars” _num_ (dollars, 40)<br>“Sam spent $ 40” _num_ ($, 40)

## _number_ : element of compound number

An element of compound number is a part of a number phrase or currency amount. We regard a number as a specialized kind of multi-word expression.

“I have four thousand sheep” _number_ (thousand, four)<br>“I lost $ 3.2 billion” _number_ (billion, 3.2)

## _parataxis_ : parataxis

The parataxis relation (from Greek for “place side by side”) is a relation between the main verb of a clause and other sentential elements, such as a sentential parenthetical, a clause after a “:” or a “;”, or two sentences placed side by side without any explicit coordination or subordination.

“The guy, John said, left early in the morning” _parataxis_ (left, said)<br>“Let’s face it we’re annoyed” _parataxis_ (Let, annoyed)

## _pcomp_ : prepositional complement

This is used when the complement of a preposition is a clause or prepositional phrase (or occasionally, an adverbial phrase). The prepositional complement of a preposition is the head of a clause following the preposition, or the preposition head of the following PP.

“We have no information on whether users are at risk” _pcomp_ (on, are)<br>“They heard about you missing classes” _pcomp_ (about, missing)

## _pobj_ : object of a preposition

The object of a preposition is the head of a noun phrase following the preposition, or the adverbs “here” and “there”. (The preposition in turn may be modifying a noun, verb, etc.) Unlike the Penn Treebank, we here define cases of VBG quasi-prepositions like “including”, “concerning”, etc. as instances of _pobj_. (The preposition can be tagged a FW for “pace”, “versus”, etc. It can also be called a CC – but we don’t currently handle that and would need to distinguish from conjoined prepositions.) In the case of preposition stranding, the object can precede the preposition (e.g., “What does CPR stand for?”).

“I sat on the chair” _pobj_ (on, chair)

## _poss_ : possession modifier

The possession modifier relation holds between the head of an NP and its possessive determiner, or a genitive ’s complement.

“their offices” _poss_ (offices, their)<br>“Bill’s clothes” _poss_ (clothes, Bill)

## _possessive_ : possessive modifier

The possessive modifier relation appears between the head of an NP and the genitive ’s.

“Bill’s clothes” _possessive_ (Bill, ’s)

## _preconj_ : preconjunct

A preconjunct is the relation between the head of an NP and a word that appears at the beginning bracketing a conjunction (and puts emphasis on it), such as “either”, “both”, “neither”).

“Both the boys and the girls are here” _preconj_ (boys, both)

## _predet_ : predeterminer

A predeterminer is the relation between the head of an NP and a word that precedes and modifies the meaning of the NP determiner.

“All the boys are here” _predet_ (boys, all)

## _prep_ : prepositional modifier

A prepositional modifier of a verb, adjective, or noun is any prepositional phrase that serves to modify the meaning of the verb, adjective, noun, or even another preposition. In the collapsed representation, this is used only for prepositions with NP complements.

“I saw a cat in a hat” _prep_ (cat, in)<br>“I saw a cat with a telescope” _prep_ (saw, with)<br>“He is responsible for meals” _prep_ (responsible, for)

## _prepc_ : prepositional clausal modifier

In the collapsed representation, a prepositional clausal modifier of a verb, adjective, or noun is a clause introduced by a preposition which serves to modify the meaning of the verb, adjective, or noun.

“He purchased it without paying a premium” _prepc\_without_ (purchased, paying)

## _prt_ : phrasal verb particle

The phrasal verb particle relation identifies a phrasal verb, and holds between the verb and its particle.

“They shut down the station” _prt_ (shut, down)

## _punct_ : punctuation

This is used for any piece of punctuation in a clause, if punctuation is being retained in the typed dependencies. By default, punctuation is not retained in the output.

“Go home!” _punct_ (Go, !)

## _quantmod_ : quantifier phrase modifier

A quantifier modifier is an element modifying the head of a QP constituent. (These are modifiers in complex numeric quantifiers, not other types of “quantification”. Quantifiers like “all” become det.)

“About 200 people came to the party” _quantmod_ (200, About)

## _rcmod_ : relative clause modifier

A relative clause modifier of an NP is a relative clause modifying the NP. The relation points from the head noun of the NP to the head of the relative clause, normally a verb.

“I saw the man you love” _rcmod_ (man, love)<br>“I saw the book which you bought” _rcmod_ (book, bought)

## _ref_ : referent

A referent of the head of an NP is the relative word introducing the relative clause modifying the NP.

“I saw the book which you bought” _ref_ (book, which)

## _root_ : root

The root grammatical relation points to the root of the sentence. A fake node “ROOT” is used as the governor. The ROOT node is indexed with “0”, since the indexation of real words in the sentence starts at 1.

“I love French fries.” _root_ (ROOT, love)<br>“Bill is an honest man” _root_ (ROOT, man)

## _tmod_ : temporal modifier

A temporal modifier (of a VP, NP, or an ADJP) is a bare noun phrase constituent that serves to modify the meaning of the constituent by specifying a time. (Other temporal modifiers are prepositional phrases and are introduced as prep.)

“Last night, I swam in the pool” _tmod_ (swam, night)

## _vmod_ : reduced non-finite verbal modifier

A reduced non-finite verbal modifier is a participial or infinitive form of a verb heading a phrase (which may have some arguments, roughly like a VP). These are used to modify the meaning of an NP or another verb. They are not core arguments of a verb or full finite relative clauses.

“Points to establish are . . . ” _vmod_ (points, establish)<br>“I don’t have anything to say to you” _vmod_ (anything, say)<br>“Truffles picked during the spring are tasty” _vmod_ (truffles, picked)<br>“Bill tried to shoot, demonstrating his incompetence” _vmod_ (shoot, demonstrating)

## _xcomp_ : open clausal complement

An open clausal complement (_xcomp_) of a verb or an adjective is a predicative or clausal complement without its own subject. The reference of the subject is necessarily determined by an argument external to the xcomp (normally by the object of the next higher clause, if there is one, or else by the subject of the next higher clause). These complements are always non-finite, and they are complements (arguments of the higher verb or adjective) rather than adjuncts/modifiers, such as a purpose clause. The name _xcomp_ is borrowed from Lexical-Functional Grammar.

“He says that you like to swim” _xcomp_ (like, swim)<br>“I am ready to leave” _xcomp_ (ready, leave)<br>“Sue asked George to respond to her offer” _xcomp_ (ask, respond)<br>“I consider him a fool” _xcomp_ (consider, fool)<br>“I consider him honest” _xcomp_ (consider, honest)

## _xsubj_ : controlling subject

A controlling subject is the relation between the head of an open clausal complement (_xcomp_) and the external subject of that clause. This is an additional dependency, not a basic dependency.

“Tom likes to eat fish” _xsubj_ (eat, Tom)

# 3. Hierarchy of typed dependencies

The grammatical relations defined in the above section stand in a hierarchy. The most generic grammatical relation, dependent (_dep_), will be used when a more precise relation in the hierarchy does not exist or cannot be retrieved by the system.

- _root_ - root
- _dep_ - dependent
    - _aux_ - auxiliary
        - _auxpass_ - passive auxiliary
        - _cop_ - copula
    - _arg_ - argument
        - _agent_ - agent
        - _comp_ - complement
            - _acomp_ - adjectival complement
            - _ccomp_ - clausal complement with internal subject
            - _xcomp_ - clausal complement with external subject
            - _obj_ - object
                - _dobj_ - direct object
                - _iobj_ - indirect object
                - _pobj_ - object of preposition
        - _subj_ - subject
            - _nsubj_ - nominal subject
                - _nsubjpass_ - passive nominal subject
            - _csubj_ - clausal subject
                - _csubjpass_ - passive clausal subject
    - _cc_ - coordination
    - _conj_ - conjunct
    - _expl_ - expletive (expletive “there”)
    - _mod_ - modifier
        - _amod_ - adjectival modifier
        - _appos_ - appositional modifier
        - _advcl_ - adverbial clause modifier
        - _det_ - determiner
        - _predet_ - predeterminer
        - _preconj_ - preconjunct
        - _vmod_ - reduced, non-finite verbal modifier
        - _mwe_ - multi-word expression modifier
        - _mark_ - marker (word introducing an _advcl_ or _ccomp_)
        - _advmod_ - adverbial modifier
            - _neg_ - negation modifier
        - _rcmod_ - relative clause modifier
        - _quantmod_ - quantifier modifier
        - _nn_ - noun compound modifier
        - _npadvmod_ - noun phrase adverbial modifier
            - _tmod_ - temporal modifier
        - _num_ - numeric modifier
        - _number_ - element of compound number
        - _prep_ - prepositional modifier
        - _poss_ - possession modifier
        - _possessive_ - possessive modifier (_’s_)
        - _prt_ - phrasal verb particle
    - _parataxis_ - parataxis
    - _goeswith_ - goes with
    - _punct_ - punctuation
    - _ref_ - referent
    - _sdep_ - semantic dependent
        - _xsubj_ - controlling subject
