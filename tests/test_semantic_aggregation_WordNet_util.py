"""#1840: WordNet Zoom IN/DOWN, the Frequency column of the verbose output.

Every lemma of a synset got the synset's total count: with the keyword "person", person, individual, someone,
somebody, mortal and soul all read 6909. Each row now carries its own lemma's count (its frequency in WordNet's
sense-tagged corpus). Fake synsets stand in for WordNet, which CI does not install.
"""

import ast
import os
from types import SimpleNamespace
from typing import Any

_SRC = os.path.join(os.path.dirname(__file__), "..", "src", "semantic_aggregation_WordNet_util.py")

# conftest stubs the GUI modules this file imports at top; the helper needs nothing
_tree = ast.parse(open(_SRC, encoding="utf-8").read())
# the helper and _by_name (hyponyms in name order), with the corpus language set to English
_ns: dict[str, Any] = {"_lang": "eng", "wordnet_language_util": SimpleNamespace(ENGLISH="eng")}
exec(
    compile(
        ast.Module([n for n in _tree.body if getattr(n, "name", "") in ("_get_all_hyponyms", "_by_name")], []),
        _SRC,
        "exec",
    ),
    _ns,
)
_get_all_hyponyms = _ns["_get_all_hyponyms"]


class Lemma:
    def __init__(self, name, n):
        self._name, self._n = name, n

    def name(self):
        return self._name

    def count(self):
        return self._n


class Synset:
    def __init__(self, lemmas, hyponyms=()):
        self._lemmas, self._hyponyms = lemmas, list(hyponyms)

    def name(self):
        return self._lemmas[0].name()

    def lemmas(self):
        return self._lemmas

    def hyponyms(self):
        return self._hyponyms


def test_each_lemma_has_its_own_count():
    adult = Synset([Lemma("adult", 40), Lemma("grownup", 2)])
    person = Synset([Lemma("person", 6833), Lemma("individual", 63), Lemma("someone", 13)], [adult])
    rows = _get_all_hyponyms(person)
    assert [(term, n) for term, _, n in rows] == [
        ("person", 6833),
        ("individual", 63),
        ("someone", 13),
        ("adult", 40),
        ("grownup", 2),
    ]
    assert rows[3][1] is adult


def test_multiword_lemmas_are_written_with_spaces():
    rows = _get_all_hyponyms(Synset([Lemma("social_worker", 1)]))
    assert rows[0][0] == "social worker"
