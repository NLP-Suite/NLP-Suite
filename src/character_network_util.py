"""Character networks: which characters appear together, from the PERSON entities of a CoNLL table (#1496).

Hutchinson, Datla and Louwerse (2012, Proceedings of the Cognitive Science Society 34: 491-496) linked two
characters whose names occur within five words of each other. Three windows are offered:
  "sentence": two characters named in the same sentence;
  "sentences": within K sentences of each other (K = 0 is the same sentence);
  "words": within K words of each other (Hutchinson et al.: K = 5), counted across sentence ends.
Every pair of mentions of two different characters inside the window counts once, so a sentence naming Harry
twice and Ron once adds two. Mentions are the PERSON entities of the table (the Multi-Word Expression column
when the table has it, so "Harry Potter" is one mention), folded into one name per character across the whole
corpus with character_names_util ("Harry", "Mr. Potter" -> "Harry Potter").

Output tables: the pairs (Character 1, Character 2, Co-occurrences, Documents), the characters (mentions,
documents, the name variants folded into each), and one row per co-occurrence for the network page
(charts_util.network_graph_visjs, which draws Character 1 to Character 2 because the middle column is blank).
No third-party imports. Tested in tests/test_character_network_util.py.
"""

from collections import Counter, defaultdict
import csv
import os

import character_names_util
import ner_spans_util

SENTENCE, SENTENCES, WORDS = "sentence", "sentences", "words"

PAIRS_HEADER = ["Character 1", "Character 2", "Co-occurrences", "Documents"]
CHARACTERS_HEADER = ["Character", "Mentions", "Documents", "Name variants"]
EDGES_HEADER = ["Character 1", "Co-occurs with", "Character 2", "Sentence ID", "Document ID", "Document"]


def _int(value):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _is_person(tag):
    return isinstance(tag, str) and tag.strip().split("-")[-1] in ("PERSON", "PER")


def mentions(header, rows):
    """[(Document ID, Document, Sentence ID, token position in the document, name)] of the PERSON entities, in
    order. The table's rows are in reading order within each document (one row per token)."""
    col = {name: i for i, name in enumerate(header)}
    form = col.get("Form", col.get("Word"))
    needed = (form, col.get("NER"), col.get("Sentence ID"), col.get("Document ID"))
    if any(c is None for c in needed):
        raise ValueError("the CoNLL table needs Form, NER, Sentence ID and Document ID columns")
    ner, sid, did = col["NER"], col["Sentence ID"], col["Document ID"]
    doc_name = col.get("Document")
    mwe = col.get("Multi-Word Expression")
    token_id = col.get("ID")

    by_doc = defaultdict(list)
    for row in rows:
        doc = _int(row[did])
        if doc is not None:
            by_doc[doc].append(row)

    found = []
    for doc in sorted(by_doc):
        doc_rows = by_doc[doc]
        tags = [r[ner] for r in doc_rows]
        if mwe is not None:
            names = [r[mwe] if _is_person(r[ner]) else "" for r in doc_rows]
        else:
            forms = [r[form] for r in doc_rows]
            person_tags = [t if _is_person(t) else "O" for t in tags]
            if not any("-" in str(t) for t in person_tags if t != "O"):
                person_tags = ner_spans_util.tags_from_types(person_tags)  # CoreNLP: a type per token
            names = ner_spans_util.entity_spans(forms, person_tags)
        word = 0  # the words before this row: Stanza's extra row for "Bennet's" is not one
        for position, (row, name) in enumerate(zip(doc_rows, names, strict=True)):
            here = word
            if token_id is None or ner_spans_util.combined_row(row[token_id]) is None:
                word += 1
            name = str(name).strip()
            if name and name.lower() != "nan" and _is_person(row[ner]):
                if position > 0 and not _is_person(doc_rows[position - 1][ner]):
                    name = character_names_util.with_title(doc_rows[position - 1][form], name)
                document = row[doc_name] if doc_name is not None else ""
                found.append((doc, document, _int(row[sid]), here, name))
    return found


def characters(found):
    """The mentions with each name folded into its character: [(doc, document, sentence, position, character)]
    and {character: Counter of the name variants}. Fullest names are registered first, as in the emotion arcs."""
    canonical = {}
    families = character_names_util.family_names(m[4] for m in found)
    ordered = sorted({m[4] for m in found}, key=lambda p: (-len(character_names_util._name_tokens(p)), -len(p), p))
    for name in ordered:
        character_names_util._normalize_character_name(name, canonical, families)
    variants = defaultdict(Counter)
    out = []
    for doc, document, sid, pos, name in found:
        who = character_names_util._normalize_character_name(name, canonical, families)
        variants[who][name] += 1
        out.append((doc, document, sid, pos, who))
    return out, variants


def cooccurrences(named, window=SENTENCE, k=0):
    """[(character 1, character 2, doc, document, sentence of the first mention)] for every pair of mentions of two
    different characters within the window; the two names in alphabetical order."""
    if window == SENTENCE:
        window, k = SENTENCES, 0
    out = []
    by_doc = defaultdict(list)
    for m in named:
        by_doc[m[0]].append(m)
    for doc in sorted(by_doc):
        # in reading order, so sentence numbers never go down: stop at the first mention outside the window
        ms = sorted((m for m in by_doc[doc] if m[2] is not None), key=lambda m: m[3])
        for i, a in enumerate(ms):
            for b in ms[i + 1 :]:
                distance = b[3] - a[3] if window == WORDS else b[2] - a[2]
                if distance > k:
                    break
                if a[4] != b[4]:
                    first, second = sorted((a[4], b[4]))
                    out.append((first, second, doc, a[1], a[2]))
    return out


def pair_rows(cooc):
    counts, docs = Counter(), defaultdict(set)
    for first, second, doc, _, _ in cooc:
        counts[(first, second)] += 1
        docs[(first, second)].add(doc)
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return [[a, b, n, len(docs[(a, b)])] for (a, b), n in ranked]


def character_rows(named, variants):
    mentions_of, docs = Counter(), defaultdict(set)
    for doc, _, _, _, who in named:
        mentions_of[who] += 1
        docs[who].add(doc)
    ranked = sorted(mentions_of.items(), key=lambda kv: (-kv[1], kv[0]))
    return [
        [
            who,
            n,
            len(docs[who]),
            "; ".join(f"{v} ({c})" for v, c in sorted(variants[who].items(), key=lambda x: (-x[1], x[0]))),
        ]
        for who, n in ranked
    ]


def edge_rows(cooc):
    return [[a, "", b, sid, doc, document] for a, b, doc, document, sid in cooc]


def window_label(window, k):
    if window == WORDS:
        return f"within {k} words"
    if window == SENTENCES and k > 0:
        return f"within {k} sentences"
    return "same sentence"


def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def run(conll_csv, output_dir, window=SENTENCE, k=0, base="NLP_character_network"):
    """Read a CoNLL table, write the three tables; returns (pairs, characters, edges) paths. The edges table is
    what the network page draws."""
    with open(conll_csv, encoding="utf-8", errors="ignore", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = [r for r in reader if len(r) == len(header)]
    named, variants = characters(mentions(header, rows))
    cooc = cooccurrences(named, window, k)
    return (
        write(os.path.join(output_dir, base + "_pairs.csv"), PAIRS_HEADER, pair_rows(cooc)),
        write(os.path.join(output_dir, base + "_characters.csv"), CHARACTERS_HEADER, character_rows(named, variants)),
        write(os.path.join(output_dir, base + "_edges.csv"), EDGES_HEADER, edge_rows(cooc)),
    )
