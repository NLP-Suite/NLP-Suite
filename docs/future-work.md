# Future work — NLP Suite

What could still be done, why, and what is known about it. [PLAN.md](../PLAN.md) gives the order; anything not named there has no date. How releases go, past decisions and measurements are in [reference.md](reference.md); what has shipped is in [CHANGELOG.md](../CHANGELOG.md). Delete an item in the PR that finishes it.

## For the course

QTM 446W runs in spring 2027, from 11 January.

- **Sample corpora.** The course proposal asked for news, fiction, speeches and social media. `lib/sampleData` has five book reviews and a few short stories. Someone has to choose the texts and check their licences (Cora).
- **Two names side by side read as one person.** After coreference puts names in place of pronouns, "Miss Bennet he acknowledged" becomes "Miss Bennet Darcy acknowledged", and the character tools count one person. No fix is known.

## Windows and menus

- **Six windows have the old look:** Excel charts, Data manipulation, PC-ACE data analysis, PC-ACE data validation, DB SQL, and Maps in Google Earth Pro (which goes away, below).
- **Package and Language Setup shows Tk's feather** in its title bar on Windows, where other windows show the NLP Suite icon. The cause is not known; a test on GitHub's Windows machine did not reach that window.
- **Greyed-out menus look active on the Mac** in DB SQL, PC-ACE data validation, the CoNLL analyzer, Knowledge graphs, GIS and Semantic aggregation. Tk 9 draws them that way and no style changes it. They are also 7 px wider, so in DB SQL the fourth Cross-complex box touches the + button; that one can be moved.
- **PC-ACE data analysis opens with a popup** about switching to its own input/output settings.
- **The "ALL options" windows could become categories of the menu.** Ask Roberto first: they are his design, and the TIPS send people to them.
- **Settings files** in `config/` could move from csv to a simpler name-and-value format.

### Dialog prose

About 450 messages in some 100 files are still in the old wording, most in Data visualization, the chart code, DB SQL, statistics (csv), PC-ACE and Data manipulation. The style is in `copy-style.md`; add each finished file to `PROSE_DONE` in `tests/test_copy_style.py`.

### Display scaling on Windows

At 150 % scaling the layout check reports 44 of 52 windows as too wide, though the ones looked at by eye are fine: it compares scaled widgets with an unscaled window. Correct the measurement with CustomTkinter's `ScalingTracker.get_window_scaling`, or run the check at 100 % only.

## Analyses

- **WSD still goes by the file name.** Semantic analysis refuses a CoNLL table whose name lacks "CoNLL"; the CoNLL analyzer stopped doing so in 1.6.64 (`CoNLL_util.is_CoNLL_table`).
- **Iconicity in the Corpus profiler differed once** between two runs of the same code (10 rows, first run in a fresh copy). Not explained.
- **DBpedia and YAGO are aging.** Wikidata would be the natural addition.
- **OpenIE, dates and the gender annotator need CoreNLP.** Little to gain by replacing it, since the zip brings Java.
- **Rare languages.** GlotLID recognizes about 2,000, if a corpus ever needs one (`language_fasttext_util.py`).

### SRL

Semantic role labeling (#129) depends on AllenNLP, abandoned in 2022, in its own Python 3.8. No maintained replacement for English was found (28 Nov). The choices are to leave it as it is, to load the same model without AllenNLP (not tried), or to use a large language model, which raises the question of reproducible results. A replacement must write the same csv columns, because SVO, Semantic analysis and the Corpus profiler read them.

## Speed

- **The first run after unzipping is slow:** BERTopic took 40 s to load on a Mac against 10 s afterwards, and 221 s against 45 on Windows. The menu has loaded the big libraries in the background since 1.6.56; nobody has measured how much that helps on a fresh copy.
- **Excel charts take over half of an N-grams run.** Leaving out rows that no chart can show would help, but it changes the workbook, so it needs a decision.
- **Large tables:** 96 loops go row by row and slow down sharply as tables grow, most in PC-ACE data analysis, the chart code and the Corpus profiler.

## Deadlines

### Google Earth Pro (June 2027)

Remove it, with its window and KML files, and use the folium web maps everywhere (Cora, 3 Dec). It is manageable: the GIS tools already fall back to folium when Google Earth is missing. About 45 files mention it, among them GIS, SVO, NER, PC-ACE, the Corpus profiler, the software setup, the menu and the TIPS. QGIS users, now told to import the KML, get the geocoded csv instead.

### Python 3.14 and gensim (October 2029)

Python 3.13 is supported until then. Gensim is what prevents 3.14: its last release (October 2025) has no build for it. If none comes:

- **Topic modeling with Gensim:** scikit-learn's LDA can replace it, with a coherence score of our own.
- **Word2Vec:** nothing maintained replaces it. Build gensim from source, or drop the option; the BERT embeddings cover the course.

Python 3.14 also brings Tk 9 to Windows, so check the windows there at 150 % scaling.

## Code and updater

- **Hidden errors:** some handlers in PC-ACE data analysis, the Corpus profiler and statistics (txt) only print an error instead of showing it.
- **Very large files:** `DB_PCACE_data_analysis_util` (7,700 lines), `charts_util` (5,600), `corpus_profiler_util` (4,200). When working in one, move what can be tested into its own function.
- **Updater:** a broken download starts again from zero, and stopping one with Ctrl-C blocks updates for 24 hours (the message says which folder to delete).
- **Documentation site:** the offline copy has no search.

## Open issues

`gh issue list` has them all. #580 (popups), #883 and #547 (speed) are partly done. #1566 is open for the "Normalize" label only (Roberto).

### Roberto's notes

Written 2021 to 2024, sorted on 3 December. Larger features: #1507 (speed), #129 (SRL), #1494 (imperatives), #288 and #312 (nominalization). The rest are his to keep as a wishlist or close:

- **Charts:** #44, #302, #445, #695, #734, #735, #1203, #1308, #1331, #1339
- **csv tools:** #273, #276, #713, #733, #1313
- **Search and spelling:** #1306, #87, #724, #1504
- **SVO filters by social actor:** #664, #1323, #1342
- **Data and knowledge bases:** #186, #481, #496, #497, #498, #770, #825, #1491
- **Other analyses:** #310, #860, #862, #1106, #1502, #1515
- **The Suite itself:** #887, #979, #1330
- **Mostly done or overtaken:** #768, #882, #884, #989, #581
