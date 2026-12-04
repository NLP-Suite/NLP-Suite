"""Character names: the PERSON mentions of a story folded into one name per character.

"Harry", "Mr. Potter" and "Harry's" are Harry Potter; a name that could be two characters already seen stays
apart. Used by the character emotion arcs (character_emotion_arcs_util) and the character networks
(character_network_util). No third-party imports. Tested in tests/test_character_emotion_arcs_util.py and
tests/test_character_network_util.py.
"""

import re


def _strip_possessive(name):
    """ "Harry's" and "Harrys" are Harry. NER hands back the possessive form of a
    name often enough that leaving it alone produced a separate character with
    1,890 sentences of its own in the Harry Potter corpus."""
    name = name.strip()
    for suffix in ("’s", "'s", "’", "'"):
        if name.endswith(suffix) and len(name) > len(suffix) + 1:
            return name[: -len(suffix)].strip()
    if len(name) > 2 and name.endswith("s") and not name.endswith("ss"):
        return name  # 'Harrys' -> left alone here; the map below folds it in
    return name


# Words that are not part of a name, and must not be what two names are matched on.
_TITLES = {
    "mr",
    "mrs",
    "ms",
    "miss",
    "dr",
    "doctor",
    "professor",
    "prof",
    "sir",
    "lady",
    "lord",
    "madam",
    "madame",
    "uncle",
    "aunt",
    "auntie",
    "the",
    "a",
    "an",
    "of",
    "and",
}


def _name_tokens(name):
    """The words of a name that identify a person: no titles, no punctuation."""
    cleaned = re.sub(r"[^\w\s]", " ", name.lower())
    return {w for w in cleaned.split() if w and w not in _TITLES}


def _normalize_character_name(name, canonical_map):
    """Fold a name into the one already seen for that person.

    Matching is on WORDS, and only when one name's words are all contained in
    the other's: "Harry" and "Mr. Potter" both fold into "Harry Potter". It used
    to be a raw substring test, which is a different thing entirely - "ron" is
    inside "the leaky cauld-RON", and "gran" inside "hermione GRAN-ger", so Ron
    and Hermione were absorbed into a pub and a grandmother.

    A name that could belong to two different people already seen is left alone.
    Uniqueness is the safeguard: guessing which character a mention belongs to
    would be worse than reporting them separately, and the CSV shows the split.

    *canonical_map* is shared by the WHOLE corpus. Rebuilt per document, each of
    199 Harry Potter files chose its own canonical form, so one person came out
    as Harry, Harry's, Harry Potter, Harrys and The Cave Harry.
    """
    name = _strip_possessive(name)
    lower = name.lower().strip()
    if not lower:
        return name
    # every entry is (the name to use, the tokens of THAT name) - an alias keeps
    # its canonical form's tokens, so aliases never widen what will match next
    if lower in canonical_map:
        return canonical_map[lower][0]

    tokens = _name_tokens(name)
    if tokens:
        candidates = {}
        for canon, canon_tokens in canonical_map.values():
            if canon_tokens and (tokens <= canon_tokens or canon_tokens <= tokens):
                candidates[canon] = canon_tokens
        if len(candidates) == 1:
            canon, canon_tokens = next(iter(candidates.items()))
            canonical_map[lower] = (canon, canon_tokens)
            return canon

    canonical_map[lower] = (name, tokens)
    return name


def characters_of_sentence(persons, canonical_map):
    """The characters one sentence's PERSON mentions stand for, in alphabetical order.

    The first variant registered in *canonical_map* names the character for the whole corpus, so the order
    matters: *persons* is a set, whose order changes with each run's hash seed, and a sentence with "Robin"
    and "Robin Ellacott" named her either way from one run to the next. The mentions are taken fullest name
    first (most name words, then longest), then alphabetically, so the same corpus always gives the same names.
    """
    ordered = sorted(persons, key=lambda p: (-len(_name_tokens(p)), -len(p), p))
    characters = {_normalize_character_name(p, canonical_map) for p in ordered}
    return sorted(characters) or ["_NARRATOR/UNATTRIBUTED_"]
