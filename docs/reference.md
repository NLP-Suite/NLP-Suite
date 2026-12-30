# Reference — NLP Suite

What stays true and is not work to do: how a release goes, what has been decided, and the measurements behind the choice of models. What is still to do is in [future-work.md](future-work.md), the order in [PLAN.md](../PLAN.md). Cite sections by name (code comments do). Comments that cite "UI overhaul #N" mean findings of the 1.6.56 to 1.6.61 redesign that have shipped; their text is in this folder's git history.

- [Release checks](#release-checks)
- [Settled decisions](#settled-decisions)
- [Models: what was measured](#models-what-was-measured)
- [How long the analyses take](#how-long-the-analyses-take)
- [Documentation site](#documentation-site)
- [Bundle size](#bundle-size)
- [Tcl/Tk 9 on the Mac](#tcltk-9-on-the-mac)
- [Dependencies](#dependencies)
- [Looks dead, is not](#looks-dead-is-not)

## Release checks

### How a release goes (since 1.6.48)

Cut `release/X` from `roberto`, one commit per item, the version in `lib/release_version.txt` and at the top of the CHANGELOG. Push it to NLP-Suite/NLP-Suite and run "Release candidate checks" there (`baseline` = the last published version). When it passes, fast-forward `roberto` and `current-stable` to that commit, then tag it: branches first, since the in-app update check reads `current-stable`. No merge or squash, which makes a new commit.

**The checks count only on NLP-Suite/NLP-Suite, on the exact commit tagged.** The tag builds nothing: `build-installers.yml` publishes the zips of the passing run for that commit and refuses when there is none. A run on the fork is a rehearsal.

**When a Mac job stops for no reason of ours** ("not acquired by Runner", cancelled after 15 minutes; "lost communication"): `gh run rerun <id> --failed` keeps what passed. 1.6.60 took five attempts.

**Read the results, not only the colours.** The gallery's Popups (1.6.62) are "new" against an older baseline. `sweep-compare` fails on lost outputs but only lists changed ones: each has to be meant and in the CHANGELOG (1.6.61's word search on Stanza tables was found there). It has no list of intended losses. The Mac runner's 1024 px screen fails the widest windows in every version: compare with the baseline, and look at the gallery (`check-macOS`, `check-Windows`), which is how 1.6.49's text drawn a third larger was caught (#1819). `sweep=false` only when no analysis code changed since a sweep that was read.

### Running the checks by hand

- **When a release changes analysis code**, compare outputs zip against zip with `tests/tool_sweep.py`: `run` each unzipped zip (the last release and the candidate) into its own folder, pass `--external-config config/NLP_setup_external_software_config.csv` so the CoreNLP recipes find CoreNLP, then `compare` the two folders. Use `--only` for the changed tools when `pip list` of the two `python-env`s is the same; run everything when it is not. Differences that are noise, seen on 1.6.44 and 1.6.45: langdetect's confidence and vocd-D (random sampling); CoreNLP's speed assessment (timing); Character Emotion Arcs' character order within a sentence and "Lady Elliot"/"Elliot" (set order); floating-point noise around 1e-14. `tool_sweep_compare.NOISE` encodes these. Without `--external-config`, CoreNLP recipes are SKIPPED (a fresh unzip has no CoreNLP path).
- **Display scaling on Windows.** The Suite is DPI-aware: CustomTkinter makes the process per-monitor aware when its first window opens (awareness 0 before, 2 after, scaling 1.5 at 150 %; a Windows 11 laptop, 19 Dec). So `windows-scaling-check.yml` (the layout gate and the gallery at lower resolutions, which stood for 125 % and 150 %; 51 of 51 windows passed on 10 Dec) shows small screens, not scaling; its header and `dpi_probe.py`'s still say the Suite is not DPI-aware. At a real 150 % `gui_gallery.py` flags 44 of 52 windows (overflow 610 px at most) because it measures CTk's scaled widgets against Tk's unscaled window; those looked at by eye (Word clouds, Syntactic analysis, the menu) are fine. To fix: scale the measurement by `ScalingTracker.get_window_scaling`, or run the gate at 100 % only.
- **Checked on a real Windows laptop** (19 Dec, the 1.6.62 zip): first model downloads, start-up with an empty `config/`, the updater from 1.6.47, MALLET, the offline TIPS (all 124, with the site unreachable) and pytest. The CoreNLP recipes, skipped there, pass on the Windows runner (1.6.63). What is left by hand is in PLAN.
- **The tool sweep from inside a packaged Windows app** (the Claude desktop app) needs `APPDATA` pointing at a plain folder: the app redirects `AppData\Roaming`, and NLTK's pathsec then refuses its own `nltk_data` (three sentiment recipes failed for that reason alone).
- **On a dev checkout the sweep reads that checkout's own `config/`** (10 Dec): a person's I/O config (another corpus, dates as `yyyy-mm-dd` in field 1) empties the Date column of the sample articles, and the compare lists it as changed text in SVO, GIS and nominalization. Compare two checkouts only with the same `config/`, or give the sweep the default one; the zips ship the default, so release checks are not affected.
- **The self-updater can be checked without clicking:** in an unzipped previous release, add a file under `lib/`, a folder, and a config line, then run that release's own `NLP_setup_self_update_util.update_zip_install(app, "<new version>")` on its `python-env` with `tkinter.messagebox` patched to answer Yes, and `NLP_SUITE_UPDATE_QUIET=1` so the swap script shows no dialog. Then diff the tree against a clean unzip of the new release, and call `remove_previous_version(app, background=False)`. It needs the new release published; the swap waits while any `NLP_Suite` process runs. A first launch of the frozen menu opens the welcome screen, which waits for a click before the menu (and its backup cleanup) runs.
- **`bundle_gate.py` sets `DO_NOT_TRACK=1`** for every program it runs, and ignores CustomTkinter's `application has been destroyed` traceback when it closes the menu (both were false alarms on 17 Nov). `lib/release_version.txt` must equal the tag (CI enforces it).

## Settled decisions

- **The look** (Cora, 7 Dec): rows, labels and button names in the order of the old window; red on Run only; ticks near-black, links black and underlined, every other control neutral; Run, then Close. Labels on the paths in the input/output row are in capitals (INPUT DIR); everything else is in sentence case (16 Dec).
- **WSI keeps bert-base-uncased** (Cora, 7 Dec, back to the 3 Dec decision after trying the other way): the Embedding model setting is one choice shared by four sentence-level tools, and its sentence encoders are not trained to separate the senses of one word, so WSI does not read it (`WSI_util.WSI_MODEL`). A WSI-only model option could come later, after measuring sense quality.
- **pygit2** is no longer a requirement (1.6.41): the source-checkout updater uses the `git` program. Don't re-add it.
- **`lib/release_manifest.tsv`** is written by the build's last step before zipping (1.6.41). The self-updater relies on it to tell the user's files from the release's: any step that adds files to `dist/` must come before it.
- **A release may delete files.** The self-updater installs the new release as a whole folder and carries over only `config/`, `reminders/` and files the user added (not in the old manifest); a release file the new release drops is left in `<folder>_previous` and goes with it. A dropped file the user had edited stays in that backup, which is then kept (`user_files` in `NLP_setup_self_update_util.py`).
- **Pillow:** don't add new `ImageTk` callers (an old Tcl/Tk crash); use `GUI_util.tk_image_from_pil`. Only the Google Earth icon preview still uses it.
- **transformers** stays at 5 or later (`requirements.txt` says why): don't add a package that holds it below.
- **Python:** 3.13 for tests, installers and the bundled `python-env` (CPython 3.13.18 from python-build-standalone `20261124`: Tcl/Tk 9.0.4 on the Mac, 8.6.15 on Windows); the build fails if that changes.
- **Mac runners:** `macos-15` since 2 Nov 2026 (`macos-14` retired). No Intel Mac build.
- **Update order matters.** The in-app check reads `current-stable`'s `lib/release_version.txt`, which changes before the tag's zips finish building. The self-updater and the launch popup both wait until that version's zip is on the release page.

## Models: what was measured

Lexicon and corpus-trained methods (VADER, NRC, hedonometer, MALLET, Word2Vec) are not state of the art but stay: they are interpretable, which matters in social-science work. A new model goes in as an option beside the old one, with its ID in the output, after a tool sweep.

- **NER:** BERT (`djagatiya/ner-roberta-base-ontonotesv5-englishv4`) and GLiNER side by side. Score a candidate with `tests/ner_eval_litbank.py`. F1 on LitBank (Mac, 16 Dec): the Suite's `gliner_medium-v2.1` 71.5 (people 79.9, organizations 7.9), BERT 55.7 (it misses the exact span), `gliner-community/gliner_medium-v2.5` 74.4. To add a model, as an option and never the default: at least 3 points above the Suite's, at most 3 times its time, an 8 GB Mac, a usable licence, no new dependency; v2.5 gains 2.9. Not scored: the two GLiNER large models (Apache-2.0, about 1.8 GB each).
- **Coreference:** CoreNLP (about 2016, pronouns only), Stanza, fastcoref ("BERT", the quick look) and [Maverick](https://aclanthology.org/2024.acl-long.722) with its LitBank weights, vendored as `maverick_vendored.py` (CC BY-NC-SA 4.0, accepted by Cora on 7 Dec). CoNLL F1 on LitBank's ten held-out novels and seconds per 2,000 words (Mac, 8 Dec): **Maverick 75.0, 34 s**; Stanza 71.4, 26 s (trained on CorefUD, which holds LitBank, so perhaps a little high); fastcoref 60.6, 0.5 s. Ten texts is small: do not trust 2 or 3 points. Maverick reads at most 2,000 words at a time (`MAVERICK_CHUNK_WORDS`): 4,000 ran out of memory on an 8 GB Mac, and 1,000 score below Stanza.
- **Cardiff RoBERTa / XLM-R** (`cardiffnlp/twitter-*`): trained on tweets, but the best licensed model on narrative (4 Dec, `tests/sentiment_model_eval.py`: 67% on Alm's fairy tales; j-hartmann's 70% has no licence and is 13 times slower). Kept as the default; the multilingual one stays for other languages.
- **bge-small-en-v1.5** is the default of BERTopic, semantic similarity and the classifier (Cora, 9 Dec); word embeddings keep all-distilroberta-v1. STS-B Spearman / clustering V-measure (9 Dec): bge-small 85.9 / 62.3, bge-base 86.4 / 63.8 at twice the time, all-MiniLM-L6-v2 82.0 / 58.6. Left out: Qwen3-Embedding-0.6B (no better, 6 to 15 times slower, 1.2 GB) and EmbeddingGemma (needs a Hugging Face sign-in and Google's terms).
- **Keep:** Gensim Word2Vec, BERTopic (swap its embedder), MALLET; Gensim LDA as the no-Java fallback.
- **Parsers:** Stanza is the default and current; CoreNLP is older, still maintained, and stays as an option.
- **MALLET:** MALLET 2.1.1 ships in the zip at `mallet/` and runs through Java directly (`topic_modeling_mallet_util.java_command`); a source checkout downloads it on the first run (`ensure_MALLET`). It needs the `jdk.jshell` module, so the build jlinks the pinned Temurin 17 JDK with the JRE's modules plus that one (52 MB compressed) and fails if any is missing; `jshell_missing` stops a run on a Java without it.

## How long the analyses take

**Minutes on 117,000 words** (Mac; `running_time_util.MINUTES` gives the start message's estimates). On 300 articles, 12 Dec: GLiNER 6.3, Stanza parse 7.5, SVO with Stanza 7.8, SVO with CoreNLP 9.7, Maverick 5.4, Stanza coreference and CoreNLP parse 15; under 1.5: spaCy, fastcoref, Gensim, BERTopic, MALLET, the sentiment dictionaries, WSI. On a stand-in, 16 Dec (300 pieces of 390 words from LitBank's novels; GLiNER and Stanza's parse within 15% of the articles): Stanza NER 3.5, BERT NER 2.5, BERT sentiment 2.8, Stanza sentiment 3.7, BERT word embeddings 3.7, shape of stories with BERT 2.5, the profiler's counts 5.3, syntax 3.6, semantics 7.1; semantic similarity and the text classifier under 0.3. Not timed: GIS, and anything on Windows.

Tried and left: Stanza's sentiment in batches changes some labels; Stanza coreference on the Mac's GPU was slower; openpyxl's write-only mode gains 3 %. One sweep's timings are not a benchmark: CoreNLP alone varied by -38 to +73 % between two.

## Documentation site

Docusaurus on GitHub Pages, https://nlp-suite.github.io/NLP-Suite/, live since 16 Dec; it replaced the GitHub wiki. Its pages come from `TIPS md/` and `docs/wiki/` through `docs-site/sync.py`, and `docs-site.yml` publishes them on a push to `roberto`, so a page about an unshipped feature waits for the release. Docusaurus was chosen to match the course site Roberto would run.

- **In the app:** a TIPS menu opens the live page when it answers (3 s), else the offline copy in the zip's `TIPS/`, else a user's own pdf of that name, else a message with the address (`TIPS_site_util`).
- **The offline copy** (`sync.py --offline-build TIPS`) uses Docusaurus's experimental hash router: check it at each upgrade (`docs-offline.yml` opens all 125 TIPS in Edge and Chrome). The one `TIPS_NLP_<name>.html` per TIPS must sit beside `index.html`: Safari refuses a page opened from disk that goes up a folder. Build with its own `node_modules`; a symlinked one crashed every page. Safari was checked on 4 pages, Firefox not at all.

## Bundle size

Zips of 1.6.56: 665 MB (Mac), 707 MB (Windows), down from 818 and 877 for 1.6.49. Unpacked (Mac, 3 Dec) it is 2.2 GB, of which `python-env` is 1,920 MB; in it torch alone is 646 MB, then llvmlite 126 (numba, for UMAP and HDBSCAN), transformers 120 and scipy 100. Bytecode (`__pycache__`, 124 MB of the zip) is kept on purpose, for the first open (Performance). The build already removes the packages' own test suites and torch's C++ headers.

What is left is mostly torch. A CPU-only torch is what the Mac wheel already is; on Windows, check that pip resolves the CPU wheel and not a CUDA one (the Windows zip is 44 MB larger).

- **No PyInstaller at all** is the larger option: a small launcher that runs `python-env/python src/NLP_menu_main.py`. It changes the Mac `codesign` step, the `.command` launcher, the Windows DLL copy step, and what `get_java_executable()` and the updater take as the app folder (`sys.executable`'s). Only if the trim leaves too much.
- Keep `umap-learn` and `hdbscan` (BERTopic needs them) and `lib/namesGender` (compresses well).

## Tcl/Tk 9 on the Mac

What keeps the Mac looking like Tk 8.6, all in `src/tk9_fonts_util.py`, macOS + Tk 9 only:
- **Fonts:** Tk 9 draws N points as 4/3 N pixels whatever `tk scaling` says; the shim turns point size N into -N px in widget options, ttk styles and `tkinter.font.Font`.
- **`tk scaling` stays at Tk 9's 1.333.** Tk 9 converts a pixel size to points with it before drawing, so setting 8.6's 1.0 made every -N px font a third larger again (the first 1.6.49 candidate; #1819). Distances in c/i/m/p units follow it too: the only ones in `src/` were the welcome screen's three unsized canvases, which now get 8.6's 283x198 px.
- With both, the default font, buttons, labels and canvases measure the same as Tk 8.6 to the pixel, and the layout gate gives the same result per GUI on a Mac (30 Nov).

## Dependencies

**The versions a release is built with are locked** (1.6.64: `requirements-lock.txt`, pip constraints from the 1.6.63 zips, checked by the build). So they move only on purpose: `.github/lock_versions.py` says how. torch stays below 2.16 until Stanza and GLiNER support it. A library with a security fix has to be moved in the lock too.

Dependabot has one open alert on the app's requirements (29 Dec): Pillow up to 13.0.0, a crash in `ImageMath` (GHSA-rr9w-vmjp-9cg9), with no fixed release yet; `src/` does not use `ImageMath`. The other 7 are the docs site's (`domutils`, `parse5`). Re-read it when a requirement changes. It does not see the SRL env (`setup_SRL.py`: `transformer-srl==2.4.6`, torch 1.7, allennlp, spaCy 2, Python 3.8): old, with advisories of its own, but opt-in and local, with no newer release to move to. The moves Python 3.11 brought (python-dateutil 4, datasets 5.2, numpy 2.4, scikit-learn 1.9, scipy 1.17) are not pinned: the 1.6.47 sweep showed no change from them.

## Looks dead, is not

Scanned 10 Nov 2026: every `src/*.py` whose module name appears nowhere else in the repo (`grep -w`). Not swept: dead functions inside live modules, `lib/` data files.

`post_build_fixup.py` (the local-build counterpart of the workflow's "Copy data directories to dist" step; delete it only with a note in the spec on building locally without it); `src/network_graph_app.py` and `NetworkGraphViewer.spec` (the Network Graph Viewer, built on `ngv-*` tags); `setup_SRL.py` (SRL for source runs); the root `requirements-mac.txt` and `requirements-windows.txt` (installed by `build-installers.yml`).
