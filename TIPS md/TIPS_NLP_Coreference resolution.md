---
title: "Coreference resolution"
---

Texts name a person once and then say *he*, *her*, *the prisoner*. Coreference resolution links each of these expressions to the entity it refers to:

![](media/TIPS_NLP_Coreference_resolution/0001-04.png)

(image © [Stanford NLP Group](https://stanfordnlp.github.io/CoreNLP/coref.html))

*I*, *my* and *she* are one person, *Nader* and *he* another. Linking a pronoun back to its antecedent is what grammar calls **anaphora**.

Without it, a count of who does what misses most of the doing. In “Bill Cato attempted to assault Mrs. Vickers, but her husband stopped him,” the man who was stopped is *him*, not *Bill Cato*. The NLP Suite replaces each pronoun with the name it refers to, and the sentence becomes “Bill Cato attempted to assault Mrs. Vickers, but Mrs. Vickers's husband stopped Bill Cato.” Subject-verb-object extraction, networks of characters and counts of who acts all work far better on the resolved text (see [SVO extraction and visualization](<TIPS_NLP_SVO extraction and visualization.pdf>)).

# Four packages

Choose one in the **Coreference resolution** window's package menu:

| Package | Languages | Speed | Notes |
|---|---|---|---|
| **BERT** (fastcoref) | English | fast | the default for English; first run downloads about 500 MB |
| **Stanza** | English | slow (minutes a document) | no Java needed |
| **Maverick** | English | slow (about 30 s per 2,000 words) | trained on novels, the most accurate on fiction; first run downloads about 2 GB; free for non-commercial use |
| **Stanford CoreNLP** | English, Chinese | medium | needs Java and CoreNLP (see [Stanford CoreNLP](<TIPS_NLP_Stanford CoreNLP.pdf>)); its neural model |

Tested by the NLP Suite on ten held-out novels of LitBank (Bamman, Lewke and Mansoor 2020), Maverick (Martinelli, Barba and Navigli 2024) scored 75 (CoNLL F1), Stanza 71 and BERT 61. Maverick reads a long text in chunks of about 2,000 words, so a pronoun is linked only to a name in its own chunk.

The NLP Suite resolves only pronouns (*he*, *her*, *their*, *himself*), not nouns that refer back (*the President* for *Obama*), which packages get wrong too often. It resolves all four cases: nominative (*he*), possessive (*his*), objective (*him*) and reflexive (*himself*).

# Checking by hand

Even the best package gets perhaps one link in four wrong, more in old prose and in long stories with many people of the same gender. Tick **Manually edit the coreferenced document** to correct them: the window shows the original text on the left and the resolved one on the right, side by side. On the left, pronouns the package resolved are highlighted, and those it did not are in blue; on the right, the replacements are in red. Edit the right-hand text like any text, and save.

![](media/TIPS_NLP_Coreference_resolution/0003-11.png)

Manual editing works on one file at a time, and it holds both texts in memory. For a corpus, the package writes one merged file; to edit it, tick **Work on the coreferenced file of an earlier run**, choose it with **Select coreferenced txt file**, and tick **Split a merged coreferenced file (filenames in `<@# #@>`) to fit memory**. **Continue manual coreferencing of the coreferenced file** takes up an edit where you left it.

# What it writes

The resolved texts, as txt files in your output folder, ready to be the INPUT of SVO, networks or any other tool.

# References

- Bamman, David, Olivia Lewke and Anya Mansoor. 2020. “An Annotated Dataset of Coreference in English Literature.” In *Proceedings of LREC 2020*, 44–54.
- Clark, Kevin and Christopher D. Manning. 2016. “Deep Reinforcement Learning for Mention-Ranking Coreference Models.” In *Proceedings of EMNLP 2016*, 2256–2262.
- Lee, Kenton, Luheng He, Mike Lewis and Luke Zettlemoyer. 2017. “End-to-End Neural Coreference Resolution.” In *Proceedings of EMNLP 2017*, 188–197.
- Martinelli, Giuliano, Edoardo Barba and Roberto Navigli. 2024. “Maverick: Efficient and Accurate Coreference Resolution Defying Recent Trends.” In *Proceedings of ACL 2024*, 13380–13394.
- Otmazgin, Shon, Arie Cattan and Yoav Goldberg. 2022. “F-coref: Fast, Accurate and Easy to Use Coreference Resolution.” In *Proceedings of AACL-IJCNLP 2022: System Demonstrations*, 48–56.
