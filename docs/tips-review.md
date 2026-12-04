# TIPS refresh: what is left

The 174 TIPS were checked against the current code, rewritten where the code had changed, given a new look
(`TIPS md/tips.typst`) and rebuilt (`docs/tips-refresh`). The decisions from the first review are applied:
credential screenshots removed, the six content cuts confirmed, the N-grams VIEWER checkbox unhidden, Frame analysis
written, the Java spelling checker sections deleted, "Work ahead" and the old GUI gallery deleted from the Package
description, PC-ACE Fig. 2 dropped, the Universal dependencies examples redrawn, the YAGO class list regenerated from
schema.org, and the Objectivity csv screenshot replaced with a table. Delete an item below once it is settled.

## 1. Ships with 1.6.53

The TIPS describe the code on `spike/1.6.53-na`, where #1823–#1832 are fixed: the Pre-processing menu lists File
merger, the splitters and the other tools again (#1832), the File merger reads "Embed filename in separators"
(#1826), and so on. The screenshots were taken on that branch. Merge this branch after it, not before.

## 2. Screenshots not retaken

Every NLP Suite GUI screenshot was retaken on the current code (the main menu is the new category browser), and
csv screenshots became tables. These were left as they are:

- **Other programs' windows**: Excel menus and dialogs (Excel smoothing, Enabling macros, Data Analysis), Gephi
  (Gephi network graphs, Date embedded in filename), QGIS (QGIS Shape files: QGIS 2.18 screenshots; the
  QuickMapServices steps need QGIS 3 ones), Google Earth Pro, OpenRefine (GIS_Geocoding), the Access export dialog,
  the Google Cloud console (GIS_Google API Key), the DBpedia website pages, Windows Explorer lists. They need a
  person at the keyboard of each program.
- **Java download install run**: Oracle JDK 14 installer screenshots; the text says Temurin 17.
- **Charts made in Excel**: CoreNLP date extractor `0004-06`, `0005-01`; Text readability `0004-00`. The chart
  types are still right; the styling is older.
- **Small dialogs** (Data reduction, Iconic language sliders, the warning and help popups): still accurate.
- **Topic modeling Mallet** `0002-09`, `0003-05`, Topic modeling `0007-00`, WordNet `0007-02`: MALLET and WordNet
  output files; MALLET is not installed here.
- **Universal dependencies**: 28 PNGs for paragraphs whose example could not be matched to the UD pages.
- PC-ACE table relations diagram `0001-00` (rotate or re-export); Sentence complexity (CLAS) `0002-00` (too wide).

## 3. Worth a look

- **SVO with spaCy** gives poor triplets on the sample texts (e.g., "room · feel · I"); the SVO TIPS now shows
  CoreNLP output. Worth an issue if it is not already known.
- **Web version**: the TIPS would work better as web pages, with links between them instead of file names. A later
  step; the PDFs stay, since the GUIs open them.

## 4. Code bugs found (filed, fixed on `spike/1.6.53-na`)

- #1832 Pre-processing menu drops File merger, splitters, converter, similarities and spelling tools
- #1823 Function words analysis counts `auxpass`, the parsers write `aux:pass`
- #1824 GIS: "View Google API key" always opens the Maps key
- #1825 File merger: positional arguments put `config_filename` in `writeRootDirectory`
- #1826 File merger: "Embed filename in separators" is never read
- #1827 Data visualization: Colormap greys out the search fields RUN requires
- #1828 Dictionary annotator: double underscore in output names
- #1829 DB SQL GUI: "SQL duplicates" template has no FROM
- #1830 Verb analysis: modal lists (two-word modals, 'll, "form", case)
- #1831 Gender annotator help still names the CoreNLP 3.5.2 models jar
