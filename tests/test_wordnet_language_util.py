"""#722, #948: WordNet in the corpus language through the Open Multilingual WordNet."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import wordnet_language_util as wl  # noqa: E402


def _config(tmp_path, language):
    (tmp_path / "NLP_default_package_language_config.csv").write_text(
        f"Parser & annotators,Corpus language\nStanza,{language}\n", encoding="utf-8"
    )
    return str(tmp_path)


def test_codes():
    assert wl.omw_code("English") == "eng"
    assert wl.omw_code("Italian") == "ita" and wl.omw_code("Spanish") == "spa" and wl.omw_code("Chinese") == "cmn"
    assert wl.omw_code("German") is None  # no German wordnet in the OMW


def test_corpus_language_decides(tmp_path):
    assert wl.wordnet_language(_config(tmp_path, "French")) == ("fra", "French")
    assert wl.wordnet_language(_config(tmp_path, "German")) == ("eng", "German")
    assert wl.wordnet_language(str(tmp_path / "none")) == ("eng", "English")


def test_language_names_with_parts():
    import corpus_language_util as cl

    assert cl.language_code("Norwegian") == "no" and cl.language_code("Chinese") == "zh"
    assert cl.language_code("Greek") == "el" and cl.language_code("Italian") == "it"
