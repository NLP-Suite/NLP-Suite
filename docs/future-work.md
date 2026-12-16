# Future work — NLP Suite

The findings behind [PLAN.md](../PLAN.md): evidence, line numbers, proposed fixes. PLAN.md says what is next and in which order; this file says why and how. What has shipped is in [CHANGELOG.md](../CHANGELOG.md). Decisions are Cora's since 1 Dec 2026.

It has two parts. **Open work** is the to-do pool: delete an item, or the fixed part of it, in the PR that fixes it. **Reference** is what stays true: how a release goes, settled decisions, and background that explains the open items. Cite sections by name, not number (code comments and PLAN.md do), so the file can be rearranged without breaking them; the numbered findings in the UI overhaul table keep their numbers.

## Contents

**Open work**
- [Found for 1.6.60](#found-for-1660)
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

## Found for 1.6.60

From reading the code on 16 Dec. Delete each with its fix.

- **A newer GLiNER** (1.6.61, 16 Dec): the evaluation is now written down, `tests/ner_eval_litbank.py` (gold: LitBank's coreference layer's PROP_ names of people and places, 3,540 in 100 texts; LitBank's own sentence lines; exact span and type; the models run as the Suite runs them). It replaces the 8 Dec figures (57.9 for GLiNER, 45.5 for BERT), whose gold selection was not recorded. Overall F1 (people / GPE / LOC / FAC / ORG), seconds of inference for the 100 texts, Mac:

  | | People | GPE | LOC | FAC | ORG | All | s |
  |---|---|---|---|---|---|---|---|
  | `gliner_medium-v2.1` (the Suite's) | 79.9 | 71.6 | 10.6 | 35.1 | 7.9 | **71.5** | 362 |
  | BERT (`ner-roberta-base-ontonotesv5`) | 55.1 | 75.0 | 32.6 | 46.9 | 19.8 | 55.7 | 126 |
  | `gliner-community/gliner_medium-v2.5` (Apache-2.0) | 83.1 | 74.9 | 14.6 | 39.5 | 6.5 | 74.4 | 405 |

  With overlap instead of exact spans: 75.5, 80.1 and 79.6 (BERT's people: 87.0, against 55.1 exact: its spans are off, not its finds). The bar (at least 3 points above the Suite's model, at most 3 times its time, an 8 GB Mac, a usable licence, no new dependency): `gliner_medium-v2.5` gains 2.9, just under it, so nothing is added. Not scored, the 60-minute timebox ran out while downloading (about 1 MB/s): `urchade/gliner_large-v2.1` and `gliner-community/gliner_large-v2.5` (both Apache-2.0 on their model cards, about 1.8 GB each, the same `gliner` package). GLiNER2 needs its own package (a new dependency), so it was not tried. The v2.5 checkpoint was scored while a Chrome check ran for its first minute, so its 405 s may be a little high.

## UI overhaul

**Decision so far:** stay with CustomTkinter (CTk). A TypeScript front end would mean rewriting 55 GUIs and the way they start each other; CTk keeps every `run()` as it is.

**The look, decided by Cora on 7 Dec** from the pilots (`pilot/` on fork `ctk/pilot`; review page "NLP Suite CTk pilots"):
- The **familiar pilot** is the base: every row, label and button name of the Tk window in the same order, the welcome text gone, more room between rows.
- **Red on Run only**; ticks near-black, links black and underlined, every other control neutral.
- **Run, then Close**, as now.
- Sentiment's "GUIs available for more analyses" row stays.
- From the redesign, two ideas come in: only the chosen method's options show (as in its Topic modeling), and the parser and language show at the top of the window. Not "Change…" beside each path.

The findings below come from building every `*_main.py` under real Tk on a Mac (1470×956 screen), screenshotting it with `tests/gui_gallery.py` and walking its widgets; Windows was not looked at. Counts are from `grep` over `src/`.

### Where the migration stands

- **A CTk migration was mostly built in July and never merged.** Branch `ctk/phase1-grid` on the coralynnkc fork (last commit 23 Jul): `GUI_theme_util.py` (theme, widget factories, tooltips; 880 lines), `ctk_bundle_util.py` (the `CTkImage` fix for the bundled Python), `nlp_suite_theme.json`, `tests/ctk_bundle_smoke.py`, `tests/gui_gallery.py`, and Phases 2–3 (all GUIs converted, PRs #7–#20 on the fork). It is 49 commits ahead and 196 behind `roberto`, and 64 files conflict, mostly because v1.6.40 reformatted `src/`. Only the grid half of Phase 1 (`placeWidget` → grid) reached `roberto`.
- **On `roberto` only the menu's tool browser is CTk.** Everything else is plain Tk: 326 `tk.Label`, 321 `tk.Checkbutton`, 273 `tk.Button`, 214 `tk.OptionMenu`, 136 `tk.Entry`, 58 `ttk.Combobox`, 9 `tk.Scale`. 171 raw `.place()` calls bypass the layout helper.
- 9 GUIs opt out of the grid layout (`GUI_IO_util.GRID_OPT_OUT`): 7 on all platforms, `charts_Excel` and `file_manager` on Mac only.
- The branch's plan is `docs/CustomTkinter-Migration-Plan.md` on `ctk/phase1-grid` (deleted from `roberto`). Its Windows bundle smoke test (its §12.1) was never run.

### What the screenshots show

Most of these are about content and chrome, not the widget toolkit; CTk alone fixes only the last few.

| # | Finding | Where |
|---|---|---|
| 1 | The same five-line "Welcome to this Python 3 script…" block tops every GUI (about 110 px): it explains the HELP buttons, TIPS and RUN, and calls the tool a script | `GUI_util.GUI_top`, all 55 |
| 7 | The grid spreads columns across the full 1350 px, so a value can sit far from its label (GIS "Country bias", N-grams "Options", Sample corpus "Date type"); columns do not line up across rows | grid layout |
| 8 | Disabled controls are faint on the Mac: Tk draws disabled checkboxes and labels in the system grey there and ignores `disabledForeground`, which now darkens them on Windows and Linux (7 Dec). CTk sets its own colours | all |
| 9 | One window still opens with a popup: PC-ACE data analysis (when it switches the I/O to its own config). Setup external software has none since 1.6.61 (#580, see Course needs); the eleven tools that warned of a missing language config copy it from `lib/config_defaults` | `DB_PCACE_data_analysis_main` |
| 14 | The menu mixes the CTk tool browser with the Tk header and footer (its RUN is gone, 7 Dec) | `NLP_menu_main` |
| 19 | The I/O paths are long plain strings (`/Users/…/Documents/…/corpus`). Proposal: one read-only path widget for both I/O layouts, the folder name in bold and the rest dimmed, middle ellipsis, the full path on hover, click to open the folder | `GUI_util.IO_config_setup_full`, `_brief` |
| 20 | **The ⓘ, the one-line version label, "Paste text…", the chart row only where a GUI charts, and RUN and CLOSE in the bottom-right corner** are on `ui/chrome-fixes` (7 Dec; checked in a Tk 9 Mac gallery at 1470 px). Left to check by hand before it ships: Windows at 1920×1080 and at 150% (the ⓘ is now sized to a button's height, which should keep windows at their old height; Narrative analysis was 640 → 711 px with the 18 pt ⓘ), and the CI Mac runner's 1024 px gallery | `GUI_IO_util.help_mark`, `GUI_util.GUI_bottom` |

### Tk 9 on the Mac: disabled comboboxes

On Tk 9 (aqua) a disabled ttk combobox draws like an enabled one (white field, separate arrow box) where 8.6 greyed it, and it is 7 px wider. In DB SQL the fourth Cross-complex query box now touches the + button; the same look shows in DB PC-ACE data validation, CoNLL table analyzer, Knowledge graphs, GIS and Semantic aggregation. It is Tk's own drawing: aqua's `Combobox.button` reads no style options and has no disabled case (`macosx/ttkMacOSXTheme.c`, unchanged on Tk's `main` on 28 Nov), so no style map fixes it. Options: accept it until Tk draws a disabled state; or, for DB SQL only, move the + button a few px right or give the four boxes width 19 on macOS + Tk 9 (measure on a Mac first).

### Proposed order (its own releases)

0. **Settings files (decided 2 Dec, not started):** `reminders.csv` mixes the reminder texts, which the code owns, with the user's on/off choice, which the updater must keep, so a changed text never reaches an existing install and every title can exist twice (1.6.56 only made the copies agree). Keep the texts in code or `lib/`, and the user's choices in a small key-value file (title → on/off); move the `config/` CSVs to the same key-value format. The reminders menu itself moved under Setup on 7 Dec; that changed no file. Do it with the toolkit work, not before: today's CSVs are read byte-identically without pandas (1.6.56).

1. **Content and chrome first, no new toolkit** (decided by Cora, 7 Dec). Done on `ui/chrome-fixes`: the ⓘ, the version label, the chart row, the RUN line (#20); Watch videos in one colour and only where there are videos (#17); chart types only in the chart menu, other GUIs from the Data tools menu (#18); the language-config popups (#9, part); one heading font (#10); SVO's column headers (#12); `ttk.Scale` sliders (#15). Also done (7 Dec review): one bottom bar with no gaps and reminders under Setup (#5), a smaller ⓘ, ↗ on the open buttons, darker disabled text off the Mac (#8), no RUN in the menu (#14), labels and defaults in a few tools. Left: one path widget for the I/O paths (#19); the last popups at open (#9); `NLP_welcome_main` and `DB_PCACE_data_analysis_tabbed_main` still have the old look (Release 1.6.31, red Courier, "?HELP"): ask Roberto whether anything still opens them, and remove them if not; a few `*` menus remain (Sentiment analysis's algorithm).
   - **Not yet:** the welcome block (#1): without it the window looked wrong when it was tried, so it goes with a larger redesign. Almost all of it lives in `GUI_util` and `GUI_IO_util`, so all 55 GUIs change at once.
2. **Bring the CTk groundwork over as new files** (no conflicts): `GUI_theme_util.py`, `ctk_bundle_util.py`, the theme JSON, `tests/ctk_bundle_smoke.py`. Run the bundle smoke test inside a built zip on Windows and on a Mac before anything uses it.
3. **CTk chrome:** `GUI_top`, `GUI_bottom`, the help/tooltip and popup widgets through the factories. Every GUI gets the new look outside its own rows.
4. **Fold the hubs into the menu** (finding #11), before the conversion, so six windows are not converted only to be deleted. Ask Roberto first: the hubs are his design, and the TIPS send people to them. Keep what they add, a grouping by subject, as a menu category or a preset search (for example "Sentiments & emotions" listing its six tools); what opens a hub opens the menu at that group instead: the menu's "(ALL options GUI)" entries, Sentiment analysis's button, and for Narrative analysis also `GIS_symbolic_main`, `GUI_util`, `GUI_IO_util` and `NLP_setup_update_util`.
5. **Per-GUI conversion in tranches**, re-running the branch's mechanical recipe on today's files instead of rebasing its 49 commits; use the branch commits as the reference for each GUI's quirks.

Each PR carries before/after screenshots from `tests/gui_gallery.py` (in `roberto` since 1.6.43; unattended since 1.6.49, and run by the release-check workflow on Windows; the Mac runner cannot take screenshots, so on a Mac run it by hand).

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

- **NER, `djagatiya/ner-roberta-base-ontonotesv5-englishv4`:** adequate RoBERTa-base fine-tune (*judgment*). GLiNER sits beside it since 1.6.56, asked for the same 18 OntoNotes tags, and since 1.6.57 for the user's own types too. **Measured on LitBank (8 Dec)**: the names among LitBank's hand-labelled entities in 100 novels (4,738), exact span and type, F1, before and after 1.6.57's two fixes (BERT joins word pieces by whole word; GLiNER asked for places in short labels):

  | | People | GPE | LOC | FAC | Organizations | All |
  |---|---|---|---|---|---|---|
  | BERT, 1.6.56 | 33.7 | 70.8 | 28.9 | 42.9 | 31.8 | 38.9 |
  | BERT, 1.6.57 | 42.1 | 72.7 | 30.5 | 43.3 | 33.5 | 45.5 |
  | GLiNER, 1.6.56 | 63.1 | 2.0 | 8.3 | 0.6 | 9.2 | 49.1 |
  | GLiNER, 1.6.57 | 62.5 | 67.8 | 8.6 | 32.3 | 8.0 | 57.9 |

  The gold selection behind these 8 Dec figures was not recorded; since 16 Dec, `tests/ner_eval_litbank.py` gives 71.5 and 55.7 (Found for 1.6.60, A newer GLiNER).

  GLiNER is the better finder of people, BERT of places and organizations. Still open: GLiNER's organizations (8, from 63 gold names: too few to tune on) and LOC; BERT's people still score 70 with any overlap against 42 exact, mostly titles and boundaries ("the Lord High Chancellor" as "Chancellor"). LitBank's text has a space before punctuation, so BERT's trimming of a stop stuck to a name is tested, not measured.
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

Built on `release/1.6.57` (7 Dec): `build-installers.yml` jlinks the pinned Temurin 17.0.21 JDK into `dist/NLP_Suite/jre` with the JRE's own 50 modules plus `jdk.jshell` (`--strip-debug --no-man-pages --no-header-files --compress=2`), and fails the build if any of those 51 is missing (jlink adds the seven modules `jdk.jshell` needs, 58 in all, 75 MB). `IO_libraries_util.MALLET_version_of_folder` accepts `bin` + `lib` (2.1) as well as `bin` + `class` (2.0.8); the download link, the file name (`mallet-2.1.1-bin.zip`, one zip for both systems) and the two MALLET TIPS point to GitHub (mimno/Mallet). Before a run, `topic_modeling_mallet_util.jshell_missing` stops a MALLET 2.1 run on a Java without `jdk.jshell` (a source checkout with a JRE) with a message, instead of MALLET's `NoClassDefFoundError: jdk/jshell/JShellException`. The release check's sweep gives the candidate MALLET 2.1.1 (checksum checked) and the baseline the 2021 build, so the compare lists any change in the topics.

**Measured on the Mac** (5 Dec, Temurin 17.0.21): the runtime is 63 MB on disk without jshell, 75 MB with (43 and 52 MB compressed; the full JDK would be 177 MB compressed). The jshell runtime gives byte-identical output to Temurin's JRE for seven CoreNLP 4.6.0 pipelines (pcfg and nn parsers, coref + quote, gender, sentiment, OpenIE, NER/dates) on three sample texts, and for MALLET 2.0.8; MALLET 2.1.1 runs on it and matches 2.0.8's topics and document proportions (seed 1, one thread).

**Still to check:** the jlink step on the Windows runner (the release check's build), and `mallet.bat` on Windows by hand (PLAN, Windows check).

**Bundled, and out of Setup** (Cora, 7 Dec): MALLET 2.1.1 (Apache 2.0, 2.9 MB without its sample data) ships at `<app>/mallet`, checksum checked in the build; a source checkout downloads the same release there on its first MALLET run (`topic_modeling_mallet_util.ensure_MALLET`, `/mallet/` ignored by git). MALLET is no longer in Setup external software, and a MALLET row in an older `NLP_setup_external_software_config.csv` is dropped when read; the MALLET installation TIPS is gone. MALLET runs through Java directly (`java_command`: bin/mallet's options, the jars on the class path), which drops MALLET_HOME, the PATH juggling and the no-spaces rule. Checked on the Mac (7 Dec): the workflow's jlink and MALLET steps run as written; topic modeling on 10 sample texts through the bundled MALLET and the jlinked Java, with spaces in all three paths, 3 s; the first-use download from GitHub matches the checksum. The sweep uses the zip's own MALLET.

### Knowledge graphs, lexicons, utilities

- **DBpedia Spotlight** (`knowledge_graphs_DBpedia_util.py:34`, a public http endpoint) and **YAGO**: aging; Wikidata is the natural fourth target (*judgment*).
- **WordNet** through NLTK is Princeton 3.0; Open English WordNet through `wn`. Wrap access in one helper first: the APIs differ.
- **Language detection:** fastText's 176-language model runs beside langdetect, spaCy, langid and Stanza since 1.6.56 (`language_fasttext_util`, through fast-langdetect). For low-resource languages, [GlotLID](https://huggingface.co/cis-lmu/glotlid) v3 (fastText, about 2,000 labels, Apache 2.0; [GitHub](https://github.com/AI-Natural-Language-Processing-Lab/GlotLID-language-identification-model)); map its ISO 639-3 codes to the 2-letter codes the language config uses.
- **Fine as they are:** textstat formulas, geopy/Nominatim, Gephi, word clouds. Spell checkers are basic (SymSpell or LanguageTool would be upgrades, *judgment*). The name-based gender annotator is a contested method, not an outdated model: a caveat in its TIPS file is enough.

## Documentation site

Decided by Cora on 3 Dec: Docusaurus on GitHub Pages under the NLP-Suite organization, built from the Markdown already in the repo: the 174 TIPS (one page per tool, searchable and linkable; the in-app TIPS PDFs keep being built from the same files) and the 15 `docs/wiki/` pages as Getting started. One source, so it replaces the wiki rather than adding a third copy. Live since 16 Dec at https://nlp-suite.github.io/NLP-Suite/; telling Roberto is still open. From 1.6.60 the app, the README and the TIPS link to the site, not the wiki, and `publish-wiki.yml` is gone (the wiki stays as it was until it is turned off, after asking Cora). Search engines do not index wikis of repos this size.

- **Why Docusaurus:** to match the course site Roberto would run on his own GitHub (modelled on Emory's NLP Essentials site). Check Astro Starlight when it starts. Tell Roberto before switching.
- **In the app** (14 Dec; offline copy 1.6.61): every TIPS menu opens the TIPS's page on the site when the page answers (a HEAD request, 3 s), and the same page in the offline copy of the site in the zip's `TIPS/` when not; then a pdf of the TIPS's name if one is there (a user's own), then a message offering the page's address (running from source with no copy built). `TIPS_site_util` decides; `lib/tips_pages.json`, the TIPS -> page map (keyed by the old pdf names, which the GUIs' `TIPS_lookup` still use), is written by `docs-site/sync.py` and tested to be current (`tests/test_docs_site.py`). No pdf is kept or shipped since 1.6.61 (`build_tips.py <name>` builds one to print).
- **The offline copy** (1.6.61): `sync.py --offline-build TIPS`, run by `build-installers.yml` (Node 22.12.0, `npm ci`): Docusaurus 3.10.2 with `DOCS_SITE_OFFLINE=1`, i.e. `future: {experimental_router: 'hash'}`, `baseUrl: '/'`, no local search (`@easyops-cn/docusaurus-search-local` fails a hash-router build; an offline search is still to be found), no "Edit this page", and a client module that scrolls to a section (a page opened at `#/page#section` opened at its top in Chrome and Safari). One `TIPS_NLP_<name>.html` per TIPS sits beside `index.html` and redirects to `index.html#/<page>`: the systems' "open this file" drop a `#`, and Safari refuses a page opened from disk that goes up to a parent folder (a first version had them in `open/`). Checked 16 Dec, from a folder named with spaces and non-ASCII letters: Chrome on the Mac, all 125 TIPS (`docs-site/offline_check.js`: rendered, 583 images, a section link scrolls, opened at a section scrolls), Safari by hand on 4 pages (render, images, opened at a section), Edge and Chrome on Windows by `docs-offline.yml`. Firefox not tried (not installed on the Mac). Sizes: 33 MB unpacked, 30 zipped, against the pdfs' 49 MB. A build with `node_modules` symlinked from elsewhere crashed every page ("Cannot read properties of undefined (reading 'id')"): build with its own `node_modules`. The setting is experimental: check it at each Docusaurus upgrade.
- **Publishing** (14 Dec): `.github/workflows/docs-site.yml` runs `sync.py`, fails on a stale `lib/tips_pages.json`, builds and deploys to GitHub Pages, on a push to `roberto` that changes `docs-site/`, `TIPS md/`, `docs/wiki/` or the map, or from the Actions tab. Each repository needs Settings > Pages > Source: GitHub Actions once; on for NLP-Suite/NLP-Suite since 16 Dec. The site's address comes from the repository (`actions/configure-pages`), so a fork publishes its own copy; the app opens `nlp-suite.github.io/NLP-Suite/`.
- **Most of the work** is checking that the 174 converted pages render.
- **What the PDFs cannot do** (Cora, 4 Dec): one scrolling page per TIPS, with links to the other TIPS and to the code in place of TIPS file names, and interactive parts (a sample input and its output, the menu's categories as a visual).
- **Design it with** the new menu and the course site mock-up (cards for each tool, search, a picture of the categories; artifact "QTM 446W course site", #corpora) so the three look like one product.
- **Cora on the preview (7 Dec):** no "read all docs" entry; the nav pane's +/− toggles sit too low (align them with their row's text); use the Suite's logo and colours.

## Course needs

What QTM 446W (spring 2027, from 11 Jan) asks of the suite, from the course site mock-up and the curriculum proposal (artifacts "QTM 446W course site" and "QTM 446W, modernized", 3 and 10 Dec), against the code on 12 Dec.

- **Check the machine** (every homework hand-checks 20 outputs of one tool): not in the suite. Built on the 1.6.59 branch and taken out (Cora, 12 Dec): students draw and score the 20 rows in a spreadsheet.
- **MALLET in the zip** ("the suite brings its own … MALLET", the course site's setup page): true from 1.6.57, whose build adds it; not in 1.6.56.
- **Sample corpora** for weeks 1 and 2: the proposal asked for one each of news, fiction, speeches and social media, pre-profiled; `lib/sampleData` has the five book reviews and a few short stories, and the course site now promises only those. Adding corpora needs them chosen (and their licences checked): Cora's call.
- **Characters from coreference** (week 10): one Run from 1.6.59: Coreference's "Then find the characters" parses the coreferenced text and runs the character network and quote attribution (`coref_characters_util`); before, three steps (measured on a hand-coded chapter on 4 Dec). The course site's week 10 can name the tick. Run for real on 12 Dec, on three chapters of *Pride and Prejudice*: BERT, Stanza and CoreNLP coreference, and Stanza, spaCy and CoreNLP as the parser. Co-occurrences went from 47 in the original text to 424 (BERT, then Stanza). Known limit, from putting names in place of pronouns: two names left side by side can read as one person ("Miss Bennet he acknowledged" gives "Miss Bennet Darcy").

### First-time popups (#580, 1.6.61)

Recorded on 16 Dec on the Mac, source tree, first-run state (no `reminders/`, `config/` seeded from `lib/config_defaults` as in the zip, no licence accepted): each course window opened under a recorder, and one tool-sweep recipe per tool run on `lib/sampleData` with reminders on (not `NLP_SILENT`). spaCy where the tool takes a parser. CoreNLP paths not recorded (no Java on the Mac).

| Where | Popup | Decision |
|---|---|---|
| Any window, first launch | The licence window | Kept (licence) |
| Setup external software, opening | Warning listing the missing software (the "Missing external software" row lists it), then "Do you want to watch the video…?" (the Videos menu has it) | Removed in 1.6.61; what was in the warning (all optional, download vs install) is the row's ⓘ |
| Setup external software, opening, source checkout with no Java | "Java error", offers the download page | Kept (download); the zip carries its JRE |
| Other course windows (menu, setup, NER, sentiment, topics, SVO, N-grams, parsers, CoNLL, coreference, word embeddings, shape of stories), opening | none | |
| Every tool's Run | "Analysis start" / "Analysis end" boxes that close themselves after a countdown (2 per step: SVO 6, shape of stories 6) | Kept, doubtful (Cora) |
| NER | "Map extracted locations?" | Kept (online service, long run) |
| Sentiment (and any tool whose outputs go in subfolders) | "Output files": the count, and that the folder opens | Kept, doubtful (Cora): it says what the opened folder shows |
| Topic modeling | Note on corpus size (topics shift with few documents) | Kept (wrong results) |
| SVO | "Gephi installation" asked once for each network graph (3 times a run) | Asked once a window since 1.6.61 |
| CoNLL table analyzer, ticking All analyses | Reminder that CoreNLP's neural-network parser gives no clause tags, whatever parser made the table | Removed in 1.6.61 (CoreNLP's parse still shows it; the reminder's on/off choice keeps working there) |
| Shape of stories | "fewer than the recommended 50 files" | Kept (wrong results) |
| Shape of stories, clustering | Three sliders in turn (window size, vector size, number of clusters), each preset to its recommended value | Kept, doubtful (Cora): could be rows of the window, or the recommended values without asking |
| N-grams, parsers, coreference, word embeddings | only the start/end boxes | |

Reminders on by default (`lib/reminders.csv`, 19 rows) that a course tool can show: "Topic modelling: Number of topics", "No SVO records extracted" (only when none), "GIS geocoder" (only when mapping). Not removed.

## Performance

### Opening a GUI

1.6.56 took pandas, the blocking alerts, the fixed sleeps and the network checks off every GUI's start, and moved 54 heavy imports from the `*_main.py` files into the functions that use them (Mac, every GUI opened warm: 239 → 126 s) and the Parser & language setup's Stanza download out of its opening (19 → 1.6 s). Left:

- The shared `_util` modules still import their heavy libraries at the top, so any tool that imports one pays for all of them at RUN.
- Re-measure on Windows with `tests/startup_bench.py` on the zip (the 9 Nov Windows figures were 2–3 times the Mac's).
- **The first open after unzipping is the slow one** (Mac, 27 Nov): BERTopic 40 s against 9.7 warm, spaCy 21–26 s against 1.2–1.4. 1.6.56 imports the heavy libraries once in the background when a new version's menu opens (`first_open_warmup_util`); measure a fresh unzip's first BERTopic run with and without it on both systems.

### The analyses themselves

Not profiled. Read from the code: 96 `iterrows()` / row-append patterns in 29 files, most in `DB_PCACE_data_analysis_util` (35), `charts_util` (13) and `corpus_profiler_util` (6); they grow quadratically on large tables. Time one real corpus run per tool with `cProfile` and fix what the profile shows. Python 3.11 left the analyses' speed unchanged (27 Nov, 20 sweep recipes, 629 → 615 s): their time is in PyTorch, spaCy, numpy/pandas and Java. One sweep's timings are not a benchmark: CoreNLP alone varied by -38 to +73 % between two sweeps. Profiled 12 Dec (`SWEEP_PROFILE=1`, 20 homework recipes, spaCy, sample data): the NLP Suite's own functions took under 1 s of each 7 to 31 s run; Shape of stories' vectorizer, the one row-by-row loop on a homework path that scales with the corpus, was rewritten (0.09 s to 0.0005 s per 3,000-sentence story). 

**At course size** (Mac, 12 Dec, `SWEEP_PROFILE=1` with `--input`: 300 articles, 117,000 words; *Pride and Prejudice* in 60 chapters, 121,000 words; N-grams, Style analysis, VADER, both parsers, the CoNLL analyzer, the character network). One hot spot of the NLP Suite's own: `IO_csv_util.remove_hyperlinks` looked each row's document up on disk (4 to 8 s a run under the profiler); fixed, same output, that step 2.8 to 1.4 s on the 300-article CoNLL table. The character network and quote attribution take 5 s. What is left is not the Suite's own code:

- **Stanza**: 13 min to parse the 300 articles, 7.5 since the documents go in batches (`text_batches_util`); the novel, before that, ran past 30 min (stopped at chapter 40 of 60). spaCy parses them in 1 and 2 min. Style analysis's complexity and readability (Stanza's constituency parser) take 7 and 9 min, its lemmas 4 and 6. Worth saying on the course site: spaCy for a novel.
- **Excel charts**: about half of an N-grams run (20 of 40 s), in openpyxl and pandas writing every row of the table into the chart's workbook. Profiled 16 Dec (N-grams, plain words, on the first 2,000 words of LitBank's 100 novels, 200,000 words; Mac): 24.4 of 41 s in `charts_Excel_util.create_excel_chart`, 13 workbooks of 640,000 rows, 2.4 million cells in all: openpyxl's save 13.3 s (its per-cell XML writer alone 8.3), `append` 6.4, `IO_files_util.getFilename` on every cell's first value 2.4 (asked only for values that could be a path since 1.6.61, `charts_Excel_util.file_tail`: the run 28.4 to 27.3 s unprofiled, three runs each, the same workbooks byte for byte). openpyxl's write-only workbook, which writes each row as it is appended, gave 23.6 s (3% less): the cost is writing each cell, not keeping it. Left as it is in 1.6.60 (the bar was about 25%). What would gain: not writing rows no chart can show (a bar chart of 50,000 N-grams; that changes the workbook, so it is a decision, not a speed-up), or writing the sheet's XML without openpyxl (a new risk for every Excel chart).
- VADER's 78 and 98 s are mostly Stanza's sentence splitting.
- **Corpus profiler's iconicity differed once** (16 Dec, sample articles): the first run in a fresh copy of the Suite wrote 10 rows of `NLP_iconicity-vocab.csv` differently from three later runs, two of them on the same code (found comparing chart workbooks for 1.6.61). Not explained; rerun on a fresh copy before trusting a sweep comparison of it.

**Every class tool on the 300 articles** (Mac, 12 Dec, after the batches; minutes): under 1.5: spaCy parse and NER, SVO with spaCy (0.8), fastcoref (0.8), Gensim, BERTopic (0.5 to 0.8), MALLET (0.3), Gensim Word2Vec, ANEW, hedonometer, SentiWordNet, WSI, shape of stories (spaCy); 2.5 to 6: BERT and Stanza sentiment, BERT and Stanza NER, BERT Word2Vec, shape of stories (BERT), Maverick (5.4), the profiler's counts, syntax and semantics; 6 to 10: GLiNER (6.3), Stanza parse (7.5), SVO with Stanza (7.8), SVO with CoreNLP (9.7); 15: Stanza coreference, CoreNLP parse. These minutes are the start message's estimates since 1.6.60 (`running_time_util.MINUTES`), those under 1.5 none. **Timed one by one (16 Dec, 1.6.61)**, on a stand-in for the 300 articles, which are no longer on disk: 300 pieces of 390 words cut from the first 2,000 words of LitBank's 100 novels (117,000 words; the novels in file-name order, each cut in turn, the first 300 pieces). On it GLiNER took 5.5 min (6.3 on the articles) and Stanza's parse 8.2 (7.5), within 15%, so its minutes stand in for the articles'. Minutes: Stanza NER 3.5, BERT NER 2.5, BERT sentiment 2.8, Stanza sentiment 3.7, BERT word embeddings 3.7, shape of stories (BERT) 2.5, the profiler's counts 5.3, syntax 3.6 and semantics 7.1, semantic similarity 0.2, the text classifier 0.04 (TF-IDF) and 0.2 (sentence embeddings; 200 labelled pieces, 100 to classify). The four in MINUTES that shared "2.5 to 6" now have their own (Stanza NER, Stanza sentiment, BERT NER, BERT word embeddings); semantic similarity and the classifier are short runs. No sleep of the Mac during any run (`pmset -g log`). Stanza NER ran while two windows were opened for a check, so its 3.5 may be a little high. Not timed: GIS (Nominatim); on Windows, none. Tried and left: Stanza's sentiment in batches changes some labels; Stanza coreference on the Mac's GPU (MPS) was slower (stopped unfinished, past the CPU's time).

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

1.6.60 rewrote the dialogs that the course tools' windows show (NER, sentiment analysis, topic modeling, word embeddings, coreference, the corpus profiler, N-grams & co-occurrences, SVO, parsers & annotators, shape of stories) and the "not set up" message of the ten windows that have it, per `docs/copy-style.md`: titles that say what is wrong ("Nothing selected", not "Warning"), no "Please,", what each button of a question does. 1.6.61 did the same for the menu, the two setup windows (input/output, parser & language), `config_util`'s missing-config message, the CoNLL table analyzer, word clouds and shape of stories' score checks (`shape_of_stories_vectorizer_util`); `tests/test_copy_style.py` keeps those files without a "Warning" title or "Please," (`PROSE_DONE`). Left: about 450 dialogs in some 100 other files, most in Data visualization, `charts_util`, DB SQL, statistics (csv), `IO_files_util`, PC-ACE and data manipulation, and the messages built in variables. Sentences written all in capitals kept INPUT and OUTPUT in capitals in 1.6.60.

### Google Earth Pro

Keep until June 2027, then remove (Cora, 3 Dec), on its own branch, swept: the Google Earth GUI and the KML outputs go, and folium maps are used everywhere. The styling options it never applied (group icons, icon type, NAME, Color) go with it; RUN lists them since 1.6.56 (#1603).

- **What it touches:** about 45 files mention it or its KML output: `GIS_Google_Earth_main`, `GIS_Google_pin_util`, the KML steps of `GIS_pipeline_util`, `GIS_geocode_util` (`geocode`, `process_geocoded_data_for_kml`, `convertToGEP`) and `GIS_main`, the GIS options of SVO, NER, PC-ACE data analysis and the corpus profiler, the external-software setup, the menu, reminders, `simplekml`, the Pillow `ImageTk` icon preview, the TIPS on Google Earth, and the wiki.
- **Why it is easy:** the pipeline already falls back to the folium HTML maps when Google Earth Pro is missing, and `GIS_main` takes a csv of locations, so the menu's "From csv file to maps" can point there. QGIS users, told today to import the KML, get the geocoded csv instead (Layer > Add Delimited Text Layer, Latitude/Longitude).

### TIPS files

Written in Markdown (`TIPS md/`) since 1.6.56; opened as pages of the documentation site, online or offline, since 1.6.61, with no pdfs. **Edits from students** (Cora, 10 Dec): the course site's "Contribute to the NLP Suite" page invites students to rewrite TIPS by editing the Markdown in GitHub's browser editor, which opens a pull request from their fork. Since 1.6.61 each page's "Edit this page" opens its source on `roberto` (`custom_edit_url`, written by `sync.py`), and a pull request that changes only a `.md` needs nothing rebuilt (the stale-pdf test went with the pdfs). `Universal dependencies` (a 2020 copy of universaldependencies.org) breaks some paragraphs where the browser broke pages. The Google Earth TIPS go with Google Earth Pro, above.

## Open issues

75 open on 7 Dec 2026, after the 1.6.56 merge (#1842) closed 51. No pull requests open.

### Since 2025

| # | Title | Kind | Note |
|---|---|---|---|
| 1616 | Progress indicator never shows "complete" | Needs info | Probably the OS busy cursor; reporter asked for OS and screenshot (1 Dec) |
| 1614 | GIS country-bias list has only 2 countries | Needs info | Not reproduced; reporter asked for a screenshot (1 Dec) |
| 1566 | Excel "by Document" charts: no Document ID, no hyperlink | Enhancement | |

### Roberto's notes (2021–2024)

Roberto's own notes (`Emory-NLP`), triaged on 3 Dec, sorted by what to do with each.

**Larger features.**
- Speed: pandas instead of per-record loops (#1507; see Performance).
- SRL (#129, already planned).
- Imperatives (#1494); nominalization (#288, #312).
- A documentation site in place of the wiki (see Documentation site).

**Roberto's call: wishlist or close.**
- Charts: #44, #302, #445, #695, #734, #735, #1203, #1308, #1331, #1339.
- csv tools: #273, #276, #713, #733, #1313.
- Search: #1306.
- SVO social-actor filters: #664, #1323, #1342.
- Spelling: #87, #724, #1504.
- Data and knowledge bases: #186, #481, #496, #497, #498, #770, #825, #1491.
- Other analyses: #310, #860, #862, #1106, #1502, #1515.
- The suite itself: #887, #979, #1330.
- Done in 1.6.61, to close when it is published: #572 (a file open in Excel), #1561 (the passive search), #580 (first-run popups; the doubtful ones are listed under Course needs).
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
- A release file the NLP Suite itself rewrites at run time would keep the backup every time; none is known.

---

# Reference

## Release checks

### How a release goes (since 1.6.48)

Each piece lands on `roberto` as its own squash-merged PR. `release/vX` is `roberto` plus one bump commit (`lib/release_version.txt`, the CHANGELOG heading). Run "Release candidate checks" (`release-checks.yml`, `baseline` = the last published version) on it; then promote `current-stable` to that commit (fast-forward), tag `vX` there, and merge the release branch back into `roberto` with a merge commit. A fix found during the checks lands on `roberto` first and is cherry-picked onto the release branch, which makes the merge-back conflict in CHANGELOG.md: resolve it to the release branch's tree (#1821).

**The checks must run on origin, on the exact commit that gets tagged.** The tag builds nothing: `build-installers.yml` publishes the zips of the newest successful release-checks run for that commit in NLP-Suite/NLP-Suite, and refuses when there is none, so a fork run does not count and any later commit needs a new run. A Mac job that never gets a runner is cancelled after 15 minutes with no steps: `gh run rerun <id> --failed` keeps the jobs that passed, and the run's result is its last attempt's. `sweep-compare` fails on any lost output and has no list of intended losses: when the analysis code has not changed since a sweep that was read, run with `sweep=false` and cite that run (1.6.56 cited 47565360441).

**Before the tag, look at the Mac gallery, not only the job colours.** The Mac layout gate on CI cannot catch a size change: the runner's ~1024 px screen fails 44 of 50 GUIs on every version. Compare `gallery-cand` with `gallery-base` in the `check-macOS` artifact (each zip's gallery is its own `src/` on its own Python, so a GUI the release changed should differ and every other one should be pixel-identical); `gallery_diff.py` lists the GUIs that differ in each check job's summary. That is how the 1.6.49 checks caught all Mac text drawn a third larger (#1819), with every job green.

**The 1.6.58 sweep against 1.6.56 (run 48608394921, 10 Dec) lists four REGRESSIONs that are meant:** `coreference_Maverick` and `SVO_CoreNLP_coref` write to `coref_Maverick_…` and `coref_BERT_…` folders, no longer the mislabelled `coref_CoreNLP_…`; `NER_timeline_only` ("Entity timeline only") draws the timeline and no longer extracts the NER tables too; `statistics_csv_field_frequency` names one chart `NLP_csv_…` (the csv/CSV copy pass). The real ones were fixed: Gensim and MALLET's pyLDAvis page on scikit-learn 1.10, the profiler's CoreNLP question no longer answered No (a recipe's `yes` keys now ignore case), and a recipe setting a variable the search window lost (now caught by `test_every_variable_a_recipe_sets_is_in_its_gui`).

### Settled decisions and checks

- **WSI keeps bert-base-uncased** (Cora, 7 Dec, back to the 3 Dec decision after trying the other way): the Embedding model setting is one choice shared by four sentence-level tools, and its sentence encoders are not trained to separate the senses of one word, so WSI does not read it (`WSI_util.WSI_MODEL`). Since 1.6.57 `WSI_classes` matches word pieces to words by character offsets (through `bert_context_embeddings_util`), not BERT's "##" marks, so any Hugging Face model would run; its output is byte-identical to 1.6.56 on three sample stories with four multi-piece keywords (7 Dec). A WSI-only model option could come later, after measuring sense quality with other models.
- **coreferee** is gone from `requirements.txt` (it pins `spacy<3.6` and broke the PyInstaller build). `fastcoref` replaces it. Don't re-add it. spaCy is unpinned.
- **pygit2** is no longer a requirement (1.6.41): the source-checkout updater uses the `git` program. Don't re-add it.
- **`lib/release_manifest.tsv`** is written by the build's last step before zipping (1.6.41). The self-updater relies on it to tell the user's files from the release's: any step that adds files to `dist/` must come before it.
- **A release may delete files.** The self-updater installs the new release as a whole folder and carries over only `config/`, `reminders/` and files the user added (not in the old manifest); a release file the new release drops is left in `<folder>_previous` and goes with it. A dropped file the user had edited stays in that backup, which is then kept (`user_files` in `NLP_setup_self_update_util.py`).
- **Pillow** is pinned to 13.0.0 (1.6.47). The old 10.4.0 pin was for a Tcl/Tk crash in `PIL.ImageTk`, which only the Google Earth icon preview still uses, inside a try/except. Don't add new `ImageTk` callers: use `GUI_util.tk_image_from_pil`.
- **transformers** is `>=5.10` (1.6.47). Don't add a package that holds it below 5; `bert-extractive-summarizer` did, and was removed for it.
- **CI Python:** 3.13 for tests and installers (1.6.56; 3.11 before). The bundled `python-env` is CPython 3.13.18 from python-build-standalone `20261124`: Tcl/Tk 9.0.4 on the Mac, 8.6.15 on Windows; the build fails if that changes (Tcl/Tk 9 on the Mac). The Mac dev env `~/envs/NLP313` is that same Python (Tk 9) with the requirements installed, so it shows what the zip shows (7 Dec; the conda envs NLP310 and NLP311, on Tk 8.6, are gone).
- **Mac runners:** `macos-15` since 2 Nov 2026 (`macos-14` retired). No Intel Mac build.
- **`src/` is Ruff-formatted** (v1.6.40). PRs opened before that need a rebase, not a hand merge.
- **Update order matters.** The in-app check reads `current-stable`'s `lib/release_version.txt`, which changes before the tag's zips finish building. The self-updater and the launch popup both wait until that version's zip is on the release page.
- **When a release changes analysis code**, compare outputs zip against zip with `tests/tool_sweep.py`: `run` each unzipped zip (the last release and the candidate) into its own folder, pass `--external-config config/NLP_setup_external_software_config.csv` so the CoreNLP recipes find CoreNLP, then `compare` the two folders. Use `--only` for the changed tools when `pip list` of the two `python-env`s is the same; run everything when it is not. Differences that are noise, seen on 1.6.44 and 1.6.45: langdetect's confidence and vocd-D (random sampling); CoreNLP's speed assessment (timing); Character Emotion Arcs' character order within a sentence and "Lady Elliot"/"Elliot" (set order); floating-point noise around 1e-14. `tool_sweep_compare.NOISE` encodes these. Without `--external-config`, CoreNLP recipes are SKIPPED (a fresh unzip has no CoreNLP path).
- **Display scaling on Windows** (`windows-scaling-check.yml`, 10 Dec): runs the layout gate and the gallery on a release-checks run's Windows zip at 1536x864 and 1280x720, the screen the DPI-unaware Suite sees on a 1080p laptop at 125 % and 150 %. Start it by hand, or push any `checks/...` branch, which uses the newest Windows zip. First run (10 Dec, 8984c66e): at 1280x720 every tool window fits in the screenshots; the menu (670 px) did not, now capped at the screen's height less 80 (`GUI_IO_util.fit_height`). Both faults of the check itself are fixed (10 Dec): it uses 1366x768 for 125 %, since the runner refuses 1536x864, and skips a size it did not take; the layout gate measures each window after `update()`, once its size holds. Second run: 51 of 51 pass at 1920x1080, 1366x768 and 1280x720.
- **On a dev checkout the sweep reads that checkout's own `config/`** (10 Dec): a person's I/O config (another corpus, dates as `yyyy-mm-dd` in field 1) empties the Date column of the sample articles, and the compare lists it as changed text in SVO, GIS and nominalization. Compare two checkouts only with the same `config/`, or give the sweep the default one; the zips ship the default, so release checks are not affected.
- **The self-updater can be checked without clicking:** in an unzipped previous release, add a file under `lib/`, a folder, and a config line, then run that release's own `NLP_setup_self_update_util.update_zip_install(app, "<new version>")` on its `python-env` with `tkinter.messagebox` patched to answer Yes, and `NLP_SUITE_UPDATE_QUIET=1` so the swap script shows no dialog. Then diff the tree against a clean unzip of the new release, and call `remove_previous_version(app, background=False)`. It needs the new release published; the swap waits while any `NLP_Suite` process runs. A first launch of the frozen menu opens the welcome screen, which waits for a click before the menu (and its backup cleanup) runs.
- **`docs/wiki/` is the source of the site's Getting started and About pages** (one file per page, under the old wiki page names; `docs-site/sync.py` turns links between them, written as bare page names, into links between the site's pages). Until 1.6.60 `publish-wiki.yml` copied it over the GitHub wiki on every push to `roberto`; it is gone, so the wiki no longer changes. A page about a feature that has not shipped waits for the release before it is merged: the site publishes from `roberto`.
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

Dependabot on `current-stable` showed 0 open alerts after 1.6.47 (23 Nov); re-read it when a requirement changes. It does not see the SRL env (`setup_SRL.py`: `transformer-srl==2.4.6`, torch 1.7, allennlp, spaCy 2, Python 3.8): old, with advisories of its own, but opt-in and local, with no newer release to move to. The moves Python 3.11 brought (python-dateutil 4, datasets 5.2, numpy 2.4, scikit-learn 1.9, scipy 1.17) are not pinned: the 1.6.47 sweep showed no change from them.

## Looks dead, is not

Scanned 10 Nov 2026: every `src/*.py` whose module name appears nowhere else in the repo (`grep -w`). Not swept: dead functions inside live modules, `lib/` data files.

`post_build_fixup.py` (the local-build counterpart of the workflow's "Copy data directories to dist" step; delete it only with a note in the spec on building locally without it); `src/network_graph_app.py` and `NetworkGraphViewer.spec` (the Network Graph Viewer, built on `ngv-*` tags); `setup_SRL.py` (SRL for source runs); the root `requirements-mac.txt` and `requirements-windows.txt` (installed by `build-installers.yml`).
