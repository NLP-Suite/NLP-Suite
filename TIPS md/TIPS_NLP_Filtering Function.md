---
title: "Filtering a csv file"
---

# Filtering Data

This TIPS describes the filtering function of PC-ACE. In PC-ACE you can filter rows in a table in three ways:

1. Select a lower and higher threshold for your data (numeric fields only)

2. Remove rows that have a specific value in one of the table fields (text fields only)

3. Remove rows where the value in a text field belongs to a set of stop words

## Filtering by numeric threshold

You can select a numeric field and choose a lower or a higher threshold for the data. The rows where the value in that field is below the lower or above the higher threshold will be removed from the table via an SQL query.

## Filtering by values

To filter the rows in the table according to a value in one of the fields you will first need to select the field, then a list of all the values in that field will be presented to you. You will now be able to select the values that you do not want to be displayed. Rows where the selected field contains one of the chosen values will be removed from the table via an SQL query.

## Using stop words list

PC-ACE can recognize a list of stop words. Stop words are in information retrieval, a set of words that do not bring a lot of information and therefore can be removed. PC-ACE recognizes the following words as stop words:

a, about, above, across, after, afterwards, again, against, all, almost, alone, along, already, also, although, always, among, amongst, amoungst, amount, an, and, another, any, anyhow, anyone, anything, anyway, anywhere, are, around, as, at, back, because, before, beforehand, behind, below, beside, besides, between, beyond, both, bottom, but, by, co, con, de, down, during, each, eg, eight, either, eleven, else, elsewhere, empty, enough, etc, even, ever, every, everything, everywhere, except, fifteen, fifty, first, five, for, former, formerly, forty, four, from, front, full, further, get, he, hence, her, here, hereafter, hereby, herein, hereupon, hers, herself, him, himself, his, how, however, hundred, i, ie, if, in, inc, indeed, into, it, last, latter, latterly, least, less, ltd, me, meanwhile, mine, more, moreover, most, mostly, much, my, myself, namely, neither, never, nevertheless, next, nine, no, nor, not, nothing, now, nowhere, of, off, often, on, once, one, only, onto, or, other, others, otherwise, our, ours, out, over, own, part, per, perhaps, please, rather, same, she, side, since, sincere, six, sixty, so, some, somehow, someone, something, sometime, sometimes, somewhere, still, such, system, ten, that, the, their, them, themselves, then, thence, there, thereafter, thereby, therefore, therein, thereupon, these, they, thick, thin, third, this, those, though, three, through, throughout, thru, thus, to, too, toward, towards, twelve, twenty, two, un, under, until, up, upon, us, via, we, well, what, whatever, when, whence, whenever, where, whereafter, whereas, whereby, wherein, whereupon, wherever, whether, which, while, whither, who, whoever, whole, whom, whose, why, with, within, without, yet, you, your, yours, yourself, yourselves.

PC-ACE also recognizes the following auxiliaries: am, be, been, being, do, done, don’t, had, has, hasn’t, have, is, isn’t, was, wasn’t, were, weren’t.

And the following modal verbs: can, can’t, cannot, could, couldn’t, may, must, shall, should, will, would.

You can choose to filter only the words belonging to one or all of the lists.

In the NLP Suite's Data manipulation GUI, filter rows with the Drop or Extract operation (in the operations menu) and a WHERE clause instead (e.g., **drop** the rows where Stopword = the; **extract** the rows where Year >= 1997).
