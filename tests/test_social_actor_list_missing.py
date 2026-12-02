"""A missing lib/wordLists/social-actor-list.csv stops the tool with a message, not the whole GUI.

file_classifier_NER_util and file_find_non_related_documents_util called sys.exit() there, which closed the GUI
(docs/future-work.md §5.2), and with sys.stdout still redirected into the tool's output file.
"""

import importlib
import sys
from unittest import mock

import pytest


@pytest.mark.parametrize("name", ["file_classifier_NER_util", "file_find_non_related_documents_util"])
def test_missing_actor_list_returns_instead_of_exiting(name, tmp_path, monkeypatch):
    module = importlib.import_module(name)
    monkeypatch.setattr(module, "GUI_IO_util", mock.MagicMock(wordLists_libPath=str(tmp_path / "missing")))
    monkeypatch.setattr(module, "mb", mock.MagicMock())
    assert module.load_soc_actors() is None
    assert module.mb.showerror.called

    out = str(tmp_path / "out.csv")
    monkeypatch.setattr(module, "IO_files_util", mock.MagicMock(generate_output_file_name=lambda *a, **k: out))
    monkeypatch.setattr(module, "config_aware_parser_util", mock.MagicMock(requires_CoreNLP=lambda: False))
    stdout = sys.stdout
    if name == "file_classifier_NER_util":
        result = module.main(mock.MagicMock(), str(tmp_path), str(tmp_path), str(tmp_path), False, "Excel", "", 0.8)
    else:
        result = module.main("", str(tmp_path), str(tmp_path), False, "Excel", "", 0.8)
    assert result == []
    assert sys.stdout is stdout
