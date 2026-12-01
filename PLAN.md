# PLAN — NLP Suite

What to do before tagging the next release, and what comes after it. The findings behind each item (evidence, line numbers, proposed fixes) are in [docs/future-work.md](docs/future-work.md); section numbers below refer to it. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release is checked is in §14. What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 30 Nov 2026 (1 Dec UTC). v1.6.49 (CPython 3.11.18, Tcl/Tk 9 on the Mac, the Git update that keeps settings) released 30 Nov; v1.6.48 (cleanup, tie order, updater start race) 30 Nov; v1.6.47 (Python 3.11, the security release) 23 Nov. Releases are Cora's (handed over by Roberto). HW 5 is due Sun 6 Dec: nothing that changes analysis output before then.

## How a release goes (since 1.6.48)

Each piece lands on `roberto` as its own squash-merged PR. `release/vX` is `roberto` plus one bump commit (`lib/release_version.txt`, the CHANGELOG heading). Run "Release candidate checks" (`release-checks.yml`, `baseline` = the last published version) on it; then promote `current-stable` to that commit (fast-forward), tag `vX` there, and merge the release branch back into `roberto` with a merge commit. A fix found during the checks lands on `roberto` first and is cherry-picked onto the release branch, which makes the merge-back conflict in CHANGELOG.md: resolve it to the release branch's tree (#1821).

**Before the tag, look at the Mac gallery, not only the job colours.** The Mac layout gate on CI cannot catch a size change: the runner's ~1024 px screen already fails 44 of 50 GUIs on the last release. Compare `gallery-cand` with `gallery-base` in the `check-macOS` artifact (most screenshots should be pixel-identical). That is how the 1.6.49 checks caught all Mac text drawn a third larger (#1819), with every job green.

## 1.6.50, after HW 5

- **Release checks, cheaper and exact** (no change to the zip):
  - a `sweep` input to `release-checks.yml`, on by default; off only for a candidate that changes no analysis code and no `python-env` (§14).
  - the tag's `build-installers.yml` run publishes the zips of the passing release-checks run for the same commit instead of rebuilding them, and refuses when there is none. Today the published zips are a second build of the checked commit, which resolves unpinned packages again.
  - the Mac check's summary compares the gallery screenshots against the baseline's and lists the GUIs that differ.
- **WordNet order** (§12.4): found on 1 Dec. It was hash order, not a build difference (NLTK 3.9+ stopped sorting relations), and it also changed a few answers in the actor typology and Zoom OUT/UP. Fix on the fork's `spike/1.6.50-wordnet-order`; it changes analysis output, so it waits until after HW 5.
- **Small student bugs** (§10): the readability tool's negative grade level (#1592), CoNLL Table Analyzer RUN doing nothing (#1607), the GIS country-bias list (#1614), the progress indicator that never shows "complete" (#1616), the encoding warning (#1582).
- **Retest and close** issues earlier releases may have fixed (§10): #1623 (boxplots), #1620, #1606, #1593, #1589.
- The 1.6.50 update is the first Git update (source checkouts) that keeps `config/` and `reminders/` (#1818): if Roberto updates his checkout, check `git stash list` afterwards.

## On the published 1.6.49, by a person on Windows

Nobody has used the app by hand on Windows since 1.6.42; CI covers the rest (sweep, bundle gate, layout at 1920x1080, gallery, self-updater). By hand:
1. The menu from the zip, and the first run of the tools that download models: BERT NER, BERTopic, fastcoref and Stanza coreference, WSI with BERT, a first Stanza download (#1704), a CoreNLP parse with the bundled JRE.
2. Shape of Stories with Hierarchical Clustering; NRC and SentiWordNet; #1705's start-up popups (menu with an empty `config/`, each Setup GUI); the welcome screen and logo.
3. The self-updater from an older install (1.6.46 or 1.6.47) through the Windows (PowerShell) swap script. Read `%TEMP%\NLP_Suite_update.log`.

Ask students who report update problems to send the update log to coralynn.yang@emory.edu.

## Next, in this order

1. **Performance:** pandas out of what every GUI loads at start-up (§6.3): about 4.6 s off every window opening on Windows (0.8 s on a Mac), and a small change.
2. **Over winter break, when few students use it:** pandas 3, then folium 1 and ipython 9 (§3.2), one per release and each checked with the sweep. Then **Python 3.14** (§3.4): needed before 3.11's end of life (October 2027) and the only way Windows gets Tk 9; its blocker is gensim, which has no 3.14 wheels.
3. **Trim the spec further** (§2.1): it keeps spaCy, pandas and the rest for the language advisor, which since #1732 runs on `python-env`. Probe build first.
4. **Needs Roberto:** his decisions on outdated flows (§5.1: SRL in the zip, Java row, coreference default, N-grams VIEWER, MALLET coherence, reminders); triage of the 2021–2024 backlog (§11); closing the four stale 2024 PRs (§9); other people's stale branches, now including his merged `docs/plan-updater-stash-config` (§13); and whether the NLP Suite gets its own site on GitHub Pages, built from `docs/wiki/`, in place of the wiki (search engines do not index wikis of repos this size).
5. PR #1682 (spaCy CoNLL IDs, a shared structure) and PR #1683, which needs changes (§9).
6. Smaller copy left from #1705 (§5.2); the repeated config warning on a first run from source (§5.3).
7. The updater's known limits: long paths, no checksum or resume, the GitHub API rate limit (§15).
8. **Later:** outdated NLP tools and models (§16), SRL env first, each its own opt-in issue checked with the sweep; tech debt in §12's order (bare `except:` first) and the missing chart regression tests (§12.6); the UI overhaul (§7), as its own releases.
