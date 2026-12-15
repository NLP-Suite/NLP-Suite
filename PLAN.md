# PLAN — NLP Suite

What comes next, in order, one line each. The evidence and the how for every item are in [docs/future-work.md](docs/future-work.md), under the section named in brackets. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release goes and is checked is in future-work's [Release checks](docs/future-work.md#release-checks). What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 12 Dec 2026, course release (1.6.59) on `claude/class-completion-1-6-59-6ccbkg`, cut from `ctk/1.6.58`; v1.6.56 released 7 Dec. Releases and the decisions below are Cora's (handed over by Roberto).

## Next, in order

Decided by Cora on 7 Dec: two releases and the documentation site are the goal; everything under "Later, or not at all" waits or is dropped. Each release goes through the full release checks.

1. **Windows by hand, on 1.6.56, before classes** (Cora or a volunteer). Nobody has used the app on Windows since 1.6.42; the checklist is below. In the same session, check MALLET 2.1 on a Java runtime with `jdk.jshell`: `mallet.bat`, and one CoreNLP tool on that runtime [MALLET 2.1].
2. **Release: tools and new models** [Outdated NLP tools and models]:
   - MALLET 2.1 [MALLET 2.1]: built on `release/1.6.57`; the release check's build and sweep are its Windows test
   - the classifier's embeddings are done (CHANGELOG v1.6.59); characters from coreference moved to 1.6.59
   - re-time a fresh unzip's first BERTopic run on Windows [Performance]; GLiNER in the course (a TIPS session)
3. **Release: UI** [UI overhaul], on `ctk/1.6.58`. Done there: fewer popups, the reminders split, `GUI_theme_util` and its bundle check. Done there too: the shared chrome (cards, header, footer), the menu and the three setup windows (Save in place of Run), matched to the pilot across the gallery. Tools' rows in batches, in homework order: batch 1 (Corpus profiler, Style analysis, N-grams, Statistics, Nominalization) and batch 2 (Topic modeling, Word2Vec, Semantic analysis, 9 Dec; review page "NLP Suite batch 2 review") done, with Cora's answers to its review (9 Dec): Method menus, Semantic analysis's other tools in "Open another tool", "English only" for BERT and WSI, and each row's ⓘ given with its row (`placeWidget(..., row_help=)`; help_buttons gone from the converted windows, and the layout gate fails on an ⓘ alone on a row). A window converted in a later batch drops its help_buttons the same way. Batch 3 (Parsers & annotators, CoNLL table analyzer, NER, Coreference, GIS, 9 Dec; review page "NLP Suite batch 3 review") done, and its review answered (Cora agreed with all seven). Batch 4 (SVO, Sentiment analysis, Shape of stories, Text classifier, 9 Dec; review page "NLP Suite batch 4 review") done, and its review answered (9 Dec); the setup windows' ⓘ done. The row help of the converted windows is in `lib/help_text.json` (9 Dec); a window converted later moves its help there too, and the hover texts and reminders follow. Batch 5 (Sentence analysis, Sample corpus, Wordclouds, Statistics csv, 10 Dec; review page "NLP Suite batch 5 review") done, its review open; with it, a row's last widget spans the grid's weighted column, so a row that grows no longer pushes indented rows right. Its answers (10 Dec) applied, and Data visualization's tabs are one chart-kind menu (batch 5b, 10 Dec; on the review page "NLP Suite batch 5b review"); the +/Reset/Show pattern becomes menus of ticks (`theme.tick_menu`, with `set_options` for a csv file's columns) in every later window, and in the Parser & language setup's multi-language +. Batch 6 (SRL, GIS distance, GIS symbolic space, Semantic aggregation, 10 Dec; review page "NLP Suite batch 6 review") done, and its review answered (Cora approved all six, 10 Dec): Google Earth Pro stays in the old look until it is removed; the two fixes (`fix/dataviz-excel-plotly`, `fix/semantic-aggregation-zoom-out-texts`) stay on the fork with no PR on the main repo and ship with this branch; typed fields are `theme.text_field` (no tk.Entry in a converted window). Batch 7 (the six hubs: File handling, Searches, Sentiments and emotions, Semantic analysis, Narrative analysis, Syntactic analysis, 10 Dec; review page "NLP Suite batch 7 review") done, its review pending. Batch 8 (the file tools: File splitter, File merger, File checker/converter/cleaner, Search by word, Spell checker, Pre-processing pipeline, 10 Dec; review page "NLP Suite batch 8 review") done, its review pending; with it `show_when` hides a widget packed in a row frame (it hid only gridded ones). Batch 9 (File classifier, File matcher, File manager, Gender annotator, HTML annotator, Knowledge graphs, 10 Dec; review page "NLP Suite batch 9 review") done, its review pending; with it Run keeps the I/O check's state when a tool's run_requirement lets go, and the File manager left GRID_OPT_OUT. Batch 10: the PC-ACE corpus checker (10 Dec). Batches 7 to 10 reviewed on one page ("NLP Suite batches 7 to 10 review"), answered 10 Dec: all approved but 9.8. Applied: Syntactic analysis's csv row and unreachable run() code deleted (7.5); All in every tick menu (7.2); number fields take digits only (8.2); "*" shown as Any/All/Both. Then (10 Dec): the hubs' rows lost their ⓘ, and the File checker/converter/cleaner runs every option chosen (convert, check, clean; the check and cleaning read the converted files). Copy pass (10 Dec): window titles name the tool, one name per tool in every "Open another tool" menu (`GUI_IO_util.TOOL_NAMES`), sentence case and no shouting in labels, menus and help (`docs/copy-style.md`, `tests/test_copy_style.py`). Left before the tag: the release checks run. Windows at 150 % looked at (10 Dec, `windows-scaling-check.yml`): windows fit, the menu capped to the screen's height. After the release: rewrite the dialog messages' prose (shorter, plainer; their style is done). Not converted (Cora, 9.8: rarely used): Excel charts, Data manipulation, PC-ACE data analysis and data validation, DB SQL stay in the old look. Every other tool window is converted. Next: the rest of the tools in batches (hubs kept), the windows on the old fixed layout (Corpus profiler and Parsers & annotators moved onto the grid), and a Windows check at 150 %. Then the first-run experience (#580) and running-time estimates in the reminders (#883, #547).
4. **Release: the course** (1.6.59), on `claude/class-completion-1-6-59-6ccbkg`, cut from `ctk/1.6.58`. Done: characters from coreference in one Run (Coreference's "Then find the characters": parse, character network, quote attribution; `coref_characters_util`, run on real chapters on the Mac, 12 Dec); N-grams' one hapax entry; Shape of stories' sentiment vectors computed without a per-row table lookup (profiled at course size on 12 Dec, 300 articles and a novel: one more hot spot, fixed; the rest is Stanza and the charts [Performance]). Merged on 12 Dec: the Windows layout fixes (`checks/windows-gate`) and the rewritten TIPS from `docs-site`. Not done, needs Cora [Course needs]: sample corpora. The version is set to 1.6.59, and 1.6.57 and 1.6.58, never published, are in its CHANGELOG section. Left before the tag: a passing release-checks run on the exact commit to be tagged.
5. **The documentation site in place of the wiki** (Docusaurus) [Documentation site]. Done on 1.6.59 (14 Dec): `docs-site/` on the branch, the Pages workflow, and the TIPS menus opening the site's page (the pdf offline). Left: tell Roberto, then turn Pages on for NLP-Suite/NLP-Suite (Settings > Pages > Source: GitHub Actions) and point the wiki at the site.

## Later, or not at all

- **TIPS edits from forks**: the stale-PDF test only on `roberto`, PDFs rebuilt after a merge; after `docs-site` is merged (Cora, 10 Dec) [TIPS files].
- **INPUT and OUTPUT in sentence case**, after 1.6.58, on its own branch (Cora, 10 Dec) [INPUT and OUTPUT in capitals].
- **SRL** (#129) [SRL, SVO, OpenIE].
- **A non-CoreNLP path** for OpenIE, dates and the gender annotator: little gain, since the zip bundles Java and clauses, quote attribution and SVO's enhanced dependencies already run on Stanza [Outdated NLP tools and models, Proposed order].
- **The updater's other limit:** no resume of a broken download [The updater].

## Deadlines

- **Before classes:** the Windows check (Next, 1).
- **Before June 2027:** Google Earth Pro out, folium maps everywhere [Google Earth Pro].
- **Before Python 3.13's end (October 2029):** replace Gensim LDA with scikit-learn's; build gensim from source for Word2Vec, or drop it [Python 3.14 and gensim]. Python stays on 3.13 until then.

## Waiting on Roberto

- His notes, triaged 3 Dec: send him the "his call" list (wishlist or close) and the 1.6.56 analysis features to confirm [Open issues, Roberto's notes].
- #1566's "Normalize" label.
- Removing `NLP_welcome_main` and `DB_PCACE_data_analysis_tabbed_main`, which nothing opens [UI overhaul].

## Only if needed

- #1507: most of the time is Stanza's own tokenizer, so only a faster tokenizer would help.
- GlotLID language detection, if a corpus needs low-resource languages.

## Windows check by hand (Next, 1)

CI covers the rest (sweep, bundle gate, layout at 1920x1080, gallery, self-updater). By hand, on the 1.6.56 zip:

1. The menu from the zip, and the first run of each tool that downloads models: BERT NER, BERTopic, fastcoref and Stanza coreference, WSI with BERT, a first Stanza download (#1704), a CoreNLP parse with the bundled JRE.
2. Shape of Stories with Hierarchical Clustering; NRC and SentiWordNet; #1705's start-up popups (the menu with an empty `config/`, each Setup GUI); the logo.
3. The self-updater from an older install (1.6.46 or 1.6.47) through the Windows (PowerShell) swap script. Read `%TEMP%\NLP_Suite_update.log`.
4. MALLET 2.1 (for Next, 2): build a Java runtime with `jdk.jshell` by the jlink command in future-work's MALLET 2.1, put it in place of the zip's `jre`, then run Topic modeling via MALLET with 2.1.1 (`mallet.bat`) and one CoreNLP parse. Compare the CoreNLP output with the bundled JRE's.

Ask students who report update problems to send the update log to coralynn.yang@emory.edu.
