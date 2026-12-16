"""The missing-module and NLTK-download messages must fit how the NLP Suite is installed today.

Users run a zip that bundles Python and every package: they have no Anaconda, no STEP1/2/3 scripts and
cannot pip install. Only a source checkout can, and it installs from requirements.txt.
"""

import importlib.util
import os
import sys
from unittest import mock

import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture(scope="module")
def iolib():
    # conftest replaces IO_libraries_util with a stub; load the real file under another name
    path = os.path.join(_SRC, "IO_libraries_util.py")
    # CI installs only pytest: stub whatever third-party module the file imports and CI lacks (psutil,
    # requests, ...). The two functions under test are pure string builders and use none of them.
    stubbed = []
    try:
        for _ in range(30):
            spec = importlib.util.spec_from_file_location("IO_libraries_util_real", path)
            module = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(module)
                break
            except ModuleNotFoundError as e:
                if not e.name or e.name in stubbed:
                    raise
                sys.modules[e.name] = mock.MagicMock()
                stubbed.append(e.name)
        else:
            raise RuntimeError("could not load IO_libraries_util.py; stubbed: " + ", ".join(stubbed))
        yield module
    finally:
        for name in stubbed:
            sys.modules.pop(name, None)


def test_missing_modules_message_names_the_script_and_the_modules(iolib):
    msg = iolib.missing_modules_message("SVO_main.py", ["stanza", "pdfminer.six"])
    assert "SVO_main.py" in msg
    assert "stanza, pdfminer.six" in msg


def test_missing_modules_message_points_to_requirements_not_the_old_install(iolib):
    msg = iolib.missing_modules_message("SVO_main.py", ["stanza"])
    assert "pip install -r requirements.txt" in msg
    assert "releases" in msg  # the way out for someone who is not a developer
    for old in ("STEP", "(base)", "zsh", "TIPS_NLP_Anaconda", "Python=3.7"):
        assert old not in msg


def test_nltk_message_in_the_zip_build_gives_no_commands_to_type(iolib):
    msg = iolib.nltk_download_message("wordnet", frozen=True)
    assert "wordnet" in msg
    for old in ("conda", "pip", "terminal", "STEP", "(base)", "nltk.downloader"):
        assert old not in msg


def test_nltk_message_from_source_gives_the_download_command(iolib):
    msg = iolib.nltk_download_message("wordnet", frozen=False)
    assert "python -m nltk.downloader wordnet" in msg
    assert "STEP" not in msg and "(base)" not in msg


def test_punkt_also_checks_punkt_tab(iolib):
    # NLTK 3.9+ tokenizers look only for punkt_tab (#1718)
    pairs = iolib.nltk_resources_to_check("tokenizers/punkt", "punkt")
    assert ("tokenizers/punkt", "punkt") in pairs
    assert ("tokenizers/punkt_tab", "punkt_tab") in pairs


def test_the_pos_tagger_also_checks_its_english_json(iolib):
    # NLTK 3.9+ PerceptronTagger loads taggers/averaged_perceptron_tagger_eng/ (SentiWordNet, nominalization)
    pairs = iolib.nltk_resources_to_check("taggers/averaged_perceptron_tagger", "averaged_perceptron_tagger")
    assert ("taggers/averaged_perceptron_tagger_eng", "averaged_perceptron_tagger_eng") in pairs


def test_other_resources_are_checked_alone(iolib):
    assert iolib.nltk_resources_to_check("corpora/wordnet", "wordnet") == [("corpora/wordnet", "wordnet")]


def test_a_missing_punkt_tab_is_downloaded(iolib):
    fake_nltk = mock.MagicMock()

    def find(path):
        if "punkt_tab" in path:
            raise LookupError(path)

    fake_nltk.data.find.side_effect = find
    with (
        mock.patch.dict(sys.modules, {"nltk": fake_nltk, "nltk.data": fake_nltk.data}),
        mock.patch.object(iolib, "IO_user_interface_util"),
        # the message's wording is tested above; here only the download matters, and downloaded_build reads
        # GUI_IO_util.NLPPath, which other tests' monkeypatching can leave deleted on the shared stub (CI)
        mock.patch.object(iolib, "downloaded_build", return_value=True),
    ):
        iolib.import_nltk_resource(None, "tokenizers/punkt", "punkt")
    fake_nltk.download.assert_called_once_with("punkt_tab")


class TestDownloadedBuild:
    """Tools in the zip run on python-env (sys.frozen False): messages must still give zip advice, not conda."""

    def test_tool_on_python_env_is_the_download(self, iolib, tmp_path):
        (tmp_path / "python-env").mkdir()
        assert iolib.downloaded_build(str(tmp_path), frozen=False)

    def test_frozen_menu_is_the_download(self, iolib, tmp_path):
        assert iolib.downloaded_build(str(tmp_path), frozen=True)

    def test_source_checkout(self, iolib, tmp_path):
        (tmp_path / ".git").mkdir()
        (tmp_path / "python-env").mkdir()
        assert not iolib.downloaded_build(str(tmp_path), frozen=False)

    def test_plain_source_folder(self, iolib, tmp_path):
        assert not iolib.downloaded_build(str(tmp_path), frozen=False)


def test_missing_modules_does_not_import_what_it_checks(iolib, tmp_path, monkeypatch):
    # Every GUI checks its packages when it opens. Importing them to check cost seconds per GUI;
    # finding them is enough. A package that is present but would fail on import must not be imported here.
    pkg = tmp_path / "nlp_suite_probe_pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("raise RuntimeError('imported')\n")
    monkeypatch.syspath_prepend(str(tmp_path))
    assert iolib.missing_python_modules(["nlp_suite_probe_pkg", "os"]) == []
    assert "nlp_suite_probe_pkg" not in sys.modules


def test_missing_modules_names_the_package_to_install(iolib):
    missing = iolib.missing_python_modules(["nlp_suite_no_such_mod", "nlp_suite_no_such_mod.sub", "os"])
    assert missing == ["nlp_suite_no_such_mod", "nlp_suite_no_such_mod.sub"]
    renamed = iolib.missing_python_modules(["os"], _find=lambda name: None)
    assert renamed == ["os"]
    for module, package in [
        ("PIL", "pillow"),
        ("spellchecker", "pyspellchecker"),
        ("docx", "python-docx"),
        ("pdfminer", "pdfminer.six"),
        ("vlc", "python-vlc"),
    ]:
        assert iolib.missing_python_modules([module], _find=lambda name: None) == [package]


def test_downloaded_suite_does_not_offer_java(iolib):
    # the zip brings its own Java (the jre folder) and uses it, so Setup external software must not offer one
    assert "Java (JDK)" not in iolib.external_software_choices(downloaded=True)
    assert "Java (JDK)" in iolib.external_software_choices(downloaded=False)
    assert iolib.external_software_choices(downloaded=True)[:3] == ["Stanford CoreNLP", "Gephi", "Google Earth Pro"]
    assert "MALLET" not in iolib.external_software_choices(downloaded=False)  # comes with the NLP Suite (1.6.57)
    # WordNet is read through NLTK, which downloads it on first use: no tool reads an installed one (1.6.58)
    assert "WordNet" not in iolib.external_software_choices(downloaded=False)


# MALLET 2.1 (bin and lib, no class) was refused as "not supported yet" until the download's Java had jdk.jshell
# (1.6.57)


def test_mallet_folders_of_both_layouts_are_recognized(iolib):
    assert iolib.MALLET_version_of_folder(["bin", "class", "lib", "sample-data"]) == "2.0.8"
    assert iolib.MALLET_version_of_folder(["bin", "lib", "stoplists", "README.md"]) == "2.1"
    assert iolib.MALLET_version_of_folder(["lib", "class"]) is None
    assert iolib.MALLET_version_of_folder(["bin", "docs"]) is None


def test_the_bundled_mallet_is_the_app_folders_mallet(iolib, tmp_path):
    # the zip ships MALLET 2.1.1 in <app>/mallet (1.6.57); found only when it is a MALLET folder
    app = tmp_path / "NLP Suite"
    assert iolib.bundled_MALLET_dir([str(app)]) is None
    (app / "mallet" / "bin").mkdir(parents=True)
    assert iolib.bundled_MALLET_dir([str(app)]) is None
    (app / "mallet" / "lib").mkdir()
    assert iolib.bundled_MALLET_dir([str(tmp_path / "other"), str(app)]) == str(app / "mallet")


def test_mallet_and_wordnet_rows_saved_by_an_older_release_are_dropped(iolib, tmp_path, monkeypatch):
    (tmp_path / "NLP_setup_external_software_config.csv").write_text(
        "Software,Installation_path,Download_link\nStanford CoreNLP,/c,u\nMALLET,/m,u\nWordNet,/w,u\n"
    )
    monkeypatch.setattr(iolib.GUI_IO_util, "configPath", str(tmp_path))
    assert [row[0] for row in iolib.get_existing_software_config()] == ["Software", "Stanford CoreNLP"]


def test_download_links_come_from_the_release_not_the_saved_config(iolib):
    rows = [["Software", "Installation_path", "Download_link"], ["Gephi", "/g", "http://old"], ["Other", "", "x"], []]
    new = iolib.current_download_links(rows)
    assert new[1] == ["Gephi", "/g", iolib.Gephi_download]  # the user's path kept, the link current
    assert new[0] == rows[0] and new[2] == rows[2] and new[3] == []


def test_a_missing_program_is_asked_about_once_a_window(iolib, monkeypatch):
    """#580: SVO asked whether to set up Gephi three times in one run, once for each network graph. Answered No, the
    question is not asked again while the window is open; the tool goes on without the program, as after each No."""
    asked = []
    monkeypatch.setattr(iolib.tk.messagebox, "askyesno", lambda *a, **k: asked.append(a) or False)
    monkeypatch.setattr(iolib, "_declined", set())
    results = [
        iolib.display_download_installation_messages("download", "Gephi", "", "", "SVO_main.py", "Gephi", False)
        for _ in range(3)
    ]
    assert len(asked) == 1
    assert {r[0] for r in results} == {""} and {r[3] for r in results} == {""}  # no folder, nothing downloaded
    # another program is still asked about
    iolib.display_download_installation_messages("download", "Google Earth Pro", "", "", "SVO_main.py", "", False)
    assert len(asked) == 2
