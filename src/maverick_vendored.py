"""Maverick coreference inference, vendored from maverick-coref 1.0.7 (https://github.com/SapienzaNLP/maverick-coref),
the MES model of Martinelli, Barba and Navigli, "Maverick: Efficient and Accurate Coreference Resolution Defying
Recent Trends", ACL 2024 (https://aclanthology.org/2024.acl-long.722).

Why it is here (1.6.57): on LitBank's ten held-out novels Maverick with its LitBank weights scored 75.0 CoNLL F1,
against 60.6 for fastcoref and 71.4 for Stanza (docs/reference.md, Models). The PyPI package pins
protobuf 3.20, nltk 3.8.1 and sentencepiece 0.2.0 and pulls hydra and pytorch-lightning, so its inference path is
copied here instead, changed only where noted:
  - the checkpoint (a pytorch-lightning file) is read by torch.load with a restricted unpickler: tensors, plain
    containers and omegaconf's config objects (read as plain dicts), nothing else, so neither hydra, lightning nor
    omegaconf is needed and a checkpoint cannot run code;
  - the encoder is built from its config (AutoModel.from_config) and filled from the checkpoint, instead of
    downloading DeBERTa-v3-large's own weights (870 MB) only to overwrite them;
  - words are split with spaCy's rule-based English tokenizer (spacy.blank), the tokenizer of en_core_web_sm without
    its pipeline, which the original loaded (and downloaded) for that alone;
  - character offsets are found in the text (_char_offsets); the original assumed one space between sentences, so
    after a line break or two spaces every offset in the rest of the text was wrong;
  - eos_mask fills each sentence's block by slicing, not cell by cell in Python (same matrix);
  - training-only code removed: losses, gold mentions and clusters, the long-document variant, the S2E and
    incremental models.
The model's computation is unchanged. tests/test_maverick_vendored.py checks the parts that are pure Python.

One file because the build copies src/*.py only.

maverick-coref and its model weights are released under the Creative Commons Attribution-NonCommercial-ShareAlike
4.0 International licence (CC BY-NC-SA 4.0); this file, an adaptation of it, is under the same licence, whose text is
lib/LICENSE-maverick-coref.txt. Copyright (c) 2024 Giuliano Martinelli, Edoardo Barba and Roberto Navigli
(Sapienza NLP). Non-commercial use only: the NLP Suite is a non-commercial research tool (Cora, 7 Dec 2026).
"""
# ruff: noqa (third-party code kept close to the original so it can be compared with it)

import collections
import pickle
import typing

import numpy as np

MODEL_ID = "sapienzanlp/maverick-mes-litbank"
CHECKPOINT_FILE = "weights.ckpt"

# ------------------------------------------------------------------------------------------- constants (constants.py)
PRONOUNS_GROUPS = {
    "i": 0,
    "me": 0,
    "my": 0,
    "mine": 0,
    "myself": 0,
    "you": 1,
    "your": 1,
    "yours": 1,
    "yourself": 1,
    "yourselves": 1,
    "he": 2,
    "him": 2,
    "his": 2,
    "himself": 2,
    "she": 3,
    "her": 3,
    "hers": 3,
    "herself": 3,
    "it": 4,
    "its": 4,
    "itself": 4,
    "we": 5,
    "us": 5,
    "our": 5,
    "ours": 5,
    "ourselves": 5,
    "they": 6,
    "them": 6,
    "their": 6,
    "themselves": 6,
    "that": 7,
    "this": 7,
}
STOPWORDS = {
    "'s",
    "a",
    "all",
    "an",
    "and",
    "at",
    "for",
    "from",
    "in",
    "into",
    "more",
    "of",
    "on",
    "or",
    "some",
    "the",
    "these",
    "those",
}
CATEGORIES = {"pron-pron-comp": 0, "pron-pron-no-comp": 1, "pron-ent": 2, "match": 3, "contain": 4, "other": 5}


# ------------------------------------------------------------------------------------------------ helpers (util.py)
def get_category_id(mention, antecedent):
    mention, mention_pronoun_id = mention
    antecedent, antecedent_pronoun_id = antecedent

    if mention_pronoun_id > -1 and antecedent_pronoun_id > -1:
        if mention_pronoun_id == antecedent_pronoun_id:
            return CATEGORIES["pron-pron-comp"]
        else:
            return CATEGORIES["pron-pron-no-comp"]

    if mention_pronoun_id > -1 or antecedent_pronoun_id > -1:
        return CATEGORIES["pron-ent"]

    if mention == antecedent:
        return CATEGORIES["match"]

    union = mention.union(antecedent)
    if len(union) == max(len(mention), len(antecedent)):
        return CATEGORIES["contain"]

    return CATEGORIES["other"]


def get_pronoun_id(span):
    if len(span) == 1:
        span = list(span)
        if span[0] in PRONOUNS_GROUPS:
            return PRONOUNS_GROUPS[span[0]]
    return -1


def flatten(l):
    return [item for sublist in l for item in sublist]


def original_token_offsets(clusters, subtoken_map, new_token_map):
    return [
        tuple(
            [
                (
                    new_token_map[subtoken_map[start]],
                    new_token_map[subtoken_map[end]],
                )
                for start, end in cluster
                if subtoken_map[start] is not None
                and subtoken_map[end] is not None  # only happens first evals, model predicts <s> as mentions
                and new_token_map[subtoken_map[start]]
                is not None  # it happens very rarely that in some weidly formatted sentences the model predicts the speaker name as a possible mention
            ]
        )
        for cluster in clusters
    ]


def create_clusters(m2a, singletons):
    # Note: mention_to_antecedent is a numpy array (no clusters given in advance: the add argument is gone)
    clusters, mention_to_cluster = [], {}
    for mention, antecedent in m2a:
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

    clusters = [tuple(cluster) for cluster in clusters]
    if len(singletons) != 0:
        clust = []
        while len(clusters) != 0 or len(singletons) != 0:
            if len(singletons) == 0:
                clust.append(clusters[0])
                clusters = clusters[1:]
            elif len(clusters) == 0:
                clust.append(tuple([tuple(singletons[0])]))
                singletons = singletons[1:]
            elif singletons[0][0] < sorted(clusters[0], key=lambda x: x[0])[0][0]:
                clust.append(tuple([tuple(singletons[0])]))
                singletons = singletons[1:]
            else:
                clust.append(clusters[0])
                clusters = clusters[1:]
        return clust
    return clusters


def _model_classes():
    """Maverick's torch modules, defined when the model is loaded (importing this module needs no torch)."""
    import math

    import torch
    from torch import nn
    from torch.nn import GELU, Dropout, LayerNorm, Linear, Module, init

    class FullyConnectedLayer(Module):
        def __init__(self, input_dim, output_dim, hidden_size, dropout_prob):
            super(FullyConnectedLayer, self).__init__()
            self.input_dim = input_dim
            self.output_dim = output_dim
            self.dropout_prob = dropout_prob

            self.dense1 = Linear(self.input_dim, hidden_size)
            self.dense = Linear(hidden_size, self.output_dim)
            self.layer_norm = LayerNorm(hidden_size)
            self.activation_func = GELU()
            self.dropout = Dropout(self.dropout_prob)

        def forward(self, inputs):
            temp = inputs
            temp = self.dense1(temp)
            temp = self.dropout(temp)
            temp = self.activation_func(temp)
            temp = self.layer_norm(temp)
            temp = self.dense(temp)
            return temp

    class RepresentationLayer(torch.nn.Module):
        # the MES model uses "FC" only; the other layer types are gone
        def __init__(self, type, input_dim, output_dim, hidden_dim, **kwargs) -> None:
            super(RepresentationLayer, self).__init__()
            self.hidden_dim = hidden_dim
            self.lt = type
            self.layer = FullyConnectedLayer(input_dim, output_dim, hidden_dim, dropout_prob=0.2)

        def forward(self, inputs):
            return self.layer(inputs)

    # ------------------------------------------------------------------------------------ the MES model (model_mes.py)
    class Maverick_mes(torch.nn.Module):
        def __init__(self, encoder_config, span_representation="concat_start_end"):
            super().__init__()
            from transformers import AutoModel

            # document transformer encoder: built from its config, the weights come from the checkpoint
            self.encoder_hf_model_name = encoder_config.name_or_path
            self.encoder = AutoModel.from_config(encoder_config)
            self.encoder_config = encoder_config
            self.encoder.resize_token_embeddings(self.encoder.embeddings.word_embeddings.num_embeddings + 3)

            # span representation, now is concat_start_end
            self.span_representation = span_representation
            self.representation_layer_type = "FC"  # fullyconnected
            self.token_hidden_size = self.encoder_config.hidden_size

            # if span representation method is to concatenate start and end, a mention hidden size will be 2*token_hidden_size
            if self.span_representation == "concat_start_end":
                self.mention_hidden_size = self.token_hidden_size * 2

            self.num_cats = len(CATEGORIES) + 1  # +1 for ALL
            self.all_cats_size = self.token_hidden_size * self.num_cats

            self.coref_start_all_mlps = RepresentationLayer(
                type=self.representation_layer_type,
                input_dim=self.token_hidden_size,
                output_dim=self.all_cats_size,
                hidden_dim=self.mention_hidden_size,
            )

            self.coref_end_all_mlps = RepresentationLayer(
                type=self.representation_layer_type,
                input_dim=self.token_hidden_size,
                output_dim=self.all_cats_size,
                hidden_dim=self.mention_hidden_size,
            )

            self.antecedent_s2s_all_weights = nn.Parameter(
                torch.empty((self.num_cats, self.token_hidden_size, self.token_hidden_size))
            )
            self.antecedent_e2e_all_weights = nn.Parameter(
                torch.empty((self.num_cats, self.token_hidden_size, self.token_hidden_size))
            )
            self.antecedent_s2e_all_weights = nn.Parameter(
                torch.empty((self.num_cats, self.token_hidden_size, self.token_hidden_size))
            )
            self.antecedent_e2s_all_weights = nn.Parameter(
                torch.empty((self.num_cats, self.token_hidden_size, self.token_hidden_size))
            )

            self.antecedent_s2s_all_biases = nn.Parameter(torch.empty((self.num_cats, self.token_hidden_size)))
            self.antecedent_e2e_all_biases = nn.Parameter(torch.empty((self.num_cats, self.token_hidden_size)))
            self.antecedent_s2e_all_biases = nn.Parameter(torch.empty((self.num_cats, self.token_hidden_size)))
            self.antecedent_e2s_all_biases = nn.Parameter(torch.empty((self.num_cats, self.token_hidden_size)))

            # mention extraction layers
            self.start_token_representation = RepresentationLayer(
                type=self.representation_layer_type,
                input_dim=self.token_hidden_size,
                output_dim=self.token_hidden_size,
                hidden_dim=self.token_hidden_size,
            )
            self.end_token_representation = RepresentationLayer(
                type=self.representation_layer_type,
                input_dim=self.token_hidden_size,
                output_dim=self.token_hidden_size,
                hidden_dim=self.token_hidden_size,
            )
            # models probability to be the start of a mention
            self.start_token_classifier = RepresentationLayer(
                type=self.representation_layer_type,
                input_dim=self.token_hidden_size,
                output_dim=1,
                hidden_dim=self.token_hidden_size,
            )
            # model mention probability from start and end representations
            self.start_end_classifier = RepresentationLayer(
                type=self.representation_layer_type,
                input_dim=self.mention_hidden_size,
                output_dim=1,
                hidden_dim=self.token_hidden_size,
            )
            self.reset_parameters()

        def reset_parameters(self) -> None:
            W = [
                self.antecedent_s2s_all_weights,
                self.antecedent_e2e_all_weights,
                self.antecedent_s2e_all_weights,
                self.antecedent_e2s_all_weights,
            ]
            B = [
                self.antecedent_s2s_all_biases,
                self.antecedent_e2e_all_biases,
                self.antecedent_s2e_all_biases,
                self.antecedent_e2s_all_biases,
            ]
            for w, b in zip(W, B):
                init.kaiming_uniform_(w, a=math.sqrt(5))
                fan_in, _ = init._calculate_fan_in_and_fan_out(w)
                bound = 1 / math.sqrt(fan_in) if fan_in > 0 else 0
                init.uniform_(b, -bound, bound)

        # takes last_hidden_states and eos_mask (inference: no gold starts or mentions, no losses)
        def eos_mention_extraction(self, lhs, eos_mask):
            start_idxs = []
            mention_idxs = []

            for bidx in range(0, lhs.shape[0]):
                lhs_batch = lhs[bidx]  # SEQ_LEN X HIDD_DIM
                eos_mask_batch = eos_mask[bidx]  # SEQ_LEN X SEQ_LEN

                # compute start logits
                start_logits_batch = self.start_token_classifier(lhs_batch).squeeze(-1)  # SEQ_LEN

                # compute start positions
                start_idxs_batch = (torch.sigmoid(start_logits_batch) > 0.5).nonzero(as_tuple=False).squeeze(-1)
                start_idxs.append(start_idxs_batch.detach().clone())

                # contains all possible start end indices pairs, i.e. for all starts, all possible ends looking at EOS index
                possibles_start_end_idxs = (eos_mask_batch[start_idxs_batch] == 1).nonzero(as_tuple=False)  # STARTS x 2

                # this is to have reference respect to original positions
                possibles_start_end_idxs[:, 0] = start_idxs_batch[possibles_start_end_idxs[:, 0]]

                possible_start_idxs = possibles_start_end_idxs[:, 0]
                possible_end_idxs = possibles_start_end_idxs[:, 1]

                # extract start and end hidden states (named as in the original, where they are swapped)
                starts_hidden_states = lhs_batch[possible_end_idxs]  # start
                ends_hidden_states = lhs_batch[possible_start_idxs]  # end

                # concatenation of start to end representations created using a representation layer
                s2e_representations = torch.cat(
                    (
                        self.start_token_representation(starts_hidden_states),
                        self.end_token_representation(ends_hidden_states),
                    ),
                    dim=-1,
                )

                # classification of mentions
                s2e_logits = self.start_end_classifier(s2e_representations).squeeze(-1)

                # mention_start_idxs and mention_end_idxs
                mention_idxs.append(possibles_start_end_idxs[torch.sigmoid(s2e_logits) > 0.5].detach().clone())

            return start_idxs, mention_idxs

        def mes_span_clustering(
            self, mention_start_reps, mention_end_reps, mention_start_idxs, mention_end_idxs, mask, sing
        ):
            if mention_start_reps[0].shape[0] == 0:
                return []
            coref_logits = self._calc_coref_logits(mention_start_reps, mention_end_reps)
            coref_logits = coref_logits[0] * mask[0]

            coref_logits = torch.stack([matrix.tril().fill_diagonal_(0) for matrix in coref_logits]).unsqueeze(0)

            coref_logits = coref_logits.sum(dim=1)
            doc, m2a, singletons = self.create_mention_to_antecedent_singletons(
                mention_start_idxs, mention_end_idxs, coref_logits
            )
            if not sing:
                singletons = []
            return create_clusters(m2a, singletons)

        def transpose_for_scores(self, x):
            new_x_shape = x.size()[:-1] + (self.num_cats, self.token_hidden_size)
            x = x.view(*new_x_shape)
            return x.permute(0, 2, 1, 3)  # bnkf/bnlg

        def _calc_coref_logits(self, top_k_start_coref_reps, top_k_end_coref_reps):
            all_starts = self.transpose_for_scores(self.coref_start_all_mlps(top_k_start_coref_reps))
            all_ends = self.transpose_for_scores(self.coref_end_all_mlps(top_k_end_coref_reps))

            logits = (
                torch.einsum("bnkf, nfg, bnlg -> bnkl", all_starts, self.antecedent_s2s_all_weights, all_starts)
                + torch.einsum("bnkf, nfg, bnlg -> bnkl", all_ends, self.antecedent_e2e_all_weights, all_ends)
                + torch.einsum("bnkf, nfg, bnlg -> bnkl", all_starts, self.antecedent_s2e_all_weights, all_ends)
                + torch.einsum("bnkf, nfg, bnlg -> bnkl", all_ends, self.antecedent_e2s_all_weights, all_starts)
            )

            biases = (
                torch.einsum("bnkf, nf -> bnk", all_starts, self.antecedent_s2s_all_biases).unsqueeze(-2)
                + torch.einsum("bnkf, nf -> bnk", all_ends, self.antecedent_e2e_all_biases).unsqueeze(-2)
                + torch.einsum("bnkf, nf -> bnk", all_ends, self.antecedent_s2e_all_biases).unsqueeze(-2)
                + torch.einsum("bnkf, nf -> bnk", all_starts, self.antecedent_e2s_all_biases).unsqueeze(-2)
            )

            return logits + biases

        def _get_categories_labels(self, tokens, subtoken_map, new_token_map, span_starts, span_ends):
            max_k = span_starts.shape[0]

            doc_spans = []
            for start, end in zip(span_starts, span_ends):
                token_indices = [new_token_map[0][idx] for idx in set(subtoken_map[0][start : end + 1]) - {None}]
                span = {tokens[0][idx].lower() for idx in token_indices if idx is not None}
                pronoun_id = get_pronoun_id(span)
                doc_spans.append((span - STOPWORDS, pronoun_id))

            categories_labels = np.zeros((max_k, max_k)) - 1
            for i in range(max_k):
                for j in list(range(max_k))[:i]:
                    categories_labels[i, j] = get_category_id(doc_spans[i], doc_spans[j])

            categories_labels = torch.tensor(categories_labels, device=self.encoder.device).unsqueeze(0)
            categories_masks = [categories_labels == cat_id for cat_id in range(self.num_cats - 1)] + [
                categories_labels != -1
            ]
            categories_masks = torch.stack(categories_masks, dim=1).int()
            return categories_labels, categories_masks

        def create_mention_to_antecedent_singletons(self, span_starts, span_ends, coref_logits):
            span_starts = span_starts.unsqueeze(0)
            span_ends = span_ends.unsqueeze(0)
            bs, n_spans, _ = coref_logits.shape
            no_ant = 1 - torch.sum(torch.sigmoid(coref_logits) > 0.5, dim=-1).bool().float()
            # [batch_size, max_k, max_k + 1]
            coref_logits = torch.cat((coref_logits, no_ant.unsqueeze(-1)), dim=-1)

            span_starts = span_starts.detach().cpu()
            span_ends = span_ends.detach().cpu()
            max_antecedents = coref_logits.argmax(axis=-1).detach().cpu()
            doc_indices = np.nonzero(max_antecedents < n_spans)[:, 0]
            # indices where antecedent is not null.
            mention_indices = np.nonzero(max_antecedents < n_spans)[:, 1]

            antecedent_indices = max_antecedents[max_antecedents < n_spans]
            span_indices = np.stack([span_starts.detach().cpu(), span_ends.detach().cpu()], axis=-1)

            mentions = span_indices[doc_indices, mention_indices]
            antecedents = span_indices[doc_indices, antecedent_indices]
            non_mentions = np.nonzero(max_antecedents == n_spans)[:, 1]

            sing_indices = np.zeros_like(len(np.setdiff1d(non_mentions, antecedent_indices)))
            singletons = span_indices[sing_indices, np.setdiff1d(non_mentions, antecedent_indices)]

            if len(mentions.shape) == 1 and len(antecedents.shape) == 1:
                mention_to_antecedent = np.stack([mentions, antecedents], axis=0)
            else:
                mention_to_antecedent = np.stack([mentions, antecedents], axis=1)

            if len(mentions.shape) == 1:
                mention_to_antecedent = [mention_to_antecedent]

            if len(singletons.shape) == 1:
                singletons = [singletons]

            return doc_indices, mention_to_antecedent, singletons

        def forward(self, input_ids, attention_mask, eos_mask, tokens, subtoken_map, new_token_map, singletons=False):
            last_hidden_states = self.encoder(input_ids=input_ids, attention_mask=attention_mask)["last_hidden_state"]

            start_idxs, mention_idxs = self.eos_mention_extraction(lhs=last_hidden_states, eos_mask=eos_mask)
            mention_idxs = mention_idxs[0]
            mention_start_idxs = mention_idxs[:, 0]
            mention_end_idxs = mention_idxs[:, 1]
            mentions_start_hidden_states = torch.index_select(last_hidden_states, 1, mention_start_idxs)
            mentions_end_hidden_states = torch.index_select(last_hidden_states, 1, mention_end_idxs)

            _, categories_masks = self._get_categories_labels(
                tokens, subtoken_map, new_token_map, mention_start_idxs, mention_end_idxs
            )
            return self.mes_span_clustering(
                mentions_start_hidden_states,
                mentions_end_hidden_states,
                mention_start_idxs,
                mention_end_idxs,
                categories_masks,
                singletons,
            )

    return Maverick_mes


# --------------------------------------------------------------------- reading the checkpoint (no lightning, hydra)
class _ConfigObject:
    """Stands in for an omegaconf object in the checkpoint: its pickled state, read by _plain."""

    def __setstate__(self, state):
        self.state = state


_ALLOWED_NAMES = frozenset(
    {
        ("collections", "OrderedDict"),
        ("collections", "defaultdict"),
        ("__builtin__", "dict"),
        ("builtins", "dict"),
        ("__builtin__", "set"),
        ("builtins", "set"),
        ("typing", "Any"),
        ("torch._utils", "_rebuild_tensor_v2"),
        ("torch._utils", "_rebuild_parameter"),
        ("torch", "FloatStorage"),
        ("torch", "LongStorage"),
        ("torch", "Size"),
    }
)


def _allowed_globals():
    """What a checkpoint may hold besides omegaconf's config objects: tensors and plain containers."""
    import torch

    return {
        ("collections", "OrderedDict"): collections.OrderedDict,
        ("collections", "defaultdict"): collections.defaultdict,
        ("__builtin__", "dict"): dict,
        ("builtins", "dict"): dict,
        ("__builtin__", "set"): set,
        ("builtins", "set"): set,
        ("typing", "Any"): typing.Any,
        ("torch._utils", "_rebuild_tensor_v2"): torch._utils._rebuild_tensor_v2,
        ("torch._utils", "_rebuild_parameter"): torch._utils._rebuild_parameter,
        ("torch", "FloatStorage"): torch.FloatStorage,
        ("torch", "LongStorage"): torch.LongStorage,
        ("torch", "Size"): torch.Size,
    }


class _RestrictedUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if module.startswith("omegaconf."):
            return type(name, (_ConfigObject,), {})
        try:
            if (module, name) not in _ALLOWED_NAMES:  # refused before torch is imported
                raise KeyError(name)
            return _allowed_globals()[(module, name)]
        except KeyError:
            raise pickle.UnpicklingError("The Maverick checkpoint holds " + module + "." + name + ", which is not read")


class _restricted_pickle:
    """A pickle module for torch.load that reads only _ALLOWED_GLOBALS and omegaconf config objects."""

    Unpickler = _RestrictedUnpickler
    load = pickle.load
    __name__ = "maverick_restricted_pickle"


def _plain(obj):
    """An omegaconf DictConfig or ListConfig, read by _RestrictedUnpickler, as plain dicts and lists."""
    if isinstance(obj, _ConfigObject):
        state = obj.state
        if "_content" in state:
            return _plain(state["_content"])
        if "_val" in state:
            return _plain(state["_val"])
        return {k: _plain(v) for k, v in state.items() if not k.startswith("_")}
    if isinstance(obj, dict):
        return {k: _plain(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_plain(v) for v in obj]
    return obj


def load_checkpoint(path):
    """(model hyperparameters, state dict) of a Maverick checkpoint, read without running anything in it."""
    import torch

    checkpoint = torch.load(path, map_location="cpu", pickle_module=_restricted_pickle, weights_only=False, mmap=True)
    hyper = _plain(checkpoint["hyper_parameters"])
    return hyper.get("model", hyper), checkpoint["state_dict"]


# ------------------------------------------------------------------------- preparing a text (maverick_model.py)
def eos_mask(input_ids_len, eos_indices):
    """len x len, 1 from each sub-token to every later one of its sentence (the original filled it cell by cell)."""
    mask = np.zeros((input_ids_len, input_ids_len))
    prec = 0
    for eos_idx in eos_indices:
        mask[prec : eos_idx + 1, prec : eos_idx + 1] = 1
        prec = eos_idx
    return np.triu(mask)


def _char_offsets(text, sentences_tokens):
    """The (first, last) character of each token in text, found in order. The original counted one space between
    sentences, which put every later offset off after a line break or two spaces."""
    offsets = []
    pos = 0
    for sentence in sentences_tokens:
        for token in sentence:
            start = text.find(token, pos)
            if start < 0:  # not in the text as split (should not happen with spaCy's tokenizer): keep the place
                start = pos
            offsets.append((start, start + len(token) - 1))
            pos = start + len(token)
    return offsets


class Maverick:
    """Maverick's MES model: predict(text) gives the clusters of a text as character spans."""

    def __init__(self, hf_name_or_path=MODEL_ID, device=None):
        import torch
        from transformers import AutoConfig, AutoTokenizer

        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.device = device
        hyper, state_dict = load_checkpoint(self.__get_model_path__(hf_name_or_path))
        encoder_name = hyper["huggingface_model_name"]
        config = AutoConfig.from_pretrained(encoder_name)
        model = _model_classes()(config, hyper.get("span_representation", "concat_start_end"))
        state_dict = {k[len("model.") :]: v for k, v in state_dict.items() if k.startswith("model.")}
        missing, unexpected = model.load_state_dict(state_dict, strict=False)
        # position_ids buffers are rebuilt by the encoder; anything else missing would leave random weights
        missing = [k for k in missing if not k.endswith("position_ids")]
        if missing:
            raise RuntimeError("The Maverick checkpoint lacks " + str(len(missing)) + " weights, such as " + missing[0])
        self.model = model.to(self.device).eval()
        self.tokenizer = AutoTokenizer.from_pretrained(encoder_name, use_fast=True, add_prefix_space=True)
        self.tokenizer.add_special_tokens({"additional_special_tokens": ["[SPEAKER_START]", "[SPEAKER_END]"]})
        self._words = None

    @staticmethod
    def __get_model_path__(hf_name_or_path):
        import os

        if os.path.isfile(hf_name_or_path):
            return hf_name_or_path
        from huggingface_hub import hf_hub_download

        return hf_hub_download(hf_name_or_path, CHECKPOINT_FILE)

    def _split(self, text):
        """Sentences (nltk) of words (spaCy's English tokenizer), as the original's preprocess."""
        from nltk import sent_tokenize

        if self._words is None:
            import spacy

            self._words = spacy.blank("en")
        return [[tok.text for tok in self._words(s)] for s in sent_tokenize(text)]

    def preprocess(self, text):
        sentences = [s for s in self._split(text) if s]
        tokens = flatten(sentences)
        eos_len = [len(value) for value in sentences]
        eos = [sum(eos_len[0 : (i + 1)]) for i in range(len(eos_len))]
        speakers = ["-"] * len(tokens)
        return tokens, eos, speakers, _char_offsets(text, sentences)

    def predict(self, text, singletons=False):
        """{"tokens", "clusters_token_offsets", "clusters_char_offsets" (first and last character, inclusive)}."""
        tokens, eos_indices, speakers, char_offsets = self.preprocess(text)
        if not tokens:
            return {"tokens": [], "clusters_token_offsets": [], "clusters_char_offsets": []}
        tokenized = self.tokenize(tokens, eos_indices, speakers)

        import torch

        with torch.no_grad():
            clusters = self.model(
                input_ids=torch.tensor(tokenized["input_ids"]).unsqueeze(0).to(self.device),
                attention_mask=torch.tensor(tokenized["attention_mask"]).unsqueeze(0).to(self.device),
                eos_mask=torch.tensor(tokenized["eos_mask"]).unsqueeze(0).to(self.device),
                tokens=[tokenized["tokens"]],
                subtoken_map=[tokenized["subtoken_map"]],
                new_token_map=[tokenized["new_token_map"]],
                singletons=singletons,
            )
        clusters_predicted = original_token_offsets(
            clusters=clusters,
            subtoken_map=tokenized["subtoken_map"],
            new_token_map=tokenized["new_token_map"],
        )
        return {
            "tokens": tokens,
            "clusters_token_offsets": clusters_predicted,
            "clusters_char_offsets": [
                [(char_offsets[span[0]][0], char_offsets[span[1]][1]) for span in cluster]
                for cluster in clusters_predicted
            ],
        }

    def tokenize(self, tokens, eos_indices, speakers):
        token_to_new_token_map = []  # len() = len(tokens), contains indices of original sequence to new sequence
        new_token_map = []  # len() = len(new_tokens), contains indices of new sequence
        new_tokens = []  # contains new tokens
        last_speaker = None

        for idx, (token, speaker) in enumerate(zip(tokens, speakers)):
            if last_speaker != speaker:
                new_tokens += ["[SPEAKER_START]", speaker, "[SPEAKER_END]"]
                new_token_map += [None, None, None]
                last_speaker = speaker
            token_to_new_token_map.append(len(new_tokens))
            new_token_map.append(idx)
            new_tokens.append(token)

        encoded_text = self.tokenizer(new_tokens, add_special_tokens=True, is_split_into_words=True)

        eos_indices = [
            encoded_text.word_to_tokens(token_to_new_token_map[eos - 1]).start
            for eos in eos_indices
            if encoded_text.word_to_tokens(token_to_new_token_map[eos - 1]) != None
        ]
        return {
            "tokens": tokens,
            "input_ids": encoded_text["input_ids"],
            "attention_mask": encoded_text["attention_mask"],
            "subtoken_map": encoded_text.word_ids(),
            "new_token_map": new_token_map,
            "eos_mask": eos_mask(len(encoded_text["input_ids"]), eos_indices),
        }
