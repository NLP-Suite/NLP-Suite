#!/usr/bin/env python
"""Score the NLP Suite's NER models on LitBank's names: the evaluation behind the GLiNER and BERT figures in
docs/future-work.md (NER and coreference; Found for 1.6.60, a newer GLiNER).

WHAT IS SCORED
- Texts: LitBank's 100 novel excerpts (about 2,000 words each), https://github.com/dbamman/litbank, the files
  coref/brat/*_brat.txt, read as they are (tokens separated by spaces, one sentence per line).
- Gold: the mentions of LitBank's coreference layer (coref/brat/*_brat.ann) whose type is PROP_PER, PROP_GPE,
  PROP_LOC, PROP_FAC or PROP_ORG: the proper names of people and places as LitBank's annotators marked them, with
  their character offsets. (Not the entity layer: it does not say which mentions are names, and the selections
  tried from it on 16 Dec, by capitals, gave 4,372 to 6,411 mentions for the same texts.) VEH and nested
  mentions are kept as LitBank gives them; a name inside a longer name is its own gold mention.
- Sentences: LitBank's own lines, one sentence each. The Suite splits with Stanza; using LitBank's lines keeps the
  splitter out of the score.
- Type mapping: the models' OntoNotes tags PERSON -> PER, GPE -> GPE, LOC -> LOC, FAC -> FAC, ORG -> ORG; a
  prediction with any other tag (NORP, DATE, WORK_OF_ART...) is not scored.
- Match: exact character span and type. Precision, recall and F1 per type and over all five (micro). Also
  "overlap": a prediction counts when it overlaps a gold mention of its type (each gold mention matched once).

THE MODELS, AS THE SUITE RUNS THEM
- GLiNER: GLiNER_util's prompts (PROMPTS: every OntoNotes tag, as the NER window's default asks), its threshold
  (THRESHOLD) and its filter (GLiNER_util.rows: a name tag needs a capitalised word and is not a pronoun),
  sentences in batches of like length (text_batches_util.predict_by_length). --gliner names another checkpoint.
- BERT: BERT_util.NER_MODEL_ID through transformers' pipeline with BERT_util.NER_AGGREGATION, and
  BERT_util.trim_entity on each entity, one sentence at a time.

USAGE
  python tests/ner_eval_litbank.py <litbank folder> --model gliner [--gliner urchade/gliner_medium-v2.1]
  python tests/ner_eval_litbank.py <litbank folder> --model bert
  [--docs N] (the first N texts in file-name order) [--json out.json]
Prints the table and the seconds the model took (loading excluded). Run one model at a time on an 8 GB Mac.
"""

import argparse
import glob
import json
import os
import sys
import time
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "src")
TYPES = ("PER", "GPE", "LOC", "FAC", "ORG")
TO_GOLD = {"PERSON": "PER", "GPE": "GPE", "LOC": "LOC", "FAC": "FAC", "ORG": "ORG"}


def gold_mentions(ann_path):
    """{(start, end, type)} of the PROP_ mentions of the five types in one coref .ann file."""
    out = set()
    with open(ann_path, encoding="utf-8") as f:
        for line in f:
            if not line.startswith("T"):
                continue
            _, middle, _text = line.rstrip("\n").split("\t", 2)
            kind, start, end = middle.split()
            if kind.startswith("PROP_") and kind[5:] in TYPES:
                out.add((int(start), int(end), kind[5:]))
    return out


def lines_with_offsets(text):
    """[(offset, line)] of the text's non-empty lines (LitBank's sentences)."""
    out, offset = [], 0
    for line in text.split("\n"):
        if line.strip():
            out.append((offset, line))
        offset += len(line) + 1
    return out


def score(gold, predicted):
    """gold and predicted: sets of (text, start, end, type). {"exact"|"overlap": {type or "All": (precision, recall,
    F1, gold n, predicted n)}}."""

    def prf(g, p, hits_p, hits_g):
        precision = hits_p / p if p else 0.0
        recall = hits_g / g if g else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        return round(100 * precision, 1), round(100 * recall, 1), round(100 * f1, 1), g, p

    exact, overlap = {}, {}
    for t in (*TYPES, "All"):
        g = {m for m in gold if t in ("All", m[3])}
        p = {m for m in predicted if t in ("All", m[3])}
        hits = len(g & p)
        exact[t] = prf(len(g), len(p), hits, hits)
        used, hits_p = set(), 0
        for doc, ps, pe, pt in sorted(p):
            match = next(
                (m for m in sorted(g) if m not in used and m[0] == doc and m[3] == pt and m[1] < pe and ps < m[2]),
                None,
            )
            if match:
                used.add(match)
                hits_p += 1
        overlap[t] = prf(len(g), len(p), hits_p, len(used))
    return {"exact": exact, "overlap": overlap}


def _suite_modules():
    """GLiNER_util and BERT_util without the GUI: their GUI and installer imports are stubbed, the rest is real."""
    sys.path.insert(0, SRC)
    for name in ("GUI_util", "IO_libraries_util", "IO_user_interface_util", "IO_internet_util"):
        sys.modules.setdefault(name, mock.MagicMock())
    import BERT_util
    import GLiNER_util
    import text_batches_util

    return GLiNER_util, BERT_util, text_batches_util


def gliner_predictor(model_id):
    GLiNER_util, _, text_batches_util = _suite_modules()
    from gliner import GLiNER

    model = GLiNER.from_pretrained(model_id)
    labels = GLiNER_util.labels_for("")  # every OntoNotes tag, the window's default
    prompts = list(labels)

    def predict(sentences):
        found = text_batches_util.predict_by_length(
            lambda batch: model.inference(batch, prompts, threshold=GLiNER_util.THRESHOLD, batch_size=len(batch)),
            sentences,
        )
        out = []
        for s, predictions in zip(sentences, found, strict=True):
            kept = []
            for p in predictions:
                if GLiNER_util.rows([p], s, 1, 1, "", labels=labels):  # the Suite's own filter
                    kept.append((p["start"], p["end"], labels[p["label"]]))
            out.append(kept)
        return out

    return predict


def bert_predictor():
    _, BERT_util, _ = _suite_modules()
    from transformers import AutoModelForTokenClassification, AutoTokenizer, pipeline

    nlp = pipeline(  # type: ignore[call-overload]  # pyright picks the wrong overload for "ner"
        "ner",  # type: ignore[arg-type]
        model=AutoModelForTokenClassification.from_pretrained(BERT_util.NER_MODEL_ID),
        tokenizer=AutoTokenizer.from_pretrained(BERT_util.NER_MODEL_ID),
        aggregation_strategy=BERT_util.NER_AGGREGATION,
    )

    def predict(sentences):
        out = []
        for s in sentences:
            kept = []
            for el in nlp(s):
                word = BERT_util.trim_entity(el["word"])
                if not word:
                    continue
                start = s.find(word, max(0, el["start"] - 1))  # the trimmed word's span inside the entity's
                if start < 0:
                    start = el["start"]
                kept.append((start, start + len(word), el["entity_group"]))
            out.append(kept)
        return out

    return predict


def evaluate(litbank, predict, docs=None):
    texts = sorted(glob.glob(os.path.join(litbank, "coref", "brat", "*_brat.txt")))[:docs]
    gold, predicted, seconds = set(), set(), 0.0
    for path in texts:
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        gold |= {(name, *m) for m in gold_mentions(path[:-4] + ".ann")}
        lines = lines_with_offsets(text)
        start = time.time()
        found = predict([line for _, line in lines])
        seconds += time.time() - start
        for (offset, _), spans in zip(lines, found, strict=True):
            for s, e, tag in spans:
                if tag in TO_GOLD:
                    predicted.add((name, offset + s, offset + e, TO_GOLD[tag]))
    return {"texts": len(texts), "seconds": round(seconds, 1), **score(gold, predicted)}


def table(result):
    lines = [f"{result['texts']} texts, {result['seconds']} s of inference"]
    for kind in ("exact", "overlap"):
        lines.append(f"{kind}: " + "  ".join(f"{t} {result[kind][t][2]}" for t in (*TYPES, "All")))
    lines.append("gold: " + "  ".join(f"{t} {result['exact'][t][3]}" for t in (*TYPES, "All")))
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("litbank")
    parser.add_argument("--model", choices=("gliner", "bert"), required=True)
    parser.add_argument("--gliner", default=None, help="a GLiNER checkpoint (default: GLiNER_util.MODEL_ID)")
    parser.add_argument("--docs", type=int, default=None)
    parser.add_argument("--json", default=None)
    a = parser.parse_args(argv)
    if a.model == "gliner":
        GLiNER_util = _suite_modules()[0]
        predict = gliner_predictor(a.gliner or GLiNER_util.MODEL_ID)
    else:
        predict = bert_predictor()
    result = evaluate(a.litbank, predict, a.docs)
    result["model"] = a.gliner or a.model
    sys.stdout.write(table(result) + "\n")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=1)


if __name__ == "__main__":
    main()
