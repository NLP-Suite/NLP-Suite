# PLAN — NLP Suite

What comes next, in order, one line each. The evidence and the how for every item are in [docs/future-work.md](docs/future-work.md), under the section named in brackets. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release goes and is checked is in future-work's [Release checks](docs/future-work.md#release-checks). What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 19 Dec 2026 (the Windows check, below). v1.6.62 is published. Releases are Roberto's or Cora's; the decisions below are Cora's.

## Before classes (11 January), not a release

1. **Windows by hand, on the 1.6.62 zip: done on 19 Dec, nothing blocking** (Windows 11 laptop at 150 % scaling; results in the checklist below). Still by hand: a CoreNLP parse (CoreNLP was not set up), SmartScreen on a browser download, the three Setup windows looked at whole, and a TIPS with the network really off.
2. **Sample corpora** for the course, only if weeks 1 and 2 need more than `lib/sampleData` [Course needs] (Cora, undecided).

## 1.6.63, only if something needs it

1.6.62 is the stopping point for the course: no release is planned. If the Windows check or a student finds a real problem, it goes here, under the same rule: no default model, parser or algorithm changes, and an output changes only where the old one was wrong, with a CHANGELOG line. Candidates, in order:

1. **Lock the library versions a release is built with** (torch 2.16 broke the first 1.6.62 checks) [Python, Tcl/Tk and dependencies].
2. **CoNLL table analyzer** skips the clause analysis when the file name lacks "CoNLL".
3. **Stanza's language menu** promises Esc for all languages; Esc does nothing [Popups during a run].
4. Dialog prose in the windows not reached yet [Dialog prose].
5. **File splitter by length fails on long paths** (Windows check, 19 Dec; Cora's call): it writes `split_files_<N>_<title>\<title>_1.txt`, the title twice, so a long article title in an ordinary folder passes Windows' 260 characters (272 in the sweep; long paths are off by default, as on the students' machines) and the write fails with a bare FileNotFoundError. Shorter names or a "path too long" message, as `IO_files_util._open_each` gives. Its short-file branch also never closes the file it writes.
6. **Package and Language Setup has Tk's feather in its title bar**; the other Setup windows and the tools have the NLP Suite icon (Windows check, 19 Dec).

Already fixed on `roberto` (Unreleased in CHANGELOG): GIS and Word clouds called `.config()` on CustomTkinter checkboxes (AttributeError; GIS raised it in the sweep, Word clouds' Clear stopped), with `tests/test_ctk_config_calls.py`.

## Later, or not at all

- Four unmerged wiki pages are on the branch `docs/wiki-pages`: merge them into `docs/wiki/` or drop them.
- #1836 and #1835, two small charts.
- **The windows in the old look** (Cora, 16 Dec: ignore for now), the settings files and the hubs [UI overhaul].
- **SRL** (#129) [SRL, SVO, OpenIE].
- **A non-CoreNLP path** for OpenIE, dates and the gender annotator: little gain, since the zip bundles Java and clauses, quote attribution and SVO's enhanced dependencies already run on Stanza [Outdated NLP tools and models, Proposed order].
- **The updater's other limit:** no resume of a broken download [The updater].
- **The layout checks at real display scaling** (Windows check, 19 Dec): CustomTkinter makes the process per-monitor DPI-aware when its first window opens (awareness 0 before, 2 after, scaling 1.5 at 150 %), so the Suite is DPI-aware after all and `windows-scaling-check.yml`'s premise (a lower resolution at 100 % stands for 125/150 %) and the "does not declare itself DPI-aware" lines in future-work are out of date. At a real 150 % `gui_gallery.py` flags 44 of 52 windows (overflow 610 px at most) because it measures CTk's scaled widgets against Tk's unscaled window; the windows looked at by eye (Word clouds, Syntactic analysis, the menu) are fine. Scale the measurement by `ScalingTracker.get_window_scaling`, or run the gate at 100 % only.

## Deadlines

- **Before classes:** the Windows check (Before classes, 1): done 19 Dec, four small items left by hand.
- **Before June 2027:** Google Earth Pro out, folium maps everywhere [Google Earth Pro].
- **Before Python 3.13's end (October 2029):** replace Gensim LDA with scikit-learn's; build gensim from source for Word2Vec, or drop it [Python 3.14 and gensim]. Python stays on 3.13 until then.

## Waiting on Roberto

- His notes, triaged 3 Dec: send him the "his call" list (wishlist or close) and the 1.6.56 analysis features to confirm [Open issues, Roberto's notes].
- #1566's "Normalize" label.

## Only if needed

- #1507: most of the time is Stanza's own tokenizer, so only a faster tokenizer would help.
- GlotLID language detection, if a corpus needs low-resource languages.

## Windows check by hand (Before classes, 1)

CI covers the rest (sweep, bundle gate, layout at 1920x1080, gallery, self-updater). By hand, on the 1.6.62 zip:

1. The menu from the zip, and the first run of each tool that downloads models: BERT NER, BERTopic, fastcoref and Stanza coreference, WSI with BERT, a first Stanza download (#1704), a CoreNLP parse with the bundled JRE.
2. Shape of Stories with Hierarchical Clustering; NRC and SentiWordNet; #1705's start-up popups (the menu with an empty `config/`, each Setup GUI); the logo.
3. The self-updater from an older install (1.6.46 or 1.6.47) through the Windows (PowerShell) swap script. Read `%TEMP%\NLP_Suite_update.log`.
4. Topic modeling with MALLET, which the zip brings, and a csv open in Excel while a tool needs it (the message should name the file).
5. A TIPS with the internet off: it opens in the browser from the zip.

Ask students who report update problems to send the update log to coralynn.yang@emory.edu.

**Results, 19 Dec 2026** (Roberto's Windows 11 laptop, 1920x1200 at 150 %, long paths off; the official `NLP-Suite-windows-x64.zip`, SHA-256 matching `SHA256SUMS.txt`, on its own python-env: Python 3.13.18, pandas 3.1.2, torch 2.15). Nothing blocks the course.

- **Tool sweep on the zip** (`tests/tool_sweep.py run`, 37 min): 128 ok, 1 FAILED, 7 EMPTY, 9 WARNED, 9 SKIPPED. The failure is the file splitter's long path (1.6.63, 5). The skips are the 9 CoreNLP recipes (CoreNLP not set up). EMPTY by design: the five file checks on clean sample texts, character N-grams ("only word N-grams are available"), BERTopic on the whole corpus ("needs at least 10 documents"; the split recipe ran and downloaded its model). WARNED: GIS (the `.config` bug, fixed on `roberto`) and the file and search tools' usual warnings. Run it with `APPDATA` pointing at a plain folder when it runs from inside a packaged app (the Claude desktop app redirects `AppData\Roaming`, and NLTK's pathsec then refuses its own `nltk_data`: three sentiment recipes failed for that reason alone).
- **1. Model downloads:** NER BERT and GLiNER, BERTopic (split), fastcoref, Maverick and Stanza coreference, WSI with BERT, word2vec BERT, BERT sentiment, Shape of Stories with BERT, spaCy and Stanza: all ok, first downloads included. **Not done: a CoreNLP parse.**
- **2. Start-up and windows:** with an empty `config/`, the menu and the three Setup windows open with no popup at all (#1705 holds); the menu writes the two default config files. Logo and version label on every window; the Package and Language Setup's title bar has Tk's feather (1.6.63, 6). NRC, SentiWordNet ok. `gui_smoke.py`: 165 builds, 150 ok, 0 crashed, 0 missing golden (it stopped on Windows before a UTF-8 fix to the script itself, now on `roberto`). The gallery's popups: all 7 ok; its window flags at 150 % are its own measurement (Later, "The layout checks at real display scaling").
- **3. Self-updater 1.6.47 -> 1.6.62** (`.github/release-checks/self_update_check.py`, the old release's own updater and the real PowerShell swap): all 12 checks passed: every file, sizes, the version, the user's lib file, folder, reminders and config line kept, backup marked then removed. The swap log ends "The NLP Suite was updated to 1.6.62".
- **4. MALLET** topic modeling ok. **A csv held open as Excel holds it:** `tests/test_file_lock_util.py` and the updater's PowerShell tests pass on this Windows (in the full suite).
- **5. TIPS offline:** all 124 TIPS the code names have their page in the zip's `TIPS/`; with the site unreachable (requests raising ConnectionError) all 124 open the local page; no offline page loads anything from the web. Not done: a page opened with the network really off.
- **pytest on Windows** (Python 3.13.17): 2494 passed, 29 skipped, 0 failed, after four test fixes now on `roberto` (Windows temp paths pasted into generated code, a long path the test could not create with long paths off, `os.symlink` without Developer Mode, a slash).
- **One venv for the NLP Suite and the family-archive-viewer works** (`Documents\GitHub code\.venv-313`, pandas held at 2.3.3 for the viewer): the 32 recipes rechecked give the same results on pandas 2.3.3 as on the zip's 3.1.2. torch must stay below 2.16 there too.
- **Not covered:** SmartScreen (the zip was not downloaded by a browser, so it had no mark of the web), the three Setup windows looked at whole by a person, a CoreNLP parse, and a TIPS with the network really off.
