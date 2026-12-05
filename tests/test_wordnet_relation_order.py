"""WordNet relations are walked in name order, so a run gives the same answer as the last one.

NLTK 3.9+ returns a synset's hyponyms() and hypernyms() in set order, which changes with Python's per-process
string hashing (NLTK 3.8 sorted them by name). Measured on 1 Dec 2026 over five PYTHONHASHSEEDs with the real
WordNet: the Zoom IN/DOWN list for "person" came out in a different order every run, 3 of 7,530 person nouns
changed social type ("quack": professional or criminal_accused), and 10 of 10,373 nouns reached a different
anchor in Zoom OUT/UP ("caravan": group or act). Each fake synset below hands out its relations in whichever
order a test asks for, and each test checks that both orders give one answer.
"""

import importlib.util
import os
import sys
import types

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


def _load(filename):
    spec = importlib.util.spec_from_file_location("_order_" + filename[:-3], os.path.join(_SRC, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Syn:
    """A synset whose relations come out reversed when `flip` is set on the class, as set order might."""

    flip = False

    def __init__(self, name, parents=(), children=()):
        self._name, self._parents, self._children = name, list(parents), list(children)

    def name(self):
        return self._name

    def lemmas(self):
        return [types.SimpleNamespace(name=lambda n=self._name: n.split(".")[0], count=lambda: 0)]

    def lexname(self):
        return "noun.Tops"

    def _order(self, xs):
        return list(reversed(xs)) if _Syn.flip else list(xs)

    def hypernyms(self):
        return self._order(self._parents)

    def hyponyms(self):
        return self._order(self._children)

    def instance_hypernyms(self):
        return []

    def hypernym_paths(self):
        if not self._parents:
            return [[self]]
        return [p + [self] for parent in self.hypernyms() for p in parent.hypernym_paths()]

    def __repr__(self):
        return self._name


def _both_orders(fn):
    """fn() with relations in one order, then the other."""
    results = []
    for flip in (False, True):
        _Syn.flip = flip
        try:
            results.append(fn())
        finally:
            _Syn.flip = False
    return results


def _diamond(a_name, b_name):
    """word has two parents, each of which is an anchor (or leads to one) at the same depth."""
    a, b = _Syn(a_name), _Syn(b_name)
    word = _Syn("word.n.01", parents=[b, a])  # listed out of name order on purpose
    return word, a, b


class TestSemanticAggregation:
    def setup_method(self):
        self.sem = _load("semantic_aggregation_WordNet_util.py")

    def test_zoom_down_lists_hyponyms_in_name_order_every_time(self):
        kids = [_Syn("zebra.n.01"), _Syn("ant.n.01"), _Syn("moth.n.01")]
        root = _Syn("animal.n.01", children=kids)
        runs = _both_orders(lambda: [t for t, _, _ in self.sem._get_all_hyponyms(root)])
        assert runs[0] == runs[1] == ["animal", "ant", "moth", "zebra"]

    def test_zoom_up_to_anchors_takes_the_same_anchor_every_time(self):
        word, act, group = _diamond("act.n.02", "group.n.01")
        runs = _both_orders(lambda: self.sem._climb_to_target(word, {act, group}, set())[0])
        assert runs[0] == runs[1] == "act"


class TestActorTypology:
    def setup_method(self):
        self.saved = {k: sys.modules.get(k) for k in ("nltk", "nltk.corpus")}
        self.typ = _load("GIS_symbolic_actor_typology_util.py")
        # two anchors of different categories, one hypernym away from the word
        self.word, self.a, self.b = _diamond("criminal.n.01", "professional.n.01")
        table = {"criminal.n.01": self.a, "professional.n.01": self.b}
        wn = types.SimpleNamespace(
            NOUN="n",
            synsets=lambda w, pos=None: [self.word] if w == "quack" else [],
            synset=lambda n: table[n] if n in table else _Syn(n),
        )
        corpus = types.ModuleType("nltk.corpus")
        corpus.wordnet = wn
        nltk = types.ModuleType("nltk")
        nltk.corpus = corpus
        sys.modules.update({"nltk": nltk, "nltk.corpus": corpus})

    def teardown_method(self):
        for k, v in self.saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v

    def test_two_anchors_on_one_level_give_the_same_type_every_time(self):
        runs = _both_orders(lambda: self.typ._wordnet_category("quack"))
        assert runs[0] == runs[1] == self.typ._wordnet_category("quack")
        assert runs[0] != self.typ.UNCLASSIFIED


class TestSpaceTypology:
    def setup_method(self):
        self.saved = {k: sys.modules.get(k) for k in ("nltk", "nltk.corpus")}
        self.typ = _load("GIS_symbolic_typology_util.py")
        # room.n.01 (domestic_interior) and farm.n.01 (field_labor), each one hypernym above the word
        self.word, self.farm, self.room = _diamond("farm.n.01", "room.n.01")
        wn = types.SimpleNamespace(
            NOUN="n",
            synsets=lambda w, pos=None: [self.word] if w == "barn" else [],
            synset=_Syn,
        )
        corpus = types.ModuleType("nltk.corpus")
        corpus.wordnet = wn
        nltk = types.ModuleType("nltk")
        nltk.corpus = corpus
        sys.modules.update({"nltk": nltk, "nltk.corpus": corpus})

    def teardown_method(self):
        for k, v in self.saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v

    def test_two_paths_to_two_anchors_give_the_same_category_every_time(self):
        runs = _both_orders(lambda: self.typ.classify("barn", lexicon={}))
        # farm.n.01 sorts before room.n.01, so its path comes first, as in NLTK 3.8
        assert runs[0] == runs[1] == "field_labor"
