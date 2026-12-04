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

- **Python 3.13** (merged from `spike/py313`): the download's Python from 3.11.18 to 3.13.18. Release checks (run 47246086698, 3 Dec): both builds, check, self-update from 1.6.49 green on both systems; the sweep compare lists the same changes as the 3.11 candidate, nothing new. The unreachable MALLET-through-gensim code removed.
- **The spec trim** (2): done (`_internal/` 144 → 60 MB on the Mac, `bundle_gate.py` clean on a local build). The release checks confirm it on both zips.
- **Kept on purpose** (Cora, 3 Dec): spaCy (TextBlob) and SentiWordNet sentiment, BERTopic and its stack, gensim (LGPL with compiled extensions: not vendorable; no release since October 2025, wheels to Python 3.13: future-work 3.4).

## 1.6.53: analysis

- **Done on `spike/1.6.53-na`:** every `pd.read_csv` in `src/` (189 calls, 50 files) goes through `csv_words_util.read_csv`, which keeps None, NA, null and nan as words and still reads them as missing in a column of numbers. The sweep compare is the check.

Output changes by design: each change gets a CHANGELOG line saying what moves, and the sweep compare is read change by change.

- **CoNLL and NER on every parser:** done on `spike/1.6.53-na`: the analyzer already read all three parsers' tables (#1790, #1682); NER and DepRel analysis from the table added (`CoNLL_NER_DepRel_analysis_util`, #1479, #816). #1579 can close with it.
- **BERT word embeddings in context** (#1671, Cora, 3 Dec): done on `spike/1.6.53-na` (`bert_context_embeddings_util`). each word's vector averaged over its occurrences in the corpus's own sentences (mean of its subword pieces), as WSI already does per keyword; today each word is encoded alone, so the vectors describe general English, not the corpus. Output changes by design; the HW 2 BERT-against-Gensim question becomes a fair comparison.
- **Multi-word NER**: done on `spike/1.6.53-na` (`ner_spans_util`: the Multi-Word Expression column from one function for all three parsers, added to CoreNLP tables as the last column; #701, #1329, #1450).
- **Models** (12.1): the embedding-model setting is done on `spike/1.6.53-na` (`embedding_model_util`; Parser & language setup, "Embedding model"): BERTopic, semantic similarity and BERT word embeddings; unset keeps each tool's model. WSI keeps bert-base-uncased (its word-piece grouping is BERT's `##`); the in-context word embeddings should read the setting and group pieces with the tokenizer's `word_ids()`, which works for any model, and WSI can move to the same. Open English WordNet done too (`wordnet_version_util`, "WordNet" in the same setup; zoom in/out, SVO, profiler; 3.0 default; its person/actor split and unranked senses are said in HELP and the CHANGELOG). Language detection done as fastText's lid.176 (`language_fasttext_util`, fast-langdetect: wheels to 3.14, model bundled), not GlotLID yet: its 2,000+ languages would be a download (model_v4 730 MB, model_v4_small 120 MB on Hugging Face, checked 3 Dec), loadable by the same fasttext-predict; worth it only for corpora in low-resource languages; the LANGID row's copy of langdetect fixed with it. New options beside the old ones, with the model ID in the output.
- **Languages:** multilingual WordNet through the Open Multilingual WordNet in NLTK (#722, #948): done on `spike/1.6.53-na` (`wordnet_language_util`, `corpus_language_util`); stopwords per language and a user stopword file (#881, #272): done on `spike/1.6.53-na` (`stopwords_util`, "Stopwords" in the Parser & language setup).
- **Speed** (5.2): profile one real corpus per heavy tool. Then replace the per-record loops the profile shows (#1507). #1506 done on `spike/1.6.53-na` (TextBlob without spaCy). #765 done on `spike/1.6.53-na` (sentence counts from the CoNLL table). #517 done on `spike/1.6.53-na` (dictionary annotator: 15 min to 13 s on 1,000 articles).
- **The first open after unzipping** (5.1; Cora, 3 Dec): done on `spike/1.6.53-na` (`first_open_warmup_util`, started by the frozen menu once per version; re-time a fresh unzip's first BERTopic run on Windows). after an install or update, import the heavy libraries once in a background process while the welcome screen shows, so a student's first BERTopic or spaCy run is not the 40 s one.
- **A sentiment model for narrative text**: measured 4 Dec, no change: the English Cardiff model already in use is the best licensed model on annotated fairy tales (future-work 12.4, `tests/sentiment_model_eval.py`).
- **GLiNER in the course** (Cora, 3 Dec): a TIPS page with a worked example (entity types the student names, e.g. "protest", "weapon", "newspaper") and a sample-corpus recipe, so the NER week can teach it.
- **Enhancements from 8.1:** #1575 (done), #1566 (done: reading order, hyperlinks), #1573 (done), #1564 (done), #1523 (done).

## 1.6.54 and on

Order (Cora, 3 Dec): the analyses students would use most come before the UI overhaul. All five are Roberto's own requests. Target: 1.6.51 to 1.6.55 all released before classes start in mid-January 2027, one release about every week after HW 5; each still goes through the full release checks, and the character tools are checked by hand on a coded chapter before they ship.

- **1.6.54, networks without Gephi:** an interactive network in the browser (pyvis or Plotly) for every tool that writes a Gephi file: SVO, co-occurrences, the knowledge graphs (#566). Same output files plus an HTML viewer, as folium did for maps; Gephi stays an option.
- **1.6.54, characters:** character co-occurrence networks from NER and coreference, drawn with the viewer above (#1496); quote attribution, who says what, from quotation marks, coreference and speech verbs (#736). Check against a hand-coded chapter of the sample stories.
- **1.6.55, a text classifier** (#946, #737): label some documents in a csv, train scikit-learn (TF-IDF + logistic regression; the configurable embeddings as an option), report cross-validated precision and recall, label the rest. Pairs with the course's LLM unit: hand labels, the classifier and the student's own chat model on the same documents.
- **Deadlines in 2027:** Google Earth Pro out before June 2027 (4.1). Python: 3.13 from 1.6.52 (supported to October 2029), not 3.14, because gensim has no 3.14 release and has not released since October 2025 (3.4). Before 3.14: replace Gensim LDA with scikit-learn's, and build gensim from source for Word2Vec or drop it (3.4 lists both).
- **Why RUN is disabled**: done on `spike/1.6.53-na` as a click on the disabled RUN (`run_disabled_reason_util`; GUI_util keeps the last I/O check). Left for the overhaul: a visible disabled look (6.2 #8) and the popups at open (#9). The rest of the overhaul waits.
- **The UI overhaul** (6) as its own releases, after the above, with the first-run experience (#580) and running-time estimates in the reminders (#883, #547).
- **SRL** (12.1, 1; #129); CoreNLP no longer the default parser (12.1, 9).
- **A documentation site in place of the wiki** (Cora, 3 Dec): Docusaurus on GitHub Pages under the NLP-Suite organization, built from the Markdown already in the repo: the 174 TIPS (one page per tool, searchable and linkable; the in-app TIPS PDFs keep being built from the same files) and the 15 `docs/wiki/` pages as Getting started. One source, so it replaces the wiki rather than adding a third copy; `publish-wiki.yml` becomes the site's build. Search engines do not index wikis of repos this size. Docusaurus to match the course site Roberto would run on his own GitHub (modelled on Emory's NLP Essentials site); check Astro Starlight when it starts. Tell Roberto before switching. Most of the work is checking that the 174 converted pages render.
- **Further features:** dates from a Date column (#1173).

## By a person on Windows, on the 1.6.53 candidate before classes (Cora or a volunteer)

Nobody has used the app by hand on Windows since 1.6.42; CI covers the rest (sweep, bundle gate, layout at 1920x1080, gallery, self-updater). By hand:
1. The menu from the zip, and the first run of the tools that download models: BERT NER, BERTopic, fastcoref and Stanza coreference, WSI with BERT, a first Stanza download (#1704), a CoreNLP parse with the bundled JRE.
2. Shape of Stories with Hierarchical Clustering; NRC and SentiWordNet; #1705's start-up popups (menu with an empty `config/`, each Setup GUI); the logo.
3. The self-updater from an older install (1.6.46 or 1.6.47) through the Windows (PowerShell) swap script. Read `%TEMP%\NLP_Suite_update.log`.

Ask students who report update problems to send the update log to coralynn.yang@emory.edu.

## Also next

1. **Roberto's notes** (8.2): triaged 3 Dec. Send him the "his call" list (wishlist or close) and the 1.6.53 features to confirm.
2. The updater's other limit: no resume (11).
