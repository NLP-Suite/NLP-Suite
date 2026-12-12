"""Who says what: quotations in a CoNLL table and their speakers (#736).

A quotation is the text between quotation marks (curly, straight or the parsers' `` and ''; single quotes are left
out, since they are also apostrophes). Its speaker is the subject of a speech verb ("said", "asked", "replied" ...)
in the quotation's sentences, outside the quotation: "Hawkshaw said", "said the barber", "he asked".
  Method "speech verb": the subject is a name (folded into one name per character, as in the character network:
  "Mr. Potter" -> "Harry Potter") or a noun ("the barber").
  Method "pronoun": the subject is he, she, they ...; the speaker is the last subject of the narration before the
  quotation that is a name or a noun ("The youth had sprung to his feet. 'You dont?' he said": the youth). A
  heuristic: check these rows.
  Method "continuation": no speech verb, but the previous quotation, a few words before, had a speaker
  ('"...," the barber said. "I know Will Mayes."').
  Method "none": no speech verb with a subject; the speaker is left blank.
This replaces nothing: CoreNLP's quote annotator stays. Its results on fiction were poor (#736) and it needs
CoreNLP; this works on any parser's CoNLL table with NER and dependencies.

Output tables: the quotations (Quote, Speaker, Method, Speech verb, Sentence ID, Document ID, Document) and the
speakers (Speaker, Quotations, Words quoted). No third-party imports. Tested in tests/test_quote_attribution_util.py.
"""

from collections import Counter, defaultdict
import csv
import os

import character_names_util
import ner_spans_util

OPEN = {"“", "``", "„", "«"}
CLOSE = {"”", "''", "»"}
STRAIGHT = {'"'}

SPEECH_VERBS = {
    "say", "ask", "reply", "answer", "tell", "shout", "cry", "call", "whisper", "murmur", "mutter", "yell",
    "scream", "exclaim", "add", "continue", "repeat", "respond", "retort", "explain", "insist", "demand",
    "declare", "announce", "admit", "agree", "protest", "observe", "remark", "suggest", "warn", "beg", "plead",
    "laugh", "sigh", "snap", "growl", "groan", "sob", "stammer", "interrupt", "inquire", "wonder", "think",
    "begin", "go", "write", "report", "claim", "state", "note", "argue", "complain", "breathe", "hiss", "roar",
}  # fmt: skip
CONTINUATION_GAP = 20  # at most this many tokens between two quotations of one speaker (the attribution)
PRONOUNS = {"he", "she", "they", "i", "we", "you", "him", "her", "it"}

QUOTES_HEADER = ["Quote", "Speaker", "Method", "Speech verb", "Sentence ID", "Document ID", "Document"]
SPEAKERS_HEADER = ["Speaker", "Quotations", "Words quoted"]


def _int(value):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _is_person(tag):
    return isinstance(tag, str) and tag.strip().split("-")[-1] in ("PERSON", "PER")


class Token:
    __slots__ = ("form", "lemma", "pos", "ner", "id", "head", "deprel", "sid", "name", "quoted")

    def __init__(self, form, lemma, pos, ner, id_, head, deprel, sid):
        self.form, self.lemma, self.pos, self.ner = form, lemma, pos, ner
        self.id, self.head, self.deprel, self.sid = id_, head, deprel, sid
        self.name = ""  # the PERSON entity this token belongs to
        self.quoted = False


def documents(header, rows):
    """{Document ID: (Document, [Token])} in reading order. Stanza's extra row for "Bennet's" (its words follow it, with
    no NER) is left out, and its entity goes on its words."""
    col = {name: i for i, name in enumerate(header)}
    needed = ["Form", "Lemma", "NER", "ID", "Head", "DepRel", "Sentence ID", "Document ID"]
    missing = [c for c in needed if c not in col]
    if missing:
        raise ValueError("the CoNLL table has no " + ", ".join(missing) + " column")
    mwe = col.get("Multi-Word Expression")
    out = {}
    combined, last, entity = None, 0, ""  # the combined row being read, its last word, its entity's name
    for r in rows:
        doc = _int(r[col["Document ID"]])
        if doc is None:
            continue
        words = ner_spans_util.combined_row(r[col["ID"]])
        if words is not None:
            combined, last = r, words[1]
            entity = r[mwe].strip() if mwe is not None and _is_person(r[col["NER"]]) else ""
            continue
        name_doc = r[col["Document"]] if "Document" in col else ""
        tok = Token(
            r[col["Form"]],
            str(r[col["Lemma"]]).lower(),
            r[col["POS"]] if "POS" in col else "",
            r[col["NER"]],
            _int(r[col["ID"]]),
            _int(r[col["Head"]]),
            str(r[col["DepRel"]]),
            _int(r[col["Sentence ID"]]),
        )
        tok.name = (r[mwe].strip() if mwe is not None and _is_person(tok.ner) else "") or ""
        if combined is not None:
            if not str(tok.ner).strip():
                tok.ner = combined[col["NER"]]
                tok.name, entity = entity, ""  # on its first word only, as in the table
            if tok.id is None or tok.id >= last:
                combined = None
        out.setdefault(doc, (name_doc, []))[1].append(tok)
    for _, toks in out.values():
        _spread_names(toks)
    return out


def _spread_names(toks):
    """Every token of a PERSON entity carries the entity's full name (the table puts it on the first token only)."""
    current, previous = "", None
    for t in toks:
        if not _is_person(t.ner):
            current, previous = "", t
            continue
        if t.name and t.name.lower() != "nan":
            current = t.name
        elif not current:
            current = str(t.form)
        if previous is not None and not _is_person(previous.ner):
            # the entity starts here: "Mrs." before it is part of who it is (Stanza leaves the title out)
            current = character_names_util.with_title(previous.form, current)
        t.name = current
        previous = t


def quotations(toks):
    """[(first token index, last token index)] of the quoted spans (the marks excluded); marks the tokens quoted."""
    spans, start = [], None
    for i, t in enumerate(toks):
        form = str(t.form)
        # a quotation mark that starts a sentence opens a quotation: fiction leaves the quotation open at the end
        # of a paragraph when the same speaker goes on, so straight quotes would otherwise pair out of step
        if start is not None and t.id == 1 and (form in OPEN or form in STRAIGHT):
            if i > start:
                spans.append((start, i - 1))
            start = i + 1
            continue
        if start is None and (form in OPEN or form in STRAIGHT):
            start = i + 1
        elif start is not None and (form in CLOSE or form in STRAIGHT):
            if i > start:
                spans.append((start, i - 1))
            start = None
        elif start is not None and form in OPEN:  # a new quotation opens before the last one closed
            if i > start:
                spans.append((start, i - 1))
            start = i + 1
    if start is not None and start < len(toks):
        spans.append((start, len(toks) - 1))
    for a, b in spans:
        for t in toks[a : b + 1]:
            t.quoted = True
    return spans


def _subject_of(verb, sentence):
    for t in sentence:
        if t.head == verb.id and t.deprel.startswith("nsubj") and not t.quoted:
            return t
    return None


def attribute(toks, spans, canonical, families=frozenset()):
    """[(quote text, speaker, method, speech verb, sentence ID)] for each quoted span."""
    by_sentence = defaultdict(list)
    for t in toks:
        by_sentence[t.sid].append(t)
    out = []
    previous_end, previous_verb = -(10**9), None
    for a, b in spans:
        quote = " ".join(str(t.form) for t in toks[a : b + 1])
        sids = [toks[a].sid, toks[b].sid]
        speaker, method, verb_form, verb_index = "", "none", "", None
        for sid in dict.fromkeys(sids):
            for verb in by_sentence[sid]:
                if verb.quoted or verb.lemma not in SPEECH_VERBS:
                    continue
                subject = _subject_of(verb, by_sentence[sid])
                if subject is None:
                    continue
                verb_form, verb_index = str(verb.form), toks.index(verb)
                if subject.name:
                    speaker, method = (
                        character_names_util._normalize_character_name(subject.name, canonical, families),
                        "speech verb",
                    )
                elif subject.lemma in PRONOUNS or str(subject.form).lower() in PRONOUNS:
                    speaker, method = _last_subject_before(toks, a, by_sentence, canonical, families), "pronoun"
                else:
                    speaker, method = _noun_phrase(subject, by_sentence[sid], canonical, families), "speech verb"
                break
            if verb_form:
                break
        if (
            not speaker
            and out
            and out[-1][1]
            and a - previous_end <= CONTINUATION_GAP
            and previous_verb is not None
            and previous_end < previous_verb < a
            and toks[a].sid - toks[previous_end].sid <= 1  # no whole sentence of narration between them
        ):
            # "...," the barber said. "I know Will Mayes." : the attribution between two quotations, the same
            # speaker goes on; two quotations with nothing between them are two speakers (a new paragraph)
            speaker, method = out[-1][1], "continuation"
            verb_index = None
        out.append((quote, speaker, method, verb_form, toks[a].sid))
        previous_end, previous_verb = b, verb_index
    return out


def _last_subject_before(toks, index, by_sentence, canonical, families=frozenset()):
    """The last subject of the narration before the quotation that is a name or a noun ("The youth had sprung to
    his feet. "You dont?" he said." -> the youth): the character the story was last about."""
    for t in reversed(toks[:index]):
        if t.quoted or not t.deprel.startswith("nsubj"):
            continue
        if t.name:
            return character_names_util._normalize_character_name(t.name, canonical, families)
        if t.lemma not in PRONOUNS and str(t.form).lower() not in PRONOUNS and t.lemma not in ("who", "that", "which"):
            return _noun_phrase(t, by_sentence[t.sid], canonical, families)
    return ""


def _noun_phrase(subject, sentence, canonical, families=frozenset()):
    """ "the barber" for the subject "barber": its determiner and adjectives in sentence order, and whose it is
    ("Mr. Bennet's wife", which is what "his wife" becomes in a coreferenced text)."""
    words = {subject.id: str(subject.form)}
    for t in sentence:
        if t.head != subject.id or t is subject:
            continue
        if t.deprel in ("det", "amod", "compound"):
            words[t.id] = str(t.form)
        elif t.deprel in ("nmod:poss", "poss"):  # poss: spaCy's label
            if t.name:
                owner = character_names_util._normalize_character_name(t.name, canonical, families)
            else:
                owner = _noun_phrase(t, sentence, canonical, families)
            mark = next((str(c.form) for c in sentence if c.head == t.id and c.deprel == "case"), "")
            words[t.id] = owner + mark  # a pronoun ("his") has no mark
    return " ".join(words[i] for i in sorted(words))


def run(conll_csv, output_dir, base="NLP_quote_attribution"):
    """Read a CoNLL table, write the quotations and the speakers tables; returns their paths."""
    with open(conll_csv, encoding="utf-8", errors="ignore", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = [r for r in reader if len(r) == len(header)]
    canonical = {}
    quote_rows = []
    docs = documents(header, rows)
    families = character_names_util.family_names(t.name for _, toks in docs.values() for t in toks if t.name)
    for doc, (document, toks) in sorted(docs.items()):
        for quote, speaker, method, verb, sid in attribute(toks, quotations(toks), canonical, families):
            quote_rows.append([quote, speaker, method, verb, sid, doc, document])
    counts, words = Counter(), Counter()
    for q in quote_rows:
        who = q[1] or "(unattributed)"
        counts[who] += 1
        words[who] += sum(1 for w in q[0].split() if any(c.isalnum() for c in w))
    speakers = [[who, n, words[who]] for who, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]
    quotes_path = os.path.join(output_dir, base + ".csv")
    speakers_path = os.path.join(output_dir, base + "_speakers.csv")
    for path, header_, rows_ in ((quotes_path, QUOTES_HEADER, quote_rows), (speakers_path, SPEAKERS_HEADER, speakers)):
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(header_)
            writer.writerows(rows_)
    return quotes_path, speakers_path
