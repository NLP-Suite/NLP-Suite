"""Shape of Stories, Hierarchical Clustering (#1722).

scikit-learn 1.4 removed AgglomerativeClustering(affinity=...), so every HC run ended in a TypeError
after the sentiment step, and SVD, NMF and best k (which come after HC in run()) never ran.

The first test needs nothing installed. The second runs the real clustering when scikit-learn is
installed (locally, not in CI).
"""

import importlib.util
import os
import sys
from unittest.mock import MagicMock, patch

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
_PATH = os.path.join(_SRC, "shape_of_stories_clustering_util.py")


def _load(name):
    spec = importlib.util.spec_from_file_location(name, _PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_LOCAL_STUBS = {
    "shape_of_stories_vectorizer_util": MagicMock(),
    "shape_of_stories_visualization_util": MagicMock(),
}


def test_hc_does_not_pass_affinity():
    stubs = dict(_LOCAL_STUBS)
    for m in (
        "matplotlib",
        "matplotlib.pyplot",
        "scipy",
        "scipy.cluster",
        "scipy.cluster.hierarchy",
        "scipy.linalg",
        "sklearn",
        "sklearn.cluster",
        "sklearn.decomposition",
        "tqdm",
    ):
        if m not in sys.modules:
            stubs[m] = MagicMock()
    with patch.dict(sys.modules, stubs):
        mod = _load("_sos_clustering_stubbed")
    assert "affinity" not in mod.HC_PARAMS
    assert mod.HC_PARAMS["metric"] == "euclidean"


def test_hc_runs_on_real_scikit_learn():
    """The clustering and the dendrogram distances, on real scikit-learn (matplotlib stays stubbed)."""
    try:
        _, saved = _real_pandas.swap_in()
    except ImportError:
        pytest.skip("pandas/numpy not installed")
    try:
        # another test file may have left stubs behind: hide them while this runs. Besides scikit-learn and
        # scipy, that means the array libraries scipy's array-API check looks up in sys.modules (a stubbed
        # torch made it raise "issubclass() arg 2 must be a class" in a full local run)
        with patch.dict(sys.modules):
            hide = ("sklearn", "scipy", "torch", "jax", "cupy", "dask", "sparse", "ndonnx", "numpy")
            for m in [k for k, v in sys.modules.items() if k.split(".")[0] in hide]:
                if isinstance(sys.modules[m], MagicMock):
                    del sys.modules[m]
            try:
                import numpy as np
                from sklearn.cluster import AgglomerativeClustering
            except ImportError:
                pytest.skip("scikit-learn not installed")
            for m in ("matplotlib", "matplotlib.pyplot", "tqdm", *_LOCAL_STUBS):
                if m not in sys.modules or m in _LOCAL_STUBS:
                    sys.modules[m] = MagicMock()
            mod = _load("_sos_clustering_real")
            vectors = np.random.default_rng(0).random((8, 5))
            model = AgglomerativeClustering(n_clusters=3, **mod.HC_PARAMS)
            labels = model.fit_predict(vectors)
            assert len(set(labels)) == 3
            distances, weights = mod.Clustering(3).get_distances(vectors, model)
            assert len(distances) == len(vectors) - 1
            assert weights[-1] == len(vectors)
    finally:
        _real_pandas.swap_out(saved)


def test_nmf_input_is_shifted_to_nonnegative():
    """spaCy polarity (-1..1) stopped NMF with "Negative values in data passed to NMF initialization"."""
    try:
        _, saved = _real_pandas.swap_in()
    except ImportError:
        pytest.skip("pandas/numpy not installed")
    try:
        import numpy as np

        stubs = dict(_LOCAL_STUBS)
        for m in (
            "matplotlib",
            "matplotlib.pyplot",
            "scipy",
            "scipy.cluster",
            "scipy.cluster.hierarchy",
            "scipy.linalg",
            "sklearn",
            "sklearn.cluster",
            "sklearn.decomposition",
            "tqdm",
        ):
            if m not in sys.modules or m.startswith(("sklearn", "scipy")):
                stubs[m] = MagicMock()
        with patch.dict(sys.modules, stubs):
            mod = _load("_sos_clustering_nmf")
        shifted = mod.nonnegative([[-0.5, 0.25], [0.75, -1.0]])
        assert shifted.min() == 0
        assert np.allclose(shifted, [[0.5, 1.25], [1.75, 0.0]])
        assert np.allclose(mod.nonnegative([[1.0, 2.0]]), [[1.0, 2.0]])
    finally:
        _real_pandas.swap_out(saved)


def _loop_reference():
    """The pre-numpy best-k helpers, kept here to check that the numpy versions give the same numbers."""

    def update_Ct_St(sample, H, C_t, S_t):
        for i in range(S_t.shape[0]):
            for j in range(S_t.shape[1]):
                if i in sample and j in sample:
                    S_t[i][j] += 1
        for col in range(H.shape[1]):
            cluster = [sample[row] for row in range(H.shape[0]) if H[row].argmax() == col]
            for idx_1 in cluster:
                for idx_2 in cluster:
                    C_t[idx_1][idx_2] += 1
        return C_t, S_t

    def compute_consensus_matrix(Ct_all, St_all):
        C = Ct_all * 0.0
        for i in range(Ct_all.shape[0]):
            for j in range(Ct_all.shape[1]):
                C[i][j] = 0 if Ct_all[i][j] == 0 else Ct_all[i][j] / St_all[i][j]
        return C

    def compute_dispersion_coeff(consensus_matrix):
        n = consensus_matrix.shape[0]
        return sum(4 * (consensus_matrix[i][j] - 0.5) ** 2 for i in range(n) for j in range(n)) / (n**2)

    return update_Ct_St, compute_consensus_matrix, compute_dispersion_coeff


def test_best_k_helpers_match_the_loop_versions():
    """Best k spent about 4 minutes per k on 958 documents in Python loops over every pair of documents."""
    try:
        _, saved = _real_pandas.swap_in()
    except ImportError:
        pytest.skip("pandas/numpy not installed")
    try:
        import numpy as np

        stubs = dict(_LOCAL_STUBS)
        for m in (
            "matplotlib",
            "matplotlib.pyplot",
            "scipy",
            "scipy.cluster",
            "scipy.cluster.hierarchy",
            "scipy.linalg",
            "sklearn",
            "sklearn.cluster",
            "sklearn.decomposition",
            "tqdm",
        ):
            if m not in sys.modules or m.startswith(("sklearn", "scipy")):
                stubs[m] = MagicMock()
        with patch.dict(sys.modules, stubs):
            mod = _load("_sos_clustering_best_k")
        ref_update, ref_consensus, ref_dispersion = _loop_reference()

        rng = np.random.default_rng(0)
        n, k = 40, 4
        C, S = np.zeros((n, n)), np.zeros((n, n))
        C_ref, S_ref = np.zeros((n, n)), np.zeros((n, n))
        for _ in range(5):
            sample = [j for j in range(n) if rng.random() <= 0.8]
            H = rng.random((len(sample), k))
            C, S = mod.update_Ct_St(sample, H, C, S)
            C_ref, S_ref = ref_update(sample, H, C_ref, S_ref)
        assert np.array_equal(C, C_ref)
        assert np.array_equal(S, S_ref)
        assert S.min() == 0  # some pairs were never sampled together: the consensus must not divide by 0

        consensus = mod.compute_consensus_matrix(C, S)
        assert np.array_equal(consensus, ref_consensus(C, S))
        assert np.isclose(mod.compute_dispersion_coeff(consensus), ref_dispersion(consensus))
    finally:
        _real_pandas.swap_out(saved)


def test_svd_modes_get_the_same_sign_on_every_machine():
    """A mode flipped by a different CPU's LAPACK comes back with the same sign (shape-of-stories positive/negative)."""
    try:
        _, saved = _real_pandas.swap_in()
    except ImportError:
        pytest.skip("numpy not installed")
    try:
        import numpy as np

        stubs = {
            m: MagicMock()
            for m in (
                "matplotlib",
                "matplotlib.pyplot",
                "scipy",
                "scipy.cluster",
                "scipy.cluster.hierarchy",
                "scipy.linalg",
                "sklearn",
                "sklearn.cluster",
                "sklearn.decomposition",
                "tqdm",
            )
        }
        stubs.update(_LOCAL_STUBS)
        with patch.dict(sys.modules, stubs):
            mod = _load("_sos_clustering_sign")
        a = np.random.default_rng(1).random((6, 4)) - 0.5  # 6 stories, 4 points each
        U, s, VT = np.linalg.svd(a)
        flipped_U, flipped_VT = U.copy(), VT.copy()
        flipped_U[:, 1] *= -1
        flipped_VT[1] *= -1  # the same decomposition, with mode 1's sign flipped
        U1, VT1 = mod.sign_fixed(U, VT)
        U2, VT2 = mod.sign_fixed(flipped_U, flipped_VT)
        assert np.allclose(U1, U2) and np.allclose(VT1, VT2)
        assert all(row[np.argmax(np.abs(row))] > 0 for row in VT1)
        assert np.allclose(U1[:, :4] @ np.diag(s) @ VT1, a)  # still the same matrix
    finally:
        _real_pandas.swap_out(saved)


def test_best_k_candidates_stop_at_the_arc_length():
    """Best k fitted NMF for k = 2..149 on arcs of 10 points: a 10-row matrix has no more than 10 independent
    shapes, so 139 of the 148 k values, 50 fits each, only added time (203 of 229 s on 100 documents, tool sweep
    4 Dec 2026). k now stops at the arc length and at the smallest sample of documents."""
    stubs = dict(_LOCAL_STUBS)
    for m in (
        "matplotlib",
        "matplotlib.pyplot",
        "scipy",
        "scipy.cluster",
        "scipy.cluster.hierarchy",
        "scipy.linalg",
        "sklearn",
        "sklearn.cluster",
        "sklearn.decomposition",
        "tqdm",
    ):
        if m not in sys.modules:
            stubs[m] = MagicMock()
    with patch.dict(sys.modules, stubs):
        mod = _load("_sos_clustering_k")
    assert list(mod.best_k_candidates(10, [80, 79, 83])) == list(range(2, 11))
    assert list(mod.best_k_candidates(10, [4, 5])) == [2, 3, 4]
    assert list(mod.best_k_candidates(500, [400])) == list(range(2, 150))  # the old ceiling stays
    assert list(mod.best_k_candidates(10, [1])) == []
