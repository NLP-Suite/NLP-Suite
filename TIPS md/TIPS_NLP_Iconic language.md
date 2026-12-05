---
title: "Iconic language"
---

# Iconic Language

## Definitions and sources

Word iconicity is defined as the **resemblance between form and meaning** (e.g., buzz, crash, moo, ouch), “whether the specific sounds used to form a word carry any cue about its meaning,” to put it with Waugh (1994: 55). Contrary to a long-held view that words in a language are arbitrary, recent research has shown that languages “exhibit a balance between iconicity and arbitrariness” (Winter et al. 2017: 21). “Iconicity is an important property of all languages,” write Perry et al., “a widespread property of language” (Perry et al. 2015: 1, 2). Perry et al., in their study of some 600 English and Spanish words found that interjections were rated highest in iconicity, followed by verbs and adjectives, with nouns lowest. With iconicity as typically related to a sensory domain (sight, sound, touch, taste and smell), auditory and tactile words tend to be more iconic than words denoting concepts related to taste, smell, and sight. Words that carry a concrete meaning, especially if related to the senses, are also more iconic than words with abstract meanings.

## _Harry Potter_ and iconic language

Maklakova et al. (2019) have shown how J. K. Rowling, in her _Harry Potter_ books, carefully chooses her words for their sound (even in chapter titles), in a masterful use of alliteration, onomatopoetic expressions, iconic vocabulary. Maklakova et al. conclude (2019: 777): “Rowling’s novels are distinguished by aesthetic excellence in her employment of the entire arsenal of phonetic stylistic devices of the English language.”

## Iconic language in the NLP Suite

The Winter et al. (2024) csv file of iconic English word ratings (iconicity_ratings.csv) is stored in the iconicityLib subdirectory of the lib subdirectory of the NLP Suite installation folder.

![](media/TIPS_NLP_Iconic_language/0002-00.png)

![](media/TIPS_NLP_Iconic_language/0002-01.png)

The file contains nearly 15,000 English words that have been rated by multiple users for their iconic value. Each rated word is listed under the column ‘word’, the rating under ‘rating’ (with values between 1, not iconic, and 7, very iconic), and the rating standard deviation under the column ‘rating_sd’. The standard deviation provides a measure of agreement over the rating of a word by the different raters. It is an important gauge of the reliability of the word’s rating.

![](media/TIPS_NLP_Iconic_language/0003-00.png)

The NLP Suite iconicity script provides a list in output of the most iconic words found in an input corpus. How do you define “most iconic words?” Probably **words with ratings > 5 and with raters’ agreement of standard deviation < 2.**

Users can enter the preferred minimum rating and maximum standard deviation values using a sliding scale.

![](media/TIPS_NLP_Iconic_language/0003-03.png)

![](media/TIPS_NLP_Iconic_language/0003-04.png)

## References

- Maklakova, Natalia, Leona Grigoryeva, Elena Besedina, Ivan Maklakov. 2019. “Stylistic analysis of the phonetic texture of J. K. Rowling’s novels.” _Revista de Ciencias Humanas y Sociales_. Vol. 35, no. 22, pp. 777-790.

- Perry, Lynn K., Marcus Perlman, Gary Lupyan. 2015. “Iconicity in English and Spanish and Its Relation to Lexical Category and Age of Acquisition.” _PLoS ONE_, 10(9): e0137147. doi:10.1371/journal.pone.0137147

- Waugh, Linda R. 1994. “Degrees of iconicity in the lexicon.” _Journal of Pragmatics_, Vol. 22, pp. 55-70.

- Winter, B., Lupyan, G., Perry, L.K., Dingemanse, M., and Perlman, M. 2024. “Iconicity ratings for 14,000+ English words.” _Behavior Research Methods_, Vol. 56, pp. 1640–1655. [doi.org/10.3758/s13428-023-02112-6](https://doi.org/10.3758/s13428-023-02112-6)

- Winter, B., Perlman, M., Perry, L., and Lupyan, G. 2017, “Which words are most iconic? Iconicity in English sensory words”, _Interaction Studies_, vol. 18, no. 3, pp. 433–454. [doi.org/10.1075/is.18.3.07win](https://doi.org/10.1075/is.18.3.07win)
