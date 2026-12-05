---
title: "Spelling checker"
---

# Spelling Checker

The NLP Suite includes a range of spelling checkers, in the Spelling checker GUI (tick Run spelling checker and choose in Select script): NLTK unusual words ([nltk.org/book/ch02.html](https://www.nltk.org/book/ch02.html)), autocorrect, pyspellchecker and TextBlob. The same GUI finds possible typos by edit distance (Levenshtein) and applies your corrections from a two-column csv file (Find & Replace string (via csv file)).

## Python NLTK unusual/misspelled words

The Python NLTK package (Natural Language Tool Kit) provides a function that compares the words in your corpus against a large body of benchmark work from the NLTK corpora; any difference is listed as either an unusual word or a misspelling.

## Python SpellChecker

The Python Pyspellchecker package provides a way to check a corpus for spelling errors. From the package website ([pypi.org/project/pyspellchecker](https://pypi.org/project/pyspellchecker/)) we read: “Pure Python Spell Checking based on Peter Norvig’s blog post on setting up a simple spell checking algorithm. It uses a Levenshtein Distance algorithm to find permutations within an edit distance of 2 from the original word. It then compares all permutations (insertions, deletions, replacements, and transpositions) to known words in a word frequency list. Those words that are found more often in the frequency list are more likely the correct results.”

In the NLP Suite, select Spell checker (via pyspellchecker) in the Spelling checker GUI.

