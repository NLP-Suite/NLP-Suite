"""Offline check of the model tools (1.6.60): with the network blocked inside this process, each Hugging Face model
already in the cache loads through IO_internet_util.load_model with no question and no download window, and a model
whose download stopped halfway counts as missing.

Run it in the NLP env on a machine that has run GLiNER, BERT NER and sentiment, and BERTopic once:

    python tests/offline_models_check.py

Nothing leaves the process: socket connections and name lookups raise. The machine's network is not touched.
The halfway download is a copy of the embedding model, without its weights, in a temporary HF_HOME; the real
caches are only read. Exit status 0 when every check passes.
"""

import os
import shutil
import socket
import sys
import tempfile
from unittest.mock import MagicMock

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
sys.path.insert(0, SRC)
for name in ("GUI_util", "IO_libraries_util", "IO_user_interface_util", "IO_files_util", "IO_csv_util"):
    sys.modules[name] = MagicMock()
sys.modules["IO_libraries_util"].install_all_Python_packages.return_value = True


def _blocked(*_a, **_k):
    raise OSError("network blocked by offline_models_check")


socket.socket.connect = _blocked
socket.socket.connect_ex = _blocked
socket.create_connection = _blocked
socket.getaddrinfo = _blocked

import IO_internet_util as net  # noqa: E402

asked = []
net.internet_on = lambda: False
net.mb = MagicMock()
net.mb.askyesno.side_effect = lambda *a, **k: asked.append(a) or False
windows = []
net.run_with_progress = lambda work, window=None, **kw: windows.append(kw)


def check(label, load, repo, expect_loaded=True):
    asked.clear()
    windows.clear()
    model = net.load_model(label, load, label, repo_ids=[repo])
    ok = (model is not None) == expect_loaded and (not asked) == expect_loaded and not windows
    print(  # noqa: T201 (a console check)
        ("ok    " if ok else "FAIL  ")
        + label
        + ": "
        + ("loaded" if model is not None else "not loaded")
        + (", asked about the internet" if asked else ", no question")
        + (", a window" if windows else "")
    )
    del model
    return ok


def main():
    from sentence_transformers import SentenceTransformer
    from transformers import AutoModelForTokenClassification, AutoTokenizer

    import BERT_util
    import GLiNER_util

    results = [
        check("GLiNER", GLiNER_util.load_GLiNER, GLiNER_util.MODEL_ID),
        check(
            "BERT NER",
            lambda: (
                AutoTokenizer.from_pretrained(BERT_util.NER_MODEL_ID),
                AutoModelForTokenClassification.from_pretrained(BERT_util.NER_MODEL_ID),
            ),
            BERT_util.NER_MODEL_ID,
        ),
        check(
            "BERT sentiment",
            lambda: BERT_util.sentiment_pipeline("cardiffnlp/twitter-roberta-base-sentiment-latest"),
            "cardiffnlp/twitter-roberta-base-sentiment-latest",
        ),
        check("BERTopic embeddings", lambda: SentenceTransformer("BAAI/bge-small-en-v1.5"), "BAAI/bge-small-en-v1.5"),
    ]

    # a download stopped halfway: the folder is there, the weights are not
    import huggingface_hub.constants as hf_constants

    real = net.huggingface_cache_dir("BAAI/bge-small-en-v1.5")
    with tempfile.TemporaryDirectory() as hub:
        copy = os.path.join(hub, os.path.basename(real))
        shutil.copytree(real, copy, symlinks=False)
        for root, _dirs, files in os.walk(copy):
            for f in files:
                if f.endswith(".safetensors"):
                    os.remove(os.path.join(root, f))
        saved = hf_constants.HF_HUB_CACHE
        hf_constants.HF_HUB_CACHE = hub
        import huggingface_hub.file_download as fd

        saved_fd = getattr(fd, "HF_HUB_CACHE", None)
        try:
            results.append(
                check(
                    "embeddings, weights missing",
                    lambda: SentenceTransformer("BAAI/bge-small-en-v1.5", cache_folder=hub),
                    "BAAI/bge-small-en-v1.5",
                    expect_loaded=False,
                )
            )
        finally:
            hf_constants.HF_HUB_CACHE = saved
            if saved_fd is not None:
                fd.HF_HUB_CACHE = saved_fd
    print("all passed" if all(results) else "FAILED")  # noqa: T201
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
