# TIPS refresh: what to review and decide

The 174 TIPS were checked against the current code and rebuilt (`docs/tips-refresh`, three review rounds). This is
what is left for a person: decisions, facts only the author has, screenshots to retake, and code bugs (filed). Delete
an item once it is settled.

## 1. Decide first: credentials in published TIPS

- [ ] **PC-ACE - Export ACCESS tables to Excel**, `0005-02.png`: the PC-ACE `utility:Security` table, with eight
  people's user names, passwords and user levels. It has been in the public repo and the release zips for years:
  blur the password column (or drop the image), and ask the people listed to change those passwords. The two
  *database* passwords in the text (`pcacenarrativedataba`, `pcaceuserlogbackend`) are there on purpose, so users can
  open the bundled database; keep or drop them.
- [ ] **GIS_Google API Key**, `0008-01.png`: shows a Google API key starting `AIzaSyD-`; the p11–12 screenshots show a
  Gmail address. Revoke the key in Google Cloud if it is still live, then blur both.

## 2. Content cuts to confirm

The review deleted these because the feature is gone from the code. Restore anything that should stay.

- [ ] **Statistical tools**: the old n-gram search sections (from "Input" to the end), replaced by a short
  "Input and output" section.
- [ ] **Style analysis**: the "Short words" section (only an unused `pydict` entry remains in `sentence_analysis_main.py`).
- [ ] **NLP searches**: the KWIC section (the tool survives only as commented-out code).
- [ ] **NLP Suite Package description**: the three old menu-category screenshots and their captions.
- [ ] **Setup external software**: the dropdown screenshot that listed SENNA (`0001-08.png`).
- [ ] **Python download install run**: the manual `nltk.download('stopwords')` steps (the Suite downloads NLTK data itself).

## 3. Decisions on content

- [ ] **N-grams VIEWER**: the 1.6.52 CHANGELOG says it works again, but `NGrams_CoOccurrences_main.py:1163-1169` still
  hides its checkbox. The TIPS follow the code ("hidden until it works again"). Unhide it, or fix the CHANGELOG.
- [ ] **Things to do with words Frame analysis**: has placeholder text only. Write it, or take it off the menu.
- [ ] **Spelling checker**: the Java spelling checker, CoreNLP tokenizer, custom dictionary and its input/output
  sections are kept, marked "no longer available, for reference". Delete them?
- [ ] **NLP Suite Package description**: the "Work ahead" list (rewrite or delete), and the gallery of 22 pre-2021
  GUI screenshots under "Specialized GUIs" (retake or delete).
- [ ] **PC-ACE Access DB Analyzer**: Fig. 2 shows the welcome screen, which no longer exists. Drop it and renumber
  Figs. 3–15, or retake it.
- [ ] **Universal dependencies**: 11 lead-ins point to example diagrams that were never captured from
  universaldependencies.org. Re-capture, or rewrite the lead-ins.
- [ ] **YAGO (schema.org) ontology classes**: the class depths could not all be recovered from the old pdf. Regenerate
  the list from schema.org (the current page differs from the 16 Aug 2020 snapshot the TIPS used)?
- [ ] **Objectivity/subjectivity**: the csv screenshot `0003-01.png` is unreadable. Crop it or replace it with a table.

## 4. Facts only the author has

- [ ] **PC-ACE Access DB Analyzer**: "over 5,0000 newspapers" was changed to 5,000. Is it 5,000 or 50,000, and
  newspapers or articles? The period is 1875–1930 on p. 4 but 1875–1935 in 13 captions: which?
- [ ] **QGIS Feature map**: what the yellow and black counties mean.
- [ ] **Nominalization**: the Biber page is cited as 61ff; check 60ff against the book.
- [ ] **References to supply**: Franzosi 2014 (Narrative analysis), Mortensen 2008 (Rhetorical analysis Arguments),
  Argamon et al. 2003b and 2007 (Function Words Analysis).
- [ ] **POSTAG**: the Brown Corpus manual link was dead (ICAME addresses timed out); the sentence was removed. Add a
  working link if there is one.

## 5. Screenshots to retake

The text now describes the current GUI; where a screenshot would mislead, the text says it shows an earlier version.

- Annotator (GUI); Annotator DBpedia; Annotator dictionary `0003-01`
- BERT Sentiment Analysis `0002-00`, `0002-02`
- Charts: Bubble `0002-00`, `0002-03`; Colormap `0001-06`, `0002-02`, `0004-03`; Multiple bar charts `0002-00`;
  Sankey `0003-01`; Sunburst `0003-00`; Time mapper `0002-00`; Treemap `0001-05`
- Data reduction SVD `0003-02` (too small to read)
- File handling `0004-02`; File manager `0001-02`; File splitter `0002-00`
- Gephi `0013-01`
- GIS `0001-10` (folium default); GIS distances `0001-06`; GIS_Geocoding Nominatim `0001-07`; GIS_Google Earth Pro
- Java download install run (Oracle JDK 14 screenshots; the text now says Temurin 17)
- Language concreteness `0003-02`
- NLP Suite General tools `0001-05`, `0003-00`, `0003-03`
- NLP Suite Package description `0004-08`, `0024-06`, `0025-00`, `0025-02`, `0026-00`, `0028-06`
- NLP Suite Tools of linguistic analysis `0001-05`, `0002-03`, `0002-06`, `0003-02`
- Objectivity/subjectivity `0002-00`
- PC-ACE Access DB Analyzer Figs. 3–4; PC-ACE table relations diagram `0001-00` (rotate or re-export)
- Python download install run `0007-00`
- QGIS Change pin or map colors `0001-02` (crop); QGIS Shape files (QGIS 2.18 screenshots; the QuickMapServices
  steps need QGIS 3 ones)
- Sentence complexity measures (CLAS) `0002-00` (too wide)
- Setup external software `0001-06`; Setup INPUT-OUTPUT options `0002-00`, `0004-06`, `0004-08`
- Stanford CoreNLP date extractor (GUI and csv output)
- Style analysis (CoNLL table analyzer, p. 6)
- SVO extraction and visualization `0002-00`, `0004-06`, `0004-08`, `0008-00` (Objects now green)
- Text readability `0002-11`, `0004-00`
- The world of emotions and sentiments `0001-04`, `0002-07`
- Things to do with words NLP approach `0004-04`, `0005-02`, `0006-00`, `0006-01`, `0007-01`, `0007-07`, `0008-00`
- Topic modeling Mallet `0003-05`
- Word similarity `0001-05`

## 6. Code bugs found (filed)

The TIPS describe what the code does today; update them when each fix lands.

- #1832 Pre-processing menu drops File merger, splitters, converter, similarities and spelling tools
- #1823 Function words analysis counts `auxpass`, the parsers write `aux:pass`
- #1824 GIS: "View Google API key" always opens the Maps key
- #1825 File merger: positional arguments put `config_filename` in `writeRootDirectory`
- #1826 File merger: "Embed filename in separators" is never read
- #1827 Data visualization: Colormap greys out the search fields RUN requires
- #1828 Dictionary annotator: double underscore in output names (the Annotator TIPS shows it)
- #1829 DB SQL GUI: "SQL duplicates" template has no FROM
- #1830 Verb analysis: modal lists (two-word modals, 'll, "form", case)
- #1831 Gender annotator help still names the CoreNLP 3.5.2 models jar
