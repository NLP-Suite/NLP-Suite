"""Dictionary terms as regular expressions, for the dictionary annotator (html_annotator_dictionary_util).

A term matches as a whole word, case-insensitively, with flexible whitespace inside multi-word terms and FrameNet's
"(particle)" notation as optional ("fall (upon)" matches "fall" and "fall upon"). The terms of a group are joined
into one regex, longest first, so a longer phrase wins over a shorter one at the same place.

Speed (#517): with a large dictionary (32,000 social actors) that regex tries every term at every position of the
text, about a second per newspaper article. A term can only match where its first word occurs, so each text is
tagged with a regex of only the terms whose first word is among the text's words: the same alternatives in the same
order, minus ones that cannot match, so the tags are the same. No third-party imports. Tested in
tests/test_dictionary_regex_util.py.
"""

import re

_WORD = re.compile(r"\w+")


def term_regex(term):
    """Whole-word regex for a dictionary term (use with re.IGNORECASE); None for an empty term."""
    pieces = []
    for piece in re.split(r"(\([^)]*\))", str(term).strip()):
        if not piece:
            continue
        if piece.startswith("(") and piece.endswith(")"):
            inner = piece[1:-1].split()
            if inner:
                pieces.append(r"(?:\s+" + r"\s+".join(re.escape(w) for w in inner) + r")?")
        else:
            words = piece.split()
            if words:
                pieces.append(r"\s+".join(re.escape(w) for w in words))
    core = "".join(pieces)
    if not core:
        return None
    return r"\b(?=\w)" + core + r"\b(?!\w)"


def first_word_key(term):
    """The lowercase first run of word characters a match of the term must start with; None when the term starts
    with an optional "(particle)" or has no word characters (such a term is tried on every text)."""
    term = str(term).strip()
    if not term or term.startswith("("):
        return None
    found = _WORD.match(term.split()[0])
    return found.group(0).lower() if found else None


def group_entries(terms, reserved=()):
    """[(first-word key, regex)] for a group of terms: longest first, duplicates (case-insensitive) and reserved
    HTML/CSS words (span, style, color names, which the annotator's own tags contain) left out."""
    reserved = {w.lower() for w in reserved}
    seen, entries = set(), []
    for term in sorted((str(t) for t in terms), key=len, reverse=True):
        lowered = term.strip().lower()
        if not lowered or lowered in seen or lowered in reserved:
            continue
        seen.add(lowered)
        pattern = term_regex(term)
        if pattern:
            entries.append((first_word_key(term), f"(?:{pattern})"))
    return entries


def combined_regex(entries):
    """One compiled regex of the entries' terms, in order; None when there are none."""
    if not entries:
        return None
    return re.compile("|".join(pattern for _, pattern in entries), re.IGNORECASE)


def regex_for_text(entries, text):
    """The combined regex of only the entries whose first word occurs in the text."""
    words = set(_WORD.findall(text.lower()))
    return combined_regex([entry for entry in entries if entry[0] is None or entry[0] in words])


def tag(entries, text, tags):
    """The text with every match wrapped in tags (opening, closing), in its original case and spacing."""
    rx = regex_for_text(entries, text)
    if rx is None:
        return text
    return rx.sub(lambda m: tags[0] + m.group(0) + tags[1], text)
