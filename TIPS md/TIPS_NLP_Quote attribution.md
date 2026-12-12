---
title: "Quote attribution"
---

Dialogue tells who speaks, how much and to whom: in a story, whose voice dominates a scene; in news, who is quoted and who is only talked about. The tool finds every quotation in the text and, where it can, its speaker.

# Running it

Open the **CoNLL table analyzer** from the menu, select a CoNLL table (the csv file a parser writes; see [The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>)), tick **Advanced CoNLL analyses** and select **Quote attribution (who says what)** from its menu. The table can come from any parser (Stanza, spaCy or Stanford CoreNLP) with NER tags and dependency relations. Stanford CoreNLP's own quote annotator (in the Parsers & annotators GUI) is still there; this tool works with every parser.

# How quotations are found

A quotation is the text between double quotation marks: curly (“ ”), straight (") or the parsers' \`\` and ''. Single quotes are left out, because they are also apostrophes. Fiction often leaves a quotation open at the end of a paragraph when the same speaker goes on in the next one; a quotation mark at the start of a sentence always opens a new quotation, so straight quotes do not pair out of step.

# How speakers are found

Each quotation's speaker comes from one of four rules, and the **Method** column says which one, so you can check the guesses:

- **speech verb**: a verb of speaking (said, asked, replied, whispered, shouted and about fifty more) in the quotation's sentences, outside the quotation, has a subject that is a name or a noun: “Hawkshaw said”, “said the barber”. Names are folded into one name per character as in the Character network (“Mr. Potter” is Harry Potter).
- **pronoun**: the subject is he, she, they ...; the speaker is the last name or noun that was the subject of the narration before the quotation (“The youth had sprung to his feet. ‘You dont?’ he said.”: the youth). A guess: check these rows.
- **continuation**: no speech verb, but the previous quotation, a few words before, had a speaker, and the attribution sits between the two (“‘No,’ the barber said. ‘She's about forty.’”): the same speaker goes on.
- **none**: no rule applies; the speaker is left blank. In long exchanges of dialogue with no attributions, readers follow the turns; the tool does not try to.

# What it writes

- **NLP_quote_attribution.csv**: each quotation, its speaker, the method, the speech verb, and the sentence and document it comes from;
- **NLP_quote_attribution_speakers.csv**: each speaker, the number of quotations and the number of words quoted, with a row for the unattributed quotations.

# How well it does

On William Faulkner's “Dry September” (in the sample data), 109 of the 144 quotations get a speaker: 62 by a speech verb, 19 by a pronoun and 28 as continuations. Most of the unattributed ones are lines of a fast exchange of dialogue. The speakers are often descriptions rather than names (“the barber”, “a hulking youth”), because that is how the story names them. On news articles, quotations of a book's text (in a book review) or of a phrase are counted as quotations too, without a speaker.
