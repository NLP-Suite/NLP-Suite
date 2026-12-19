"""Tests for src/IO_internet_util.py, one file per module (folded from 2 files, 23 Nov 2026).

From test_IO_internet_util.py:

Tests for the model-download failure reporting.

The behaviour under test is what an inexperienced user sees when a language model cannot be
downloaded: previously a ConnectionError reached the terminal only and the process exited, so someone
running the Suite from the app saw the window vanish with no explanation.

From test_stanza_offline.py:

Stanza pipelines reuse the models already on disk instead of fetching resources.json on every build (#1764).

stanza.Pipeline() defaults to DownloadMethod.DOWNLOAD_RESOURCES: it downloads resources.json from GitHub every time a
pipeline is built, so with no internet every Stanza tool stopped with ConnectionError although its models had been
downloaded. IO_internet_util.stanza_pipeline builds it with DownloadMethod.REUSE_RESOURCES: the local resources.json
and models are used, and only a missing model (or a missing resources.json) is downloaded. Every pipeline in src/ is
built through it. Stanza is stubbed: CI does not install it.
"""

import ast
import os
import sys
import threading
import time
import types

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import IO_internet_util as net  # noqa: E402


class _Recorder:
    """Stands in for tkinter.messagebox, recording what the user would have been shown."""

    def __init__(self, answer=True):
        self.errors = []
        self.answer = answer

    def showerror(self, title, message):
        self.errors.append((title, message))

    def showwarning(self, title, message):
        self.errors.append((title, message))

    def askyesno(self, title, message):
        return self.answer


def _offline(monkeypatch, answer=True):
    rec = _Recorder(answer)
    monkeypatch.setattr(net, "mb", rec)
    monkeypatch.setattr(net, "internet_on", lambda: False)
    return rec


def _module(name, **attrs):
    """A stand-in module with the given attributes."""
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    return module


def _boom():
    raise ConnectionError("getaddrinfo failed")


class TestDownloadWithWarning:
    def test_success_is_silent(self, monkeypatch):
        rec = _Recorder()
        monkeypatch.setattr(net, "mb", rec)
        monkeypatch.setattr(net, "internet_on", lambda: True)
        assert net.download_with_warning("x", lambda: None) is True
        assert rec.errors == []

    def test_retries_once_when_the_user_bypasses_the_check(self, monkeypatch):
        _offline(monkeypatch, answer=True)
        calls = []

        def fn():
            calls.append(1)
            raise ConnectionError("getaddrinfo failed")

        net.download_with_warning("x", fn)
        # the old code offered the bypass but never tried again, so answering Yes changed nothing
        assert len(calls) == 2

    def test_retry_can_succeed(self, monkeypatch):
        _offline(monkeypatch, answer=True)
        state = {"n": 0}

        def fn():
            state["n"] += 1
            if state["n"] == 1:
                raise ConnectionError("transient")

        assert net.download_with_warning("x", fn) is True

    def test_reports_failure_and_returns_false(self, monkeypatch):
        rec = _offline(monkeypatch, answer=True)
        assert net.download_with_warning("x", _boom) is False
        assert len(rec.errors) == 1

    def test_declining_the_bypass_still_reports(self, monkeypatch):
        rec = _offline(monkeypatch, answer=False)
        assert net.download_with_warning("x", _boom) is False
        assert len(rec.errors) == 1

    def test_only_one_dialog_beyond_the_yes_no_question(self, monkeypatch):
        rec = _offline(monkeypatch, answer=True)
        net.download_with_warning("x", _boom)
        assert len(rec.errors) == 1


def _model_folder(tmp_path, lang="en", files=("tokenize/combined.pt",)):
    """A Stanza-like resources folder under tmp_path; returns the resources root."""
    for rel in files:
        target = tmp_path / lang / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"x")
    return str(tmp_path)


class TestStanzaModelPresent:
    """Opening a GUI must not re-check a model that is already on disk (9-11 s per check)."""

    def test_present_when_the_tokenizer_model_is_there(self, tmp_path):
        assert net.stanza_model_present("en", resources_dir=_model_folder(tmp_path)) is True

    def test_absent_when_the_folder_is_missing(self, tmp_path):
        assert net.stanza_model_present("en", resources_dir=str(tmp_path)) is False

    def test_absent_for_another_language(self, tmp_path):
        assert net.stanza_model_present("it", resources_dir=_model_folder(tmp_path, "en")) is False

    def test_an_interrupted_download_is_not_a_model(self, tmp_path):
        # the first download writes default.zip and unpacks it afterwards
        root = _model_folder(tmp_path, files=("default.zip",))
        assert net.stanza_model_present("en", resources_dir=root) is False

    def test_an_empty_tokenize_folder_is_not_a_model(self, tmp_path):
        (tmp_path / "en" / "tokenize").mkdir(parents=True)
        assert net.stanza_model_present("en", resources_dir=str(tmp_path)) is False

    def test_a_download_stopped_after_the_tokenizer_is_not_a_model(self, tmp_path):
        # resources.json names the default processors; each is a complete .pt once Stanza has copied it over
        (tmp_path / "resources.json").write_text(
            '{"en": {"default_processors": {"tokenize": "combined", "ner": "ontonotes", "optional": {"coref": "x"}}}}'
        )
        root = _model_folder(tmp_path, files=("tokenize/combined.pt",))
        assert net.stanza_model_present("en", resources_dir=root) is False
        _model_folder(tmp_path, files=("ner/ontonotes.pt",))
        assert net.stanza_model_present("en", resources_dir=root) is True  # the optional coref is not needed

    def test_without_a_readable_resources_list_the_tokenizer_decides(self, tmp_path):
        (tmp_path / "resources.json").write_text("{not json")
        assert net.stanza_model_present("en", resources_dir=_model_folder(tmp_path)) is True

    def test_looks_where_stanza_itself_keeps_models(self, tmp_path, monkeypatch):
        # Stanza 1.10+ keeps models in a per-version cache folder (e.g. ~/Library/Caches/stanza/1.14.0/resources
        # on Mac, %LOCALAPPDATA%\StanfordNLP\stanza\Cache\<version>\resources on Windows), not in
        # ~/stanza_resources. Checking the old folder made every import re-download (issue #1703).
        root = _model_folder(tmp_path)
        fake = _module("stanza.resources.common", DEFAULT_MODEL_DIR=root)
        monkeypatch.setitem(sys.modules, "stanza.resources", types.ModuleType("stanza.resources"))
        monkeypatch.setitem(sys.modules, "stanza.resources.common", fake)
        assert net.stanza_resources_dir() == root
        assert net.stanza_model_present("en") is True


_RESOURCES = {
    "en": {"lang_name": "English", "default_processors": {}},
    "it": {"lang_name": "Italian"},
    "english": {"alias": "en"},
    "url": "https://example.org",
}


def _write_resources(folder):
    import json

    with open(os.path.join(folder, "resources.json"), "w") as f:
        json.dump(_RESOURCES, f)


def _no_internet(model_dir):
    raise ConnectionError("getaddrinfo failed")


class TestStanzaLanguages:
    """Issue #1728: on a new install resources.json is not there yet, and Stanza_util used to close every
    GUI that imported it (Shape of Stories, Style analysis, SVO, ...) instead of fetching it."""

    def test_read_from_resources_json(self, tmp_path):
        _write_resources(str(tmp_path))
        names, codes = net.stanza_languages(str(tmp_path), fetch=_no_internet)
        assert names == {"en": "English", "it": "Italian"}
        assert codes == {"English": "en", "Italian": "it"}

    def test_a_missing_file_is_fetched_first(self, tmp_path):
        fetched = []

        def fetch(model_dir):
            fetched.append(model_dir)
            _write_resources(model_dir)

        names, _ = net.stanza_languages(str(tmp_path), fetch=fetch)
        assert fetched == [str(tmp_path)] and names["en"] == "English"

    def test_not_fetched_when_present(self, tmp_path):
        _write_resources(str(tmp_path))
        net.stanza_languages(str(tmp_path), fetch=_no_internet)  # _no_internet would raise if called

    def test_no_internet_gives_empty_lists_not_an_exit(self, tmp_path):
        assert net.stanza_languages(str(tmp_path), fetch=_no_internet) == ({}, {})

    def test_a_damaged_file_gives_empty_lists(self, tmp_path):
        (tmp_path / "resources.json").write_text("{not json")
        assert net.stanza_languages(str(tmp_path), fetch=_no_internet) == ({}, {})


class TestStanzaUtilDoesNotExitAtImport:
    def test_no_sys_exit_at_module_level_for_resources_json(self):
        # the module-level guard that closed the GUI; sys.exit() inside functions is not this check
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "Stanza_util.py")
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        top_level_ifs = [n for n in tree.body if isinstance(n, ast.If) and "resources_path" in ast.unparse(n.test)]
        assert top_level_ifs == []


class TestEnsureStanzaModel:
    def test_no_download_when_the_model_is_on_disk(self, tmp_path):
        calls = []
        ok = net.ensure_stanza_model("x", lambda: calls.append(1), resources_dir=_model_folder(tmp_path))
        assert ok is True
        assert calls == []

    def test_downloads_when_the_model_is_missing(self, tmp_path, monkeypatch):
        monkeypatch.setattr(net, "mb", _Recorder())
        calls = []
        ok = net.ensure_stanza_model("x", lambda: calls.append(1), resources_dir=str(tmp_path))
        assert ok is True
        assert calls == [1]

    def test_a_failed_download_is_reported_not_swallowed(self, tmp_path, monkeypatch):
        rec = _offline(monkeypatch, answer=False)
        assert net.ensure_stanza_model("x", _boom, resources_dir=str(tmp_path)) is False
        assert len(rec.errors) == 1

    def test_the_default_download_fetches_the_requested_language(self, tmp_path, monkeypatch):
        monkeypatch.setattr(net, "mb", _Recorder())
        calls = []
        fake = _module("stanza", download=lambda lang, model_dir=None: calls.append((lang, model_dir)))
        monkeypatch.setitem(sys.modules, "stanza", fake)
        assert net.ensure_stanza_model("x", lang="it", resources_dir=str(tmp_path)) is True
        assert calls == [("it", str(tmp_path))]

    def test_the_download_does_not_run_on_the_calling_thread(self, tmp_path, monkeypatch):
        # the calling thread is the Tk thread: blocking it is what froze the GUI (issue #1703)
        monkeypatch.setattr(net, "mb", _Recorder())
        threads = []
        net.ensure_stanza_model("x", lambda: threads.append(threading.current_thread()), resources_dir=str(tmp_path))
        assert threads and threads[0] is not threading.current_thread()


def _fake_huggingface_hub(monkeypatch, cache="/nowhere"):
    """A stand-in huggingface_hub whose constants the download code reads and changes."""
    constants = _module("huggingface_hub.constants", HF_HUB_DISABLE_XET=False, HF_HUB_CACHE=cache)
    hub = _module("huggingface_hub", constants=constants)
    monkeypatch.setitem(sys.modules, "huggingface_hub", hub)
    monkeypatch.setitem(sys.modules, "huggingface_hub.constants", constants)
    return constants


class TestXetOff:
    """Xet downloads of the Stanza models stalled at 0 bytes on a Mac; plain HTTP finished (issue #1703)."""

    def test_the_stanza_download_runs_with_xet_off_and_restores_it(self, tmp_path, monkeypatch):
        monkeypatch.setattr(net, "mb", _Recorder())
        constants = _fake_huggingface_hub(monkeypatch)
        seen = []
        fake = _module("stanza", download=lambda lang, model_dir=None: seen.append(constants.HF_HUB_DISABLE_XET))
        monkeypatch.setitem(sys.modules, "stanza", fake)
        assert net.ensure_stanza_model("x", resources_dir=str(tmp_path)) is True
        assert seen == [True]
        assert constants.HF_HUB_DISABLE_XET is False  # the rest of the Suite is left as it was

    def test_restored_even_when_the_download_fails(self, monkeypatch):
        constants = _fake_huggingface_hub(monkeypatch)
        try:
            with net.xet_off():
                raise ConnectionError("x")
        except ConnectionError:
            pass
        assert constants.HF_HUB_DISABLE_XET is False

    def test_works_without_huggingface_hub(self, monkeypatch):
        monkeypatch.setitem(sys.modules, "huggingface_hub", None)  # older Stanza downloads without it
        with net.xet_off():
            pass


class TestDownloadProgress:
    """Stanza 1.14 downloads into the Hugging Face cache and copies the files over at the end, so the
    Stanza folder alone showed 0 MB for the whole download."""

    def test_the_huggingface_cache_folder_of_the_language(self, monkeypatch):
        _fake_huggingface_hub(monkeypatch, cache=os.path.join("c", "hub"))
        assert net.huggingface_stanza_cache_dir("my") == os.path.join("c", "hub", "models--stanfordnlp--stanza-my")

    def test_no_cache_folder_without_huggingface_hub(self, monkeypatch):
        monkeypatch.setitem(sys.modules, "huggingface_hub", None)
        assert net.huggingface_stanza_cache_dir("en") is None

    def test_counts_the_first_folder_that_exists(self, tmp_path):
        (tmp_path / "hf").mkdir()
        (tmp_path / "hf" / "blob.incomplete").write_bytes(b"x" * (2 * 1024 * 1024))
        (tmp_path / "stanza").mkdir()
        dirs = [str(tmp_path / "hf"), str(tmp_path / "stanza")]
        assert net.downloaded_mb(dirs) == 2

    def test_falls_back_to_the_stanza_folder(self, tmp_path):
        (tmp_path / "stanza").mkdir()
        (tmp_path / "stanza" / "default.zip").write_bytes(b"x" * (1024 * 1024))
        assert net.downloaded_mb([None, str(tmp_path / "hf"), str(tmp_path / "stanza")]) == 1


class TestRunWithProgress:
    def test_runs_the_work_and_waits_for_it(self):
        done = []
        net.run_with_progress(lambda: (time.sleep(0.05), done.append(1)), poll_seconds=0.01)
        assert done == [1]

    def test_an_error_in_the_work_reaches_the_caller(self):
        try:
            net.run_with_progress(_boom, poll_seconds=0.01)
        except ConnectionError:
            return
        raise AssertionError("the error was swallowed")


class _FakeTk:
    """Stands in for tkinter's Toplevel and Label, recording each call on the progress window in order."""

    def __init__(self, events):
        self.events = events
        outer = self

        class _Widget:
            def __init__(self, *a, **k):
                pass

            def __getattr__(self, name):
                if name == "config":  # as a CustomTkinter widget does: only configure works
                    raise AttributeError("'config' is not implemented for CTk widgets")
                return lambda *a, **k: outer.events.append(name)

        class _Toplevel(_Widget):
            def __init__(self, *a, **k):
                outer.events.append("Toplevel")

        self.Toplevel = _Toplevel
        self.Label = _Widget


class TestProgressWindowOnMac:
    """Issue #1725: on a Mac, raising the progress window while the Hugging Face download was opening its
    connections crashed the whole process (NSInvalidArgumentException in Tk's raise)."""

    def _run(self, monkeypatch):
        import tkinter

        events = []
        fake = _FakeTk(events)
        monkeypatch.setattr(tkinter, "Toplevel", fake.Toplevel)
        monkeypatch.setattr(tkinter, "Label", fake.Label)
        # the window as download_box builds it (GUI_theme_util.popup, 1.6.62): a Toplevel and its status line
        monkeypatch.setattr(net, "download_box", lambda window, title, message: (fake.Toplevel(), fake.Label()))
        net.run_with_progress(lambda: events.append("work starts"), window=object(), poll_seconds=0.01)
        return events

    def test_the_window_is_not_raised_or_given_focus(self, monkeypatch):
        events = self._run(monkeypatch)
        assert "lift" not in events and "focus_force" not in events

    def test_the_download_starts_only_after_the_window_is_drawn(self, monkeypatch):
        events = self._run(monkeypatch)
        assert "update" in events and "work starts" in events
        assert events.index("update") < events.index("work starts")

    def test_the_window_still_blocks_a_second_run_and_closes(self, monkeypatch):
        events = self._run(monkeypatch)
        assert "grab_set" in events and events[-1] == "destroy"

    def test_the_mb_so_far_are_written_while_the_download_runs(self, monkeypatch, tmp_path):
        """The status line is a CustomTkinter label since 1.6.62, and .config() on one raises: every model
        download stopped there, and the tools that needed the model with it (found by the tool sweep)."""
        events = []
        fake = _FakeTk(events)
        monkeypatch.setattr(net, "download_box", lambda window, title, message: (fake.Toplevel(), fake.Label()))
        net.run_with_progress(lambda: time.sleep(0.1), window=object(), watch_dir=str(tmp_path), poll_seconds=0.01)
        assert "configure" in events and events[-1] == "destroy"


_REAL_DOWNLOAD = """
import sys, time, tkinter
sys.path.insert(0, sys.argv[1])
try:
    root = tkinter.Tk()
except tkinter.TclError:
    print("NO DISPLAY")
    sys.exit(0)
import IO_internet_util
IO_internet_util.run_with_progress(lambda: time.sleep(0.5), root, title="t", message="m", watch_dir=sys.argv[2])
print("DONE", len(root.winfo_children()))
"""


def test_the_real_download_window_lives_through_a_download(tmp_path):
    """The same with the real widgets, in a process of its own (conftest stubs them here)."""
    import subprocess
    import sys

    import pytest

    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
    done = subprocess.run(
        [sys.executable, "-c", _REAL_DOWNLOAD, src, str(tmp_path)], capture_output=True, text=True, timeout=120
    )
    if "NO DISPLAY" in done.stdout or "No module named 'customtkinter'" in done.stderr:
        pytest.skip("needs a display and CustomTkinter")
    assert done.stdout.split() == ["DONE", "0"], done.stderr[-2000:]


class TestDownloadMessage:
    def test_gives_the_real_size_and_says_it_stays_up(self):
        msg = net.stanza_download_message("en")
        assert "about 1 GB" in msg and "525" not in msg
        assert "closes by itself" in msg

    def test_names_the_language(self):
        assert "Italian" in net.stanza_download_message("it", "Italian")


class TestFolderSize:
    def test_counts_every_file_below(self, tmp_path):
        (tmp_path / "a").mkdir()
        (tmp_path / "a" / "big.bin").write_bytes(b"x" * (3 * 1024 * 1024))
        assert net.folder_size_mb(str(tmp_path)) == 3

    def test_a_missing_folder_is_zero(self, tmp_path):
        assert net.folder_size_mb(str(tmp_path / "nope")) == 0


def _module_level_calls(path):
    """Names of the functions a module calls when it is imported (outside def/class bodies)."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    names = []

    def visit(node):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            return
        if isinstance(node, ast.Call):
            f = node.func
            names.append(f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", ""))
        for child in ast.iter_child_nodes(node):
            visit(child)

    for stmt in tree.body:
        visit(stmt)
    return names


class TestNoDownloadAtImport:
    """Opening a GUI must not download or re-check a Stanza model (issue #1703)."""

    def test_the_stanza_modules_do_not_download_when_imported(self):
        src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
        for module in ("Stanza_util", "Stanza_functions_util", "statistics_txt_util", "wordclouds_util"):
            calls = _module_level_calls(os.path.join(src, module + ".py"))
            for banned in ("download", "ensure_stanza_model", "Pipeline", "timed_alert"):
                assert banned not in calls, module + " calls " + banned + " at import"


class TestLazyModel:
    """The shared Stanza pipeline is built the first time it is used, not when a GUI opens."""

    def test_nothing_is_built_until_first_use(self):
        built = []
        net.LazyModel(lambda: built.append(1), "x")
        assert built == []

    def test_built_once_and_called_through(self):
        built = []

        def build():
            built.append(1)
            return lambda text: text.upper()

        pipe = net.LazyModel(build, "x")
        assert pipe("a") == "A"
        assert pipe("b") == "B"
        assert built == [1]

    def test_attributes_come_from_the_real_model(self):
        class _Pipe:
            lang = "en"

        assert net.LazyModel(_Pipe, "x").lang == "en"

    def test_a_build_failure_is_shown_and_raised(self, monkeypatch):
        rec = _Recorder()
        monkeypatch.setattr(net, "mb", rec)
        pipe = net.LazyModel(_boom, "Stanza_functions_util.py", "the Stanza English language model")
        try:
            pipe("text")
        except ConnectionError:
            pass
        else:
            raise AssertionError("the failure must not be swallowed")
        assert len(rec.errors) == 1
        assert "Stanza_functions_util.py" in rec.errors[0][1]

    def test_a_failed_build_is_retried_on_the_next_use(self, monkeypatch):
        monkeypatch.setattr(net, "mb", _Recorder())
        state = {"n": 0}

        def build():
            state["n"] += 1
            if state["n"] == 1:
                raise ConnectionError("transient")
            return lambda text: text

        pipe = net.LazyModel(build, "x")
        try:
            pipe("a")
        except ConnectionError:
            pass
        assert pipe("a") == "a"

    def test_a_builder_that_returns_nothing_is_an_error(self, monkeypatch):
        monkeypatch.setattr(net, "mb", _Recorder())
        pipe = net.LazyModel(lambda: None, "x")
        try:
            pipe("a")
        except RuntimeError:
            pass
        else:
            raise AssertionError("a missing model must raise, not return None")


class TestReportDownloadFailure:
    def test_message_carries_the_real_exception(self, monkeypatch):
        rec = _Recorder()
        monkeypatch.setattr(net, "mb", rec)
        net.report_download_failure("Stanza_functions_util.py", ConnectionError("getaddrinfo failed"))
        _, message = rec.errors[0]
        assert "ConnectionError" in message
        assert "getaddrinfo failed" in message

    def test_message_names_the_script_and_says_what_to_do(self, monkeypatch):
        rec = _Recorder()
        monkeypatch.setattr(net, "mb", rec)
        net.report_download_failure("wordclouds_util.py", OSError("nope"), "the Stanza English language model")
        _, message = rec.errors[0]
        assert "wordclouds_util.py" in message
        assert "the Stanza English language model" in message
        assert "What to do" in message

    def test_suggests_the_firewall_and_alternative_package_routes(self, monkeypatch):
        rec = _Recorder()
        monkeypatch.setattr(net, "mb", rec)
        net.report_download_failure("x", OSError("nope"))
        _, message = rec.errors[0]
        assert "raw.githubusercontent.com" in message
        assert "spaCy" in message


# ---- formerly tests/test_stanza_offline.py ------------------------------------------------------------------

import enum  # noqa: E402
import glob  # noqa: E402

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
sys.path.insert(0, SRC)


class _DownloadMethod(enum.Enum):
    NONE = 1
    REUSE_RESOURCES = 2
    DOWNLOAD_RESOURCES = 3


def _fake_stanza(monkeypatch):
    calls = []
    stanza = types.ModuleType("stanza")
    stanza.Pipeline = lambda *args, **kwargs: calls.append((args, kwargs)) or "pipeline"
    core = types.ModuleType("stanza.pipeline.core")
    core.DownloadMethod = _DownloadMethod
    pipeline = types.ModuleType("stanza.pipeline")
    pipeline.core = core
    stanza.pipeline = pipeline
    monkeypatch.setitem(sys.modules, "stanza", stanza)
    monkeypatch.setitem(sys.modules, "stanza.pipeline", pipeline)
    monkeypatch.setitem(sys.modules, "stanza.pipeline.core", core)
    return calls


def test_pipeline_reuses_local_resources(monkeypatch):
    calls = _fake_stanza(monkeypatch)
    assert net.stanza_pipeline(lang="en", processors="tokenize,lemma", verbose=False) == "pipeline"
    (args, kwargs) = calls[0]
    assert kwargs["download_method"] is _DownloadMethod.REUSE_RESOURCES
    assert kwargs["lang"] == "en" and kwargs["processors"] == "tokenize,lemma" and kwargs["verbose"] is False


def test_positional_language_is_passed_through(monkeypatch):
    calls = _fake_stanza(monkeypatch)
    net.stanza_pipeline("fr", processors="tokenize")
    assert calls[0][0] == ("fr",)


def test_an_explicit_download_method_is_kept(monkeypatch):
    calls = _fake_stanza(monkeypatch)
    net.stanza_pipeline(lang="en", download_method=_DownloadMethod.DOWNLOAD_RESOURCES)
    assert calls[0][1]["download_method"] is _DownloadMethod.DOWNLOAD_RESOURCES


def test_no_pipeline_in_src_is_built_with_stanza_pipeline_directly():
    direct = []
    for path in sorted(glob.glob(os.path.join(SRC, "*.py"))):
        if os.path.basename(path) == "IO_internet_util.py":
            continue
        for n in ast.walk(ast.parse(open(path, encoding="utf-8-sig").read())):
            if (
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr == "Pipeline"
                and isinstance(n.func.value, ast.Name)
                and n.func.value.id == "stanza"
            ):
                direct.append(f"{os.path.basename(path)}:{n.lineno}")
    assert direct == [], "build Stanza pipelines with IO_internet_util.stanza_pipeline: " + ", ".join(direct)


def test_multilingual_pipeline_reuses_local_resources(monkeypatch):
    _fake_stanza(monkeypatch)
    calls = []
    multilingual = types.ModuleType("stanza.pipeline.multilingual")
    multilingual.MultilingualPipeline = lambda *args, **kwargs: calls.append(kwargs) or "multilingual"
    monkeypatch.setitem(sys.modules, "stanza.pipeline.multilingual", multilingual)
    assert net.stanza_multilingual_pipeline(lang_id_config={"langid_lang_subset": ["en"]}) == "multilingual"
    assert calls[0]["download_method"] is _DownloadMethod.REUSE_RESOURCES
    assert calls[0]["lang_id_config"] == {"langid_lang_subset": ["en"]}


def test_no_multilingual_pipeline_in_src_is_built_directly():
    direct = []
    for path in sorted(glob.glob(os.path.join(SRC, "*.py"))):
        if os.path.basename(path) == "IO_internet_util.py":
            continue
        for n in ast.walk(ast.parse(open(path, encoding="utf-8-sig").read())):
            if (
                isinstance(n, ast.Call)
                and getattr(n.func, "id", getattr(n.func, "attr", None)) == "MultilingualPipeline"
            ):
                direct.append(f"{os.path.basename(path)}:{n.lineno}")
    assert direct == [], "build it with IO_internet_util.stanza_multilingual_pipeline: " + ", ".join(direct)


class _Resp:
    def __init__(self, status, text):
        self.status_code, self.text = status, text


def test_release_check_asks_github_once_per_session(monkeypatch):
    # every window used to ask GitHub before it could be used; the first answer is
    # kept in the environment, which the windows the menu starts inherit
    import IO_internet_util

    monkeypatch.delenv(IO_internet_util.GITHUB_RELEASE_ENV, raising=False)
    monkeypatch.setattr(IO_internet_util, "internet_on", lambda: True)
    calls = []
    requests = types.SimpleNamespace(get=lambda url, timeout: calls.append(url) or _Resp(200, "1.6.50\n\n"))
    monkeypatch.setitem(sys.modules, "requests", requests)
    assert IO_internet_util.fetch_GitHub_release_version() == "1.6.50"
    assert IO_internet_util.fetch_GitHub_release_version() == "1.6.50"
    assert len(calls) == 1
    assert os.environ[IO_internet_util.GITHUB_RELEASE_ENV] == "1.6.50"


def test_release_check_failure_is_not_remembered(monkeypatch):
    import IO_internet_util

    monkeypatch.delenv(IO_internet_util.GITHUB_RELEASE_ENV, raising=False)
    monkeypatch.setattr(IO_internet_util, "internet_on", lambda: False)
    assert IO_internet_util.fetch_GitHub_release_version() == "0.0.0"
    monkeypatch.setattr(IO_internet_util, "internet_on", lambda: True)
    monkeypatch.setitem(sys.modules, "requests", types.SimpleNamespace(get=lambda url, timeout: _Resp(404, "")))
    assert IO_internet_util.fetch_GitHub_release_version() == "0.0.0"
    assert IO_internet_util.GITHUB_RELEASE_ENV not in os.environ


def test_wait_for_server_returns_as_soon_as_the_port_answers():
    # CoreNLP used to be given a fixed 5 s to start: often too long, sometimes too short
    import socket

    import IO_internet_util

    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    port = server.getsockname()[1]
    threading.Timer(0.3, server.listen).start()
    start = time.time()
    try:
        assert IO_internet_util.wait_for_server(port, timeout=10)
    finally:
        server.close()
    assert time.time() - start < 3


def test_wait_for_server_stops_when_the_server_process_has_died():
    import socket

    import IO_internet_util

    free = socket.socket()
    free.bind(("127.0.0.1", 0))
    port = free.getsockname()[1]
    free.close()  # nothing listens on port now
    dead = types.SimpleNamespace(poll=lambda: 1)
    start = time.time()
    assert not IO_internet_util.wait_for_server(port, process=dead, timeout=10)
    assert time.time() - start < 2
    assert not IO_internet_util.wait_for_server(port, timeout=0.5)


def test_stanza_resources_dir_honours_STANZA_RESOURCES_DIR(monkeypatch, tmp_path):
    import IO_internet_util

    monkeypatch.setenv("STANZA_RESOURCES_DIR", str(tmp_path))
    assert IO_internet_util._stanza_resources_dir_without_stanza() == str(tmp_path)


def test_stanza_resources_dir_without_stanza_matches_stanza(monkeypatch):
    """The Parser & language setup GUI lists Stanza's languages without importing Stanza (3.4 s): the folder it
    computes must be Stanza's own DEFAULT_MODEL_DIR."""
    import subprocess
    import sys

    import pytest

    monkeypatch.delenv("STANZA_RESOURCES_DIR", raising=False)
    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
    code = (
        f"import sys; sys.path.insert(0, {src!r})\n"
        "try:\n    from stanza.resources.common import DEFAULT_MODEL_DIR\nexcept ImportError:\n    print('SKIP'); raise SystemExit\n"
        "import importlib.util, os\n"
        f"spec = importlib.util.spec_from_file_location('iu', os.path.join({src!r}, 'IO_internet_util.py'))\n"
        "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
        "print(m._stanza_resources_dir_without_stanza() == DEFAULT_MODEL_DIR)"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120).stdout.strip()
    if out.endswith("SKIP"):
        pytest.skip("stanza not installed")
    assert out.endswith("True")


def test_stanza_download_only_as_a_fallback():
    """stanza.download() fetches resources.json from GitHub on every call. Before a pipeline it is not needed
    (IO_internet_util.stanza_pipeline downloads only what is missing), and offline it fails: only call it in
    an except handler, after the pipeline could not be built (DB_PCACE's lemmatizer called it every run)."""
    import ast
    import os

    _SRC = os.path.join(os.path.dirname(__file__), "..", "src")
    bad = []
    for f in sorted(os.listdir(_SRC)):
        if not f.endswith(".py") or f in ("IO_internet_util.py", "NLP_setup_package_language_main.py"):
            continue
        tree = ast.parse(open(os.path.join(_SRC, f), encoding="utf-8").read())
        handled = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                handled |= {id(n) for n in ast.walk(node)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and ast.unparse(node.func) == "stanza.download" and id(node) not in handled:
                bad.append(f"{f}:{node.lineno}")
    assert not bad, bad


# Offline with the models on disk (1.6.60) -----------------------------------------------------------------------


class _Hub:
    """Stands in for huggingface_hub.constants: records the offline flag each load ran under."""

    HF_HUB_OFFLINE = False
    HF_HUB_DISABLE_XET = False
    HF_HUB_CACHE = "/hub"


def _fake_hub(monkeypatch):
    hub = _Hub()
    package = _module("huggingface_hub", constants=hub)
    monkeypatch.setitem(sys.modules, "huggingface_hub", package)
    monkeypatch.setitem(sys.modules, "huggingface_hub.constants", hub)
    return hub


def _windows(monkeypatch):
    shown = []

    def run_with_progress(work, window=None, **kw):
        shown.append(kw)
        work()

    monkeypatch.setattr(net, "run_with_progress", run_with_progress)
    return shown


def test_a_model_on_disk_loads_offline_with_no_question_and_no_window(monkeypatch):
    hub = _fake_hub(monkeypatch)
    rec = _offline(monkeypatch, answer=False)  # no network, and No to the question: neither may matter
    shown = _windows(monkeypatch)
    modes = []

    def load():
        modes.append(hub.HF_HUB_OFFLINE)
        return "model"

    assert net.load_model("tool", load, "the model", repo_ids=["org/name"]) == "model"
    assert modes == [True]  # loaded from disk, the Hub offline
    assert hub.HF_HUB_OFFLINE is False  # and put back
    assert shown == [] and rec.errors == []


def test_a_missing_file_asks_about_the_internet_and_stops_on_no(monkeypatch):
    _fake_hub(monkeypatch)
    _offline(monkeypatch, answer=False)
    shown = _windows(monkeypatch)
    calls = []

    def load():
        calls.append(1)
        raise FileNotFoundError("model.safetensors")  # a first run, or a download stopped halfway

    assert net.load_model("tool", load, "the model", repo_ids=["org/name"]) is None
    assert calls == [1] and shown == []


def test_a_missing_model_downloads_behind_a_window_with_its_name_and_size(monkeypatch):
    hub = _fake_hub(monkeypatch)
    monkeypatch.setattr(net, "internet_on", lambda: True)
    shown = _windows(monkeypatch)
    modes = []

    def load():
        modes.append(hub.HF_HUB_OFFLINE)
        if hub.HF_HUB_OFFLINE:
            raise OSError("not in the cache")
        return "model"

    model = net.load_model(
        "tool", load, 'the GLiNER model "urchade/gliner_medium-v2.1"', repo_ids=["urchade/gliner_medium-v2.1"]
    )
    assert model == "model"
    assert modes == [True, False]
    (window,) = shown
    assert 'the GLiNER model "urchade/gliner_medium-v2.1" (about 750 MB)' in window["message"]
    assert "closes by itself" in window["message"]
    assert window["watch_dir"] == [os.path.join("/hub", "models--urchade--gliner_medium-v2.1")]


def test_a_failed_download_is_shown_in_a_dialog(monkeypatch):
    _fake_hub(monkeypatch)
    monkeypatch.setattr(net, "internet_on", lambda: True)
    rec = _Recorder()
    monkeypatch.setattr(net, "mb", rec)
    _windows(monkeypatch)

    def load():
        raise OSError("Connection reset")

    assert net.load_model("tool", load, "the model", repo_ids=["org/name"]) is None
    assert rec.errors and "Connection reset" in rec.errors[0][1]


def test_an_error_that_is_not_a_missing_file_is_raised(monkeypatch):
    _fake_hub(monkeypatch)
    shown = _windows(monkeypatch)

    def load():
        raise ValueError("bad configuration")

    try:
        net.load_model("tool", load, "the model")
        raise AssertionError("not raised")
    except ValueError:
        pass
    assert shown == []


def test_internet_needed_asks_only_when_something_is_missing(monkeypatch):
    rec = _offline(monkeypatch, answer=False)
    assert net.internet_needed("tool", False) is True
    assert net.internet_needed("tool", True) is False
    assert rec.errors == []


def test_size_text():
    assert net.size_text(750) == "about 750 MB"
    assert net.size_text(1100) == "about 1.1 GB"
    assert net.size_text(None) == ""


def test_model_tools_no_longer_ask_about_the_internet_before_every_run():
    # they asked whether or not the model was on disk, and No ended the run (docs/future-work.md);
    # the network tools (geocoding, DBpedia, YAGO, websites) keep the question
    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
    for name in (
        "GLiNER_util.py",
        "BERT_util.py",
        "sentiment_analysis_main.py",
        "shape_of_stories_main.py",
        "topic_modeling_main.py",
        "word2vec_Gensim_util.py",
    ):
        with open(os.path.join(src, name), encoding="utf-8") as f:
            assert "check_internet_availability_warning(" not in f.read(), name
    for name in ("GIS_geocode_util.py", "knowledge_graphs_main.py"):
        with open(os.path.join(src, name), encoding="utf-8") as f:
            assert "check_internet_availability_warning(" in f.read(), name


def test_a_finished_file_is_not_counted_twice(tmp_path):
    # the Hugging Face cache keeps each file once, in blobs/, and links to it from snapshots/: following the link
    # counted it twice, and the download window jumped from 80 MB to 173 at the end of a 90 MB model
    blobs = tmp_path / "blobs"
    blobs.mkdir()
    (blobs / "abc").write_bytes(b"x" * 2 * 1024 * 1024)
    snapshot = tmp_path / "snapshots" / "rev"
    snapshot.mkdir(parents=True)
    try:
        os.symlink(blobs / "abc", snapshot / "model.safetensors")
    except OSError as e:  # Windows makes links only for an administrator or in Developer Mode (WinError 1314)
        import pytest

        pytest.skip("cannot make a symbolic link here: %s" % e)
    assert net.folder_size_mb(str(tmp_path)) == 2


def _calls_outside_load_model(path, names):
    """Calls to any of `names` in the file that are not inside an IO_internet_util.load_model(...) call."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    parents = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node

    def name_of(func):
        return func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")

    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and name_of(node.func) in names:
            up = parents.get(node)
            while up is not None and not (isinstance(up, ast.Call) and name_of(up.func) == "load_model"):
                up = parents.get(up)
            if up is None:
                found.append(node.lineno)
    return found


def test_every_model_a_tool_downloads_goes_through_the_download_window():
    # a model's first download shows the window with its name, size and MB so far (#580); a SentenceTransformer or
    # from_pretrained call outside load_model downloads with no window, or only a 6-second alert
    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
    loads = {"SentenceTransformer", "sentiment_pipeline", "FCoref", "Maverick", "load_GLiNER"}
    for name in (
        "BERT_util.py",
        "GLiNER_util.py",
        "semantic_similarity_util.py",
        "text_classifier_util.py",
        "topic_modeling_bert_util.py",
        "coreference_neural_util.py",
        "WSI_util.py",
    ):
        path = os.path.join(src, name)
        outside = _calls_outside_load_model(path, loads)
        # BERT_util's sentiment_analysis_BERT reuses the pipeline load_model built first (sentiment_pipeline caches it)
        allowed = {"BERT_util.py": 1}
        assert len(outside) <= allowed.get(name, 0), (name, outside)
    for name in ("BERT_util.py", "WSI_util.py", "topic_modeling_bert_util.py", "spaCy_util.py"):
        with open(os.path.join(src, name), encoding="utf-8") as f:
            assert "for the first time" not in f.read(), name  # the 6-second alerts the window replaces


def test_a_spacy_model_downloads_behind_the_window(monkeypatch):
    import spacy_model_util

    monkeypatch.setattr(net, "internet_on", lambda: True)
    shown = _windows(monkeypatch)
    ran = []
    monkeypatch.setattr(spacy_model_util.subprocess, "check_call", ran.append)
    spacy_model_util.download("en_core_web_sm")
    assert ran and ran[0][-1] == "en_core_web_sm"
    assert 'the spaCy model "en_core_web_sm" (about 13 MB)' in shown[0]["message"]


def test_no_spacy_download_when_the_user_says_no(monkeypatch):
    import spacy_model_util

    _offline(monkeypatch, answer=False)
    ran = []
    monkeypatch.setattr(spacy_model_util.subprocess, "check_call", ran.append)
    try:
        spacy_model_util.download("en_core_web_sm")
        raise AssertionError("no OSError")
    except OSError:
        pass
    assert ran == []
