# PLAN — NLP Suite

What comes next, in order, one line each. The evidence and the how for every item are in [docs/future-work.md](docs/future-work.md), under the section named in brackets. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release goes and is checked is in future-work's [Release checks](docs/future-work.md#release-checks). What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 29 Dec 2026. v1.6.63 is published. Releases are Roberto's or Cora's; the decisions below are Cora's.

## Before classes (11 January), not a release

1. **By hand on Windows, what the check of 19 Dec left** (it found nothing blocking), on the 1.6.63 zip: SmartScreen on a browser download, the three Setup windows looked at whole, a TIPS with the network really off, and splitting a file with a very long name.
2. **DBpedia on a long text**, on any system, when its server answers (it did not on 29 Dec; the 1.6.63 fix was checked against a simulated refusal).
3. **Sample corpora** for the course, only if weeks 1 and 2 need more than `lib/sampleData` [Course needs] (Cora, undecided).

## 1.6.64, only if something needs it

No release is planned. Same rule as before: no default model, parser or algorithm changes, and an output changes only where the old one was wrong, with a CHANGELOG line. Candidates, in order:

1. **Lock the library versions a release is built with** (torch 2.16 broke the first 1.6.62 checks) [Python, Tcl/Tk and dependencies].
2. **CoNLL table analyzer** skips the clause analysis when the file name lacks "CoNLL".
3. **Stanza's language menu** promises Esc for all languages; Esc does nothing [Popups during a run].
4. Dialog prose in the windows not reached yet [Dialog prose].
5. **Package and Language Setup has Tk's feather in its title bar** on Windows; the other Setup windows and the tools have the NLP Suite icon.
6. **File splitter by keyword, with a single file as input**, looks for its folder at the root of the disk (`file_splitter_main.py`, `splitByKeyword`); by length was fixed in 1.6.63.

## Later, or not at all

- Four rewritten wiki pages are on the local branch `docs/wiki-pages`: merge them into `docs/wiki/` or drop them.
- #1836 and #1835, two small charts.
- **The windows in the old look** (Cora, 16 Dec: ignore for now), the settings files and the hubs [UI overhaul].
- **SRL** (#129) [SRL, SVO, OpenIE].
- **A non-CoreNLP path** for OpenIE, dates and the gender annotator: little gain, since the zip bundles Java and clauses, quote attribution and SVO's enhanced dependencies already run on Stanza [Outdated NLP tools and models, Proposed order].
- **The updater's other limit:** no resume of a broken download [The updater].
- **The layout checks at real display scaling** measure wrongly at 150 % [Display scaling on Windows].

## Deadlines

- **Before June 2027:** Google Earth Pro out, folium maps everywhere [Google Earth Pro].
- **Before Python 3.13's end (October 2029):** replace Gensim LDA with scikit-learn's; build gensim from source for Word2Vec, or drop it [Python 3.14 and gensim]. Python stays on 3.13 until then.

## Waiting on Roberto

- His notes, triaged 3 Dec: send him the "his call" list (wishlist or close) and the 1.6.56 analysis features to confirm [Open issues, Roberto's notes].
- #1566's "Normalize" label.

## Only if needed

- #1507: most of the time is Stanza's own tokenizer, so only a faster tokenizer would help.
- GlotLID language detection, if a corpus needs low-resource languages.
