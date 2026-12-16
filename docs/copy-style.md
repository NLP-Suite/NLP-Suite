# Copy style

How the words in the NLP Suite's windows are written (1.6.58). The tool list of the menu
(`NLP_menu_tools_util.TOOL_NAMES`) already follows it; a window follows it when it is converted to the new look.
`tests/test_copy_style.py` checks the rules a program can check.

## Case

- **Window titles** (`GUI_label`, after "Graphical User Interface (GUI) for") are in Title Case and name the
  tool: "File Matcher", "Gender Annotator: First Names and Pronouns". No "via", no article in front.
- **Everything else** is in sentence case: row labels, buttons, ticks, menu entries, headings inside a window,
  placeholders, Run's reasons and the help. "Open another tool", "Select csv file", "Word frequency
  distribution (Zipf's law)".
- Names keep their owners' spelling: CoNLL, CoreNLP, WordNet, VerbNet, FrameNet, Word2Vec, BERT, BERTopic,
  MALLET, Gensim, spaCy, Stanza, DBpedia, YAGO, Google Earth Pro, PC-ACE. Acronyms stay in capitals (NER, SVO,
  SRL, WSD, WSI, POS, NLP).
- **No capitals for emphasis.** Input and output too are in sentence case (1.6.60): "Select input files directory", "Setup input/output configuration". They stay in capitals where code reads them (the I/O display string "INPUT DIR: …", a TIPS pdf's file name) and in the small grey labels of the paths in the I/O row, which are field labels, not copy: INPUT FILE, INPUT DIR, OUTPUT DIR (1.6.61, Cora). Buttons, help, messages and reminders that name them use sentence case.

## Words

- **One name per tool**, the one the menu's tool list gives, in every "Open another tool" menu, hub and help
  text: "N-grams & co-occurrences", "Corpus profiler", "Word clouds", "Semantic role labeling (SRL)". An entry of
  "Open another tool" is the tool's name alone: the menu's own label says it opens a tool, so no "(Open GUI)".
- American spelling: labeling, modeling, analyze, color.
- Dialog titles and messages in sentence case, no words in capitals for emphasis; a message quotes an option by its label exactly as the window shows it ('Map locations', 'NOUN').
- File types in lower case: csv, txt, docx, pdf, rtf, kml, png ("a csv file", "Select input csv file"). Markup languages keep their capitals: HTML, JSON, XML ("an HTML file", "annotate in HTML"); an extension is written as it is typed (.html).
- "&" inside a tool's name ("N-grams & co-occurrences") and in short menu entries; "and" in sentences.
- An ellipsis (…) ends a button only when it opens a dialog that asks for more ("Make new Social Security
  files…").
- A menu entry is a noun phrase or a short instruction, without a verb that every entry would share ("Compute
  …", "Run …").
- Run's reason is a short instruction without a full stop: "Choose an option", "Select the TOC file".

## Punctuation

- No full stop after a label, button, tick or menu entry. Help text is sentences, with full stops.
- "e.g.," and "i.e.," with their commas; ranges with an en dash only in help text.
- Straight quotes in code strings (Tk shows them as typed).
