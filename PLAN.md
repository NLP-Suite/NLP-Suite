# PLAN — NLP Suite

What to do before tagging the next release, and what comes after it. The findings behind each item (evidence, line numbers, proposed fixes) are in [docs/future-work.md](docs/future-work.md); section numbers below refer to it. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release is checked is in §14. What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 2 Dec 2026. v1.6.49 (CPython 3.11.18, Tcl/Tk 9 on the Mac, the Git update that keeps settings) released 30 Nov; v1.6.48 (cleanup, tie order, updater start race) 30 Nov; v1.6.47 (Python 3.11, the security release) 23 Nov. Releases and the decisions below are Cora's (handed over by Roberto). HW 5 is due Sun 6 Dec: nothing that changes analysis output before then.

## How a release goes (since 1.6.48)

Each piece lands on `roberto` as its own squash-merged PR. `release/vX` is `roberto` plus one bump commit (`lib/release_version.txt`, the CHANGELOG heading). Run "Release candidate checks" (`release-checks.yml`, `baseline` = the last published version) on it; then promote `current-stable` to that commit (fast-forward), tag `vX` there, and merge the release branch back into `roberto` with a merge commit. A fix found during the checks lands on `roberto` first and is cherry-picked onto the release branch, which makes the merge-back conflict in CHANGELOG.md: resolve it to the release branch's tree (#1821).

**Before the tag, look at the Mac gallery, not only the job colours.** The Mac layout gate on CI cannot catch a size change: the runner's ~1024 px screen already fails 44 of 50 GUIs on the last release. Compare `gallery-cand` with `gallery-base` in the `check-macOS` artifact (each zip's gallery is its own `src/` on its own Python, so a GUI the release changed should differ and every other one should be pixel-identical). That is how the 1.6.49 checks caught all Mac text drawn a third larger (#1819), with every job green.

## 1.6.50, after HW 5 (before finals; no change to defaults)

Decided by Cora on 1 Dec. Each piece is on a fork branch (`spike/1.6.50-*`) until its PR.

- **Release checks, cheaper and exact:** `spike/1.6.50-release-checks`; can merge before HW 5 (no change to the zip).
- **#1607** (RUN off without a word): `spike/1.6.50-student-bugs`; can merge before HW 5. **#1592** (textstat floor) and **WordNet order** (`spike/1.6.50-wordnet-order`) change output: after HW 5.
- **Faster window opening:** pandas out of `GUI_util`'s imports (§6.3); `install_all_Python_packages` tests with `find_spec` (§6.2 step 1). Re-measure on Windows.
- **No freezing on a slow network:** the release check in the background, once per session; a timeout on "Watch videos" (§6.6). The fixed sleeps (§6.5).
- **Alerts:** OK-type alerts close themselves and let the run go on; the countdown equals the timeout. Yes/No still waits (§6.4).
- **Menu items that cannot work** (§5.1): hide the N-grams VIEWER (#8), Wordle and Tagxedo (#18), the SRL checkboxes in the zip (#2); remove MALLET coherence (#9); bundle `pytesseract` and `pdf2image` for OCR (#10); hide the Java row when the bundled JRE is found (#3); the annotator menu (#11), the launchers (#12), reminders (#16, #7); delete the two old design docs (#19); drop the welcome-screen redirect (#6).
- **The rest of §5.2.** A TIPS note that BERT word embeddings are context-free (#1671).
- The 1.6.50 update is the first Git update (source checkouts) that keeps `config/` and `reminders/` (#1818): if Roberto updates his checkout, check `git stash list` afterwards.

## 1.6.51, winter break

- **#1653:** long Windows paths (the zip under `AppData`, and the self-updater's `_update` folder).
- **Defaults:** coreference to Stanza, with the menu labels (§5.1 #4); the parser-config fallback to Stanza (#5).
- **PRs:** merge #1682 (spaCy CoNLL IDs); fix #1683's three problems (§9) or close it.
- **pandas 3, then folium 1 and ipython 9** (§3.2), one per release, each checked with the sweep.

## On the published 1.6.49, by a person on Windows

Nobody has used the app by hand on Windows since 1.6.42; CI covers the rest (sweep, bundle gate, layout at 1920x1080, gallery, self-updater). By hand:
1. The menu from the zip, and the first run of the tools that download models: BERT NER, BERTopic, fastcoref and Stanza coreference, WSI with BERT, a first Stanza download (#1704), a CoreNLP parse with the bundled JRE.
2. Shape of Stories with Hierarchical Clustering; NRC and SentiWordNet; #1705's start-up popups (menu with an empty `config/`, each Setup GUI); the welcome screen and logo.
3. The self-updater from an older install (1.6.46 or 1.6.47) through the Windows (PowerShell) swap script. Read `%TEMP%\NLP_Suite_update.log`.

Ask students who report update problems to send the update log to coralynn.yang@emory.edu.

## Next, in this order

1. **Python 3.14** (§3.4): needed before 3.11's end of life (October 2027) and the only way Windows gets Tk 9; its blocker is gensim, which has no 3.14 wheels.
2. **Trim the spec further** (§2.1): it keeps spaCy, pandas and the rest for the language advisor, which since #1732 runs on `python-env`. Probe build first.
3. **A GitHub Pages site** built from `docs/wiki/` in place of the wiki (search engines do not index wikis of repos this size): tell Roberto before switching.
4. The backlog's enhancements and unlabelled notes (§11): keep the few still wanted, close the rest.
5. The updater's other limits: no checksum or resume, the GitHub API rate limit (§15). The repeated config warning on a first run from source (§5.3).
6. **Later:** outdated NLP tools and models (§16), each its own opt-in change checked with the sweep; tech debt in §12's order (bare `except:` first) and the missing chart regression tests (§12.6); the UI overhaul (§7), as its own releases.
