"""Named entities as whole spans, for the CoNLL table's Multi-Word Expression column (#701, #1329, #1450).

The table has one row per token, so "New York" is two rows tagged GPE. The Multi-Word Expression column puts the
entity's full text ("New York") on its first token and a blank on the others, so a count or a map uses whole names.

The parsers tag tokens three ways; each is turned into BIOES-style tags ("B-GPE", "I-GPE", "E-GPE", "S-GPE", "O"):
  Stanza: BIOES already (token.ner);
  spaCy: IOB plus a type (token.ent_iob_, token.ent_type_): iob_tags();
  Stanford CoreNLP: a type per token, no boundaries: tags_from_types() joins consecutive tokens of one type.

entity_spans() replaces the reconstructions in Stanza_util and spaCy_util, which lost some spans (two adjacent
entities, a title with quotation marks). No third-party imports; tested in tests/test_ner_spans_util.py.
"""

import re


def _split(tag):
    """("B", "GPE") from "B-GPE"; ("O", "") for O, blank or missing."""
    if not isinstance(tag, str) or tag.strip() in ("", "O", "_"):
        return "O", ""
    tag = tag.strip()
    if len(tag) > 2 and tag[1] == "-" and tag[0] in "BIESL U":
        prefix = {"L": "E", "U": "S"}.get(tag[0], tag[0])
        return prefix, tag[2:]
    return "I", tag  # a bare type: inside an entity of that type


def iob_tags(iobs, types):
    """spaCy's ent_iob_ ("B", "I", "O", "") and ent_type_ as "B-GPE"-style tags."""
    out = []
    for iob, typ in zip(iobs, types, strict=True):
        iob = iob if isinstance(iob, str) else ""
        typ = typ if isinstance(typ, str) else ""
        out.append(iob + "-" + typ if iob in ("B", "I") and typ else "O")
    return out


def tags_from_types(types):
    """CoreNLP's one type per token ("PERSON", "O") as B-/I- tags: consecutive tokens of one type are one entity."""
    out = []
    previous = ""
    for typ in types:
        typ = typ.strip() if isinstance(typ, str) else ""
        if typ in ("", "O", "_"):
            out.append("O")
            previous = ""
            continue
        out.append(("I-" if typ == previous else "B-") + typ)
        previous = typ
    return out


def combined_row(token_id):
    """(first, last) word IDs when a CoNLL row is Stanza's multi-word token ("(13, 14)" for "Bennet's", followed by
    its words "Bennet" and "'s"), else None. Such a row holds the entity tag but is not a word of its own."""
    ids = re.fullmatch(r"\(?\s*(\d+)\s*[,-]\s*(\d+)\s*\)?", str(token_id).strip())
    return (int(ids.group(1)), int(ids.group(2))) if ids else None


def _untagged(tag):
    return not isinstance(tag, str) or tag.strip() in ("", "nan")


def entity_spans(forms, tags, blank="", skip_untagged=False):
    """One value per token: the entity's full text (its forms joined by spaces) on its first token, blank on every
    other token. An entity starts at B or S, or at I or E when no entity of that type is open; it ends after E or
    S, or before O, B, S or a change of type.

    skip_untagged (Stanza): a row with no tag at all is one of the words of the multi-word token before it
    ("Kuntaw's" is followed by "Kuntaw" and "'s", untagged); it neither ends an entity nor adds to its text."""
    out = [blank] * len(forms)
    start = None
    open_type = ""
    members = []

    def close(end):
        nonlocal start, open_type, members
        if start is not None:
            out[start] = " ".join(str(forms[k]) for k in members)
        start, open_type, members = None, "", []

    for i, tag in enumerate(tags):
        if skip_untagged and _untagged(tag):
            continue
        prefix, typ = _split(tag)
        if prefix == "O":
            close(i)
            continue
        if prefix in ("B", "S") or start is None or typ != open_type:
            close(i)
            start, open_type = i, typ
        members.append(i)
        if prefix in ("E", "S"):
            close(i + 1)
    close(len(tags))
    return out
