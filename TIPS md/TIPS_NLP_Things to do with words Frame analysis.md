---
title: "Frame analysis"
---

# Frames: What a text makes salient

To frame, in Robert Entman’s (1993: 52) much-cited definition, is “to select some aspects of a perceived reality and make them more salient in a communicating text, in such a way as to promote a particular problem definition, causal interpretation, moral evaluation, and/or treatment recommendation for the item described.” The same strike can be told as workers defending their wages or as a union holding the public hostage; the same protest as a fight for rights or as a threat to public order. The facts may be the same; the frame decides which facts come first, which are left out, who is to blame and what should be done.

The idea goes back to Erving Goffman’s _Frame Analysis_ (1974), where frames are the “schemata of interpretation” that let people make sense of what happens around them (“what is it that’s going on here?”). It travelled from there into the study of the media (Gitlin 1980; Gamson and Modigliani 1989), of social movements, where activists build frames to mobilize supporters (Snow et al. 1986; Benford and Snow 2000), and of public opinion, where the way a choice is framed changes the answer people give (Tversky and Kahneman 1981; Chong and Druckman 2007).

## Frame analysis: Both qualitative and quantitative

Frame analysis sits between the approaches of the Things to do with words TIPS. Like **discourse analysis**, it reads texts closely and pays attention to what is said and what is not said, to metaphors, catchphrases, examples and images. Like **content analysis**, it can turn that reading into numbers: once the frames are defined, coders (or computers) can count how often each frame appears, in which sources, and how its weight changes over time.

Gamson and Modigliani (1989) describe a frame as a “package” held together by a central organizing idea and signalled by **framing devices**: metaphors, exemplars, catchphrases, depictions and visual images; and by **reasoning devices**: the causes, consequences and moral principles the package appeals to. Entman’s four functions give a coding scheme of their own. For each text (or paragraph), ask:

1. **Problem definition**: what is the issue, and what is it about?
2. **Causal interpretation**: who or what is responsible?
3. **Moral evaluation**: who is good, who is bad, who is a victim?
4. **Treatment recommendation**: what should be done, and by whom?

The answers to these questions, coded across many texts, show which frames dominate a debate and which ones compete with them.

## Finding frames: Deductive and inductive approaches

**Deductive** frame analysis starts from a list of frames defined in advance, from theory or from earlier studies (e.g., the generic news frames of conflict, human interest, economic consequences, morality and responsibility; Semetko and Valkenburg 2000), and looks for the words and phrases that signal each frame. **Inductive** frame analysis starts from the texts and lets the frames emerge from them, first by close reading of a sample, more and more often today by computational methods that group words that occur together (DiMaggio, Nag and Blei 2013).

Either way, a frame is never a single word. It is a pattern: a cluster of words, actors and actions that keep appearing together, and the evaluation that goes with them.

## Frame analysis in the NLP Suite

There is no single “frame analysis” button in the NLP Suite. But several of its tools capture parts of what makes up a frame, and used together they go a long way.

- **Topic modeling** (Gensim or MALLET) finds clusters of words that occur together across a corpus. Topics are not frames, but they are often the best place to start an inductive search for them: read the documents that weigh most on each topic and ask what problem, cause, evaluation and remedy they share. See [Topic modeling](<TIPS_NLP_Topic modeling.pdf>).
- **N-grams and co-occurrences** show the catchphrases that recur (n-grams) and the words that appear near a key term (co-occurrences); the **N-grams VIEWER** follows them over time, when the date is part of the file name. See [N-grams (words and characters)](<TIPS_NLP_Ngram (word & character).pdf>) and [N-gram and co-occurrence viewer](<TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf>).
- **Word embeddings** (Word2Vec, BERT) show which words a corpus uses in similar contexts, e.g., whether “strikers” sits closer to “workers” or to “thugs.” See [Word2Vec](<TIPS_NLP_Word2Vec.pdf>) and [Word embeddings with BERT](<TIPS_NLP_BERT word embeddings.pdf>).
- **SVO extraction** answers Entman’s causal question directly: who does what to whom. The Subjects of negative actions are the ones a text holds responsible. See [Subject-verb-object (SVO) extraction](<TIPS_NLP_SVO extraction and visualization.pdf>).
- **Sentiment analysis** gives the moral evaluation a first, rough measure: positive or negative language around an actor or an issue. See [Sentiment analysis](<TIPS_NLP_Sentiment analysis.pdf>).
- **Dictionary annotator** highlights, in an html copy of each text, the words of a csv list you supply (for instance, the words that signal a frame), so that you can read every passage that uses them. See [Dictionary annotator](<TIPS_NLP_Annotator dictionary.pdf>).

A typical workflow combines the two approaches. Run topic modeling and n-grams to find candidate frames inductively; read the documents behind them; write a dictionary of the words that signal each frame; annotate the corpus with it to check the dictionary against the texts; then count each frame by source and by time.

## References

Benford, Robert D. and David A. Snow. 2000. “Framing Processes and Social Movements: An Overview and Assessment.” _Annual Review of Sociology_, Vol. 26, pp. 611–639.

Chong, Dennis and James N. Druckman. 2007. “Framing Theory.” _Annual Review of Political Science_, Vol. 10, pp. 103–126.

DiMaggio, Paul, Manish Nag and David Blei. 2013. “Exploiting Affinities between Topic Modeling and the Sociological Perspective on Culture: Application to Newspaper Coverage of U.S. Government Arts Funding.” _Poetics_, Vol. 41, No. 6, pp. 570–606.

Entman, Robert M. 1993. “Framing: Toward Clarification of a Fractured Paradigm.” _Journal of Communication_, Vol. 43, No. 4, pp. 51–58.

Gamson, William A. and Andre Modigliani. 1989. “Media Discourse and Public Opinion on Nuclear Power: A Constructionist Approach.” _American Journal of Sociology_, Vol. 95, No. 1, pp. 1–37.

Gitlin, Todd. 1980. _The Whole World Is Watching: Mass Media in the Making and Unmaking of the New Left_. Berkeley: University of California Press.

Goffman, Erving. 1974. _Frame Analysis: An Essay on the Organization of Experience_. New York: Harper & Row.

Semetko, Holli A. and Patti M. Valkenburg. 2000. “Framing European Politics: A Content Analysis of Press and Television News.” _Journal of Communication_, Vol. 50, No. 2, pp. 93–109.

Snow, David A., E. Burke Rochford, Steven K. Worden and Robert D. Benford. 1986. “Frame Alignment Processes, Micromobilization, and Movement Participation.” _American Sociological Review_, Vol. 51, No. 4, pp. 464–481.

Tversky, Amos and Daniel Kahneman. 1981. “The Framing of Decisions and the Psychology of Choice.” _Science_, Vol. 211, No. 4481, pp. 453–458.
