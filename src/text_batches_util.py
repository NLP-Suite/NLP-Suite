"""Texts given to a model several at a time, which is faster than one by one and gives the same results.

Checked on 300 articles (12 Dec): GLiNER's entities and the SVO table identical; Stanza's CoNLL table identical but for
one sentence of 144,000 rows, a text's unfinished last line ("Hannah: Oh,") kept whole instead of split in two. GLiNER
took 6.3 min for 10.6, the parse 7.5 for 12.7. Stanza's sentiment is not run this way: some labels changed.
No third-party imports. Tested in tests/test_text_batches_util.py.
"""


def parse_documents(nlp, texts, max_docs=30, max_words=12_000):
    """Each text's Stanza document, in order, parsed in batches of up to max_docs documents and max_words words (a
    longer document is a batch of its own), so a batch of chapters does not fill the memory."""
    batch, words = [], 0
    for text in texts:
        n = len(text.split())
        if batch and (len(batch) == max_docs or words + n > max_words):
            yield from nlp.bulk_process(batch)
            batch, words = [], 0
        batch.append(text)
        words += n
    if batch:
        yield from nlp.bulk_process(batch)


def predict_by_length(predict, sentences, size=8):
    """predict(list of sentences) over all the sentences, size at a time with those of like length together (a batch
    takes as long as its longest sentence); the predictions in the sentences' order."""
    order = sorted(range(len(sentences)), key=lambda i: len(sentences[i]))
    out = [None] * len(sentences)
    for start in range(0, len(order), size):
        ids = order[start : start + size]
        for i, prediction in zip(ids, predict([sentences[i] for i in ids]), strict=True):
            out[i] = prediction
    return out
