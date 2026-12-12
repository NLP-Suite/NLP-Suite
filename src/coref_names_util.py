"""The words that replace a pronoun in a coreferenced text (Stanza and BERT/fastcoref coreference).

Each coreference cluster's pronouns are replaced by one mention of the cluster. That used to be the cluster's first
mention that is not a pronoun, which is often a description: in chapter 3 of Pride and Prejudice Stanza put "her
husband" first in Mr. Bennet's chain and 87 pronouns became "her husband", and fastcoref turned 20 of Jane's into
"the only handsome girl in the room". Scored against a hand-coded chapter (he/she/him/her...), taking the name used
most often in the cluster raised the pronouns given the right character from 17% to 66% (Stanza) and from 58%
to 69% (fastcoref). A cluster with no name keeps the first description ("the barber").

No third-party imports. Tested in tests/test_coref_names_util.py.
"""

from collections import Counter
import re

# a name: an optional title, then capitalised words ("Mr. Darcy", "Elizabeth Bennet", "Jane")
_NAME = re.compile(
    r"\b(?:(?:Mr|Mrs|Ms|Miss|Dr|Doctor|Professor|Sir|Lady|Lord|Madam|Madame)\.? )?[A-Z][a-z'’-]+(?: [A-Z][a-z'’-]+)*"
)
# capitalised words that start a description, not a name ("The youth", "Her report", "Oh")
_NOT_NAMES = {
    "the", "a", "an", "this", "that", "these", "those", "his", "her", "their", "its", "my", "your", "our",
    "he", "she", "they", "it", "i", "we", "you", "him", "them", "me", "us", "oh", "o", "but", "and", "if", "not",
    "come", "then", "so", "yes", "no", "well", "one", "every", "some", "all", "both", "each",
}  # fmt: skip
_PRONOUNS = {
    "i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "us", "them", "my", "mine", "your", "yours",
    "his", "hers", "its", "our", "ours", "their", "theirs", "myself", "yourself", "himself", "herself", "itself",
    "ourselves", "yourselves", "themselves", "oneself",
}  # fmt: skip
# pronouns that are always possessive; "her" may be either (her_is_possessive)
_POSSESSIVE = {"my", "mine", "your", "yours", "his", "its", "our", "ours", "their", "theirs", "hers"}
# words that do not start what someone owns: after one of them "her" is the person ("saw her at", "told her that")
_NOT_OWNED = frozenset(
    """a an the this that these those my your his its our their some any all both each every no another either
    i you he she it we they me him us them himself who whom whose which what when where why how if whether because
    although though while until till unless since as than so and or but nor yet
    to of in on at by for from with without into onto upon over under through about after before against among between
    behind beside besides beyond during near off out up down away back again around across along towards toward within
    is are was were be been am has have had do does did will would shall should can could may might must not never
    here there now then too also just even ever still always once twice already soon enough well else alone together
    much rather quite instead perhaps likewise everywhere upstairs downstairs
    everything nothing something anything one know feel""".split()
)
# words in -ly that are not adverbs ("her family", "her only son"); other -ly words follow the person ("loved her dearly")
_LY_NOT_ADVERB = frozenset(
    """family only early lovely lively friendly elderly daily weekly holy ugly silly lonely belly reply ally likely
    sickly deadly costly orderly worldly heavenly homely motherly sisterly womanly""".split()
)
_NEXT_WORD = re.compile(r"\s*[\"“‘'(]?([A-Za-z][\w’'-]*)")


def is_pronoun(text):
    return str(text).strip().lower() in _PRONOUNS


def _names_in(mention):
    out = []
    for m in _NAME.finditer(str(mention)):
        name = m.group().rstrip("'’")
        if name.endswith("’s") or name.endswith("'s"):
            name = name[:-2]
        if name.split()[0].lower() in _NOT_NAMES:
            continue
        out.append(name)
    return out


def canonical_mention(mentions):
    """The words for a cluster's pronouns: the name used most often in its mentions ("Mr. Darcy" inside "his
    friend Mr. Darcy" counts, and "Darcy" counts toward "Mr. Darcy"); ties go to the earliest. Without a name, the
    first mention that is not a pronoun; None when every mention is a pronoun."""
    names = [n for mention in mentions for n in _names_in(mention)]
    if names:
        counts = Counter(names)
        for short in list(counts):
            longer = [n for n in counts if n != short and n.endswith(" " + short)]
            if len(longer) == 1:  # "Bennet" beside both "Mr. Bennet" and "Mrs. Bennet" counts for neither
                counts[longer[0]] += counts.pop(short)
        first = {n: i for i, n in reversed(list(enumerate(names)))}
        return max(counts, key=lambda n: (counts[n], -first.get(n, len(names))))
    for mention in mentions:
        if str(mention).strip() and not is_pronoun(mention):
            return str(mention).strip()
    return None


def her_is_possessive(after):
    """Whether "her" followed by this text owns what comes next ("her mother") or is the person ("saw her at").

    Read from the next word alone. Against spaCy's tags (PRP$ or PRP) it is right for 95% of the 2,216 "her" of Pride
    and Prejudice and 98% of the 506 in 300 articles; taking every one for the person, as before, for 35% and 21%."""
    m = _NEXT_WORD.match(after)
    if m is None:
        return False
    word = m.group(1).lower()
    return word not in _NOT_OWNED and (not word.endswith("ly") or word in _LY_NOT_ADVERB)


def replacement(pronoun, name, after=""):
    """What replaces the pronoun: the name, with 's for a possessive ("his" -> "Mr. Bingley's"). after is the text
    that follows the pronoun, which tells "her mother" from "saw her"."""
    word = str(pronoun).strip().lower()
    if word not in _POSSESSIVE and not (word == "her" and her_is_possessive(after)):
        return name
    return name + ("'" if name.endswith("s") else "'s")


def apply_replacements(text, replacements):
    """The text with each (start char, end char, new words) replaced; everything else, paragraph breaks
    included, as it was. Overlapping spans after the first are skipped."""
    out, cursor = [], 0
    for start, end, new in sorted(replacements, key=lambda r: r[0]):
        if start < cursor:
            continue
        out.append(text[cursor:start])
        out.append(new)
        cursor = end
    out.append(text[cursor:])
    return "".join(out)
