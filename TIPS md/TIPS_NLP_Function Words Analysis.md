---
title: "Function words analysis"
---

# Function Words and Content Words

_Function words & stop words (vs. content words)_

**Function words**, also known as **“junk” words** or **stop words**, comprise the set of words represented by _pronouns_ (e.g., I, you, we, mine), _articles_ (e.g., a, the), _conjunctions_ (e.g., and, or), _prepositions_ (e.g., after, in, to, on, with), and auxiliary verbs (e.g., can, would). According to Pennebaker: “In the English language there are fewer than 200 commonly used particles [function words], yet they account for over half of the words we use.” (Pennebaker et al. 2003: 570; “fewer than 400… function words” in Chung and Pennebaker 2007: 347).

**Content words**, on the other hand, are represented by nouns, verbs, and adjectives. Content words in English include over 100,000 words, compared to 200 or 400 function words.

Pennebaker recommends focusing one’s attention on function words rather than content words in analyzing text. These words can tell us a great deal about a speaker’s/writer’s style, about gender differences in style, and about the psychological state of speakers/writers. Kestemont (2014: 60) also recommends moving “away from a language’s low-frequency features to a language’s high-frequency features, which often tend to be function words.”

Stanford CoreNLP tags function words with the Penn treebank tags ([ling.upenn.edu/…/penn\_treebank\_pos.html](https://www.ling.upenn.edu/courses/Fall_2003/ling001/penn_treebank_pos.html)):

- Pronouns (POStag = PRP, PRP\$, WP, WP\$)
- Prepositions (POStag = IN)
- Articles (POStag = DT)
- Conjunctions (POStag = CC, IN)
- Auxiliary verbs (DEPREL = aux, aux:pass; auxpass in tables made by older parsers)

## _Pronouns_

Pronouns can be personal pronouns (PRP), possessive pronouns (PRP\$), Wh-pronouns (WP) and Wh-possessive pronouns (WP\$)

**_PRP_ Personal pronoun**

I, you, she, he, it, we, they (as subjects of the sentence)

me, you, her, him, it, us, them (as objects of the sentence)

**_PRP\$ Possessive pronoun_**

my, your, his, her, its, our, their (the independent forms mine, yours, hers, ours and theirs are tagged PRP and counted with the personal pronouns)

**_WP_ Wh-pronoun**

what, who, whom, whoever

**_WP\$_ Possessive Wh-pronoun**

whose

**_WDT_** Wh-determiner, not a WP Wh-pronoun for CoreNLP, and not counted among the pronouns

which

## _Argamon’s work_

Argamon, working with different groups, has produced impressive evidence on gendered writing style using different types of big data: a large subset of the British National Corpus (BNC) covering a range of different genres (Koppel et al. 2002; Argamon et al. 2003a), a large database of electronic messages of newsgroups postings on different topics (Argamon et al. 2003b), tens of thousands of blogs (Schler et al. 2006; Argamon et al. 2007). The findings are very consistent across methods and data. Male style is characterized by a more frequent use of noun specifiers (determiners – a, the, that, these – numbers – one, two, more, some – modifiers, preposition of, and pronoun its), while female style uses more negations, pronouns – I, you, she, her, their, myself, yourself, herself – prepositions for and with, and conjunction and, auxiliary verbs, and quotations, thus introducing other people’s voices. As for bloggers, “male and female bloggers blog about different thing and use different blogging styles.” (Schler et al. 2006) Male bloggers talk more about politics, technology, and business than female bloggers, who tend to discuss their personal lives, using a more personal writing style, home, religion, romance, fun. Regardless of gender, however, writing style grows increasingly “male” with age.

## _Pennebaker’s work_

Pennebaker’s work shows how function words are associated to style and how these vary across age and gender. “The ways people use function words reflects their linguistic style” (Chung and Pennebaker 2007: 347). Using a data archive of some 100,000 text files of different kinds of writing of some 80,000 people and for nearly 70 million words, Pennebaker shows that **males’ writing** contains higher rates of articles and nouns, particularly concrete nouns, while **females** use more verbs (especially auxiliary verbs) and first person singular pronouns (Chung and Pennebaker 2007: 353-354). **Age** also affects style, older people displaying greater cognitive complexity and, “interestingly,” using “more future tense and less past tense the older they get” (Chung and Pennebaker 2007: 354). But Pennebaker extends the analysis of function words beyond demographics, arguing that **function words “carry an array of psychological meanings”** (Chung and Pennebaker 2007: 355; See also Pennebaker and King 1999) and where “pronouns are among the most revealing” since they “may provide insight into people’s level of social integration as well as self-focus.” (Pennebaker et al. 2003: 570, 569) Depressed people use more “I” references than non-depressed people. “Too much attention to the self [through the use of “I”] is associated with highly negative emotional states such as depression,” as shown even by the writing of suicidal poets (Chung and Pennebaker 2007: 352, 351) Yarkoni (2010), on the basis of a small sample of 694 blogs and the LIWC software, also shows the high correlation between personality and language use, choice of words clearly associated to the Big Five factors of personality: neuroticism, extraversion, openness, agreeableness, and conscientiousness.

**Do your documents show a differential use of function words?**

**Does the use of function words vary along a text, if you plot function words by sentence index?**

For more information on tag values, see the TIPS files on Part of Speech Tags (POSTAG) and Dependency Relations (DEPREL).

## _References_

- Argamon, Shlomo, Moshe Koppel, Jonathan Fine, and Anat Rachel Shimoni. 2003a. “Gender, Genre, and Writing Style in Formal Written Texts,” _Text_, Vol. 23, No. 3, pp. 321–346.

- Chung, Cindy and James Pennebaker. 2007. “The Psychological Functions of Function Words.” In: pp. 343-359, Klaus Fiedler (Ed.), _Social Communication_, New York: Psychology Press.

- Kestemont, Mike. 2014. “Function Words in Authorship Attribution. From Black Magic to Theory?” Proceedings of the 3rd Workshop on Computational Linguistics for Literature (CLfL) @ EACL 2014, pp. 59–66, Gothenburg, Sweden, April 27, 2014.

- Koppel, Moshe, Shlomo Argamon, and Anat Rachel Shimoni. 2002. “Automatically Categorizing Written Texts by Author Gender.” _Literary and Linguistic Computing_, Vol. 17, No. 4, pp. 401–412.

- Newman, Matthew L, James W. Pennebaker, Diane S. Berry, and Jane M. Richards. 2003. “Lying Words: Predicting Deception from Linguistic Styles.” _Personality and Social Psychology Bulletin_, Vol. 29 No. 5, pp. 665-675.

- Pennebaker, James W. and Laura A. King. 1999. “Linguistic Styles: Language Use as an Individual Difference,” _Journal of Personality and Social Psychology_, Vol. 77, No.6, pp. 1296-1312.

- Pennebaker, James W., Matthias R. Mehl, and Kate G. Niederhoffer. 2003. “Psychological Aspects of Natural Language Use: Our Words, Our Selves.” _Annual Review of Psychology_, Vol. 54, pp. 547–77.

- Schler, Jonathan, Moshe Koppel, Shlomo Argamon, and James W. Pennebaker. 2006. “Effects of Age and Gender on Blogging.” AAAI Spring Symposium: Computational Approaches to Analyzing Weblogs, pp. 199–205.

- Yarkoni, Tal. 2010. “Personality in 100,000 Words: A Large-scale Analysis of Personality and Word Use among Bloggers,” _Journal of Research in Personality_, Vol. 44, No. 3, pp. 363–373.
