# PLAN — NLP Suite

What comes next, in order. What is known about each item is in [docs/future-work.md](docs/future-work.md); how a release goes and is checked is in [docs/reference.md](docs/reference.md#release-checks); how to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue). What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 29 Dec 2026. Releases are Roberto's or Cora's; the decisions below are Cora's.

## Now: 1.6.64

Written, on `release/1.6.64`: the splitter by keyword, CoNLL tables under any name, Esc in Stanza's language menu, the locked library versions, and CoreNLP 4.6.1 (out 26 Dec; every CoreNLP tool of 1.6.63 fails with it). Left: the release checks, run again and read; Cora's go; the tag.

## Before classes (11 January), not a release

1. **By hand on Windows, what the check of 19 Dec left** (it found nothing blocking), on the 1.6.63 zip: SmartScreen on a browser download, the three Setup windows looked at whole, a TIPS with the network really off, and splitting a file with a very long name.
2. **DBpedia on a long text**, on any system, when its server answers (it did not on 29 Dec; the 1.6.63 fix was checked against a simulated refusal).
3. **Sample corpora** for the course, only if weeks 1 and 2 need more than `lib/sampleData` (Cora, undecided).

## Later, or not at all

No release is planned after 1.6.64. The rule stays: no default model, parser or algorithm changes, and an output changes only where the old one was wrong.

- The feather in Package and Language Setup's title bar on Windows, and WSD's check of the file name: small.
- The old wording of the dialogs not reached yet.
- #1836 and #1835, two small charts.
- The windows in the old look (Cora, 16 Dec: ignore for now), the settings files and the "ALL options" windows.
- SRL (#129), and a path without CoreNLP for OpenIE, dates and the gender annotator.
- The updater's broken downloads; the layout check at 150 % scaling.

## Deadlines

- **Before June 2027:** Google Earth Pro out, folium maps everywhere.
- **Before Python 3.13's end (October 2029):** replace Gensim LDA with scikit-learn's; build gensim from source for Word2Vec, or drop it. Python stays on 3.13 until then.

## Waiting on Roberto

- His notes, triaged 3 Dec: send him the "his call" list (wishlist or close) and the 1.6.56 analysis features to confirm.
- #1566's "Normalize" label.

## Only if needed

- #1507: most of the time is Stanza's own tokenizer, so only a faster tokenizer would help.
- GlotLID language detection, if a corpus needs low-resource languages.
