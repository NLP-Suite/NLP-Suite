# Future work — NLP Suite

The findings behind [PLAN.md](../PLAN.md): evidence, line numbers, proposed fixes. PLAN.md says what is next and in which order; this file says why and how. What has shipped is in [CHANGELOG.md](../CHANGELOG.md). Decisions are Cora's since 1 Dec 2026.

It has two parts. **Open work** is the to-do pool: delete an item, or the fixed part of it, in the PR that fixes it. **Reference** is what stays true: how a release goes, settled decisions, and background that explains the open items. Cite sections by name, not number (code comments and PLAN.md do), so the file can be rearranged without breaking them.

## Contents

**Open work**
- [UI overhaul](#ui-overhaul)
- [Outdated NLP tools and models](#outdated-nlp-tools-and-models)
- [Documentation site](#documentation-site)
- [Course needs](#course-needs)
- [Performance](#performance)
- [Python 3.14 and gensim](#python-314-and-gensim)
- [Outdated flows and copy](#outdated-flows-and-copy) (Dialog prose, Google Earth Pro, TIPS)
- [Open issues](#open-issues)
- [Tech debt](#tech-debt)
- [Bundle size](#bundle-size)
- [The updater: known limits](#the-updater-known-limits)

**Reference**
- [Release checks](#release-checks)
- [Python, Tcl/Tk and dependencies](#python-tcltk-and-dependencies)
- [Looks dead, is not](#looks-dead-is-not)

---

# Open work

## UI overhaul

Every window has the new look (CustomTkinter, 1.6.58 and 1.6.59) except Excel charts, Data manipulation, PC-ACE data analysis and validation, DB SQL and Maps in Google Earth Pro. Code comments cite findings by number (#2 to #20); those not listed here have shipped.

**The look, decided by Cora on 7 Dec:** rows, labels and button names in the order of the old window; red on Run only; ticks near-black, links black and underlined, every other control neutral; Run, then Close. Labels on the paths in the input/output row are in capitals (INPUT DIR); everything else is in sentence case (16 Dec).

### Tk 9 on the Mac: disabled comboboxes

On Tk 9 (aqua) a disabled ttk combobox draws like an enabled one (white field, separate arrow box) where 8.6 greyed it, and it is 7 px wider. In DB SQL the fourth Cross-complex query box now touches the + button; the same look shows in DB PC-ACE data validation, CoNLL table analyzer, Knowledge graphs, GIS and Semantic aggregation. It is Tk's own drawing: aqua's `Combobox.button` reads no style options and has no disabled case (`macosx/ttkMacOSXTheme.c`, unchanged on Tk's `main` on 28 Nov), so no style map fixes it. Options: accept it until Tk draws a disabled state; or, for DB SQL only, move the + button a few px right or give the four boxes width 19 on macOS + Tk 9 (measure on a Mac first).

### Proposed order (its own releases)

1. **The six windows in the old look.** Maps in Google Earth Pro goes with Google Earth Pro, below, so do not convert it.
2. **Settings files:** move the `config/` CSVs to a key-value format (`reminders.csv` was split in 1.6.58: texts in `lib/`, the user's choices in `reminders/`).
3. **Fold the hubs into the menu** (finding #11). Ask Roberto first: the hubs are his design, and the TIPS send people to them. Keep what they add, a grouping by subject, as a menu category or a preset search. What opens a hub would open the menu at that group: the menu's "(ALL options GUI)" entries, Sentiment analysis's button, and for Narrative analysis also `GIS_symbolic_main`, `GUI_util`, `GUI_IO_util` and `NLP_setup_update_util`.
4. **PC-ACE data analysis opens with a popup** when it switches the I/O to its own config (finding #9).

## Outdated NLP tools and models

Scanned 28 Nov 2026 from `requirements.txt`, the model IDs in `src/` and the GUI menus; replacements were checked with web searches (results only), and entries marked *judgment* were not checked. Lexicon and corpus-trained methods (VADER, NRC, hedonometer, MALLET, Word2Vec) are not state of the art but stay: they are interpretable, which matters in social-science work. Every swap changes outputs, so add new options beside the old ones, record the model ID in the output, and run the tool sweep (Release checks).

### Proposed order

| # | Change | Where | Risk |
|---|---|---|---|
| 1 | Retire the `transformer-srl` / AllenNLP 3.8 env | `SRL_util.py`, `SRL_worker.py`, `setup_SRL.py`, `lib/SRL/` | High: no maintained drop-in (SRL, SVO, OpenIE) |
| 2 | GlotLID for low-resource languages (only if a corpus needs them) | `language_fasttext_util.py`, `file_spell_checker_util.py` | Low: fastText identification is already in |
| 3 | A non-CoreNLP path for OpenIE, normalized dates (SUTime) and the gender annotator. Already parser-independent: clauses (Stanza constituency), quote attribution (`quote_attribution_util`, any CoNLL table) and SVO's enhanced dependencies (`Stanza_util` rebuilds conj/case labels). Small gain: the zip bundles Java (Cora, 7 Dec: later or not at all) | `SVO_main.py`, `Stanford_CoreNLP_util.py`, `parsers_annotators_main.py:138` | Medium (dates by `dateparser`); OpenIE has no maintained replacement |

### Parsers

- **Stanford CoreNLP** (repo mentions 4.2.0 and 4.6.0): pre-transformer models; still released (4.5.9 / 4.5.10 in 2025), mostly maintenance ([releases](https://github.com/stanfordnlp/CoreNLP/releases)). Keep as an option.
- **Stanza** (`>=1.12.2`): current and maintained ([release history](https://stanfordnlp.github.io/stanza/release_history.html)). Keep as default.

### NER and coreference

- **NER:** BERT (`djagatiya/ner-roberta-base-ontonotesv5-englishv4`) and GLiNER side by side. Score a candidate with `tests/ner_eval_litbank.py` (3,540 names of LitBank's coreference layer in 100 texts; exact span and type). F1 and seconds, Mac, 16 Dec:

  | | People | GPE | LOC | FAC | ORG | All | s |
  |---|---|---|---|---|---|---|---|
  | `gliner_medium-v2.1` (the Suite's) | 79.9 | 71.6 | 10.6 | 35.1 | 7.9 | **71.5** | 362 |
  | BERT | 55.1 | 75.0 | 32.6 | 46.9 | 19.8 | 55.7 | 126 |
  | `gliner-community/gliner_medium-v2.5` (Apache-2.0) | 83.1 | 74.9 | 14.6 | 39.5 | 6.5 | 74.4 | 405 |

  BERT finds people but misses the exact span (87.0 with overlap). To add a model, as an option and never the default: at least 3 points above the Suite's, at most 3 times its time, an 8 GB Mac, a usable licence, no new dependency. v2.5 gains 2.9. Not scored: `urchade/gliner_large-v2.1` and `gliner-community/gliner_large-v2.5` (Apache-2.0, about 1.8 GB each).
- **Coreference:** four packages: CoreNLP (about 2016, pronouns only), Stanza, fastcoref ("BERT", the quick look) and, since 1.6.57, [Maverick](https://aclanthology.org/2024.acl-long.722) (ACL 2024) with its LitBank weights, vendored as `maverick_vendored.py` (its PyPI package pins protobuf 3.20 and pulls hydra and lightning; on current torch it no longer loads its checkpoint, and on transformers 5 its encoder came up in half precision and crashed). Licence CC BY-NC-SA 4.0, accepted by Cora on 7 Dec (the Suite is non-commercial). **Measured on LitBank**, its ten held-out novels, CoNLL F1 without and with singletons, people's chains only, and seconds per text (about 2,000 words) on Cora's Mac (8 Dec): fastcoref 60.6 / 52.2 / 61.3, 0.5 s; LingMess 65.4 / 55.5 / 65.5, 8.9 s; Maverick OntoNotes 66.2 / 56.6 / 67.7, 30 s; Maverick PreCo 63.6 / 51.8 / 77.7, 32 s; Stanza 71.4 / 75.4 / 78.9, 26 s; **Maverick LitBank 75.0 / 78.1 / 82.9, 34 s**. Ten texts is small: trust the gap between fastcoref and the top two, not 2 or 3 points. Stanza's model is trained on CorefUD, which holds LitBank, so its score may be a little high. The vendored copy scores the same 75.0 (9 Dec). It reads a text in chunks of whole sentences of at most 2,000 words (`MAVERICK_CHUNK_WORDS`): DeBERTa-v3-large's attention and the sentence mask grow with the square of the length, and on an 8 GB Mac 4,000 words ran out of memory; on the same ten novels 1,500-word chunks score 72.5 and 1,000-word chunks 69.1, below Stanza.

### Sentiment and emotion

- **Cardiff RoBERTa / XLM-R** (`cardiffnlp/twitter-*`): trained on tweets, but measured on narrative (4 Dec 2026, `tests/sentiment_model_eval.py`: Alm's annotated fairy tales and SST-5) the English one is the best licensed model: 67% on the fairy tales against 70% for j-hartmann's 3-class RoBERTa-large (no licence, 13 times slower) and 29% for SiEBERT (no neutral class; most story sentences are neutral). Kept as the default; the multilingual one stays for other languages.
- **Keep:** VADER, hedonometer (also feeds Shape of Stories), NRC EmoLex.

### SRL, SVO, OpenIE

- **SRL:** [transformer-srl](https://github.com/riccorl/transformer-srl) (BERT-base, Shi & Lin 2019) on AllenNLP 1.2 / torch 1.7 / Python 3.8; AllenNLP was archived in 2022. The search found no maintained, pip-installable English PropBank SRL with pretrained models; research continues ([2025 survey](https://arxiv.org/html/2502.08660)). Options: keep it frozen and isolated; re-host the checkpoint on current torch/transformers without AllenNLP (*judgment*, unverified); or LLM extraction (open question: acceptable for an offline, reproducible research tool?). Any replacement must write the CSV columns `SRL_util` already produces, so `SRL_main`, `SVO_main`, `semantic_analysis_main` and `corpus_profiler_util` keep working.
- **OpenIE via CoreNLP** (2015, `SVO_main.py:441`): outdated; neural OpenIE or LLM triples (*judgment*).
- **SVO by dependency rules:** sound; improves with the parser.

### Embeddings and topics

- `all-MiniLM-L6-v2`, `all-distilroberta-v1` (2021), `bert-base-uncased` (2018) are dated. **Measured on 9 Dec** (`embed_eval.py`, CPU): STS-B Spearman, 20 Newsgroups k-means V-measure (as BERTopic clusters) and classifier accuracy, and seconds for the 657 sentences of the sample stories: all-MiniLM-L6-v2 82.0 / 58.6 / 72.1, 1.0 s; all-distilroberta-v1 82.4 / 55.4 / 73.2, 2.8 s; bge-small-en-v1.5 85.9 / 62.3 / 73.0, 2.3 s; bge-base-en-v1.5 86.4 / 63.8 / 74.2, 5.2 s; Qwen3-Embedding-0.6B (full precision; in bfloat16, how sentence-transformers loads it, it was slower still on CPU) 85.3 / 62.1 / 74.4, 33.7 s. So Qwen3 is not in the Embedding model menu: no better than the BGE models already there, and 6 to 15 times slower, with a 1.2 GB download. EmbeddingGemma is not either: its download needs a Hugging Face sign-in and Google's Gemma terms. bge-small is the default of BERTopic, semantic similarity and the classifier since 1.6.57 (Cora, 9 Dec); word embeddings keep all-distilroberta-v1. The tool sweep's compare will list those three tools' outputs as changed.
- **Keep:** Gensim Word2Vec, BERTopic (swap its embedder), MALLET; Gensim LDA as the no-Java fallback.

### MALLET 2.1

MALLET 2.1.1 ships in the zip at `mallet/` and runs through Java directly (`topic_modeling_mallet_util.java_command`); a source checkout downloads it on the first run (`ensure_MALLET`). It needs the `jdk.jshell` module, so the build jlinks the pinned Temurin 17 JDK with the JRE's 50 modules plus that one and fails if any is missing (75 MB on disk, 52 compressed; the full JDK would be 177). `jshell_missing` stops a run on a Java without it. CoreNLP 4.6.0's output on this runtime was byte-identical to the plain JRE's (Mac, 5 Dec). It ran on a real Windows laptop on 19 Dec.

### Knowledge graphs, lexicons, utilities

- **DBpedia Spotlight** (`knowledge_graphs_DBpedia_util.py:34`, a public http endpoint) and **YAGO**: aging; Wikidata is the natural fourth target (*judgment*).
- **WordNet** through NLTK is Princeton 3.0; Open English WordNet through `wn`. Wrap access in one helper first: the APIs differ.
- **Language detection:** fastText's 176-language model runs beside langdetect, spaCy, langid and Stanza since 1.6.56 (`language_fasttext_util`, through fast-langdetect). For low-resource languages, [GlotLID](https://huggingface.co/cis-lmu/glotlid) v3 (fastText, about 2,000 labels, Apache 2.0; [GitHub](https://github.com/AI-Natural-Language-Processing-Lab/GlotLID-language-identification-model)); map its ISO 639-3 codes to the 2-letter codes the language config uses.
- **Fine as they are:** textstat formulas, geopy/Nominatim, Gephi, word clouds. Spell checkers are basic (SymSpell or LanguageTool would be upgrades, *judgment*). The name-based gender annotator is a contested method, not an outdated model: a caveat in its TIPS file is enough.

## Documentation site

Docusaurus on GitHub Pages, https://nlp-suite.github.io/NLP-Suite/, live since 16 Dec; it replaced the GitHub wiki. Its pages come from `TIPS md/` and `docs/wiki/` through `docs-site/sync.py`, and `docs-site.yml` publishes them on a push to `roberto`, so a page about an unshipped feature waits for the release. Docusaurus was chosen to match the course site Roberto would run.

- **In the app:** a TIPS menu opens the live page when it answers (3 s), else the offline copy in the zip's `TIPS/`, else a user's own pdf of that name, else a message with the address (`TIPS_site_util`).
- **The offline copy** (`sync.py --offline-build TIPS`) uses Docusaurus's experimental hash router: check it at each upgrade (`docs-offline.yml` opens all 125 TIPS in Edge and Chrome). The one `TIPS_NLP_<name>.html` per TIPS must sit beside `index.html`: Safari refuses a page opened from disk that goes up a folder. Build with its own `node_modules`; a symlinked one crashed every page. Safari was checked on 4 pages, Firefox not at all.
- **Open:** an offline search (the search plugin fails a hash-router build); interactive parts (a sample input and its output, a picture of the menu's categories); one look shared with the menu and the course site (cards for each tool).

## Course needs

What QTM 446W (spring 2027, from 11 Jan) asks of the Suite.

- **Sample corpora** for weeks 1 and 2: the proposal asked for one each of news, fiction, speeches and social media; `lib/sampleData` has five book reviews and a few short stories, and the course site promises only those. Adding corpora needs them chosen and their licences checked: Cora's call.
- **Characters from coreference** (week 10), known limit: with names in place of pronouns, two names side by side can read as one person ("Miss Bennet he acknowledged" gives "Miss Bennet Darcy").

### Popups during a run (#580; 1.6.61, 1.6.62)

Left after 1.6.62's progress window and restyled popups:

- A tool that prints no "Processing file i/n" lines gets a moving bar, not a count. The old-look windows' popups are not restyled.
- Stanza's language menu promises Esc for all languages; Esc does nothing (as before).
- The CoNLL table analyzer skips the clause analysis when the table's file name lacks "CoNLL" (seen 17 Dec, not fixed).

## Performance

### Opening a GUI

1.6.56 took pandas, the blocking alerts, the fixed sleeps and the network checks off every GUI's start, and moved 54 heavy imports from the `*_main.py` files into the functions that use them (Mac, every GUI opened warm: 239 → 126 s) and the Parser & language setup's Stanza download out of its opening (19 → 1.6 s). Left:

- The shared `_util` modules still import their heavy libraries at the top, so any tool that imports one pays for all of them at RUN.
- Windows, measured 17 Dec on the 1.6.61 zip (GitHub runner, first / warm, s): BERTopic 221 / 45, sentence-transformers 41 / 30, seaborn 27 / 11, spaCy 25 / 13, Stanza 22 / 18, all the GUIs 248 / 186. The background import below was not running in that test.
- **The first open after unzipping is the slow one** (Mac, 27 Nov): BERTopic 40 s against 9.7 warm, spaCy 21–26 s against 1.2–1.4. 1.6.56 imports the heavy libraries once in the background when a new version's menu opens (`first_open_warmup_util`); measure a fresh unzip's first BERTopic run with it on both systems.

### The analyses themselves

On the homework tools the time is in the parser, PyTorch and the charts, not the Suite's own code (profiled 12 Dec with `SWEEP_PROFILE=1`, sample data and 300 articles). Not profiled: the tools outside the course. 96 `iterrows()` / row-append patterns in 29 files grow quadratically on large tables, most in `DB_PCACE_data_analysis_util` (35), `charts_util` (13) and `corpus_profiler_util` (6). One sweep's timings are not a benchmark: CoreNLP alone varied by -38 to +73 % between two.

- **Excel charts** are over half of an N-grams run (24 of 41 s on 200,000 words, 16 Dec): openpyxl writes 2.4 million cells. Its write-only mode gains 3%. What would gain: leaving out rows no chart can show (it changes the workbook, so it is a decision), or writing the sheet's XML ourselves (a risk for every chart).
- **Corpus profiler's iconicity differed once** (16 Dec): the first run in a fresh copy wrote 10 rows of `NLP_iconicity-vocab.csv` differently from later runs of the same code. Not explained.
- **Tried and left:** Stanza's sentiment in batches changes some labels; Stanza coreference on the Mac's GPU was slower.

**Minutes on 117,000 words** (Mac; `running_time_util.MINUTES` gives the start message's estimates). On 300 articles, 12 Dec: GLiNER 6.3, Stanza parse 7.5, SVO with Stanza 7.8, SVO with CoreNLP 9.7, Maverick 5.4, Stanza coreference and CoreNLP parse 15; under 1.5: spaCy, fastcoref, Gensim, BERTopic, MALLET, the sentiment dictionaries, WSI. On a stand-in, 16 Dec (300 pieces of 390 words from LitBank's novels; GLiNER and Stanza's parse within 15% of the articles): Stanza NER 3.5, BERT NER 2.5, BERT sentiment 2.8, Stanza sentiment 3.7, BERT word embeddings 3.7, shape of stories with BERT 2.5, the profiler's counts 5.3, syntax 3.6, semantics 7.1; semantic similarity and the text classifier under 0.3. Not timed: GIS, and anything on Windows.

## Python 3.14 and gensim

Python stays on 3.13 (supported to October 2029).

**Why not 3.14: gensim.** Its last release, 4.4.0 (Oct 2025), has wheels for cp39–cp313; the repo's last push was Nov 2025, with 465 open issues. On 3.14 pip would build it from C/Cython source on each runner. Everything else resolved on 3.14 on 28 Nov (uv pip compile): torch, transformers, spaCy, stanza, BERTopic and its stack, scikit-learn all have cp314 wheels. Windows gets Tcl/Tk 9 only with 3.14 (3.11–3.13 Windows builds carry 8.6), which nothing needs yet.

**What gensim does here, and what could replace it** (if no cp314 wheel comes before 3.13's end, or earlier by choice):
- **Gensim LDA** (`topic_modeling_gensim_util`; the corpus profiler's topics step): `Dictionary`, `Phrases` (bigrams), `LdaModel`, `CoherenceModel` (c_v), `pyLDAvis.gensim`. Replaceable by scikit-learn's `LatentDirichletAllocation` (variational Bayes, like gensim's), with `pyLDAvis.lda_model` for the map and a short c_v coherence of our own (NPMI over a sliding window). Topics would differ from gensim's run to run anyway; the sweep compare says how much. MALLET and BERTopic stay as the other two topic models. The MALLET-through-gensim path (`gensim.models.wrappers`, removed in gensim 4.0) could not be reached and was deleted in 1.6.56.
- **Word2Vec** (`word2vec_Gensim_util`, the "Word2Vec (via Gensim)" option): no maintained library trains skip-gram/CBOW as gensim does. Options: build gensim from source on the runners (it is still pure C/Cython against numpy and scipy), or keep Word2Vec and BERT side by side until then. The in-context BERT embeddings (1.6.56) cover the course's use of word vectors.
- `statistics_txt_util` only has a commented-out import.

**When 3.14 comes, Windows gets Tk 9.** Check whether Tk 9 declares the process DPI-aware and what 150 % scaling does to the placed layout, and a fallback for any Tk 9 feature used (SVG images, `tk sysnotify`, `tk print`). The shim does nothing on Windows.

## Outdated flows and copy

### Dialog prose

Done in the course tools, the menu, the setup windows, the CoNLL table analyzer and word clouds (1.6.60, 1.6.61), per `docs/copy-style.md`; `tests/test_copy_style.py` (`PROSE_DONE`) keeps those files so. Left: about 450 dialogs in some 100 files, most in Data visualization, `charts_util`, DB SQL, statistics (csv), `IO_files_util`, PC-ACE and data manipulation, and messages built in variables.

### Google Earth Pro

Keep until June 2027, then remove (Cora, 3 Dec), on its own branch, swept: the Google Earth GUI and the KML outputs go, and folium maps are used everywhere. The styling options it never applied (group icons, icon type, NAME, Color) go with it; RUN lists them since 1.6.56 (#1603).

- **What it touches:** about 45 files mention it or its KML output: `GIS_Google_Earth_main`, `GIS_Google_pin_util`, the KML steps of `GIS_pipeline_util`, `GIS_geocode_util` (`geocode`, `process_geocoded_data_for_kml`, `convertToGEP`) and `GIS_main`, the GIS options of SVO, NER, PC-ACE data analysis and the corpus profiler, the external-software setup, the menu, reminders, `simplekml`, the Pillow `ImageTk` icon preview, the TIPS on Google Earth, and the wiki.
- **Why it is easy:** the pipeline already falls back to the folium HTML maps when Google Earth Pro is missing, and `GIS_main` takes a csv of locations, so the menu's "From csv file to maps" can point there. QGIS users, told today to import the KML, get the geocoded csv instead (Layer > Add Delimited Text Layer, Latitude/Longitude).

### TIPS files

Edit the Markdown in `TIPS md/`; students can from "Edit this page" on the site, which opens a pull request. `Universal dependencies` (a 2020 copy of universaldependencies.org) breaks some paragraphs where the browser broke pages. The Google Earth TIPS go with Google Earth Pro, above.

## Open issues

Counts and titles: `gh issue list`. Partly done: #580 (Popups during a run), #883 and #547 (The analyses themselves).

### Since 2025

| # | Title | Kind | Note |
|---|---|---|---|
| 1614 | GIS country-bias list has only 2 countries | Needs info | Not reproduced; reporter asked for a screenshot (1 Dec) |
| 1566 | Excel "by Document" charts: no Document ID, no hyperlink | Enhancement | ID and links shipped in 1.6.62; open for the "Normalize" label (Roberto) |

### Roberto's notes (2021–2024)

Roberto's own notes (`Emory-NLP`), triaged on 3 Dec, sorted by what to do with each.

**Larger features.**
- Speed: pandas instead of per-record loops (#1507; see Performance).
- SRL (#129, already planned).
- Imperatives (#1494); nominalization (#288, #312).

**Roberto's call: wishlist or close.**
- Charts: #44, #302, #445, #695, #734, #735, #1203, #1308, #1331, #1339.
- csv tools: #273, #276, #713, #733, #1313.
- Search: #1306.
- SVO social-actor filters: #664, #1323, #1342.
- Spelling: #87, #724, #1504.
- Data and knowledge bases: #186, #481, #496, #497, #498, #770, #825, #1491.
- Other analyses: #310, #860, #862, #1106, #1502, #1515.
- The suite itself: #887, #979, #1330.
- Mostly done or overtaken: #768 (BERT: NER, coreference, embeddings and sentiment exist); #882 (NER output: IBM gone, GLiNER writes the shared layout); #884 and #989 (audio and videos); #581 (Harry Potter notebook).

## Tech debt

Measured 18 Nov 2026 over `src/` (223 files).

- **Silent failures:** no bare `except:` is left, and since 1.6.56 the user-facing handlers of `IO_files_util`, `charts_util` (the all-charts function) and `file_filename_util` report in a window (`IO_user_interface_util.report_not_produced`). Left: `pass`/`print` handlers in the other modules; most are per-row or per-sentence and rightly go on. Next by size: `DB_PCACE_data_analysis_util`, `corpus_profiler_util`, `statistics_txt_util`.
- **Hygiene:** 496 unused variables (F841); about 900 `print()` calls (move to `logging` over time). Large modules (lines): `DB_PCACE_data_analysis_util` 7,731 · `charts_util` 5,620 · `corpus_profiler_util` 4,191 · `Stanford_CoreNLP_util` 3,563 · `statistics_txt_util` 3,033. When you open one for a feature, pull testable helpers out instead of adding in place.

## Bundle size

Zips of 1.6.56: 665 MB (Mac), 707 MB (Windows), down from 818 and 877 for 1.6.49. Unpacked (Mac, 3 Dec) it is 2.2 GB, of which `python-env` is 1,920 MB; in it torch alone is 646 MB, then llvmlite 126 (numba, for UMAP and HDBSCAN), transformers 120 and scipy 100. Bytecode (`__pycache__`, 124 MB of the zip) is kept on purpose, for the first open (Performance). The build already removes the packages' own test suites and torch's C++ headers.

What is left is mostly torch. A CPU-only torch is what the Mac wheel already is; on Windows, check that pip resolves the CPU wheel and not a CUDA one (the Windows zip is 44 MB larger).

- **No PyInstaller at all** is the larger option: a small launcher that runs `python-env/python src/NLP_menu_main.py`. It changes the Mac `codesign` step, the `.command` launcher, the Windows DLL copy step, and what `get_java_executable()` and the updater take as the app folder (`sys.executable`'s). Only if the trim leaves too much.
- Keep `umap-learn` and `hdbscan` (BERTopic needs them) and `lib/namesGender` (compresses well).

## The updater: known limits

- No resume of a broken download. Ctrl-C during the download leaves `_update` behind, which blocks updates for 24 h (the message says which folder to delete).
- Ask students who report update problems to send the update log (`%TEMP%\NLP_Suite_update.log` on Windows) to coralynn.yang@emory.edu.
- A release file the NLP Suite itself rewrites at run time would keep the backup every time; none is known.

---

# Reference

## Release checks

### How a release goes (since 1.6.48)

Cut `release/X` from `roberto`, one commit per item, the version in `lib/release_version.txt` and at the top of the CHANGELOG. Push it to NLP-Suite/NLP-Suite and run "Release candidate checks" there (`baseline` = the last published version). When it passes, fast-forward `roberto` and `current-stable` to that commit, then tag it: branches first, since the in-app update check reads `current-stable`. No merge or squash, which makes a new commit.

**The checks count only on NLP-Suite/NLP-Suite, on the exact commit tagged.** The tag builds nothing: `build-installers.yml` publishes the zips of the passing run for that commit and refuses when there is none. A run on the fork is a rehearsal.

**When a Mac job stops for no reason of ours** ("not acquired by Runner", cancelled after 15 minutes; "lost communication"): `gh run rerun <id> --failed` keeps what passed. 1.6.60 took five attempts.

**Read the results, not only the colours.** The gallery's Popups (1.6.62) are "new" against an older baseline. `sweep-compare` fails on lost outputs but only lists changed ones: each has to be meant and in the CHANGELOG (1.6.61's word search on Stanza tables was found there). It has no list of intended losses. The Mac runner's 1024 px screen fails the widest windows in every version: compare with the baseline, and look at the gallery (`check-macOS`, `check-Windows`), which is how 1.6.49's text drawn a third larger was caught (#1819). `sweep=false` only when no analysis code changed since a sweep that was read.

### Settled decisions and checks

- **WSI keeps bert-base-uncased** (Cora, 7 Dec, back to the 3 Dec decision after trying the other way): the Embedding model setting is one choice shared by four sentence-level tools, and its sentence encoders are not trained to separate the senses of one word, so WSI does not read it (`WSI_util.WSI_MODEL`). A WSI-only model option could come later, after measuring sense quality.
- **coreferee** is gone from `requirements.txt` (it pins `spacy<3.6` and broke the PyInstaller build). `fastcoref` replaces it. Don't re-add it. spaCy is unpinned.
- **pygit2** is no longer a requirement (1.6.41): the source-checkout updater uses the `git` program. Don't re-add it.
- **`lib/release_manifest.tsv`** is written by the build's last step before zipping (1.6.41). The self-updater relies on it to tell the user's files from the release's: any step that adds files to `dist/` must come before it.
- **A release may delete files.** The self-updater installs the new release as a whole folder and carries over only `config/`, `reminders/` and files the user added (not in the old manifest); a release file the new release drops is left in `<folder>_previous` and goes with it. A dropped file the user had edited stays in that backup, which is then kept (`user_files` in `NLP_setup_self_update_util.py`).
- **Pillow** is pinned to 13.0.0 (1.6.47). The old 10.4.0 pin was for a Tcl/Tk crash in `PIL.ImageTk`, which only the Google Earth icon preview still uses, inside a try/except. Don't add new `ImageTk` callers: use `GUI_util.tk_image_from_pil`.
- **transformers** is `>=5.10` (1.6.47). Don't add a package that holds it below 5; `bert-extractive-summarizer` did, and was removed for it.
- **CI Python:** 3.13 for tests and installers (1.6.56; 3.11 before). The bundled `python-env` is CPython 3.13.18 from python-build-standalone `20261124`: Tcl/Tk 9.0.4 on the Mac, 8.6.15 on Windows; the build fails if that changes (Tcl/Tk 9 on the Mac).
- **Mac runners:** `macos-15` since 2 Nov 2026 (`macos-14` retired). No Intel Mac build.
- **`src/` is Ruff-formatted** (v1.6.40). PRs opened before that need a rebase, not a hand merge.
- **Update order matters.** The in-app check reads `current-stable`'s `lib/release_version.txt`, which changes before the tag's zips finish building. The self-updater and the launch popup both wait until that version's zip is on the release page.
- **When a release changes analysis code**, compare outputs zip against zip with `tests/tool_sweep.py`: `run` each unzipped zip (the last release and the candidate) into its own folder, pass `--external-config config/NLP_setup_external_software_config.csv` so the CoreNLP recipes find CoreNLP, then `compare` the two folders. Use `--only` for the changed tools when `pip list` of the two `python-env`s is the same; run everything when it is not. Differences that are noise, seen on 1.6.44 and 1.6.45: langdetect's confidence and vocd-D (random sampling); CoreNLP's speed assessment (timing); Character Emotion Arcs' character order within a sentence and "Lady Elliot"/"Elliot" (set order); floating-point noise around 1e-14. `tool_sweep_compare.NOISE` encodes these. Without `--external-config`, CoreNLP recipes are SKIPPED (a fresh unzip has no CoreNLP path).
- **Display scaling on Windows.** The Suite is DPI-aware: CustomTkinter makes the process per-monitor aware when its first window opens (awareness 0 before, 2 after, scaling 1.5 at 150 %; a Windows 11 laptop, 19 Dec). So `windows-scaling-check.yml` (the layout gate and the gallery at lower resolutions, which stood for 125 % and 150 %; 51 of 51 windows passed on 10 Dec) shows small screens, not scaling; its header and `dpi_probe.py`'s still say the Suite is not DPI-aware. At a real 150 % `gui_gallery.py` flags 44 of 52 windows (overflow 610 px at most) because it measures CTk's scaled widgets against Tk's unscaled window; those looked at by eye (Word clouds, Syntactic analysis, the menu) are fine. To fix: scale the measurement by `ScalingTracker.get_window_scaling`, or run the gate at 100 % only.
- **Checked on a real Windows laptop** (19 Dec, the 1.6.62 zip): first model downloads, start-up with an empty `config/`, the updater from 1.6.47, MALLET, the offline TIPS (all 124, with the site unreachable) and pytest. The CoreNLP recipes, skipped there, pass on the Windows runner (1.6.63). What is left by hand is in PLAN.
- **The tool sweep from inside a packaged Windows app** (the Claude desktop app) needs `APPDATA` pointing at a plain folder: the app redirects `AppData\Roaming`, and NLTK's pathsec then refuses its own `nltk_data` (three sentiment recipes failed for that reason alone).
- **On a dev checkout the sweep reads that checkout's own `config/`** (10 Dec): a person's I/O config (another corpus, dates as `yyyy-mm-dd` in field 1) empties the Date column of the sample articles, and the compare lists it as changed text in SVO, GIS and nominalization. Compare two checkouts only with the same `config/`, or give the sweep the default one; the zips ship the default, so release checks are not affected.
- **The self-updater can be checked without clicking:** in an unzipped previous release, add a file under `lib/`, a folder, and a config line, then run that release's own `NLP_setup_self_update_util.update_zip_install(app, "<new version>")` on its `python-env` with `tkinter.messagebox` patched to answer Yes, and `NLP_SUITE_UPDATE_QUIET=1` so the swap script shows no dialog. Then diff the tree against a clean unzip of the new release, and call `remove_previous_version(app, background=False)`. It needs the new release published; the swap waits while any `NLP_Suite` process runs. A first launch of the frozen menu opens the welcome screen, which waits for a click before the menu (and its backup cleanup) runs.
- **`bundle_gate.py` sets `DO_NOT_TRACK=1`** for every program it runs, and ignores CustomTkinter's `application has been destroyed` traceback when it closes the menu (both were false alarms on 17 Nov). `lib/release_version.txt` must equal the tag (CI enforces it).

## Python, Tcl/Tk and dependencies

### Python 3.13 (1.6.56)

1.6.56 bundles CPython 3.13.18 from python-build-standalone `20261124` (3.11.18 before), with Tcl/Tk 9 on the Mac and 8.6 on Windows; the build's Tcl check expects exactly that. Support runs to October 2029.

### Tcl/Tk 9 on the Mac (since 1.6.49)

What keeps the Mac looking like Tk 8.6, all in `src/tk9_fonts_util.py`, macOS + Tk 9 only:
- **Fonts:** Tk 9 draws N points as 4/3 N pixels whatever `tk scaling` says; the shim turns point size N into -N px in widget options, ttk styles and `tkinter.font.Font`.
- **`tk scaling` stays at Tk 9's 1.333.** Tk 9 converts a pixel size to points with it before drawing, so setting 8.6's 1.0 made every -N px font a third larger again (the first 1.6.49 candidate; #1819). Distances in c/i/m/p units follow it too: the only ones in `src/` were the welcome screen's three unsized canvases, which now get 8.6's 283x198 px.
- With both, the default font, buttons, labels and canvases measure the same as Tk 8.6 to the pixel, and the layout gate gives the same result per GUI on a Mac (30 Nov).

Open problems: the disabled comboboxes (UI overhaul) and Windows on Tk 9 (Python 3.14 and gensim).

### Dependencies

**Lock the versions a release is built with.** The build takes the newest of every library without a pin, so two builds a few hours apart differ: on 17 Dec torch 2.16 came out between the 1.6.62 rehearsal and its official checks and stopped every model-based tool (held at `torch<2.16` in `requirements.txt`; to lift it, Stanza and GLiNER must support it). A constraints file written by the last passing build would stop this.

Dependabot has one open alert on the app's requirements (29 Dec): Pillow up to 13.0.0, a crash in `ImageMath` (GHSA-rr9w-vmjp-9cg9), with no fixed release yet; `src/` does not use `ImageMath`. The other 7 are the docs site's (`domutils`, `parse5`). Re-read it when a requirement changes. It does not see the SRL env (`setup_SRL.py`: `transformer-srl==2.4.6`, torch 1.7, allennlp, spaCy 2, Python 3.8): old, with advisories of its own, but opt-in and local, with no newer release to move to. The moves Python 3.11 brought (python-dateutil 4, datasets 5.2, numpy 2.4, scikit-learn 1.9, scipy 1.17) are not pinned: the 1.6.47 sweep showed no change from them.

## Looks dead, is not

Scanned 10 Nov 2026: every `src/*.py` whose module name appears nowhere else in the repo (`grep -w`). Not swept: dead functions inside live modules, `lib/` data files.

`post_build_fixup.py` (the local-build counterpart of the workflow's "Copy data directories to dist" step; delete it only with a note in the spec on building locally without it); `src/network_graph_app.py` and `NetworkGraphViewer.spec` (the Network Graph Viewer, built on `ngv-*` tags); `setup_SRL.py` (SRL for source runs); the root `requirements-mac.txt` and `requirements-windows.txt` (installed by `build-installers.yml`).
