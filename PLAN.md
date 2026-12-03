# PLAN — NLP Suite

What to do before tagging the next release, and what comes after it. The findings behind each item (evidence, line numbers, proposed fixes) are in [docs/future-work.md](docs/future-work.md); section numbers below refer to it. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release is checked is in its section 10. What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 3 Dec 2026. v1.6.49 (CPython 3.11.18, Tcl/Tk 9 on the Mac, the Git update that keeps settings) released 30 Nov; v1.6.48 (cleanup, tie order, updater start race) 30 Nov; v1.6.47 (Python 3.11, the security release) 23 Nov. Releases and the decisions below are Cora's (handed over by Roberto). HW 5 is due Sun 6 Dec: nothing that changes analysis output before then.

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
- **Menu items that cannot work** (#1671): done on `spike/1.6.50-menu-cleanup`, reminders on `spike/1.6.50-reminders`. Parsers & annotators changes what some choices run: after HW 5.
- The 1.6.50 update is the first Git update (source checkouts) that keeps `config/` and `reminders/` (#1818): if Roberto updates his checkout, check `git stash list` afterwards.

## Scope of the next releases (Cora, 3 Dec)

Releases can be large: the aim is to clear the backlog and have the suite in shape for next semester. What keeps a large release safe is the release checks (sweep compare, gallery, bundle gate, self-update) on the whole set, plus a CHANGELOG line for every output change. Work happens on `spike/1.6.51-backlog` (fork) and, for PRs already open, on their branches; nothing changing output merges before HW 5 (6 Dec).

## 1.6.51, winter break: the backlog and next semester's defaults

- **Done on `spike/1.6.51-backlog`** (CHANGELOG "Unreleased (1.6.51)"): Stanza the default for coreference and the config fallback; failures shown, not printed (a failed backup now stops the change); the "by Document" chart shape tested (`chart_shape_util`); long Windows paths (#1653: the updater writes with `\\?\`, the build fails on a path over 180 characters); the last four slow GUIs; the install TIPS split into zip and source code, the readability TIPS merged with its draft; the sentiment menus' "Legacy" group; GLiNER NER in place of the IBM placeholder; Cancel in the I/O config file dialog opens the I/O setup (#1619); 86 dead functions and one dead module removed (vulture, no mention anywhere in the repo); heavy imports at RUN, not at open (Mac, every GUI warm: 239 → 126 s); the Parser & language setup opens in 1.6 s; one missing-config warning; Plotly per-category charts and the Colormap colour fix; no `eval` or shell; the updater checks the zip's checksum; no bare `except:`; the TIPS built from Markdown.
- **PRs:** #1683 (gender lookup) and #1682 (spaCy CoNLL IDs), both merged with `roberto` and mergeable (3 Dec); #1682 is merged into this branch, #1683's fix was applied to it. Merge both on `roberto` after HW 5.

## 1.6.52: dependencies, size, and options that do nothing

Little output should change: the sweep compare against 1.6.51 is the check, and any change it shows needs a CHANGELOG line or a fix.

- **pandas 3** (3.2): the deprecation warnings on 2.3 are fixed (none left in the warning sweep); next the pin, with a sweep under `future.infer_string`. Each its own commit, the sweep on the set. folium 1 done (the GIS recipes: same markers and data). (IPython is no longer installed since 1.6.51.)
- **The spec trim** (2): `_internal/` (195 MB) holds copies of packages the frozen menu no longer imports. Trim it and check with `bundle_gate.py` on both zips.
- **Updating on a campus network** (11; Cora, 3 Dec): a class updating from one Emory IP shares GitHub's 60 API calls an hour, and the updater's release lookup gets 403. Find the version and the zip without the API (the `releases/latest/download/` links and `lib/release_version.txt` on `current-stable` are not rate-limited), keeping the checksum check.
- **MALLET 2.1.1** (12.6; Cora, 3 Dec): run the topic-modeling recipes on 2.1.1 (GitHub `mimno/Mallet`), then point Setup external software's link there.
- **Kept on purpose** (Cora, 3 Dec): spaCy (TextBlob) and SentiWordNet sentiment, BERTopic and its stack, gensim (LGPL with compiled extensions: not vendorable; maintained).

## 1.6.53: analysis

Output changes by design: each change gets a CHANGELOG line saying what moves, and the sweep compare is read change by change.

- **CoNLL and NER on every parser:** the CoNLL Table Analyzer and NER on Stanza and spaCy tables, DepRel and NER analysis from the CoNLL table (#1579, #816, #1479; after #1682).
- **BERT word embeddings in context** (#1671, Cora, 3 Dec): each word's vector averaged over its occurrences in the corpus's own sentences (mean of its subword pieces), as WSI already does per keyword; today each word is encoded alone, so the vectors describe general English, not the corpus. Output changes by design; the HW 2 BERT-against-Gensim question becomes a fair comparison.
- **Words read as missing values:** pandas reads the tokens None, NA, null and nan as missing in about 150 `read_csv` calls on word tables (CoNLL, NER, n-grams, frequencies); "None of them came" loses its first word. One shared reader (`keep_default_na=False, na_values=[""]`), call by call, with the sweep compare. Fixed so far in the CoNLL sentence table and the noun/verb lists.
- **Multi-word NER** as one record, a "Complete NER" field (#701, #1329, #1450).
- **Models** (12.1): one configurable embedding model (2); Open English WordNet beside 3.0 (8); GlotLID for language detection (3). New options beside the old ones, with the model ID in the output.
- **Languages:** multilingual WordNet through the Open Multilingual WordNet in NLTK (#722, #948); stopwords per language and a user stopword file (#881, #272).
- **Speed** (5.2): profile one real corpus per heavy tool. Then replace the per-record loops the profile shows (#1507, #517, #765, #1506).
- **The first open after unzipping** (5.1; Cora, 3 Dec): after an install or update, import the heavy libraries once in a background process while the welcome screen shows, so a student's first BERTopic or spaCy run is not the 40 s one.
- **A sentiment model for narrative text** (12.4, 12.1 #7; Cora, 3 Dec): the BERT sentiment default and Shape of Stories use Cardiff's tweet-trained model. Add a model trained on longer text as an option beside it, with the model ID in the output; decide the default from the sweep.
- **Enhancements from 8.1:** #1575 (WSI csv), #1566 (Document ID in "by Document" charts), #1573, #1564, #1523 (colloquial gerunds in the spell checker).

## 1.6.54 and on

- **Python 3.14** (3.4) when gensim has wheels.
- **The UI overhaul** (6) as its own releases, with the first-run experience (#580) and running-time estimates in the reminders (#883, #547).
- **SRL** (12.1, 1; #129); CoreNLP no longer the default parser (12.1, 9).
- **Networks in Python** beside Gephi (#566).
- **A documentation site in place of the wiki** (Cora, 3 Dec): Docusaurus on GitHub Pages under the NLP-Suite organization, built from the Markdown already in the repo: the 174 TIPS (one page per tool, searchable and linkable; the in-app TIPS PDFs keep being built from the same files) and the 15 `docs/wiki/` pages as Getting started. One source, so it replaces the wiki rather than adding a third copy; `publish-wiki.yml` becomes the site's build. Search engines do not index wikis of repos this size. Docusaurus to match the course site Roberto would run on his own GitHub (modelled on Emory's NLP Essentials site); check Astro Starlight when it starts. Tell Roberto before switching. Most of the work is checking that the 174 converted pages render.
- **Further features:** a text classifier (#946, #737); quote attribution (#736); character networks (#1496); dates from a Date column (#1173).

## By a person on Windows, on the 1.6.53 candidate before classes (Cora or a volunteer)

Nobody has used the app by hand on Windows since 1.6.42; CI covers the rest (sweep, bundle gate, layout at 1920x1080, gallery, self-updater). By hand:
1. The menu from the zip, and the first run of the tools that download models: BERT NER, BERTopic, fastcoref and Stanza coreference, WSI with BERT, a first Stanza download (#1704), a CoreNLP parse with the bundled JRE.
2. Shape of Stories with Hierarchical Clustering; NRC and SentiWordNet; #1705's start-up popups (menu with an empty `config/`, each Setup GUI); the logo.
3. The self-updater from an older install (1.6.46 or 1.6.47) through the Windows (PowerShell) swap script. Read `%TEMP%\NLP_Suite_update.log`.

Ask students who report update problems to send the update log to coralynn.yang@emory.edu.

## Also next

1. **Roberto's notes** (8.2): triaged 3 Dec. Send him the "his call" list (wishlist or close) and the 1.6.53 features to confirm.
2. The updater's other limits: no resume, the GitHub API rate limit (11); the slow first open after unzipping (5.1).
