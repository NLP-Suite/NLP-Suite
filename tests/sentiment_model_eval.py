"""Compare sentiment models on narrative and review sentences (run by hand; not part of pytest).

Narrative: Cecilia Ovesdotter Alm's affect-annotated fairy tales (Grimm, H. C. Andersen, B. Potter; two annotators
per sentence; free to use, http://people.rc.rit.edu/~coagla/affectdata/index.html). Emotions are mapped to polarity
(happy, positive surprise -> positive; angry, disgusted, fearful, sad, negative surprise -> negative; neutral) and
only sentences both annotators agree on, of three or more words, are kept. Reviews: the SST-5 test set (SetFit/sst5),
very negative/negative -> negative, neutral, positive/very positive -> positive.

    python tests/sentiment_model_eval.py <data dir with alm/{Grimms,HCAndersen,Potter}/emmood and sst5/test.jsonl>
        <results.json> <number of fairy-tale sentences> <model,model,...>

Results on 4 Dec 2026 (1,200 fairy-tale sentences, 600 SST-5; accuracy over positive/neutral/negative):

    model                                                    fairy tales  neutral found  SST-5  licence
    j-hartmann/sentiment-roberta-large-english-3-classes        0.70         0.84        0.57   none
    cardiffnlp/twitter-roberta-base-sentiment-latest            0.67         0.73        0.67   CC-BY-4.0
    cardiffnlp/twitter-xlm-roberta-base-sentiment               0.60         0.58        0.69   none
    nlptown/bert-base-multilingual-uncased-sentiment            0.31         0.07        0.68   MIT
    siebert/sentiment-roberta-large-english                     0.29         0.00        0.81   none (no neutral class)
    lxyuan/distilbert-base-multilingual-cased-sentiments-student 0.28        0.05        0.59   Apache-2.0
"""

import glob
import json
import os
import random
import sys
import time

from transformers import pipeline

data_dir, out_file, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
POS, NEG = {"H", "Su+", "+"}, {"A", "D", "F", "Sa", "Su-", "-"}


def pol(tag):
    e = tag.split(":")[0]
    return "positive" if e in POS else "negative" if e in NEG else "neutral" if e == "N" else None


alm = []
for f in sorted(glob.glob(os.path.join(data_dir, "alm", "*", "emmood", "*.emmood"))):
    for line in open(f, encoding="latin-1"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 4:
            continue
        a, b = pol(parts[1]), pol(parts[2])
        if a and a == b and len(parts[3].split()) >= 3:
            alm.append((parts[3], a))
sst = []
for line in open(os.path.join(data_dir, "sst5", "test.jsonl"), encoding="utf-8"):
    d = json.loads(line)
    sst.append((d["text"], ["negative", "negative", "neutral", "positive", "positive"][d["label"]]))
rng = random.Random(0)
sets = {"fairy tales": rng.sample(alm, min(n, len(alm))), "SST-5": rng.sample(sst, min(n // 2, len(sst)))}
print({k: len(v) for k, v in sets.items()}, "agreed fairy sentences:", len(alm), flush=True)  # noqa: T201


def to3(scores, model):
    """Polarity label and valence (p_pos - p_neg) from a pipeline's scores for all labels."""
    s = {d["label"].lower(): d["score"] for d in scores}
    if "nlptown" in model:  # 1-5 stars
        neg = s.get("1 star", 0) + s.get("2 stars", 0)
        neu = s.get("3 stars", 0)
        pos = s.get("4 stars", 0) + s.get("5 stars", 0)
    else:
        pos = s.get("positive", 0)
        neg = s.get("negative", 0)
        neu = s.get("neutral", 0)
    best = max((pos, "positive"), (neg, "negative"), (neu, "neutral"))[1]
    return best, pos - neg


models = sys.argv[4].split(",")
results = {}
for m in models:
    t = time.time()
    p = pipeline("text-classification", model=m, top_k=None, truncation=True, max_length=512)
    results[m] = {}
    for name, items in sets.items():
        preds = [to3(o, m) for o in p([x for x, _ in items], batch_size=16)]
        gold = [y for _, y in items]
        labels = ["positive", "neutral", "negative"]
        acc = sum(pr[0] == g for pr, g in zip(preds, gold, strict=True)) / len(gold)
        f1s = []
        for lab in labels:
            tp = sum(pr[0] == lab and g == lab for pr, g in zip(preds, gold, strict=True))
            fp = sum(pr[0] == lab and g != lab for pr, g in zip(preds, gold, strict=True))
            fn = sum(pr[0] != lab and g == lab for pr, g in zip(preds, gold, strict=True))
            f1s.append(0 if tp == 0 else 2 * tp / (2 * tp + fp + fn))
        # polar-only accuracy: positive vs negative sentences, sign of valence
        polar = [(pr[1], g) for pr, g in zip(preds, gold, strict=True) if g != "neutral"]
        pacc = sum((v > 0) == (g == "positive") for v, g in polar) / max(1, len(polar))
        neutral_called = sum(pr[0] == "neutral" for pr, g in zip(preds, gold, strict=True) if g == "neutral") / max(
            1, gold.count("neutral")
        )
        results[m][name] = dict(
            acc=round(acc, 3),
            macroF1=round(sum(f1s) / 3, 3),
            polar_acc=round(pacc, 3),
            neutral_recall=round(neutral_called, 3),
        )
    results[m]["seconds"] = round(time.time() - t)
    print(m, results[m], flush=True)  # noqa: T201
    json.dump(results, open(out_file, "w"), indent=1)
