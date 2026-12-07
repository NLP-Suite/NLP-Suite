"""F-coref coreference inference, vendored from fastcoref 2.1.6 (https://github.com/shon-otmazgin/fastcoref).

Why it is here (1.6.52): fastcoref has had no release since 2023. On transformers 5 it would not load without a patch,
and it required the `datasets` package (with pyarrow, dill, multiprocess, xxhash: 110 MB of the zip) only to sort and
batch the input texts. This module is its inference path for the F-coref model (biu-nlp/f-coref), which is all the
NLP Suite uses (coreference_neural_util.fastcoref_coref), changed only where noted:
  - plain lists of dicts instead of datasets.Dataset (_create_dataset, DynamicBatchSampler);
  - FCorefModel calls post_init() (transformers 5 sets all_tied_weights_keys there; init_weights() alone did not);
  - training-only code removed: gold clusters, the loss, the trainer, metrics, LingMess, the spaCy component;
  - no logging.basicConfig at import (fastcoref configured the root logger of the whole process) and no tqdm bar.
The model's computation is unchanged; tests/test_fastcoref_vendored.py checks the parts that are pure Python, and the
sweep recipe coreference_BERT_fastcoref compares clusters with the last release.

One file because the build copies src/*.py only.

fastcoref is released under the MIT License:

    MIT License

    Copyright (c) 2022 Shon Otmazgin

    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights
    to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.
"""
# ruff: noqa (third-party code kept close to the original so it can be compared with it)
# pyright: basic

import logging
import math
import random

import numpy as np

logger = logging.getLogger(__name__)

MODEL_ID = "biu-nlp/f-coref"


# ---------------------------------------------------------------------------------------------- pure helpers (util.py)


def encode(batch, tokenizer, nlp):
    """batch: {"text": [...]} (spaCy tokenizes) or {"tokens": [[...], ...]} (pretokenized)."""
    if nlp is not None:
        tokenized_texts = tokenize_with_spacy(batch["text"], nlp)
    else:
        tokenized_texts = {"tokens": batch["tokens"]}
        tokenized_texts["offset_mapping"] = [
            (list(zip(range(len(tokens)), range(1, 1 + len(tokens))))) for tokens in tokenized_texts["tokens"]
        ]
    encoded_batch = tokenizer(
        tokenized_texts["tokens"],
        add_special_tokens=True,
        is_split_into_words=True,
        return_length=True,
        return_attention_mask=False,
    )
    return {
        "tokens": tokenized_texts["tokens"],
        "input_ids": encoded_batch["input_ids"],
        "length": encoded_batch["length"],
        # bpe token -> spacy tokens
        "subtoken_map": [enc.word_ids for enc in encoded_batch.encodings],
        "new_token_map": [list(range(len(tokens))) for tokens in tokenized_texts["tokens"]],
        # spacy tokens -> text char
        "offset_mapping": tokenized_texts["offset_mapping"],
    }


def tokenize_with_spacy(texts, nlp):
    def handle_doc(doc):
        tokens = []
        offset_mapping = []
        for tok in doc:
            tokens.append(tok.text)
            offset_mapping.append((tok.idx, tok.idx + len(tok.text)))
        return tokens, offset_mapping

    tokenized_texts = {"tokens": [], "offset_mapping": []}
    disabled_pipe_names = [pipe_name for pipe_name in nlp.pipe_names if pipe_name not in ["tok2vec"]]
    for doc in nlp.pipe(texts, disable=disabled_pipe_names):
        tokens, offset_mapping = handle_doc(doc)
        tokenized_texts["tokens"].append(tokens)
        tokenized_texts["offset_mapping"].append(offset_mapping)
    return tokenized_texts


def align_to_char_level(span_starts, span_ends, token_to_char, subtoken_map=None, new_token_map=None):
    char_map = {}
    reverse_char_map = {}
    for idx, (start, end) in enumerate(zip(span_starts, span_ends)):
        new_start, new_end = start.copy(), end.copy()

        try:
            if subtoken_map is not None:
                new_start, new_end = subtoken_map[new_start], subtoken_map[new_end]
                if new_start is None or new_end is None:
                    # this is a special token index
                    char_map[(start, end)] = None, None
                    continue
            if new_token_map is not None:
                new_start, new_end = new_token_map[new_start], new_token_map[new_end]
            new_start, new_end = token_to_char[new_start][0], token_to_char[new_end][1]
            char_map[(start, end)] = idx, (new_start, new_end)
            reverse_char_map[(new_start, new_end)] = idx, (start, end)
        except IndexError:
            # this is padding index
            char_map[(start, end)] = None, None
            continue

    return char_map, reverse_char_map


def create_clusters(mention_to_antecedent):
    # Note: mention_to_antecedent is a numpy array
    clusters, mention_to_cluster = [], {}
    for mention, antecedent in mention_to_antecedent:
        mention, antecedent = tuple(mention), tuple(antecedent)
        if antecedent in mention_to_cluster:
            cluster_idx = mention_to_cluster[antecedent]
            if mention not in clusters[cluster_idx]:
                clusters[cluster_idx].append(mention)
                mention_to_cluster[mention] = cluster_idx
        elif mention in mention_to_cluster:
            cluster_idx = mention_to_cluster[mention]
            if antecedent not in clusters[cluster_idx]:
                clusters[cluster_idx].append(antecedent)
                mention_to_cluster[antecedent] = cluster_idx
        else:
            cluster_idx = len(clusters)
            mention_to_cluster[mention] = cluster_idx
            mention_to_cluster[antecedent] = cluster_idx
            clusters.append([antecedent, mention])

    return [tuple(cluster) for cluster in clusters]


def create_mention_to_antecedent(span_starts, span_ends, coref_logits):
    batch_size, n_spans, _ = coref_logits.shape

    max_antecedents = coref_logits.argmax(axis=-1)
    doc_indices, mention_indices = np.nonzero(max_antecedents < n_spans)  # indices where antecedent is not null.
    antecedent_indices = max_antecedents[max_antecedents < n_spans]
    span_indices = np.stack([span_starts, span_ends], axis=-1)

    mentions = span_indices[doc_indices, mention_indices]
    antecedents = span_indices[doc_indices, antecedent_indices]
    mention_to_antecedent = np.stack([mentions, antecedents], axis=1)

    return doc_indices, mention_to_antecedent


def rows_by_length(columns):
    """{"text": [...], "length": [...], ...} -> one dict per text, shortest first (datasets' .sort("length"):
    stable, so texts of equal length keep their order)."""
    keys = list(columns)
    rows = [dict(zip(keys, values)) for values in zip(*(columns[k] for k in keys))]
    return sorted(rows, key=lambda row: row["length"])


class DynamicBatchSampler:
    """Batches of examples (dicts, shortest first) whose padded length stays under max_tokens."""

    def __init__(self, rows, collator, max_tokens, max_segment_len, max_doc_len=None):
        self.max_tokens = max_tokens
        self.dataset = rows
        self.collator = collator
        self.max_segment_len = max_segment_len
        self.max_doc_len = max_doc_len

    def __iter__(self):
        batch = []
        per_example_batch_len = 0
        for example in self.dataset:
            if self.max_doc_len is not None and example["length"] > self.max_doc_len:
                logger.info(f"Skipping doc with len {example['length']}. max_doc_len is {self.max_doc_len}")
                continue
            if not batch:
                per_example_batch_len = self.calc_effective_per_example_batch_len(example["length"])
            elif (len(batch) + 1) * per_example_batch_len > self.max_tokens:
                yield self.collator(batch)
                batch = []
                per_example_batch_len = self.calc_effective_per_example_batch_len(example["length"])
            batch.append(example)
        if len(batch) > 0:
            yield self.collator(batch)

    def calc_effective_per_example_batch_len(self, example_len):
        return math.ceil(example_len / self.max_segment_len) * self.max_segment_len


class CorefResult:
    def __init__(self, text, clusters, char_map, reverse_char_map, coref_logit, text_idx):
        self.text = text
        self.clusters = clusters
        self.char_map = char_map
        self.reverse_char_map = reverse_char_map
        self.coref_logit = coref_logit
        self.text_idx = text_idx

    def get_clusters(self, as_strings=True):
        if not as_strings:
            return [[self.char_map[mention][1] for mention in cluster] for cluster in self.clusters]

        return [
            [
                self.text[self.char_map[mention][1][0] : self.char_map[mention][1][1]]
                for mention in cluster
                if None not in self.char_map[mention]
            ]
            for cluster in self.clusters
        ]

    def __repr__(self):
        text_to_print = f"{self.text[:50]}..." if len(self.text) > 50 else self.text
        return f'CorefResult(text="{text_to_print}", clusters={self.get_clusters()})'


# --------------------------------------------------------------------------------- torch parts (imported when used)


def _model_classes():
    import torch
    from torch.nn import Dropout, LayerNorm, Linear, Module
    from transformers import AutoModel, BertPreTrainedModel
    from transformers.activations import ACT2FN

    def mask_tensor(t, mask):
        t = t + ((1.0 - mask.float()) * -10000.0)
        return torch.clamp(t, min=-10000.0, max=10000.0)

    # took from: https://github.com/yuvalkirstain/s2e-coref
    class FullyConnectedLayer(Module):
        def __init__(self, config, input_dim, output_dim, dropout_prob):
            super().__init__()
            self.input_dim = input_dim
            self.output_dim = output_dim
            self.dropout_prob = dropout_prob

            self.dense = Linear(self.input_dim, self.output_dim)
            self.layer_norm = LayerNorm(self.output_dim, eps=config.layer_norm_eps)
            self.activation_func = ACT2FN[config.hidden_act]
            self.dropout = Dropout(self.dropout_prob)

        def forward(self, inputs):
            temp = self.dense(inputs)
            temp = self.activation_func(temp)
            temp = self.layer_norm(temp)
            return self.dropout(temp)

    class FCorefModel(BertPreTrainedModel):
        def __init__(self, config):
            super().__init__(config)
            self.max_span_length = config.coref_head["max_span_length"]
            self.top_lambda = config.coref_head["top_lambda"]
            self.ffnn_size = config.coref_head["ffnn_size"]
            self.dropout_prob = config.coref_head["dropout_prob"]

            base_model = AutoModel.from_config(config)
            FCorefModel.base_model_prefix = base_model.base_model_prefix
            FCorefModel.config_class = base_model.config_class
            setattr(self, self.base_model_prefix, base_model)

            self.start_mention_mlp = FullyConnectedLayer(config, config.hidden_size, self.ffnn_size, self.dropout_prob)
            self.end_mention_mlp = FullyConnectedLayer(config, config.hidden_size, self.ffnn_size, self.dropout_prob)

            self.start_coref_mlp = FullyConnectedLayer(config, config.hidden_size, self.ffnn_size, self.dropout_prob)
            self.end_coref_mlp = FullyConnectedLayer(config, config.hidden_size, self.ffnn_size, self.dropout_prob)

            self.mention_start_classifier = Linear(self.ffnn_size, 1)
            self.mention_end_classifier = Linear(self.ffnn_size, 1)
            self.mention_s2e_classifier = Linear(self.ffnn_size, self.ffnn_size)

            self.antecedent_s2s_classifier = Linear(self.ffnn_size, self.ffnn_size)
            self.antecedent_e2e_classifier = Linear(self.ffnn_size, self.ffnn_size)
            self.antecedent_s2e_classifier = Linear(self.ffnn_size, self.ffnn_size)
            self.antecedent_e2s_classifier = Linear(self.ffnn_size, self.ffnn_size)

            # was self.init_weights(); post_init() also sets what transformers 5's from_pretrained reads
            self.post_init()

        def _get_span_mask(self, batch_size, k, max_k):
            size = (batch_size, max_k)
            idx = torch.arange(max_k, device=self.device).unsqueeze(0).expand(size)
            len_expanded = k.unsqueeze(1).expand(size)
            return (idx < len_expanded).int()

        def _prune_topk_mentions(self, mention_logits, attention_mask):
            batch_size, seq_length, _ = mention_logits.size()
            actual_seq_lengths = torch.sum(attention_mask, dim=-1)  # [batch_size]

            k = (actual_seq_lengths * self.top_lambda).int()  # [batch_size]
            max_k = int(torch.max(k))  # the k for the largest input in the batch, we will need to pad

            _, topk_1d_indices = torch.topk(mention_logits.view(batch_size, -1), dim=-1, k=max_k)

            span_mask = self._get_span_mask(batch_size, k, max_k)  # [batch_size, max_k]
            # drop the invalid indices and set them to the last index
            topk_1d_indices = (topk_1d_indices * span_mask) + (1 - span_mask) * ((seq_length**2) - 1)
            # sorting for coref mention order
            sorted_topk_1d_indices, _ = torch.sort(topk_1d_indices, dim=-1)  # [batch_size, max_k]

            topk_mention_start_ids = torch.div(sorted_topk_1d_indices, seq_length, rounding_mode="floor")
            topk_mention_end_ids = sorted_topk_1d_indices % seq_length  # [batch_size, max_k]

            topk_mention_logits = mention_logits[
                torch.arange(batch_size).unsqueeze(-1).expand(batch_size, max_k),
                topk_mention_start_ids,
                topk_mention_end_ids,
            ]  # [batch_size, max_k]

            # antecedent scores - rows mentions, cols coref mentions
            topk_mention_logits = topk_mention_logits.unsqueeze(-1) + topk_mention_logits.unsqueeze(-2)

            return topk_mention_start_ids, topk_mention_end_ids, span_mask, topk_mention_logits

        def _mask_antecedent_logits(self, antecedent_logits, span_mask):
            # for each pair of spans (i,j): is j a candidate for being antecedent of i?
            antecedents_mask = torch.ones_like(antecedent_logits, dtype=self.dtype).tril(diagonal=-1)
            antecedents_mask = antecedents_mask * span_mask.unsqueeze(-1)  # [batch_size, k, k]
            return mask_tensor(antecedent_logits, antecedents_mask)

        def _get_mention_mask(self, mention_logits_or_weights):
            mention_mask = torch.ones_like(mention_logits_or_weights, dtype=self.dtype)
            mention_mask = mention_mask.triu(diagonal=0)
            return mention_mask.tril(diagonal=self.max_span_length - 1)

        def _calc_mention_logits(self, start_mention_reps, end_mention_reps):
            start_mention_logits = self.mention_start_classifier(start_mention_reps).squeeze(-1)
            end_mention_logits = self.mention_end_classifier(end_mention_reps).squeeze(-1)

            temp = self.mention_s2e_classifier(start_mention_reps)
            joint_mention_logits = torch.matmul(temp, end_mention_reps.permute([0, 2, 1]))

            mention_logits = (
                joint_mention_logits + start_mention_logits.unsqueeze(-1) + end_mention_logits.unsqueeze(-2)
            )
            mention_mask = self._get_mention_mask(mention_logits)
            return mask_tensor(mention_logits, mention_mask)

        def _calc_coref_logits(self, top_k_start_coref_reps, top_k_end_coref_reps):
            temp = self.antecedent_s2s_classifier(top_k_start_coref_reps)
            top_k_s2s_coref_logits = torch.matmul(temp, top_k_start_coref_reps.permute([0, 2, 1]))

            temp = self.antecedent_e2e_classifier(top_k_end_coref_reps)
            top_k_e2e_coref_logits = torch.matmul(temp, top_k_end_coref_reps.permute([0, 2, 1]))

            temp = self.antecedent_s2e_classifier(top_k_start_coref_reps)
            top_k_s2e_coref_logits = torch.matmul(temp, top_k_end_coref_reps.permute([0, 2, 1]))

            temp = self.antecedent_e2s_classifier(top_k_end_coref_reps)
            top_k_e2s_coref_logits = torch.matmul(temp, top_k_start_coref_reps.permute([0, 2, 1]))

            return top_k_s2e_coref_logits + top_k_e2s_coref_logits + top_k_s2s_coref_logits + top_k_e2e_coref_logits

        def forward_transformer(self, batch):
            input_ids = batch["input_ids"]
            attention_mask = batch["attention_mask"]

            docs, segments, segment_len = input_ids.size()
            input_ids, attention_mask = input_ids.view(-1, segment_len), attention_mask.view(-1, segment_len)

            outputs = self.base_model(input_ids, attention_mask=attention_mask)
            sequence_output = outputs.last_hidden_state

            attention_mask = attention_mask.view((docs, segments * segment_len))  # [docs, seq_len]
            sequence_output = sequence_output.view((docs, segments * segment_len, -1))  # [docs, seq_len, dim]

            leftovers_ids, leftovers_mask = batch["leftovers"]["input_ids"], batch["leftovers"]["attention_mask"]
            if len(leftovers_ids) > 0:
                res_outputs = self.base_model(leftovers_ids, attention_mask=leftovers_mask)
                res_sequence_output = res_outputs.last_hidden_state

                attention_mask = torch.cat([attention_mask, leftovers_mask], dim=1)
                sequence_output = torch.cat([sequence_output, res_sequence_output], dim=1)

            return sequence_output, attention_mask

        def forward(self, batch, return_all_outputs=False):
            sequence_output, attention_mask = self.forward_transformer(batch)

            start_mention_reps = self.start_mention_mlp(sequence_output)
            end_mention_reps = self.end_mention_mlp(sequence_output)

            start_coref_reps = self.start_coref_mlp(sequence_output)
            end_coref_reps = self.end_coref_mlp(sequence_output)

            mention_logits = self._calc_mention_logits(start_mention_reps, end_mention_reps)

            mention_start_ids, mention_end_ids, span_mask, topk_mention_logits = self._prune_topk_mentions(
                mention_logits, attention_mask
            )

            batch_size, _, dim = start_coref_reps.size()
            max_k = mention_start_ids.size(-1)
            size = (batch_size, max_k, dim)

            topk_start_coref_reps = torch.gather(
                start_coref_reps, dim=1, index=mention_start_ids.unsqueeze(-1).expand(size)
            )
            topk_end_coref_reps = torch.gather(end_coref_reps, dim=1, index=mention_end_ids.unsqueeze(-1).expand(size))
            coref_logits = self._calc_coref_logits(topk_start_coref_reps, topk_end_coref_reps)

            final_logits = topk_mention_logits + coref_logits
            final_logits = self._mask_antecedent_logits(final_logits, span_mask)
            # adding zero logits for null span
            final_logits = torch.cat((final_logits, torch.zeros((batch_size, max_k, 1), device=self.device)), dim=-1)

            if return_all_outputs:
                return (mention_start_ids, mention_end_ids, mention_logits, final_logits)
            return tuple()

    class LeftOversCollator:
        def __init__(self, tokenizer, device, max_segment_len):
            self.tokenizer = tokenizer
            self.device = device
            self.max_segment_len = max_segment_len

        def __call__(self, batch):
            # pad to the longest doc in the batch
            batch = self.tokenizer.pad(batch)
            batch["leftovers"] = {"input_ids": [], "attention_mask": []}

            # break down to segments of segment len
            input_ids = [
                [ids[i : i + self.max_segment_len] for i in range(0, len(ids), self.max_segment_len)]
                for ids in batch["input_ids"]
            ]
            attention_mask = [
                [mask[i : i + self.max_segment_len] for i in range(0, len(mask), self.max_segment_len)]
                for mask in batch["attention_mask"]
            ]

            # more than 1 segment and the last shorter than segment_len: leftovers
            if len(input_ids[0]) > 1 and len(input_ids[0][-1]) < self.max_segment_len:
                batch["leftovers"]["input_ids"] = torch.tensor([ids[-1] for ids in input_ids], device=self.device)
                batch["leftovers"]["attention_mask"] = torch.tensor(
                    [mask[-1] for mask in attention_mask], device=self.device
                )
                input_ids = [ids[:-1] for ids in input_ids]
                attention_mask = [mask[:-1] for mask in attention_mask]

            batch["input_ids"] = torch.tensor(input_ids, device=self.device)
            batch["attention_mask"] = torch.tensor(attention_mask, device=self.device)
            return batch

    return torch, FCorefModel, LeftOversCollator


class FCoref:
    """fastcoref's FCoref: FCoref(device=...).predict(texts=[...]) -> [CorefResult]."""

    def __init__(self, model_name_or_path=MODEL_ID, device=None, nlp="en_core_web_sm"):
        import spacy
        import transformers
        from transformers import AutoConfig, AutoTokenizer

        torch, FCorefModel, LeftOversCollator = _model_classes()
        self._torch = torch
        self.seed = 42
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))

        config = AutoConfig.from_pretrained(model_name_or_path)
        self.max_segment_len = config.coref_head["max_segment_len"]
        self.max_doc_len = config.coref_head.get("max_doc_len")

        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name_or_path, use_fast=True, add_prefix_space=True, verbose=False
        )
        self.collator = LeftOversCollator(
            tokenizer=self.tokenizer, device=self.device, max_segment_len=self.max_segment_len
        )
        self.nlp = spacy.load(nlp, exclude=["tagger", "parser", "lemmatizer", "ner", "textcat"])

        self.model = FCorefModel.from_pretrained(model_name_or_path, config=config)
        self.model.to(self.device)

        random.seed(self.seed)
        np.random.seed(self.seed)
        torch.manual_seed(self.seed)
        if torch.cuda.device_count() > 0:
            torch.cuda.manual_seed_all(self.seed)
        transformers.logging.set_verbosity_error()

    def _batch_inference(self, batch):
        texts = batch["text"]
        subtoken_map = batch["subtoken_map"]
        token_to_char = batch["offset_mapping"]
        idxs = batch["idx"]
        with self._torch.no_grad():
            outputs = self.model(batch, return_all_outputs=True)

        span_starts, span_ends, mention_logits, coref_logits = tuple(t.cpu().numpy() for t in outputs)
        doc_indices, mention_to_antecedent = create_mention_to_antecedent(span_starts, span_ends, coref_logits)

        results = []
        for i in range(len(texts)):
            doc_mention_to_antecedent = mention_to_antecedent[np.nonzero(doc_indices == i)]
            predicted_clusters = create_clusters(doc_mention_to_antecedent)
            char_map, reverse_char_map = align_to_char_level(
                span_starts[i], span_ends[i], token_to_char[i], subtoken_map[i]
            )
            results.append(
                CorefResult(
                    text=texts[i],
                    clusters=predicted_clusters,
                    char_map=char_map,
                    reverse_char_map=reverse_char_map,
                    coref_logit=coref_logits[i],
                    text_idx=idxs[i],
                )
            )
        return results

    def predict(self, texts, max_tokens_in_batch=10000):
        """texts: a string or a list of strings. Returns one CorefResult per string (a list for a list)."""
        is_batched = isinstance(texts, (list, tuple))
        if not is_batched:
            texts = [texts]
        columns = {"text": list(texts), "idx": list(range(len(texts)))}
        columns.update(encode({"text": columns["text"]}, self.tokenizer, self.nlp))
        batches = DynamicBatchSampler(
            rows_by_length(columns),
            collator=self.collator,
            max_tokens=max_tokens_in_batch,
            max_segment_len=self.max_segment_len,
            max_doc_len=self.max_doc_len,
        )
        self.model.eval()
        results = []
        for batch in batches:
            results.extend(self._batch_inference(batch))
        preds = sorted(results, key=lambda res: res.text_idx)
        return preds if is_batched else preds[0]
