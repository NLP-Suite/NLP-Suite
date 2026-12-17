# PLAN — NLP Suite

What comes next, in order, one line each. The evidence and the how for every item are in [docs/future-work.md](docs/future-work.md), under the section named in brackets. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release goes and is checked is in future-work's [Release checks](docs/future-work.md#release-checks). What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 16 Dec 2026. v1.6.61 is published. Releases are Roberto's or Cora's; the decisions below are Cora's.

## Before classes (11 January), not a release

1. **Windows by hand, on the 1.6.61 zip** (Cora or a volunteer): the checklist below. Nobody has used the app on a real Windows machine since 1.6.42; CI does not cover SmartScreen or what a first model download looks like to someone waiting.
2. **Sample corpora** for the course, only if weeks 1 and 2 need more than `lib/sampleData` [Course needs] (Cora, undecided).

## 1.6.62

It lands during the course: no default model, parser or algorithm changes, and an output changes only where the old one was wrong, with a CHANGELOG line.

On `release/1.6.62` (coralynnkc fork), one commit per item:

1. **The 17 security alerts**, all in the documentation site's build tools [Documentation site].
2. **One progress window** in place of the "Analysis start" and "Analysis end" boxes: the step, the document count where the tool goes through documents one by one (a moving bar where a library does it all at once), the time so far; its last screen replaces the "Output files" box, with an Open folder button (#580, #1616) [First-time popups]. Course tools first.
3. **Shape of stories' three sliders:** the recommended values without asking, and a "Choose these myself" tick box [First-time popups].
4. **Excel charts by document:** the Document ID and the link to the document (#1566; its "Normalize" label waits for Roberto).
5. **First-run speed on Windows**, measured on the zip [Opening a GUI].
6. **What the Windows check finds.**
7. If time allows: dialog prose in the windows not reached yet [Dialog prose].

## Later, or not at all

- Four unmerged wiki pages are on the branch `docs/wiki-pages`: merge them into `docs/wiki/` or drop them.
- #1836 and #1835, two small charts.
- **The windows in the old look** (Cora, 16 Dec: ignore for now), the settings files and the hubs [UI overhaul].
- **SRL** (#129) [SRL, SVO, OpenIE].
- **A non-CoreNLP path** for OpenIE, dates and the gender annotator: little gain, since the zip bundles Java and clauses, quote attribution and SVO's enhanced dependencies already run on Stanza [Outdated NLP tools and models, Proposed order].
- **The updater's other limit:** no resume of a broken download [The updater].

## Deadlines

- **Before classes:** the Windows check (Before classes, 1).
- **Before June 2027:** Google Earth Pro out, folium maps everywhere [Google Earth Pro].
- **Before Python 3.13's end (October 2029):** replace Gensim LDA with scikit-learn's; build gensim from source for Word2Vec, or drop it [Python 3.14 and gensim]. Python stays on 3.13 until then.

## Waiting on Roberto

- His notes, triaged 3 Dec: send him the "his call" list (wishlist or close) and the 1.6.56 analysis features to confirm [Open issues, Roberto's notes].
- #1566's "Normalize" label.

## Only if needed

- #1507: most of the time is Stanza's own tokenizer, so only a faster tokenizer would help.
- GlotLID language detection, if a corpus needs low-resource languages.

## Windows check by hand (Before classes, 1)

CI covers the rest (sweep, bundle gate, layout at 1920x1080, gallery, self-updater). By hand, on the 1.6.61 zip:

1. The menu from the zip, and the first run of each tool that downloads models: BERT NER, BERTopic, fastcoref and Stanza coreference, WSI with BERT, a first Stanza download (#1704), a CoreNLP parse with the bundled JRE.
2. Shape of Stories with Hierarchical Clustering; NRC and SentiWordNet; #1705's start-up popups (the menu with an empty `config/`, each Setup GUI); the logo.
3. The self-updater from an older install (1.6.46 or 1.6.47) through the Windows (PowerShell) swap script. Read `%TEMP%\NLP_Suite_update.log`.
4. Topic modeling with MALLET, which the zip brings, and a csv open in Excel while a tool needs it (the message should name the file).
5. A TIPS with the internet off: it opens in the browser from the zip.

Ask students who report update problems to send the update log to coralynn.yang@emory.edu.
