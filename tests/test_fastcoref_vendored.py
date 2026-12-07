"""The vendored fastcoref (src/fastcoref_vendored.py): its pure-Python parts, and that nothing needs the package.

fastcoref 2.1.6 sorted and batched the texts with datasets.Dataset; the vendored copy does it with lists. The model's
own computation is the original's, checked end to end by the coreference_BERT_fastcoref sweep recipe (on the sample
articles it gave the same clusters as fastcoref 2.1.6, 3 Dec 2026).
"""

import ast
import importlib.util
import os
import pathlib

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture
def fv():
    """The module, loaded with the real numpy (conftest stubs it)."""
    try:
        _, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real numpy not available: {exc}")
    spec = importlib.util.spec_from_file_location(
        "fastcoref_vendored_real", os.path.join(_SRC, "fastcoref_vendored.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yield module
    _real_pandas.swap_out(saved)


def test_rows_sorted_by_length_and_stable(fv):
    cols = {"text": ["c", "a", "b", "d"], "idx": [0, 1, 2, 3], "length": [30, 10, 30, 5]}
    rows = fv.rows_by_length(cols)
    assert [r["idx"] for r in rows] == [3, 1, 0, 2]  # equal lengths keep their order, as datasets' sort did
    assert rows[0] == {"text": "d", "idx": 3, "length": 5}


def test_batches_stay_under_max_tokens(fv):
    rows = [{"length": n, "idx": i} for i, n in enumerate([100, 200, 300, 600])]
    batches = list(
        fv.DynamicBatchSampler(rows, collator=lambda b: [r["idx"] for r in b], max_tokens=1024, max_segment_len=512)
    )
    # a batch's padded length is its first (shortest) example's: 512 for 100, so 100 and 200 fit in 1024;
    # the next batch starts at 300 (512) and 600 still fits beside it, as in fastcoref
    assert batches == [[0, 1], [2, 3]]


def test_too_long_documents_are_skipped(fv):
    rows = [{"length": 50, "idx": 0}, {"length": 5000, "idx": 1}]
    batches = list(fv.DynamicBatchSampler(rows, collator=list, max_tokens=10000, max_segment_len=512, max_doc_len=4096))
    assert [[r["idx"] for r in b] for b in batches] == [[0]]


def test_clusters_join_chains_of_antecedents(fv):
    m2a = fv.np.array([[[5, 5], [1, 2]], [[9, 9], [5, 5]], [[20, 21], [15, 15]]])
    assert fv.create_clusters(m2a) == [((1, 2), (5, 5), (9, 9)), ((15, 15), (20, 21))]


def test_spans_mapped_back_to_characters(fv):
    text = "Ann said she left."
    # subtokens: [CLS] Ann said she left . [SEP] -> words 0..4
    subtoken_map = [None, 0, 1, 2, 3, 4, None]
    offsets = [(0, 3), (4, 8), (9, 12), (13, 17), (17, 18)]
    starts, ends = fv.np.array([1, 3, 0]), fv.np.array([1, 3, 0])
    char_map, _ = fv.align_to_char_level(starts, ends, offsets, subtoken_map)
    result = fv.CorefResult(text, [((1, 1), (3, 3))], char_map, {}, None, 0)
    assert result.get_clusters(as_strings=False) == [[(0, 3), (9, 12)]]
    assert result.get_clusters() == [["Ann", "she"]]
    assert char_map[(0, 0)] == (None, None)  # [CLS] is not a word


def test_nothing_imports_the_fastcoref_package_or_datasets():
    found = []
    for path in sorted(pathlib.Path(_SRC).glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            found += [f"{path.name}:{node.lineno} {n}" for n in names if n.split(".")[0] in ("fastcoref", "datasets")]
    assert found == []
