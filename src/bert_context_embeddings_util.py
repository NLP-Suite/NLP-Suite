"""BERT word embeddings in context (#1671): each word's vector averaged over its occurrences in the corpus.

Encoding a word alone gives the model's general sense of it ("bank" as most English uses it). Here every sentence
of the corpus goes through the model; the vectors of a word's pieces (sub-word tokens) are averaged into one
vector per occurrence, and a word's occurrences are averaged into its vector, so the vector says how THIS corpus
uses the word. WSI does the same per keyword; this does it for every word.

Pieces are matched to words by the tokenizer's character offsets, so any fast Hugging Face tokenizer works (BERT's
## pieces, RoBERTa's byte pairs with a leading space). The sentence is the word list joined with spaces (the
words the tool already split, lemmatized when Lemmatize is ticked). A word that only ever occurs past the model's
length limit gets no vector here; the caller encodes it alone, as before.

Tested in tests/test_bert_context_embeddings_util.py (the matching and averaging; the model run is checked by the
tool sweep).
"""

import numpy as np


def join_words(words):
    """The sentence as text, and each word's (start, end) character span in it."""
    spans, pos = [], 0
    for w in words:
        spans.append((pos, pos + len(w)))
        pos += len(w) + 1
    return " ".join(words), spans


def piece_words(offsets, spans, special):
    """For each piece, the index of the word it belongs to (None for special tokens)."""
    result, j = [], 0
    for (start, end), is_special in zip(offsets, special, strict=True):
        if is_special or end <= start:
            result.append(None)
            continue
        # a piece may start on the space before its word (RoBERTa's " bank"): use its last character
        last = end - 1
        while j < len(spans) and spans[j][1] <= last:
            j += 1
        result.append(j if j < len(spans) and spans[j][0] <= last else None)
    return result


class Accumulator:
    """Sums of occurrence vectors per word, for the words asked for."""

    def __init__(self):
        self.sums = {}
        self.counts = {}

    def add(self, words, piece_word, piece_vectors, keep):
        by_word = {}
        for i, w in enumerate(piece_word):
            if w is not None:
                by_word.setdefault(w, []).append(i)
        for w, rows in by_word.items():
            word = words[w]
            if word not in keep:
                continue
            occurrence = np.asarray(piece_vectors)[rows].mean(axis=0)
            if word in self.sums:
                self.sums[word] = self.sums[word] + occurrence
                self.counts[word] += 1
            else:
                self.sums[word] = occurrence.astype(float)
                self.counts[word] = 1

    def vectors(self, normalize=True):
        out = {}
        for word, total in self.sums.items():
            v = total / self.counts[word]
            if normalize:
                n = np.linalg.norm(v)
                v = v / n if n else v
            out[word] = v
        return out


def contextual_word_vectors(sentence_words, keep, model_id, batch_size=32, max_length=256):
    """{word: unit vector} for the words in keep, from every sentence (a list of word lists) they occur in."""
    import torch
    from transformers import AutoModel, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModel.from_pretrained(model_id)
    model.eval()
    limit = min(max_length, getattr(tokenizer, "model_max_length", max_length) or max_length)
    acc = Accumulator()
    todo = [words for words in sentence_words if words and keep.intersection(words)]
    for b in range(0, len(todo), batch_size):
        batch = todo[b : b + batch_size]
        joined = [join_words(words) for words in batch]
        enc = tokenizer(
            [text for text, _ in joined],
            return_offsets_mapping=True,
            return_special_tokens_mask=True,
            truncation=True,
            max_length=limit,
            padding=True,
            return_tensors="pt",
        )
        offsets = enc.pop("offset_mapping").tolist()
        special = enc.pop("special_tokens_mask").tolist()
        with torch.no_grad():
            hidden = model(**enc).last_hidden_state.numpy()
        mask = enc["attention_mask"].tolist()
        for k, (words, (_text, spans)) in enumerate(zip(batch, joined, strict=True)):
            n = sum(mask[k])  # padding is at the end
            pieces = piece_words(offsets[k][:n], spans, [bool(s) for s in special[k][:n]])
            acc.add(words, pieces, hidden[k][:n], keep)
    return acc.vectors(), acc.counts
