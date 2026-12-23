"""DBpedia: a text Spotlight refuses as too long (HTTP 414) is split, every part is annotated, and only the split files
are deleted afterwards. Spotlight is a function here; nothing goes over the network."""

import json
import os
import subprocess
import sys

import pytest

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")

# In a process of its own: the module needs pandas, requests and bs4 stubbed its own way, and it deletes folders.
RUNNER = r"""
import json, os, sys, types
from unittest.mock import MagicMock
src, corpus, out, limit = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
sys.path.insert(0, src)
for m in ("GUI_util", "IO_libraries_util", "IO_csv_util", "IO_files_util", "IO_user_interface_util", "reminders_util",
          "charts_util", "bs4", "pandas", "requests"):
    sys.modules[m] = MagicMock()
class Timeout(Exception): pass
sent = []
def get(url, params=None, headers=None, timeout=None):
    if len(params["text"]) > limit:
        return types.SimpleNamespace(status_code=414)
    if "json" in headers["Accept"]:
        sent.append(params["text"])
    return types.SimpleNamespace(status_code=200, json=lambda: {}, text="<p>" + params["text"] + "</p>")
sys.modules["requests"].exceptions = types.SimpleNamespace(Timeout=Timeout, ConnectionError=Timeout)
sys.modules["requests"].Session = lambda: types.SimpleNamespace(get=get)
sys.modules["IO_files_util"].getFileList = lambda *a, **k: [os.path.join(corpus, "doc.txt")]
import knowledge_graphs_DBpedia_util as dbpedia
dbpedia._preprocessing = lambda text: text
opened = dbpedia.DBpedia_annotate("", corpus, out, "", False, ["Thing"], ["blue"])
sys.stderr.flush()
print("\n" + json.dumps({"sent": sent, "opened": opened}))
"""


def _annotate(tmp_path, text, limit):
    corpus, out = tmp_path / "corpus", tmp_path / "out"
    corpus.mkdir()
    out.mkdir()
    (corpus / "doc.txt").write_text(text, encoding="utf-8")
    (corpus / "other.txt").write_text("keep me", encoding="utf-8")
    done = subprocess.run(
        [sys.executable, "-c", RUNNER, SRC, str(corpus), str(out), str(limit)],
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert done.returncode == 0, done.stderr[-800:]
    return corpus, out, json.loads(done.stdout.splitlines()[-1])


@pytest.mark.parametrize("limit", [100_000, 3500, 10])  # accepted; accepted in parts; never accepted
def test_the_input_folder_is_never_deleted(tmp_path, limit):
    # 5,400 characters: under the first split size (7,000), so the splitter gave back the document itself and
    # its folder, the user's corpus, was deleted as if it held the split files
    corpus, _out, _ = _annotate(tmp_path, "One two. " * 600, limit)
    assert sorted(os.listdir(corpus)) == ["doc.txt", "other.txt"]


@pytest.mark.parametrize("limit", [6500, 3500, 2100])
def test_every_part_is_annotated_once_and_in_order(tmp_path, limit):
    # a part refused in its turn took the place of all the others
    text = " ".join(f"Sentence number {i}." for i in range(900))
    _corpus, out, got = _annotate(tmp_path, text, limit)
    assert "".join(got["sent"]) == text
    page = (out / "NLP_DBpedia_annotated_doc.html").read_text(encoding="utf-8")
    assert page.replace("<p>", "").replace("</p>", "") == text
    assert got["opened"] == [str(out / "NLP_DBpedia_annotated_doc.html")]


def test_only_the_annotated_page_is_left_in_the_output_folder(tmp_path):
    _corpus, out, _ = _annotate(tmp_path, "One two. " * 2000, 3500)
    assert os.listdir(out) == ["NLP_DBpedia_annotated_doc.html"]
