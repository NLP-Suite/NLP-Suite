# PLAN — NLP Suite

What to do before tagging the next release, and what comes after it. The findings behind each item (evidence, line numbers, proposed fixes) are in [docs/future-work.md](docs/future-work.md); section numbers below refer to it. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release is checked is in its section 10. What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 7 Dec 2026. v1.6.56 (the 1.6.50 to 1.6.56 work: Python 3.13, speed and models, the look of every window, TIPS in Markdown) is being released; v1.6.49 (CPython 3.11.18, Tcl/Tk 9 on the Mac, the Git update that keeps settings) released 30 Nov; v1.6.48 30 Nov; v1.6.47 (Python 3.11, the security release) 23 Nov. Releases and the decisions below are Cora's (handed over by Roberto).

## How a release goes (since 1.6.48)

Each piece lands on `roberto` as its own squash-merged PR. `release/vX` is `roberto` plus one bump commit (`lib/release_version.txt`, the CHANGELOG heading). Run "Release candidate checks" (`release-checks.yml`, `baseline` = the last published version) on it; then promote `current-stable` to that commit (fast-forward), tag `vX` there, and merge the release branch back into `roberto` with a merge commit. A fix found during the checks lands on `roberto` first and is cherry-picked onto the release branch, which makes the merge-back conflict in CHANGELOG.md: resolve it to the release branch's tree (#1821).

**Before the tag, look at the Mac gallery, not only the job colours.** The Mac layout gate on CI cannot catch a size change: the runner's ~1024 px screen already fails 44 of 50 GUIs on the last release. Compare `gallery-cand` with `gallery-base` in the `check-macOS` artifact (each zip's gallery is its own `src/` on its own Python, so a GUI the release changed should differ and every other one should be pixel-identical). That is how the 1.6.49 checks caught all Mac text drawn a third larger (#1819), with every job green.

## 1.6.50, after HW 5 (before finals; no change to defaults)

Decided by Cora on 1 Dec. Each piece is on a fork branch (`spike/1.6.50-*`) until its PR.

- **Release checks, cheaper and exact:** `spike/1.6.50-release-checks`; can merge before HW 5 (no change to the zip).
- **#1607** (RUN off without a word): `spike/1.6.50-student-bugs`; can merge before HW 5. **#1592** (textstat floor) and **WordNet order** (`spike/1.6.50-wordnet-order`) change output: after HW 5.
- **Faster window opening:** pandas out of `GUI_util`'s imports; `install_all_Python_packages` tests with `find_spec`. Re-measure on Windows.
- **No freezing on a slow network:** the release check in the background, once per session; a timeout on "Watch videos". The fixed sleeps.
- **Alerts:** OK-type alerts close themselves and let the run go on; the countdown equals the timeout. Yes/No still waits.
- **Menu items that cannot work** (§5.1): done on `spike/1.6.50-menu-cleanup`, reminders on `spike/1.6.50-reminders`. Parsers & annotators changes what some choices run: after HW 5.
- The 1.6.50 update is the first Git update (source checkouts) that keeps `config/` and `reminders/` (#1818): if Roberto updates his checkout, check `git stash list` afterwards.

## Scope of the next releases (Cora, 3 Dec)

Releases can be large: the aim is to clear the backlog and have the suite in shape for next semester. What keeps a large release safe is the release checks (sweep compare, gallery, bundle gate, self-update) on the whole set, plus a CHANGELOG line for every output change. Work happens on `spike/1.6.51-backlog` (fork) and, for PRs already open, on their branches; nothing changing output merges before HW 5 (6 Dec).

## 1.6.51, winter break: the backlog and next semester's defaults

- **Done on `spike/1.6.51-backlog`** (CHANGELOG "Unreleased (1.6.51)"): Stanza the default for coreference and the config fallback; failures shown, not printed (a failed backup now stops the change); the "by Document" chart shape tested (`chart_shape_util`); long Windows paths (#1653: the updater writes with `\\?\`, the build fails on a path over 180 characters); the last four slow GUIs; the install TIPS split into zip and source code, the readability TIPS merged with its draft; the sentiment menus' "Legacy" group; GLiNER NER in place of the IBM placeholder; Cancel in the I/O config file dialog opens the I/O setup (#1619); 86 dead functions and one dead module removed (vulture, no mention anywhere in the repo); heavy imports at RUN, not at open (Mac, every GUI warm: 239 → 126 s); the Parser & language setup opens in 1.6 s; one missing-config warning; Plotly per-category charts and the Colormap colour fix; no `eval` or shell; the updater checks the zip's checksum; no bare `except:`; the TIPS built from Markdown.
- **PRs:** #1683 (gender lookup) and #1682 (spaCy CoNLL IDs), both merged with `roberto` and mergeable (3 Dec); #1682 is merged into this branch, #1683's fix was applied to it. Merge both on `roberto` after HW 5.

## 1.6.52: dependencies, size, and options that do nothing

Little output should change: the sweep compare against 1.6.51 is the check, and any change it shows needs a CHANGELOG line or a fix.

- **Python 3.13** (merged from `spike/py313`): the download's Python from 3.11.18 to 3.13.18. Release checks (run 47246086698, 3 Dec): both builds, check, self-update from 1.6.49 green on both systems; the sweep compare lists the same changes as the 3.11 candidate, nothing new. The unreachable MALLET-through-gensim code removed.
- **The spec trim** (2): done (`_internal/` 144 → 60 MB on the Mac, `bundle_gate.py` clean on a local build). The release checks confirm it on both zips.
- **Kept on purpose** (Cora, 3 Dec): spaCy (TextBlob) and SentiWordNet sentiment, BERTopic and its stack, gensim (LGPL with compiled extensions: not vendorable; no release since October 2025, wheels to Python 3.13: future-work 3.4).

## 1.6.53: analysis

Output changes by design: each change gets a CHANGELOG line saying what moves, and the sweep compare is read change by change.

- **Done on `spike/1.6.53-na`** (CHANGELOG "Unreleased (1.6.53)"): `csv_words_util.read_csv` everywhere; NER and DepRel analysis from the CoNLL table (#1479, #816; #1579 can close with it); multi-word NER (#701, #1329, #1450); BERT word embeddings in context; the embedding-model, WordNet-version and stopwords settings; fastText language detection; multilingual WordNet (#722, #948); stopwords by language (#881, #272); speed (#517, #765, #1506); the first-open warm-up; #1575, #1566, #1573, #1564, #1523. Sentiment model: measured, no change (future-work 12.4).
- **Open:** the in-context embeddings should read the embedding-model setting (group pieces with `word_ids()`), and WSI can follow; re-time a fresh unzip's first BERTopic run on Windows; #1507 (most of the time is Stanza's tokenizer itself, so only a faster tokenizer would help); #1566's "Normalize" label is Roberto's call; GLiNER in the course (TIPS session); GlotLID only if a corpus needs low-resource languages.

## 1.6.54 and on

Order (Cora, 3 Dec): the analyses students would use most come before the UI overhaul. All five are Roberto's own requests. Target: 1.6.51 to 1.6.55 all released before classes start in mid-January 2027, one release about every week after HW 5; each still goes through the full release checks, and the character tools are checked by hand on a coded chapter before they ship.

- **Done on `spike/1.6.54`** (CHANGELOG "Unreleased (1.6.54)"): networks in the browser (#566), character network (#1496), quote attribution (#736), text classifier (#946, #737). **Open:** check the character tools against a hand-coded chapter; characters from coreference, not only names; the classifier with the configurable embeddings.
- **Deadlines in 2027:** Google Earth Pro out before June 2027 (4.1). Python: 3.13 from 1.6.52 (supported to October 2029), not 3.14, because gensim has no 3.14 release and has not released since October 2025 (3.4). Before 3.14: replace Gensim LDA with scikit-learn's, and build gensim from source for Word2Vec or drop it (3.4 lists both).
- **Why RUN is disabled**: left for the overhaul, a visible disabled look (6.2 #8).
- **The UI overhaul** (6) as its own releases, after the above, with the first-run experience (#580) and running-time estimates in the reminders (#883, #547).
- **SRL** (12.1, 1; #129). CoreNLP is no longer the default (Stanza since 1.6.51); left of 12.1, 9: non-CoreNLP OpenIE, enhanced dependencies, clauses and dates.
- **A documentation site in place of the wiki** (Cora, 3 Dec): Docusaurus on GitHub Pages under the NLP-Suite organization, built from the Markdown already in the repo: the 174 TIPS (one page per tool, searchable and linkable; the in-app TIPS PDFs keep being built from the same files) and the 15 `docs/wiki/` pages as Getting started. One source, so it replaces the wiki rather than adding a third copy; `publish-wiki.yml` becomes the site's build. Search engines do not index wikis of repos this size. Docusaurus to match the course site Roberto would run on his own GitHub (modelled on Emory's NLP Essentials site); check Astro Starlight when it starts. Tell Roberto before switching. Most of the work is checking that the 174 converted pages render. What the PDFs cannot do (Cora, 4 Dec): one scrolling page per TIPS, with links to the other TIPS and to the code in place of TIPS file names, and interactive parts (a sample input and its output, the menu's categories as a visual). Design it with the new menu and the course site mock-up (cards for each tool, search, a picture of the categories; artifact "QTM 446W course site", #corpora) so the three look like one product.

## By a person on Windows, on the 1.6.53 candidate before classes (Cora or a volunteer)

Nobody has used the app by hand on Windows since 1.6.42; CI covers the rest (sweep, bundle gate, layout at 1920x1080, gallery, self-updater). By hand:
1. The menu from the zip, and the first run of the tools that download models: BERT NER, BERTopic, fastcoref and Stanza coreference, WSI with BERT, a first Stanza download (#1704), a CoreNLP parse with the bundled JRE.
2. Shape of Stories with Hierarchical Clustering; NRC and SentiWordNet; #1705's start-up popups (menu with an empty `config/`, each Setup GUI); the logo.
3. The self-updater from an older install (1.6.46 or 1.6.47) through the Windows (PowerShell) swap script. Read `%TEMP%\NLP_Suite_update.log`.

Ask students who report update problems to send the update log to coralynn.yang@emory.edu.

## Also next

1. **Roberto's notes** (8.2): triaged 3 Dec. Send him the "his call" list (wishlist or close) and the 1.6.53 features to confirm.
2. The updater's other limit: no resume (11).
3. **MALLET 2.1 (its own release after 1.6.56, with its own release check).** 2.1 needs the `jdk.jshell` module, which Temurin's JRE lacks, so the Suite stays on 2.0.8 until the bundled Java has it. Plan: in `build-installers.yml` download the pinned Temurin 17 JDK (checksum as now) and `jlink` the JRE's 50 modules plus `jdk.jshell` into `dist/NLP_Suite/jre` (`--strip-debug --no-man-pages --no-header-files --compress=2`); `IO_libraries_util`'s MALLET folder check accepts `bin` + `lib` (2.1) as well as `bin` + `class` (2.0.8), with a test; the download link, the MALLET reminder and the MALLET installation TIPS go back to GitHub's releases (mimno/Mallet). Measured on the Mac (5 Dec, Temurin 17.0.21): the runtime 63 MB on disk without jshell, 75 MB with (43 and 52 MB compressed; the full JDK would be 177 MB compressed). The jshell runtime gives byte-identical output to Temurin's JRE for seven CoreNLP 4.6.0 pipelines (pcfg and nn parsers, coref + quote, gender, sentiment, OpenIE, NER/dates) on three sample texts, and for MALLET 2.0.8; MALLET 2.1.1 runs on it and matches 2.0.8's topics and document proportions (seed 1, one thread). Still to check: Windows (`mallet.bat`, the jlink build on the Windows runner), and a sweep recipe that downloads MALLET so the release check covers topic modeling.
