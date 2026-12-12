---
title: "Character emotion arcs"
---

Kurt Vonnegut drew stories as curves, a character's fortunes rising and falling over the plot (“Man in Hole”, “Cinderella”), and Reagan et al. (2016) found six such shapes in the sentiment of 1,327 Project Gutenberg books, a method Jockers's Syuzhet package (2015) had made common in the digital humanities. Character emotion arcs ask the question per character: whose story rises, whose falls, who is surrounded by fear while another is surrounded by joy, and where the arcs cross.

# Running it

- In **Sentiment analysis**, tick **Do sentiments fluctuate across actors and/or locations? (Character Emotion Arcs, by NER values)**.
- The **Corpus profiler** runs it in **Zooming in on characters**. There it is much faster: it uses the NER table the profile has already made, where the Sentiment analysis window parses the corpus again (about an hour and a half for the seven Harry Potter novels).

English only: the names come from an English NER model and the emotions from an English word list. With another language set in the setup, it says so and stops.

# What it does

1. Stanza's named-entity recognizer finds the PERSON names in every sentence. A sentence that names two characters counts for both; a sentence that names none goes to **\_NARRATOR/UNATTRIBUTED\_**.
2. Each sentence is scored on the eight emotions of the NRC lexicon (Mohammad and Turney 2013): anger, anticipation, disgust, fear, joy, sadness, surprise and trust. The scores are shares: they add up to 1 across the eight, so a rise in one is a fall in the others.
3. Each character's sentences are put in order and smoothed with a rolling mean over 5 sentences (or one two-hundredth of the character's appearances, if that is more). A character with more than 400 appearances is drawn instead as the means of 120 stretches with equal numbers of sentences.

Names are merged across the corpus: titles (Mr., Professor) are set aside, and a name whose words are all in a fuller name already seen is folded into it, so “Harry”, “Harry Potter” and “Mr. Potter” become one character, and so, less happily, do “Anna” and “Anna Maria”. A name that could belong to two characters is left on its own. Check the **Character** column of the csv file to see who was merged with whom.

Charts are drawn for the five characters named in the most sentences, among those named in at least five; the narrator/unattributed rows are left out of the ranking. These thresholds cannot be changed in the window.

# What it writes

In a `character_emotion_arcs` folder in the output directory:

| File | What it holds |
|---|---|
| `character_emotion_arcs…csv` | A row per document, sentence and character, with the sentence and its eight scores: the data behind every chart, and the file to open when a chart surprises you |
| `character_emotion_summary_….csv` | A row per character: sentences, average score on each emotion, dominant emotion |
| `emotion_arc_<Character>.png` | A character's arcs, one small panel per emotion, all on the same scale |
| `dominant_emotion_timeline_<Character>.png` | A ribbon of the strongest emotion at each point: the same data read as a sequence of moods |
| `character_comparison_<emotion>.png` | Joy, anger, fear and sadness for all the leading characters on one chart, on the corpus's sentence axis so the arcs line up; its `…_by_own_appearances` twin puts each on its own appearances, to compare shapes |
| `emotion_arcs_<corpus>.html` | The arcs to explore in a browser (no internet needed): choose a character and an emotion, which comes to the front with the other seven in grey; point at the chart to read all eight values there |

The png files are the ones for a paper, the HTML file the one to explore. Eight emotions over thousands of appearances (Hermione has about 5,000) cross each other into a band of color on one pair of axes, which is why the png draws one panel per emotion and the HTML file draws 120 means.

# Reading the arcs

- **The horizontal axis is the character's own sentences**, the first, second, third in which they are named: not time, and not the position in the text. A character absent for fifty pages leaves no gap. The comparison charts are the exception.
- **The emotion belongs to the sentence, not to the character.** A calm character in a frightening room scores fear; the character causing the fear scores it too. The arc measures the emotional weather around a character, not the character's feelings.
- **Read the shape, not the height.** Across the seven Harry Potter books, Harry, Ron and Hermione rank the eight emotions in the same order and their averages differ in the third decimal: that is the books' vocabulary, not three personalities. Compare how arcs move, and characters at the same moment.
- **Single sentences spike.** A sentence with one emotion word gives that emotion all of its score. Read the smoothed lines and the averages.
- **The lexicon counts words.** It does not see negation (“not afraid” is fear), irony or figures of speech.
- **Only names count.** A character called “the old woman” or “he” throughout is invisible; coreference resolution would be needed (see [Coreference resolution](<TIPS_NLP_Coreference resolution.pdf>)).
- **Several files are read one after another**, in Document ID order. If they are separate stories rather than chapters, run one at a time, or the arc strings several stories together.

The charts show where to look; the text shows why. Find where one character's joy overtakes another's, open the csv file at those sentences, and read what happens there. Compare a character's arc with the sentiment of the whole story (see [Sentiment analysis](<TIPS_NLP_Sentiment analysis.pdf>)): a character who diverges from the story is often the point.

# References

- Jockers, Matthew L. 2015. *Syuzhet: Extract Sentiment and Plot Arcs from Text*. R package. https://github.com/mjockers/syuzhet.
- Mohammad, Saif M. and Peter D. Turney. 2013. “Crowdsourcing a Word-Emotion Association Lexicon.” *Computational Intelligence* 29 (3): 436–465.
- Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes.” *EPJ Data Science* 5: 31.
- Vonnegut, Kurt. 1981. *Palm Sunday: An Autobiographical Collage*. New York: Delacorte Press.
