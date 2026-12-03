# Future work — NLP Suite

The findings behind PLAN.md: evidence, line numbers, proposed fixes. PLAN.md says what is next and in which release; this file says why and how. It lists open items only: delete an item, or the fixed part of it, in the PR that fixes it, and renumber when a section goes (code and tests do not cite these numbers; PLAN.md does). What has shipped is in [CHANGELOG.md](../CHANGELOG.md). Decisions are Cora's since 1 Dec 2026.

## Contents

1. [Dead code](#1-dead-code)
2. [Bundle size](#2-bundle-size)
3. [Python and pinned dependencies](#3-python-and-pinned-dependencies)
4. [Outdated flows and copy](#4-outdated-flows-and-copy)
5. [Performance](#5-performance)
6. [UI overhaul](#6-ui-overhaul)
7. [Open pull requests](#7-open-pull-requests)
8. [Open issues](#8-open-issues)
9. [Tech debt](#9-tech-debt)
10. [Release checks and settled decisions](#10-release-checks-and-settled-decisions)
11. [The updater: known limits](#11-the-updater-known-limits)
12. [Outdated NLP tools and models](#12-outdated-nlp-tools-and-models)

---

## 1. Dead code

Scanned 10 Nov 2026: every `src/*.py` whose module name appears nowhere else in the repo (`grep -w`). Not swept: dead functions inside live modules, `lib/` data files.

- **Looks dead, is not:** `post_build_fixup.py` (the local-build counterpart of the workflow's "Copy data directories to dist" step; delete it only with a note in the spec on building locally without it); `src/network_graph_app.py` and `NetworkGraphViewer.spec` (the Network Graph Viewer, built on `ngv-*` tags); `setup_SRL.py` (SRL for source runs); the root `requirements-mac.txt` and `requirements-windows.txt` (installed by `build-installers.yml`).
- **Next:** a `vulture src/` pass for dead functions. Expect false positives: GUI callbacks are bound by name and modules are launched by string.

## 2. Bundle size

Zips of 1.6.49: 818 MB (Mac), 877 MB (Windows). 1.6.44 trimmed the spec to what the menu runs and dropped TensorFlow and 14 unused packages. Per-package sizes inside the zip were never measured: unpack one release and run `du` on `_internal/` and `python-env/.../site-packages`.

- **`_internal/` still carries spacy, numpy, pandas, scipy, matplotlib, plotly and openpyxl** because the menu's language advisor once imported `spaCy_util` in-process. Since #1732 it runs on `python-env`, so they can probably go: check with a probe build (an entry script importing every module the menu imports) before cutting.
- **No PyInstaller at all** is the larger option: a small launcher that runs `python-env/python src/NLP_menu_main.py`. It changes the Mac `codesign` step, the `.command` launcher, the Windows DLL copy step, and what `get_java_executable()` and the updater take as the app folder (`sys.executable`'s). Only if the trim leaves too much.
- Keep `umap-learn` and `hdbscan` (BERTopic needs them) and `lib/namesGender` (compresses well).

## 3. Python and pinned dependencies

### 3.1 Dependabot

Dependabot on `current-stable` showed 0 open alerts after 1.6.47 (23 Nov). Re-read it when a requirement changes.

Not seen by Dependabot: the SRL env (`setup_SRL.py`: `transformer-srl==2.4.6`, torch 1.7, allennlp, spaCy 2, Python 3.8). Old, with advisories of its own, but opt-in and local, with no newer release to move to.

### 3.2 Held back on purpose

Each of these was found while testing 1.6.47 and is pinned or patched so that release changed only Python and the security packages. Each is its own later change, checked with the tool sweep.

| What | Where | Why it is held | To move it |
|---|---|---|---|
| `pandas>=2.2,<3` | `requirements.txt` | Python 3.10 held it at 2.x; on 3.11 it resolves to 3.1 (default string dtype, copy-on-write). Two tests failed on it (`test_conll_sentence_table`, `test_shape_of_stories_clustering`) | A migration of its own: the pandas 3 deprecation warnings on 2.3 first, then the sweep |
| `folium<1`, `ipython<9` | `requirements.txt` | 3.11 lifts them to 1.0 and 9; held so GIS maps and pyLDAvis change only when tested for it | Lift one at a time; the GIS and topic-modeling recipes |
| fastcoref 2.1.6 patched at load | `coreference_neural_util.patch_fastcoref_post_init` | Unmaintained since 2023; on transformers 5 `FCorefModel` misses `post_init()` ("no attribute 'all_tied_weights_keys'"). The patch calls it; weights and clusters match 4.51.3 | Drop the patch if fastcoref gets a release, or replace fastcoref |
| Transitive moves 3.11 brought | python-dateutil 3 → 4, datasets 2.14 → 5.2 (fastcoref), numpy 2.2 → 2.4, scikit-learn 1.7 → 1.9, scipy 1.15 → 1.17 | Not pinned: the 1.6.47 sweep showed no change from them | Watch in the next sweeps |

The local dev env for 3.11 is `NLP311` (conda, Python 3.11.18, Tcl 8.6.15). It did not catch the Tcl 9 crash, because conda's Python has Tcl 8.6: only a sweep or `bundle_gate.py` on the built zip did.

### 3.3 Tcl/Tk 9 on the Mac (since 1.6.49)

1.6.49 bundles CPython 3.11.18 (python-build-standalone `20261124`): Tcl/Tk 9.0.4 on the Mac, 8.6.15 on Windows (the build's Tcl check expects exactly that). What keeps the Mac looking like 8.6, all in `src/tk9_fonts_util.py`, macOS + Tk 9 only:
- **Fonts:** Tk 9 draws N points as 4/3 N pixels whatever `tk scaling` says; the shim turns point size N into -N px in widget options, ttk styles and `tkinter.font.Font`.
- **`tk scaling` stays at Tk 9's 1.333.** Tk 9 converts a pixel size to points with it before drawing, so setting 8.6's 1.0 made every -N px font a third larger again (the first 1.6.49 candidate; #1819). Distances in c/i/m/p units follow it too: the only ones in `src/` were the welcome screen's three unsized canvases, which now get 8.6's 283x198 px.
- With both, the default font, buttons, labels and canvases measure the same as Tk 8.6 to the pixel, and the layout gate gives the same result per GUI on a Mac (30 Nov).

Open:
- **Disabled ttk comboboxes: Tk 9's own drawing, no fix at the style level.** On Tk 9 (aqua) they draw a white field with a separate square arrow box, like an enabled one, where 8.6 drew them greyed; they are also 7 px wider. In DB SQL the fourth Cross-complex query box (x +680, width 20) now touches the + button (x +840; the other boxes are 180–190 px apart, this gap 160); the same look in DB PC-ACE data validation, CoNLL table analyzer, Knowledge graphs, GIS and Semantic aggregation (10 px wider window). Tk's source (`macosx/ttkMacOSXTheme.c`, the same in 9.0.4, `core-9-0-branch` and `main` on 28 Nov): the aqua `TCombobox` layout is `Combobox.button` > padding > textarea, and `Combobox.button` reads no style options (`TtkNullElementOptions`) and draws the disabled case like the enabled one (`// Need to add the disabled case to entryDesign.`), so a style map for `fieldbackground` changes nothing; `aquaTheme.tcl` already maps the disabled text to `systemDisabledControlTextColor`. The padding grew from `{4, 4, 20, 4}` (8.6.14) to `{7, 5, 24, 5}`. Options: accept it until Tk draws a disabled state; or, for DB SQL only, move the + button a few px right, or give the four boxes width 19 on macOS + Tk 9 (measure on a Mac first: the expand checkbox is 40 px after the + button).
- **Windows on Tk 9** comes only with Python 3.14 (3.4). Then: whether Tk 9 declares the process DPI-aware and what 150 % scaling does to the placed layout, and a fallback for any Tk 9 feature used (SVG images, `tk sysnotify`, `tk print`). The shim does nothing on Windows.

### 3.4 Tcl/Tk 9 on Windows means Python 3.14 (resolution check, 28 Nov 2026)

Which python-build-standalone `20261124` Windows builds (`x86_64-pc-windows-msvc`) carry which Tcl/Tk, from the DLLs in each archive: 3.11.18, 3.12.16 and 3.13.18 have `tcl86t.dll`/`tk86t.dll` (8.6); 3.14.10 and 3.15.2 have `tcl90.dll`/`tcl9tk90.dll` (9.0). So Windows gets Tk 9 only with Python 3.14. Nothing needs it now (1.6.49 gets the CPython patches on 8.6); it matters for a Tk 9 feature on Windows, and for Python 3.11's end of life (October 2027).

`uv pip compile requirements.txt requirements-<os>.txt` (uv 0.11.32, PyPI on 28 Nov), Windows x64 and macOS arm64, Python 3.11 and 3.14:
- **Both resolve, to the same 174 (Windows) / 175 (Mac) packages.** Only five versions move on 3.14: numpy 2.4.6 → 2.5.5, scipy 1.17.1 → 1.18.1, contourpy 1.3.3 → 1.4.0, networkx 3.6.1 → 3.7, soupsieve 2.10 → 4.1.3. The heavy ones are unchanged and have cp314 wheels for both platforms: torch 2.15.0, transformers 5.24.1, spaCy 3.8.18 (thinc 8.3.14, blis 1.3.4), stanza 1.15.1, sentence-transformers 6.3.0, bertopic 0.17.4 (hdbscan 0.8.44, umap-learn 0.6.0, numba 0.68.1), scikit-learn 1.9.1, pandas 2.3.3, Pillow 13.0.0.
- **gensim is the blocker.** Its latest release, 4.4.0 (Oct 2025), has wheels for cp39–cp313 only, so on 3.14 pip builds it from source (C/Cython, against numpy 2.5 and scipy 1.18) on the build runner. Not tried. It is used by Word2Vec (`word2vec_Gensim_util`, the "Word2Vec (via Gensim)" option) and Gensim LDA topic modeling (`topic_modeling_gensim_util`, also the corpus profiler's topics step); `statistics_txt_util` only has a commented-out import. Its release pace is the cause: cp312 wheels came with 4.3.3 (Jul 2024), cp313 with 4.4.0 (Oct 2025), and nothing since (PyPI, 28 Nov 2026).
- **Source-only on 3.11 too** (pure Python, install today): autocorrect, fastcoref, langdetect, langid, pycorenlp, simplekml.
- **Not checked:** whether anything runs on 3.14 (fastcoref, unmaintained since 2023, subclasses transformers internals; pyLDAvis; tkcolorpicker), the frozen menu's PyInstaller build on 3.14, or SRL (its own 3.8 env, unaffected).

Before a 3.14 release: build gensim from source on both runners (or drop or replace it), then a full candidate with the sweep and the bundle gate, as for 1.6.47.

## 4. Outdated flows and copy

### 4.1 Decided, not done

| What | Evidence | Proposal |
|---|---|---|
| Coreference default | `coreference_main` defaults to Stanford CoreNLP (needs Java); Stanza and BERT need nothing. Menu labels still say "CoreNLP annotator - coreference", "Pronominal resolution via CoreNLP" (`constants_util` 1011, 1067; `NLP_menu_tools_util` 40, 87, 97) | Default to Stanza; rename the labels (keys change in three files together) |
| `config_util` fallback | When the package config cannot be read the fallback is Stanford CoreNLP (line 199) | Stanza |
| Google Earth Pro: keep until June 2027, then remove (Cora, 3 Dec) | About 45 files mention it or its KML output: `GIS_Google_Earth_main`, `GIS_Google_pin_util`, the KML steps of `GIS_pipeline_util`, `GIS_geocode_util` (`geocode`, `process_geocoded_data_for_kml`, `convertToGEP`) and `GIS_main`, the GIS options of SVO, NER, PC-ACE data analysis and the corpus profiler, the external-software setup, the menu, reminders, `simplekml`, the Pillow `ImageTk` icon preview (10), the TIPS on Google Earth, and the wiki. The pipeline already falls back to the folium HTML maps when Google Earth Pro is missing, and `GIS_main` takes a csv of locations, so the menu's "From csv file to maps" can point there. QGIS users are told to import the KML: point them to the geocoded csv (Layer > Add Delimited Text Layer, Latitude/Longitude) | Before June 2027, its own branch: remove the Google Earth GUI and KML outputs, folium everywhere, swept. Until then, grey out the Google Earth styling options that do nothing (#1603) |

### 4.2 TIPS files

Built from Markdown since 1.6.51 (`TIPS md/`, `build_tips.py`). `Universal dependencies` (a 2020 copy of universaldependencies.org) breaks some paragraphs where the browser broke pages.

- The Java, Stanford CoreNLP and MALLET installation TIPS and "NLP Suite Package description" tell every user to install Java and Python; true only from source code (the zip bundles both). Mark those parts "From source code" or trim them.
- `TIPS docx/TIPS_NLP_Text readability.docx.txt` (June 2026, in git history) is a never-published draft on the five readability formulas. It says the NLP Suite counts syllables with its own regex and clamps scores, which the textstat-based tool and #1592 contradict: check it against `statistics_txt_util` before merging it into `TIPS_NLP_Text readability.md`.
- The Google Earth TIPS go with 4.1.

## 5. Performance

### 5.1 Opening a GUI

1.6.50 took pandas, the blocking alerts, the fixed sleeps and the network checks off every GUI's start. 1.6.51 moves 54 heavy imports from the `*_main.py` files into the functions that use them (Mac, every GUI opened warm: 239 → 126 s) and stops the Parser & language setup's Stanza download at open (19 → 1.6 s). Left:

- Four GUIs need a heavy module to build their window: `DB_PCACE_data_analysis_main` and `DB_PCACE_data_validation_main` (`Stanza_util`), `GIS_main` (`GIS_pipeline_util`), `wordclouds_main` (`wordclouds_util`). Move what the window needs into a light module.
- The shared `_util` modules still import their heavy libraries at the top, so any tool that imports one pays for all of them at RUN.
- Re-measure on Windows with `tests/startup_bench.py` on the zip (the 9 Nov Windows figures were 2–3 times the Mac's).
- **The first open after unzipping is the slow one** (Mac, 27 Nov): the first import of each library on a fresh unzip takes several times the warm figure (BERTopic 40 s against 9.7, spaCy 21–26 s against 1.2–1.4, scikit-learn 19 s against 0.9), most likely macOS checking each library file once; the zip ships its `.pyc` files. Possible fix: after an install or update, import the heavy libraries once in a background process while the welcome screen shows.

### 5.2 The analyses themselves

Not profiled. Read from the code: 96 `iterrows()` / row-append patterns in 29 files, most in `DB_PCACE_data_analysis_util` (35), `charts_util` (13) and `corpus_profiler_util` (6); they grow quadratically on large tables. Time one real corpus run per tool with `cProfile` and fix what the profile shows. Python 3.11 left the analyses' speed unchanged (27 Nov, 20 sweep recipes, 629 → 615 s): their time is in PyTorch, spaCy, numpy/pandas and Java. One sweep's timings are not a benchmark: CoreNLP alone varied by -38 to +73 % between two sweeps.

## 6. UI overhaul

**Decision so far:** stay with CustomTkinter (CTk). A TypeScript front end would mean rewriting 55 GUIs and the way they start each other; CTk keeps every `run()` as it is.

**How it was looked at:** each `*_main.py` built under real Tk on a Mac (macOS, 1470×956 logical screen, the NLP310 env, `config/` seeded from `lib/config_defaults`), screenshotted, and its widgets walked: the `gui_layout_gate.py` method, plus the screenshot step of `tests/gui_gallery.py` from the CTk branch, adapted to `roberto`. All 55 GUIs, Windows not looked at. Counts are from `grep` over `src/`.

### 6.1 Where the migration stands

- **A CTk migration was mostly built in July and never merged.** Branch `ctk/phase1-grid` on the coralynnkc fork (last commit 23 Jul): `GUI_theme_util.py` (theme, widget factories, tooltips; 880 lines), `ctk_bundle_util.py` (the `CTkImage` fix for the bundled Python), `nlp_suite_theme.json`, `tests/ctk_bundle_smoke.py`, `tests/gui_gallery.py`, and Phases 2–3 (all GUIs converted, PRs #7–#20 on the fork). It is 49 commits ahead and 196 behind `roberto`, and 64 files conflict, mostly because v1.6.40 reformatted `src/`. Only the grid half of Phase 1 (`placeWidget` → grid) reached `roberto`.
- **On `roberto` only the menu's tool browser is CTk.** Everything else is plain Tk: 326 `tk.Label`, 321 `tk.Checkbutton`, 273 `tk.Button`, 214 `tk.OptionMenu`, 136 `tk.Entry`, 58 `ttk.Combobox`, 9 `tk.Scale`. 171 raw `.place()` calls bypass the layout helper.
- 9 GUIs opt out of the grid layout (`GUI_IO_util.GRID_OPT_OUT`): 7 on all platforms, `charts_Excel` and `file_manager` on Mac only.
- The branch's plan is `docs/CustomTkinter-Migration-Plan.md` on `ctk/phase1-grid` (deleted from `roberto`). Its Windows bundle smoke test (its §12.1) was never run.

### 6.2 What the screenshots show

Most of these are about content and chrome, not the widget toolkit; CTk alone fixes only the last few.

| # | Finding | Where |
|---|---|---|
| 1 | The same five-line "Welcome to this Python 3 script…" block tops every GUI (about 110 px): it explains the HELP buttons, TIPS and RUN, and calls the tool a script | `GUI_util.GUI_top`, all 55 |
| 2 | A "? HELP" button starts every row: 597 of them. Some rows have nothing else (`file_classifier`, two in `DB_PCACE_data_validation`) | `place_help_button` |
| 3 | Four blank buttons right of the I/O row (`text=""`, 9 such buttons in `GUI_util`); what they do shows only on hover. The right-most is cut off at the window edge: Wordclouds draws 71 px past its window | `GUI_util` I/O row |
| 4 | "Release 1.6.41/1.6.41": local/GitHub version, not explained | `GUI_util.py:533` |
| 5 | Nine controls of chrome on every analysis GUI: the chart row (Excel, Bar chart, No transformation, Data tools), even in tools that make no chart, plus Read Me, Watch videos, Open TIPS files, Open reminders, Setup. "Watch videos" is red in some GUIs and black in others; the colour code is not explained | `GUI_util.GUI_bottom` |
| 6 | Window titles all start "Graphical User Interface (GUI) for …" | `GUI_label` in each GUI |
| 7 | The grid spreads columns across the full 1350 px, so a value can sit far from its label (GIS "Country bias", N-grams "Options", Sample corpus "Date type"); columns do not line up across rows | grid layout |
| 8 | Disabled controls are very faint, and a disabled RUN looks almost like an enabled one; why it is disabled is said only in a popup at open | all |
| 9 | 14 GUIs show one to three popups before the window can be used, mostly "requires a csv FILE in INPUT; RUN is disabled": CoNLL table analyzer (2), PC-ACE data analysis (3), Excel charts (2), Data manipulation (2), Setup external software (2, one asks to watch a video), the menu (the "three setup options" question, removed in #1705), GIS Google Earth, GIS distance, GIS symbolic, Corpus checker, Data visualization, File classifier, File manager, Statistics csv | `check_IO_requirements`-style code at the end of each GUI |
| 10 | Mixed fonts: tab labels and section headings in red bold Courier (PC-ACE data analysis, Data visualization, Narrative analysis ALL); italic red headings in the welcome window | those GUIs |
| 11 | The five "ALL" hubs (File handler, File search, Semantic analysis, Sentiments & emotions, Syntactic analysis) are lists of "(Open GUI)" buttons, each with a HELP button. The menu's searchable tool list already does this | the `_ALL_main` GUIs |
| 12 | Column groups without headers: SVO's three Lemmatize/Filter groups do not say which parser each is | `SVO_main` |
| 13 | Every window is 1350 px wide (Wordclouds 1450, File search by word 1418) on a 1470 px screen, though most use the left half. None is taller than this screen | `get_GUI_width` |
| 14 | The menu mixes the CTk tool browser with the Tk header and footer; its footer still has RUN beside the browser's own Open button | `NLP_menu_main` |
| 15 | Old-style Tk sliders (`tk.Scale`) | Setup package & language, Semantic analysis (WSI) |

### 6.3 Proposed order (its own releases)

0. **Settings files (decided 2 Dec, not started):** `reminders.csv` mixes the reminder texts, which the code owns, with the user's on/off choice, which the updater must keep, so a changed text never reaches an existing install and every title can exist twice (1.6.50 only made the copies agree). Keep the texts in code or `lib/`, and the user's choices in a small key-value file (title → on/off); move the `config/` CSVs to the same key-value format. Do it with the toolkit work, not before: today's CSVs are read byte-identically without pandas (1.6.50).

1. **Content and chrome first, no new toolkit** (6.2 #1–9, #11): cut the welcome block to one line or nothing; replace the HELP column with an ⓘ beside each label that shows the same text; label or icon the four I/O buttons; show the chart row only in GUIs that chart; say why RUN is disabled next to RUN instead of in popups; shorter titles. Almost all of it lives in `GUI_util` and `GUI_IO_util`, so all 55 GUIs change at once.
2. **Bring the CTk groundwork over as new files** (no conflicts): `GUI_theme_util.py`, `ctk_bundle_util.py`, the theme JSON, `tests/ctk_bundle_smoke.py`. Run the bundle smoke test inside a built zip on Windows and on a Mac before anything uses it.
3. **CTk chrome:** `GUI_top`, `GUI_bottom`, the help/tooltip and popup widgets through the factories. Every GUI gets the new look outside its own rows.
4. **Per-GUI conversion in tranches**, re-running the branch's mechanical recipe on today's files instead of rebasing its 49 commits; use the branch commits as the reference for each GUI's quirks.
5. **Fold the hubs into the menu** (6.2 #11).

Each PR carries before/after screenshots from `tests/gui_gallery.py` (in `roberto` since 1.6.43; unattended since 1.6.49, and run by the release-check workflow on Windows; the Mac runner cannot take screenshots, so on a Mac run it by hand).

## 7. Open pull requests

| PR | What | State |
|---|---|---|
| #1682 | spaCy CoNLL ID/HEAD sentence-level and 1-based | Correct (Stanza and CoreNLP already write 1-based, sentence-level, root 0, and no reader compensates for spaCy's old values). Conflicts only from the v1.6.40 ruff format. A shared structure: its own release, with "re-parse spaCy tables" in the CHANGELOG |
| #1683 | Gender dictionary looks up only PERSON tokens | To close (decided 3 Dec): it calls `Stanford_CoreNLP_util.CoreNLP_annotate` whatever parser is configured (so the option needs Java), returns `''` with no message when no NER csv comes back, and once "Will" is a PERSON anywhere every "will" is tagged. Redesign: take the NER column of the configured parser's CoNLL table and tag only the tokens that are PERSON where they occur |

## 8. Open issues

126 open on 3 Dec 2026.

### 8.1 Since 2025

"Retest": a later release may have fixed it; rerun on the latest release and close if it is gone.

| # | Title | Kind | Note |
|---|---|---|---|
| 1671 | BERT word embeddings are context-free | Design | Each word is encoded alone, so vectors do not depend on the corpus. Affects a homework question. Keep, document, or encode in context |
| 1653 | Windows zip: JavaScript paths too long under `AppData\Local\Programs` | Bug | MAX_PATH in bundled node_modules. Shorten in the build or document the install location; the self-updater's staging folder hits it too (11) |
| 1619 | Selecting a new input file/directory (pdf converter) | Retest | Screenshots show Release 5.3.1 (2025): retest the CANCEL path |
| 1616 | Progress indicator never shows "complete" | Needs info | Probably the OS busy cursor; reporter asked for OS and screenshot (1 Dec) |
| 1614 | GIS country-bias list has only 2 countries | Needs info | Not reproduced; reporter asked for a screenshot (1 Dec) |
| 1609 | Parser runs but writes nothing | Retest | Needs a reproduction |
| 1603 | Google Earth GUI: "Icon for group of values" not implemented | Bug | `GIS_pipeline` takes the group, icon, name, scale, colour, bold and italic lists and uses none of them; every place gets a red pushpin. Grey the options out (4.1) |
| 1599 | PC-ACE analyzer: complex-object frequencies count identifiers | Enhancement | |
| 1598 | Data visualization 1: colormap/heatmap error on SVO csv | Retest | Works on an SVO Stanza table on the 1.6.50 rc (3 Dec); the report used a PC-ACE SVO table: ask for it, or close |
| 1579 | CoNLL Table Analyzer works only on CoreNLP tables | Enhancement | Extend to Stanza and spaCy. Related: PR #1682 |
| 1575 | WSI output: csv extension, chartable | Enhancement | v1.6.39 fixed the crash, not the output format |
| 1573 | Normalize punctuation frequencies | Enhancement | |
| 1566 | Excel "by Document" charts: no Document ID, no hyperlink | Enhancement | |
| 1564 | Search words by document: chart and word label | Enhancement | 4 comments |
| 1561 | CoNLL analyzer passive verbs: wrong DEPRELs in output | Bug | Possibly the DEPREL filter fixed by PR #1679 |
| 1560 | Bubble chart problem (Mac M2) | Bug | |
| 1558 | utf-8 problem in n-grams VIEWER output (Mac M2) | Bug | |

### 8.2 Found in the code (no issue)

- **GIS distance from a csv that is not geocoded crashes.** `GIS_distance_util` (about line 451) calls `GIS_geocode_util.geocode(window, locations, inputFilename, outputDir, locationColumnName, geocoder, "", encodingValue)`: the encoding lands in `area`, `restrict` and `encodingValue` are missing (TypeError), and it unpacks two values from a function that returns four. Pass the arguments by name and take the first two results; add a test.

### 8.3 The 2021–2024 backlog

107 open, #44 to #1551: 101 are Roberto's own notes (`Emory-NLP`); 65 are labelled enhancement, 3 help wanted, 39 unlabelled. Every student bug report from those years was closed as stale on 2–3 Dec (121 issues), with a comment asking to reopen with steps if it still happens on v1.6.49 or later. Left: Roberto's notes. Keep the few still wanted (in 8.1 or under a `wishlist` label) and close the rest; his call.

## 9. Tech debt

Measured 18 Nov 2026 over `src/` (223 files).

- **Silent failures:** no bare `except:` is left (1.6.51), but many handlers are `pass` or a `print`. On user-facing paths, catch the specific exception and report it with `messagebox`. Worst files in July: `IO_files_util`, `GIS_geocode_util`, `file_filename_util`, `charts_util`, `Stanford_CoreNLP_util`. Do these first.
- **Tests:** no multi-column chart regression test for `charts_util` (the v1.6.4 "by Document" grouped-bar fix has none).
- **Hygiene:** 496 unused variables (F841); about 900 `print()` calls (move to `logging` over time). Large modules (lines): `DB_PCACE_data_analysis_util` 7,731 · `charts_util` 5,620 · `corpus_profiler_util` 4,191 · `Stanford_CoreNLP_util` 3,563 · `statistics_txt_util` 3,033. When you open one for a feature, pull testable helpers out instead of adding in place.

## 10. Release checks and settled decisions

- **coreferee** is gone from `requirements.txt` (it pins `spacy<3.6` and broke the PyInstaller build). `fastcoref` replaces it. Don't re-add it. spaCy is unpinned.
- **pygit2** is no longer a requirement (1.6.41): the source-checkout updater uses the `git` program. Don't re-add it.
- **`lib/release_manifest.tsv`** is written by the build's last step before zipping (1.6.41). The self-updater relies on it to tell the user's files from the release's: any step that adds files to `dist/` must come before it.
- **A release may delete files.** The self-updater installs the new release as a whole folder and carries over only `config/`, `reminders/` and files the user added (not in the old manifest); a release file the new release drops is left in `<folder>_previous` and goes with it. A dropped file the user had edited stays in that backup, which is then kept (`user_files` in `NLP_setup_self_update_util.py`).
- **Pillow** is pinned to 13.0.0 (1.6.47). The old 10.4.0 pin was for a Tcl/Tk crash in `PIL.ImageTk`, which only the Google Earth icon preview still uses, inside a try/except. Don't add new `ImageTk` callers: use `GUI_util.tk_image_from_pil`.
- **transformers** is `>=5.10` (1.6.47). Don't add a package that holds it below 5; `bert-extractive-summarizer` did, and was removed for it.
- **CI Python:** 3.11 for tests and installers. The bundled `python-env` is CPython 3.11.18 from python-build-standalone `20261124` (1.6.49): Tcl/Tk 9.0.4 on the Mac, 8.6.15 on Windows; the build fails if that changes (3.3). The dev env `NLP311` (conda) has Tcl 8.6, so it cannot show Mac Tk 9 problems: use the zip's `python-env`.
- **Mac runners:** `macos-15` since 2 Nov 2026 (`macos-14` retired). No Intel Mac build.
- **`src/` is Ruff-formatted** (v1.6.40). PRs opened before that need a rebase, not a hand merge.
- **Update order matters.** The in-app check reads `current-stable`'s `lib/release_version.txt`, which changes before the tag's zips finish building. The self-updater and the launch popup both wait until that version's zip is on the release page.
- **Before every tag:** build, unzip both artifacts, confirm `Launch NLP Suite (Mac).command` and the Windows entry point exist, run `tests/bundle_gate.py` (`snapshot` the last release and the candidate, then `compare`), then draft the CHANGELOG section.
- **The Mac gallery is the only Mac look check on CI.** The Mac runner's ~1024 px screen fails 44 of 50 GUIs in the layout gate on every version, so a size change goes unseen there. Compare the `check-macOS` artifact's `gallery-cand` with `gallery-base` before the tag (on 30 Nov all Mac text was a third larger with every job green; #1819). `gallery_diff.py` lists the GUIs that differ in each check job's summary.
- **When a release changes analysis code**, compare outputs zip against zip with `tests/tool_sweep.py`: `run` each unzipped zip (the last release and the candidate) into its own folder, pass `--external-config config/NLP_setup_external_software_config.csv` so the CoreNLP recipes find CoreNLP, then `compare` the two folders. Use `--only` for the changed tools when `pip list` of the two `python-env`s is the same; run everything when it is not. Differences that are noise, seen on 1.6.44 and 1.6.45: langdetect's confidence and vocd-D (random sampling); CoreNLP's speed assessment (timing); Character Emotion Arcs' character order within a sentence and "Lady Elliot"/"Elliot" (set order); floating-point noise around 1e-14. `tool_sweep_compare.NOISE` encodes these. Without `--external-config`, CoreNLP recipes are SKIPPED (a fresh unzip has no CoreNLP path).
- **The self-updater can be checked without clicking:** in an unzipped previous release, add a file under `lib/`, a folder, and a config line, then run that release's own `NLP_setup_self_update_util.update_zip_install(app, "<new version>")` on its `python-env` with `tkinter.messagebox` patched to answer Yes, and `NLP_SUITE_UPDATE_QUIET=1` so the swap script shows no dialog. Then diff the tree against a clean unzip of the new release, and call `remove_previous_version(app, background=False)`. It needs the new release published; the swap waits while any `NLP_Suite` process runs. A first launch of the frozen menu opens the welcome screen, which waits for a click before the menu (and its backup cleanup) runs.
- **The wiki is published from `docs/wiki/`** (one file per page, exact wiki names, plus `_Sidebar.md` and `_Footer.md`). `publish-wiki.yml` copies it over the wiki on every push to `roberto` that touches it, deleting pages that are not there, so edit `docs/wiki/`, never the wiki. On a PR to `roberto` it prints what would change without pushing. The wiki is not tied to releases: a page about a feature that has not shipped waits for the release before it is merged.
- **`bundle_gate.py` sets `DO_NOT_TRACK=1`** for every program it runs, and ignores CustomTkinter's `application has been destroyed` traceback when it closes the menu (both were false alarms on 17 Nov). `lib/release_version.txt` must equal the tag (CI enforces it).

## 11. The updater: known limits

- **Long paths:** staging is 17 characters deeper than the install; without Windows LongPathsEnabled the deep `node_modules` paths (#1653) fail to unpack. Fails safely with a message. Fix with #1653.
- No resume of a broken download. Ctrl-C during the download leaves `_update` behind, which blocks updates for 24 h (the message says which folder to delete).
- GitHub allows 60 unauthenticated API calls an hour per IP; on a shared campus network the exit-time release lookup can get 403. The fallback is the download page with the reason.
- A release file the NLP Suite itself rewrites at run time would keep the backup every time; none is known.

## 12. Outdated NLP tools and models

Scanned 28 Nov 2026. What each tool uses, whether it is still current, and what would replace it. Inventory from `requirements.txt`, model IDs hard-coded in `src/`, and the GUI menus. Replacements were checked with web searches on 28 Nov 2026 (search results only; the pages were not read in full); entries marked *judgment* were not checked. Lexicon and corpus-trained methods (VADER, NRC, hedonometer, MALLET, Word2Vec) are not state of the art on benchmarks but remain defensible in social-science work because they are interpretable: keep them. Every swap changes outputs, so add new options beside the old ones rather than replacing them, record the model ID in the output, and run `tests/tool_sweep.py` (10).

### 12.1 Proposed order

| # | Change | Where | Risk |
|---|---|---|---|
| 1 | Retire the `transformer-srl` / AllenNLP 3.8 env | `SRL_util.py`, `SRL_worker.py`, `setup_SRL.py`, `lib/SRL/` | High: no maintained drop-in (12.5) |
| 2 | One configurable embedding model instead of three hard-coded 2018–2021 ones | `semantic_similarity_util.py:56`, `topic_modeling_bert_util.py:82`, `BERT_util.py:227`; `bert-base-uncased` in `WSI_util.py:219`, `:244` | Medium: outputs change, download grows |
| 3 | GlotLID for language detection | `file_spell_checker_util.py`, `corpus_profiler_util.py:256`, style analysis | Low; adds `fasttext` |
| 4 | Maverick as a coreference option; fastcoref as default (ties to 4.1) | `coreference_neural_util.py`, `coreference_main.py:348` | Medium: licence |
| 5 | GLiNER in place of the unimplemented IBM zshot NER option | `BERT_util.NER_tags_BERT()` sibling, `NER_main.py:489` | Low; check its transformers pin against `>=5.10` |
| 6 | "Legacy" group in the sentiment menu (CoreNLP, Stanza, SentiWordNet, TextBlob) | `SA_algorithms` in `sentiment_analysis_main.py`, `sentiment_analysis_util.selected_algorithms()`, the group-name test at `sentiment_analysis_main.py:792` | Low |
| 7 | A sentiment model not trained on tweets | `BERT_util.sentiment_analysis_BERT(model_path=...)` | Medium |
| 8 | Open English WordNet via `wn` (already a requirement) | 7 files import `nltk.corpus.wordnet`; SentiWordNet must stay on WordNet 3.0 | Low |
| 9 | CoreNLP no longer the default parser | `NLP_setup_package_language_main.py`; first give OpenIE, enhanced dependencies and clauses a non-CoreNLP path | High |

### 12.2 Parsers

- **Stanford CoreNLP** (repo mentions 4.2.0 and 4.6.0): pre-transformer models; still released (4.5.9 / 4.5.10 in 2025), mostly maintenance ([releases](https://github.com/stanfordnlp/CoreNLP/releases)). Keep as an option.
- **Stanza** (`>=1.12.2`): current and maintained ([release history](https://stanfordnlp.github.io/stanza/release_history.html)). Keep as default.
- **spaCy `en_core_web_sm`** (18 call sites): lowest-accuracy English model. Route all loads through one `spaCy_util` loader with a sm/trf choice in setup; `en_core_web_trf` is already used in 2 places.

### 12.3 NER and coreference

- **NER, `djagatiya/ner-roberta-base-ontonotesv5-englishv4`:** adequate RoBERTa-base fine-tune (*judgment*). Add [GLiNER](https://github.com/urchade/GLiNER) for user-named entity types; a fork, [neuml/gliner](https://github.com/neuml/gliner), exists to relax its transformers pin.
- **Coreference:** CoreNLP (about 2016, pronouns only) and Stanza are the menu's first options; fastcoref ("BERT") also clusters nominal mentions. [Maverick](https://aclanthology.org/2024.acl-long.722) (ACL 2024, `pip install maverick-coref`) reports state of the art on CoNLL-2012 at much lower memory and time; a mirror lists its licence as CC BY-NC 4.0 ([libraries.io](https://libraries.io/pypi/maverick-coref)): confirm on the official repo before shipping. It fits as a second backend in `coreference_neural_util.py` under the same `(corefed_files, errorFound)` contract.

### 12.4 Sentiment and emotion

- **Cardiff RoBERTa / XLM-R** (`cardiffnlp/twitter-*`): trained on tweets, a poor fit for narrative text. The multilingual one is the hard-coded default in `BERT_util.sentiment_main()`.
- **Obsolete for accuracy:** CoreNLP sentiment (RNTN, 2013), Stanza sentiment, SentiWordNet 3.0, TextBlob/Pattern. Move to "Legacy".
- **ANEW** (`lib/sentimentLib/EnglishANEW.csv`, 1999, about 1,000 words): Warriner et al. 2013 (about 14k words) or NRC VAD have the same valence/arousal/dominance columns (*judgment*).
- **Keep:** VADER, hedonometer (also feeds Shape of Stories), NRC EmoLex.

### 12.5 SRL, SVO, OpenIE

- **SRL:** [transformer-srl](https://github.com/riccorl/transformer-srl) (BERT-base, Shi & Lin 2019) on AllenNLP 1.2 / torch 1.7 / Python 3.8; AllenNLP was archived in 2022. The search found no maintained, pip-installable English PropBank SRL with pretrained models; research continues ([2025 survey](https://arxiv.org/html/2502.08660)). Options: keep it frozen and isolated; re-host the checkpoint on current torch/transformers without AllenNLP (*judgment*, unverified); or LLM extraction (open question: acceptable for an offline, reproducible research tool?). Any replacement must write the CSV columns `SRL_util` already produces, so `SRL_main`, `SVO_main`, `semantic_analysis_main` and `corpus_profiler_util` keep working.
- **OpenIE via CoreNLP** (2015, `SVO_main.py:441`): outdated; neural OpenIE or LLM triples (*judgment*).
- **SVO by dependency rules:** sound; improves with the parser.

### 12.6 Embeddings and topics

- `all-MiniLM-L6-v2`, `all-distilroberta-v1` (2021), `bert-base-uncased` (2018) are dated. 2026 blog rankings name Qwen3-Embedding-0.6B and EmbeddingGemma-300m as strong small models and bge-small-en-v1.5 as the smallest ([supermemory](https://supermemory.ai/blog/best-open-source-embedding-models-benchmarked-and-ranked/), [app-lab](https://app-lab.ai/blog/choose-embedding-model-2026/)); confirm on the MTEB leaderboard and check licences (EmbeddingGemma uses Gemma terms, *judgment*).
- **Keep:** Gensim Word2Vec, BERTopic (swap its embedder), MALLET; Gensim LDA as the no-Java fallback.
- MALLET: Setup external software links to mallet.cs.umass.edu, whose newest download is 2.0.8 (2016). The project lives on GitHub (`mimno/Mallet`), 2.1.1 of 4 Aug 2026. Try 2.1.1 with the topic-modeling recipes before pointing the link there (checked 3 Dec).

### 12.7 Knowledge graphs, lexicons, utilities

- **DBpedia Spotlight** (`knowledge_graphs_DBpedia_util.py:34`, a public http endpoint) and **YAGO**: aging; Wikidata is the natural fourth target (*judgment*).
- **WordNet** through NLTK is Princeton 3.0; Open English WordNet through `wn`. Wrap access in one helper first: the APIs differ.
- **Language detection:** `langdetect`, `langid`, `spacy-langdetect` → [GlotLID](https://huggingface.co/cis-lmu/glotlid) v3 (fastText, about 2,000 labels, Apache 2.0; [GitHub](https://github.com/AI-Natural-Language-Processing-Lab/GlotLID-language-identification-model)). Map its ISO 639-3 codes to the 2-letter codes the language config uses.
- **Fine as they are:** textstat formulas, geopy/Nominatim, Gephi, word clouds. Spell checkers are basic (SymSpell or LanguageTool would be upgrades, *judgment*). The name-based gender annotator is a contested method, not an outdated model: a caveat in its TIPS file is enough.
