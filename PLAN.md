# PLAN — NLP Suite

What comes next, in order, one line each. The evidence and the how for every item are in [docs/future-work.md](docs/future-work.md), under the section named in brackets. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release goes and is checked is in future-work's [Release checks](docs/future-work.md#release-checks). What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 16 Dec 2026. v1.6.59, the course release, published 15 Dec (1.6.57 and 1.6.58, never published, are in its CHANGELOG section). 1.6.60 is ready on `release/1.6.60` (coralynnkc fork), waiting for Cora. Releases are Roberto's or Cora's; the decisions below are Cora's.

## Before classes (11 January), not a release

1. **Windows by hand, on the 1.6.59 zip** (Cora or a volunteer): the checklist below. Nobody has used the app on a real Windows machine since 1.6.42; CI covers layout and display scaling, not SmartScreen or what a first model download looks like to someone waiting.
2. **The documentation site** [Documentation site], live since 16 Dec (https://nlp-suite.github.io/NLP-Suite/): tell Roberto (draft in Cora's notes). The app's and README's links to the wiki point at the site from 1.6.60, and `publish-wiki.yml` is gone, so the GitHub wiki no longer changes.
3. **Sample corpora** for the course [Course needs] (Cora).

## 1.6.60, in order

All on one branch, `release/1.6.60`, one commit per item. Release checks that count run on **NLP-Suite/NLP-Suite**, on the exact commit that gets tagged: `build-installers.yml` publishes only the zips of a passing run in its own repository. A run on the fork first is a rehearsal.

**Rule for this release:** it lands during the course, so no default model, parser or algorithm changes. An output changes only where the old one was wrong, and the CHANGELOG says so.

Done on the branch, in its CHANGELOG section: verb voice (#1561), the statistics' Sum header, the model tools offline, one download window, running-time estimates, the statistics' csv read once, the text classifier's charts (#1834), plainer messages in the course tools, help links to the documentation site, input and output in sentence case.

Left out, with the measurements in future-work:

6. **Excel charts' workbooks**, about half of an N-grams run [Performance]: measured 16 Dec. openpyxl's own cell writing is the cost; its write-only mode saved 3%, not the 25% asked for. Only fewer rows (a change to the workbooks) or a writer of our own would gain much.
11. **A newer GLiNER** beside `gliner_medium-v2.1`, as an option, never the default [Found for 1.6.60]: the 8 Dec score of 57.9 could not be reproduced (its gold selection was not recorded), so no candidate could be measured against it; the evaluation has to be written down first.

**Before the tag, by a person:** what the Windows check finds (Before classes, 1).

**After 1.6.60 is published:** turn the GitHub wiki off, after asking Cora (Settings > Features > Wikis on NLP-Suite/NLP-Suite); `docs/wiki/` stays, as the source of the site's pages.

Not in 1.6.60: the windows left in the old look (Excel charts, Data manipulation, PC-ACE data analysis and validation, DB SQL; Cora, 9.8); Google Earth Pro, which goes before June 2027 (Deadlines); SRL (no maintained replacement found on 16 Dec either); the CTk conversion and the settings files.

## 1.6.61

On `release/1.6.61`, cut from 1.6.60's commit (b8406ac8), one commit per item. **Same rule as 1.6.60:** it lands during the course, so no default model, parser or algorithm changes, and an output changes only where the old one was wrong, with a CHANGELOG line. Not tagged before 1.6.60 is published: its release checks need 1.6.60 as the baseline.

1. **The TIPS offline as a copy of the documentation site**, in place of the pdfs [Documentation site]. Only if it opens from disk in Safari, Chrome and Firefox on the Mac and Edge on Windows (CI); if not, the pdfs stay and the result is recorded.
2. **TIPS edits from students**: an "Edit this page" link on each TIPS page to its Markdown on GitHub, and a pull request that changes only a `.md` passes the tests without a rebuilt pdf [TIPS files].
3. **The CoNLL table search for passive verbs** (#1561): run the issue's own search (any verb, `aux:pass`) on tables from the three parsers, and fix what is still wrong. 1.6.60 fixed verb voice, another tool.
4. **A file open in Excel** (#572, and the crash in #1561): reading or writing a csv or xlsx that Windows has locked says which file to close, instead of "Permission denied".
5. **Fewer interruptions for a first-time user** (#580): list every reminder and popup a new install shows on the course tools' path; take out the ones that repeat what the window already says, and the last popups at opening [UI overhaul, finding 9].
6. **Running times for the tools not timed** (#883, #547): semantic similarity, the text classifier, and one by one the tools now sharing a "2.5 to 6 minutes" range [Performance].
7. **Excel charts: the file-name check on every cell** (2.4 of 41 s of an N-grams run), with identical workbooks [Performance].
8. **The NER evaluation written down**: a script that scores `gliner_medium-v2.1` on LitBank, then the newer GLiNER candidates against it, as an option, never the default [Found for 1.6.60].
9. **Dialog prose** in the windows 1.6.60 did not reach [Dialog prose].
10. **PDF to Word on the Mac**: already fixed on 7 Dec (55f07d22, in 1.6.59: a JPEG with an Adobe APP14 marker is re-saved as PNG); the test passes in `~/envs/NLP313` (16 Dec). No package version to find.
11. If time allows: #1836 and #1835, the two small charts.

Also: 1.6.60's CHANGELOG cites #580 for the download window and #1561 for verb voice, and neither issue asks for that; correct both references.

## Later, or not at all

- The `docs-site` branch is gone (15 Dec): all of it was on `roberto` but four wiki pages, which are on `docs/wiki-pages`.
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
- Removing `NLP_welcome_main` and `DB_PCACE_data_analysis_tabbed_main`, which nothing opens [UI overhaul].

## Only if needed

- #1507: most of the time is Stanza's own tokenizer, so only a faster tokenizer would help.
- GlotLID language detection, if a corpus needs low-resource languages.

## Windows check by hand (Before classes, 1)

CI covers the rest (sweep, bundle gate, layout at 1920x1080, gallery, self-updater). By hand, on the 1.6.59 zip:

1. The menu from the zip, and the first run of each tool that downloads models: BERT NER, BERTopic, fastcoref and Stanza coreference, WSI with BERT, a first Stanza download (#1704), a CoreNLP parse with the bundled JRE.
2. Shape of Stories with Hierarchical Clustering; NRC and SentiWordNet; #1705's start-up popups (the menu with an empty `config/`, each Setup GUI); the logo.
3. The self-updater from an older install (1.6.46 or 1.6.47) through the Windows (PowerShell) swap script. Read `%TEMP%\NLP_Suite_update.log`.
4. MALLET 2.1: build a Java runtime with `jdk.jshell` by the jlink command in future-work's MALLET 2.1, put it in place of the zip's `jre`, then run Topic modeling via MALLET with 2.1.1 (`mallet.bat`) and one CoreNLP parse. Compare the CoreNLP output with the bundled JRE's.

Ask students who report update problems to send the update log to coralynn.yang@emory.edu.
