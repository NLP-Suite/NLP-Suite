---
title: "Corpus profiler"
---

The Corpus profiler is the first look at a new corpus. It runs a set of analyses with their default settings, from word counts to topics, sentiment and maps, and gathers the results in one HTML report. Each analysis has its own window, with more options; the profiler is for seeing what is there before you choose where to dig.

# Running it

Open **Corpus profiler: a sweeping view of what's in your corpus** from the menu, select a folder of txt files (or a single file) in the input/output row, and click **Run**. Every group is ticked, and each group's menu is set to **All**. Untick a group, or pick one analysis from its menu, to run less.

| Group | What it runs by default |
|---|---|
| **How big / how varied?** | Sentences, words and syllables; n-grams; sentence length; vocabulary richness (TTR, Yule's K); lexical diversity (MTLD, vocd-D); word frequency (Zipf's law); TF-IDF; unusual words; abstract and concrete words; iconic words; capital-initial words; people, organizations and locations (NER) |
| **Who said what, and when?** | Gender of the characters, quoted dialogue and who speaks it, dates normalized (Stanford CoreNLP only) |
| **Where does it all happen?** | The places the texts name, geocoded and drawn as a map, and the symbolic places (house, field, forest) |
| **Grammar & structure** | Parts of speech: nouns, verbs, adjectives, adverbs, pronouns, and the noun-to-verb ratio |
| **What do the words mean?** | Nouns and verbs grouped by WordNet class; word embeddings of the 200 most frequent words, as a map |
| **What is it about?** | Topic modeling (Gensim LDA, 10 topics) |
| **Who did what to whom?** | Subject-verb-object triplets and semantic role labeling |
| **How does it feel?** | Sentiment (Stanza) |
| **Zooming in on characters** | Each character's emotions across the story, and where each character goes |

Menu entries that end in “(opens …)” do not run in the profile: they open the window of that tool, for the analyses that need choices you have to make (a geocoder and its key, coreference, a different sentiment model).

Some of it depends on what is installed. **Who said what, and when?** needs Stanford CoreNLP and Java, and is skipped without them; semantic role labeling needs its own environment, and is skipped if it is not installed. The report says what was skipped and why. The map geocodes only the 40 places mentioned most often, so a large corpus cannot stall the run.

# What it writes

Everything goes into one folder in the output directory, `corpus_profile_` followed by the name of the input folder, with a subfolder for each analysis. Only the report opens: `NLP_corpus_profile.html`, with a section per group, its charts, and a link to every csv and chart file. `NLP_corpus_profile_summary.html` reads the same results as a short paper: a few paragraphs on the corpus, with the numbers in the text.

Read the report as a list of leads, not findings. Ten LDA topics from 20 documents are a guess (topic models need hundreds of documents; see [Topic modeling](<TIPS_NLP_Topic modeling.pdf>)), and the entity and sentence counts come from a parser that makes mistakes. Check a sample against the texts before you build an argument on any of them.

# Time

The counts, vocabulary and parts of speech take minutes. Stanford CoreNLP, semantic role labeling and coreference take much longer: hours, on a corpus of a few hundred documents. Semantic role labeling runs in a separate process and shows no progress while it works, so a window that seems frozen is not a crash.

A run that stops halfway (a crash, a closed laptop) is not lost. Run the profiler again on the same folder: it finds the folder from the last run and asks **Reuse existing results?** **Yes** keeps the CoreNLP and part-of-speech results already there and goes on from them; **No** deletes the folder and starts again.

**Rebuild the report & summary from an existing profile in the output directory (runs no analysis)** writes the two HTML files again from the tables already in the folder, in seconds. Use it after a change to a chart or to the wording of the summary, when the analyses themselves do not need to run again.

# Then what

Each analysis has a window of its own that does more with it: **Statistics: sentences, words, lines** for the counts with text options (see [Corpus statistics](<TIPS_NLP_Statistical tools.pdf>)), **Sentence analysis (all options)** for sentence length and complexity, **Topic modeling**, **Subject-verb-object (SVO) extraction & visualization**, **Sentiments & emotions (all options)** and **Geographic maps from texts**. The measures in the report are explained in [TF-IDF, lexical diversity and word frequency](<TIPS_NLP_Corpus text analysis tools.pdf>) and [Statistical measures](<TIPS_NLP_Statistical measures.pdf>).
