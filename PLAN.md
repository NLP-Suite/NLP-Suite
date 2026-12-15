# PLAN — NLP Suite

What comes next, in order, one line each. The evidence and the how for every item are in [docs/future-work.md](docs/future-work.md), under the section named in brackets. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release goes and is checked is in future-work's [Release checks](docs/future-work.md#release-checks). What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 15 Dec 2026. v1.6.59, the course release, published 15 Dec (1.6.57 and 1.6.58, never published, are in its CHANGELOG section). Releases are Roberto's or Cora's; the decisions below are Cora's.

## Before classes (11 January), not a release

1. **Windows by hand, on the 1.6.59 zip** (Cora or a volunteer): the checklist below. Nobody has used the app on a real Windows machine since 1.6.42; CI covers layout and display scaling, not SmartScreen or what a first model download looks like to someone waiting.
2. **The documentation site live** [Documentation site]: tell Roberto (draft in Cora's notes), then Settings > Pages > Source: GitHub Actions on NLP-Suite/NLP-Suite, run `docs-site.yml`, and point the wiki at the site. The TIPS menus of 1.6.59 open the site's pages by themselves once it answers; until then they open the pdfs. A copy is up on the fork (coralynnkc.github.io/NLP-Suite, branch `docs-preview`, not for `roberto`).
3. **Sample corpora** for the course [Course needs] (Cora).

## 1.6.60, in order

Each item on its own branch off `roberto`, then one release branch. Release checks run on **NLP-Suite/NLP-Suite**, not a fork: `build-installers.yml` publishes only the zips of a passing run in its own repository (the 1.6.59 tag waited 40 minutes on a second run for that).

1. **What the Windows check finds** (Before classes, 1), first.
2. **INPUT and OUTPUT in sentence case** (Cora, 10 Dec) [INPUT and OUTPUT in capitals].
3. **The dialog messages' prose**: shorter and plainer; their style is done [UI overhaul].
4. **The first run** (#580): a model download that says what it is doing and how long it takes, and running-time estimates in the reminders (#883, #547) [UI overhaul, Performance]. Re-time a fresh unzip's first BERTopic run on Windows with it.
5. **Text classifier charts** (#1834): precision, recall and F1 per label, and a confusion-matrix heat map. #1835 and #1836 are low priority.

Not in 1.6.60: the windows left in the old look (Excel charts, Data manipulation, PC-ACE data analysis and validation, DB SQL; Cora, 9.8) and Google Earth Pro, which goes before June 2027 (Deadlines).

## Later, or not at all

- **TIPS edits from forks**: the stale-PDF test only on `roberto`, PDFs rebuilt after a merge (Cora, 10 Dec; `docs-site/` is on `roberto` since 1.6.59) [TIPS files]. The `docs-site` branch is gone (15 Dec): all of it was on `roberto` but four wiki pages, which are on `docs/wiki-pages`.
- **SRL** (#129) [SRL, SVO, OpenIE].
- **A non-CoreNLP path** for OpenIE, dates and the gender annotator: little gain, since the zip bundles Java and clauses, quote attribution and SVO's enhanced dependencies already run on Stanza [Outdated NLP tools and models, Proposed order].
- **The updater's other limit:** no resume of a broken download [The updater].

## Deadlines

- **Before classes:** the Windows check and the documentation site (Before classes, 1 and 2).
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
