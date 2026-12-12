---
title: "Style analysis"
---

Stylometry is “the statistical analysis of literary style” (Holmes 1998, 111): counting the features of a text that its author chooses without thinking, such as the length of words and sentences, the richness of the vocabulary, the commonest little words, the shape of the syntax. What a text says can be imitated; how its author habitually says it is much harder to fake, and that is what stylometry measures. It has three main uses (Neal et al. 2017): **attribution** (who wrote this?), **verification** (did this author write it?) and **profiling** (what kind of person wrote it?).

# What counts as style

Stylometry has measured almost everything a text has:

- **Words**: their length, the words used only once (*hapax legomena*), the richness of the vocabulary (the ratio of different words to all words, or Yule's K), “vowel words” that begin with a vowel, and above all **function words**, the pronouns, articles, prepositions, conjunctions and auxiliaries that make up half of what we write (Holmes 1992, 1998; Pennebaker, Mehl and Niederhoffer 2003). See [Vocabulary richness (Yule)](<TIPS_NLP_Yule - Measures of vocabulary richness.pdf>) and [Stopwords](<TIPS_NLP_Stopwords.pdf>).
- **N-grams** of words and of characters (Kjell, Woods and Frieder 1994; Kestemont 2014). See [N-grams](<TIPS_NLP_Ngram (word & character).pdf>).
- **Syntax**: the share of each part of speech and dependency relation from a parser (Koppel and Schler 2003), sentence complexity (Feng, Banerjee and Choi 2012), clause types (Ashok, Feng and Choi 2013), the passive voice and verb tense (Argamon, Šarić and Stein 2003), nominalization as a way of hiding who acts. See [Sentence complexity](<TIPS_NLP_Sentence complexity.pdf>), [Clause analysis](<TIPS_NLP_Clause analysis.pdf>) and [Nominalization](<TIPS_NLP_Nominalization.pdf>).
- **Word lists**: how concrete or abstract the vocabulary is (Brysbaert, Warriner and Kuperman 2014), how iconic, how subjective. See [Concreteness of language](<TIPS_NLP_Language concreteness analysis.pdf>), [Iconic language](<TIPS_NLP_Iconic language.pdf>) and [Objectivity and subjectivity](<TIPS_NLP_Objectivity_subjectivity (via spaCy and TextBlob).pdf>).

Sophisticated methods, from neural networks to probabilistic grammars, have been tried on all of these. They do not reliably beat the simple ones: function words and n-grams perform nearly as well, at a fraction of the cost, and remain the benchmark new methods are measured against (Sarawgi, Gajulapalli and Choi 2011, 82; Kestemont 2014).

# What stylometry has found

**Who wrote it.** Mosteller and Wallace (1964) settled the authorship of the disputed *Federalist Papers* for Madison by counting words such as *upon* and *whilst*. The method has since been turned on the *Book of Mormon* (Holmes 1992; Jockers, Witten and Criddle 2008), on Julius Caesar (Kestemont et al. 2016), and on *The Cuckoo's Calling*, a 2013 detective novel by an unknown “Robert Galbraith,” whom function words and character n-grams showed to be J. K. Rowling (Juola 2015).

**Who the author is.** On large corpora (the British National Corpus, newsgroups, tens of thousands of blogs), men's writing used more noun specifiers (determiners, numbers, *of*), women's more pronouns, negations and auxiliary verbs, and everyone's writing grew more “male” with age (Koppel, Argamon and Shimoni 2002; Argamon et al. 2003; Schler et al. 2006; Argamon et al. 2007). Pennebaker's archive of some 70 million words points the same way, and further: function words “carry an array of psychological meanings” (Chung and Pennebaker 2007, 355). The rate of *I* rises with depression, as in the writing of poets who took their lives. These are differences of average between large groups, many of them binary by design; they do not tell you who wrote any one text.

**What makes writing good.** Successful novels use more nouns, prepositions and determiners, less successful ones more verbs and adverbs, and the successful ones have more complex and inverted sentences (Ashok, Feng and Choi 2013). Literary novels have more relative clauses and prepositional phrases than chick lit (Jautze et al. 2013). In poetry, the strongest mark of award-winning poems over amateur ones is concrete imagery (Kao and Jurafsky 2012). Corpus linguists reach style differently, by factor analysis of dozens of features at once: Biber (1988) found six dimensions of variation in English, such as informational against involved, and Egbert (2012) found three of them in nineteenth-century fiction.

# What rhetoric would say

For stylometry, style is “a set of measurable patterns which may be unique to an author” (Tweedie, Singh and Holmes 1996, 1), largely carried by a few hundred function words. That this works for attribution is remarkable, but it is a thin idea of style. In classical rhetoric, style (*elocutio*) was one of five canons, with invention, arrangement, memory and delivery, and for Vico (1996, 107) the most important, “to the extent that eloquence has taken its very name from it.” “It is not enough to know what to say, we must also know how to say it” (Aristotle, *Rhetoric* III.1): the choice and order of words, rhythm and sound, fitted to the occasion, and above all the tropes and figures, more than two hundred of them in the Renaissance, of which metaphor alone survived into the twentieth century (Franzosi 2017; Franzosi and Vicari 2018). Counting *the* and *of* tells you who wrote a text; it says little about how the text persuades.

# The Style analysis window

The **Style analysis** window gathers the measures that work on plain text. Tick one of three analyses.

**Complexity/readability analysis**, with **All**, **Sentence complexity** (Yngve and Frazier depth of each sentence's parse; see [Sentence complexity](<TIPS_NLP_Sentence complexity.pdf>)) or **Text readability** (Flesch, Gunning Fog and other grade-level formulas, via textstat; see [Text readability](<TIPS_NLP_Text readability.pdf>)). Readability formulas were made for ordinary English prose: use them to compare your documents, not to grade them.

**Vocabulary analysis**, with **All** or one of these:

- **Words**: **Vocabulary (unigrams): every word of each document**, or the same lemmatized by **Vocabulary (Stanza lemmatizer, many languages)**; the hapax legomena, as words only (**words that occur once**) or with numbers and symbols (**unigrams that occur once**); **Words with capital initial (proper nouns)**; **Word length**; **Vowel words**; **Sentence length**.
- **Richness and distribution**: **Vocabulary richness (word type/token ratio or Yule’s K)**; **Lexical diversity (TTR, MTLD, vocd-D)**, measures that, unlike the plain type/token ratio, do not fall as documents get longer; **Word frequency distribution (Zipf's law)**, how closely the corpus follows the rule that the second commonest word is half as frequent as the first; **TF-IDF (most distinctive words per document)**, the words frequent in one document and rare in the others.
- **Word lists**: **Abstract/concrete vocabulary**; **Objectivity/subjectivity (spaCy)**; **Vocabulary: unusual words (NLTK)**, words not in NLTK's English word list. These are often misspellings, but also names, words Stanza lemmatized wrongly, or words capitalized differently, so check the list before you count it.
- **Rhetoric**: **Punctuation as figures of pathos (? !)**, the questions and exclamations that appeal to emotion; and three **Repetition** finders, for the figures of repetition: words shared by the first K and last K sentences of a document; the last K words of a sentence repeated as the first K of the next (*anadiplosis*); and n-grams of K words repeated across sentences. The window asks for K.
- **Language detection**, the language of each document, by langdetect, langid and spaCy, as a two-letter ISO 639 code.

**Who wrote the text (Gender guesser)** opens the Gender Guesser website, where you paste a text and it guesses the author's gender from its function words, by the method of Argamon and Koppel. Treat its answer with the cautions above.

The window also opens, from **Open another tool**, the tools for the measures that need a parser: the **CoNLL table analyzer** for clauses, function words, nouns and verbs (see [Clause analysis](<TIPS_NLP_Clause analysis.pdf>), [Function words analysis](<TIPS_NLP_Function Words Analysis.pdf>), [Noun analysis](<TIPS_NLP_Noun analysis.pdf>), [Verb analysis](<TIPS_NLP_Verb analysis.pdf>)), **Nominalization**, **N-grams & co-occurrences**, **Corpus statistics**, **Corpus profiler**, **WordNet, VerbNet & FrameNet** and the **Spell checker**.

# What the window writes

Each analysis writes csv files, by document and for the corpus, with charts, to your output folder; **All** under Vocabulary analysis puts them together in a `style` subfolder. Most files list the words behind each count, so you can read what a number is made of.

# References

- Argamon, Shlomo, Moshe Koppel, Jonathan Fine and Anat Rachel Shimoni. 2003. “Gender, Genre, and Writing Style in Formal Written Texts.” *Text* 23 (3): 321–346.
- Argamon, Shlomo, Moshe Koppel, James W. Pennebaker and Jonathan Schler. 2007. “Mining the Blogosphere: Age, Gender and the Varieties of Self-Expression.” *First Monday* 12 (9).
- Argamon, Shlomo, Marin Šarić and Sterling S. Stein. 2003. “Style Mining of Electronic Messages for Multiple Authorship Discrimination: First Results.” In *Proceedings of the 9th ACM SIGKDD*, 475–480. New York: ACM Press.
- Aristotle. *Rhetoric*.
- Ashok, Vikas Ganjigunte, Song Feng and Yejin Choi. 2013. “Success with Style: Using Writing Style to Predict the Success of Novels.” In *Proceedings of EMNLP 2013*, 1753–1764.
- Biber, Douglas. 1988. *Variation Across Speech and Writing*. Cambridge: Cambridge University Press.
- Brysbaert, Marc, Amy Beth Warriner and Victor Kuperman. 2014. “Concreteness Ratings for 40 Thousand Generally Known English Word Lemmas.” *Behavior Research Methods* 46: 904–911.
- Chung, Cindy and James W. Pennebaker. 2007. “The Psychological Functions of Function Words.” In *Social Communication*, edited by Klaus Fiedler, 343–359. New York: Psychology Press.
- Egbert, Jesse. 2012. “Style in Nineteenth Century Fiction: A Multi-Dimensional Analysis.” *Scientific Study of Literature* 2 (2): 167–198.
- Feng, Song, Ritwik Banerjee and Yejin Choi. 2012. “Characterizing Stylistic Elements in Syntactic Structure.” In *Proceedings of EMNLP-CoNLL 2012*, 1522–1533.
- Franzosi, Roberto, ed. 2017. *Landmark Essays on Tropes and Figures*. New York: Routledge.
- Franzosi, Roberto and Stefania Vicari. 2018. “What's in a Text? Answers from Frame Analysis and Rhetoric for Measuring Meaning Systems and Argumentative Structures.” *Rhetorica* 36 (4): 393–429.
- Holmes, David I. 1992. “A Stylometric Analysis of Mormon Scripture and Related Texts.” *Journal of the Royal Statistical Society, Series A* 155 (1): 91–120.
- Holmes, David I. 1998. “The Evolution of Stylometry in Humanities Scholarship.” *Literary and Linguistic Computing* 13 (3): 111–117.
- Jautze, Kim, Corina Koolen, Andreas van Cranenburgh and Hayco de Jong. 2013. “From High Heels to Weed Attics: A Syntactic Investigation of Chick Lit and Literature.” In *Proceedings of the Second Workshop on Computational Linguistics for Literature*, 72–81.
- Jockers, Matthew L., Daniela M. Witten and Craig S. Criddle. 2008. “Reassessing Authorship of the *Book of Mormon* Using Delta and Nearest Shrunken Centroid Classification.” *Literary and Linguistic Computing* 23 (4): 465–491.
- Juola, Patrick. 2015. “The Rowling Case: A Proposed Standard Analytic Protocol for Authorship Questions.” *Digital Scholarship in the Humanities* 30 (1): 100–113.
- Kao, Justine and Dan Jurafsky. 2012. “A Computational Analysis of Style, Affect, and Imagery in Contemporary Poetry.” In *Workshop on Computational Linguistics for Literature*, 8–17.
- Kestemont, Mike. 2014. “Function Words in Authorship Attribution: From Black Magic to Theory?” In *Proceedings of the 3rd Workshop on Computational Linguistics for Literature*, 59–66.
- Kestemont, Mike, Justin Stover, Moshe Koppel, Folgert Karsdorp and Walter Daelemans. 2016. “Authenticating the Writings of Julius Caesar.” *Expert Systems with Applications* 63: 86–96.
- Kjell, Bradley, W. Addison Woods and Ophir Frieder. 1994. “Discrimination of Authorship Using Visualization.” *Information Processing and Management* 30 (1): 141–150.
- Koppel, Moshe, Shlomo Argamon and Anat Rachel Shimoni. 2002. “Automatically Categorizing Written Texts by Author Gender.” *Literary and Linguistic Computing* 17 (4): 401–412.
- Koppel, Moshe and Jonathan Schler. 2003. “Exploiting Stylistic Idiosyncrasies for Authorship Attribution.” In *Proceedings of the IJCAI'03 Workshop on Computational Approaches to Style Analysis and Synthesis*, 72–79.
- Mosteller, Frederick and David L. Wallace. 1964. *Inference and Disputed Authorship: The Federalist*. Reading, MA: Addison-Wesley.
- Neal, Tempestt, Kalaivani Sundararajan, Aneez Fatima, Yiming Yan, Yingfei Xiang and Damon Woodard. 2017. “Surveying Stylometry Techniques and Applications.” *ACM Computing Surveys* 50 (6): 86:1–86:36.
- Pennebaker, James W., Matthias R. Mehl and Kate G. Niederhoffer. 2003. “Psychological Aspects of Natural Language Use: Our Words, Our Selves.” *Annual Review of Psychology* 54: 547–577.
- Sarawgi, Ruchita, Kailash Gajulapalli and Yejin Choi. 2011. “Gender Attribution: Tracing Stylometric Evidence beyond Topic and Genre.” In *Proceedings of CoNLL 2011*, 78–86.
- Schler, Jonathan, Moshe Koppel, Shlomo Argamon and James W. Pennebaker. 2006. “Effects of Age and Gender on Blogging.” In *AAAI Spring Symposium: Computational Approaches to Analyzing Weblogs*, 199–205.
- Tweedie, Fiona J., Sameer Singh and David I. Holmes. 1996. “Neural Network Applications in Stylometry: The *Federalist Papers*.” *Computers and the Humanities* 30 (1): 1–10.
- Vico, Giambattista. 1996. *The Art of Rhetoric (Institutiones Oratoriae, 1711–1741)*. Translated by Giorgio A. Pinton and Arthur W. Shippee. Amsterdam: Rodopi.
