"""The progress window of a tool's Run (#580, #1616): what it reads from the messages the tools already give."""

import io
import os
import sys

import pytest

import progress_window_util as pw


class FakeWindow:
    """Stands for the window's process: records what it is sent."""

    def __init__(self):
        self.sent = []

    def poll(self):
        return None


@pytest.fixture
def opened(monkeypatch):
    runs = []

    def _open(self):
        self.process = FakeWindow()
        runs.append(self)

    monkeypatch.delenv("NLP_SILENT", raising=False)
    monkeypatch.setattr(pw.ProgressRun, "_open", _open)
    monkeypatch.setattr(pw.ProgressRun, "send", lambda self, **m: self.process and self.process.sent.append(m))
    monkeypatch.setattr(pw.ProgressRun, "quit", lambda self: self.process and self.process.sent.append({"quit": True}))
    monkeypatch.setattr(pw, "_last_window", None)
    return runs


def now():
    """The run under way (a test calls it only inside one)."""
    run = pw.current()
    assert run is not None
    return run


def sent(run, key):
    return [m[key] for m in run.process.sent if key in m]


@pytest.mark.parametrize(
    "text, step",
    [
        ("Started running GLiNER for NER annotators at", ("Started", "GLiNER for NER annotators")),
        ("Started running MALLET Topic modeling at ", ("Started", "MALLET Topic modeling")),
        ("Finished running GLiNER NER annotator at", ("Finished", "GLiNER NER annotator")),
        ("Started geocoding locations at", ("Started", "geocoding locations")),
        ("No sort order available. Files will be read without sorting.", None),
        ("Opening 3 output files... Please wait...", None),
    ],
)
def test_step_of(text, step):
    assert pw.step_of(text) == step


@pytest.mark.parametrize(
    "line",
    ["Processing file 12/300 a b.txt", "Processing file  12 \\ 300 a b.txt", "OCR processing file 12/300 a b.txt"],
)
def test_document_lines(line):
    found = pw.DOCUMENT.match(line)
    assert found is not None and found.groups() == ("12", "300", "a b.txt")


def test_duration():
    assert [pw.duration(s) for s in (4.9, 250, 3900)] == ["4 s", "4 min 10 s", "1 h 5 min"]


def test_a_run_shows_its_step_documents_and_result(opened, tmp_path, capsys):
    def tool():
        run = now()
        assert run.message("Started running BERT NER at", "It may take 3 minutes. Please, be patient...")
        for i in (1, 2, 3):
            print(f"Processing file {i}/3 doc{i}.txt")  # noqa: T201 (what the tools print)
        assert run.message("Finished running BERT NER at")
        assert run.files(4, 4, 9, str(tmp_path))

    pw.with_progress_window(tool)()
    (run,) = opened
    assert sent(run, "step") == ["BERT NER"]
    assert sent(run, "note")[0] == "It may take 3 minutes."
    documents = sent(run, "document")
    assert documents[0] == [1, 3, "doc1.txt"] and documents[-1] == [3, 3, "doc3.txt"]
    (done,) = sent(run, "done")
    assert done["text"] == "4 files produced, all opened now. The folder holds 9 files in all."
    assert done["folder"] == str(tmp_path)
    assert "Processing file 2/3 doc2.txt" in capsys.readouterr().out  # the terminal still has every line
    assert pw.current() is None


def test_a_run_stopped_by_a_message_opens_no_window(opened):
    pw.with_progress_window(lambda: None)()
    assert opened == []


def test_a_run_that_stops_after_its_start_just_closes(opened):
    pw.with_progress_window(lambda: now().message("Started running X at"))()
    assert sent(opened[0], "quit") and not sent(opened[0], "done")


def test_an_error_closes_the_window_and_is_raised(opened):
    def tool():
        now().message("Started running X at")
        raise KeyError("column")

    before = sys.stdout
    with pytest.raises(KeyError):
        pw.with_progress_window(tool)()
    assert sys.stdout is before and pw.current() is None
    assert sent(opened[0], "quit") and not sent(opened[0], "done")


def test_the_next_run_closes_the_last_window(opened):
    def tool():
        now().message("Started running X at")
        now().message("Finished running X at")

    run = pw.with_progress_window(tool)
    run()
    assert not sent(opened[0], "quit")
    run()
    assert sent(opened[0], "quit") and len(opened) == 2


def test_hidden_while_a_dialog_waits(opened):
    from tkinter import commondialog

    def tool():
        now().message("Started running X at")
        commondialog.Dialog.show(FakeDialog())  # pyright: ignore[reportArgumentType] (a stand-in)

    class FakeDialog:
        def _fixoptions(self):
            raise RuntimeError("shown")

    original = commondialog.Dialog.show
    with pytest.raises(RuntimeError):
        pw.with_progress_window(tool)()
    assert sent(opened[0], "hidden") == [True, False]
    assert commondialog.Dialog.show is original


def test_silent_runs_have_no_window(opened, monkeypatch):
    monkeypatch.setenv("NLP_SILENT", "1")
    pw.with_progress_window(lambda: pytest.fail("a run") if pw.current() else None)()


def test_a_window_whose_process_ended_does_not_stop_the_analysis():
    run = pw.ProgressRun()

    class Gone:
        stdin = io.StringIO()

    Gone.stdin.close()
    run.process = Gone()  # pyright: ignore[reportAttributeAccessIssue] (a stand-in for the window's process)
    assert run.send(step="X") is False


def test_too_many_files_are_said_not_opened():
    assert pw.result_text(14, 0, 14) == "14 files produced, too many to open at once."
    assert pw.result_text(1, 1, 1) == "1 file produced, opened now."


def test_every_tool_gets_it_from_the_run_button():
    with open(os.path.join(os.path.dirname(pw.__file__), "GUI_theme_util.py"), encoding="utf-8") as f:
        assert "progress_window_util.with_progress_window(kwargs" in f.read()


# ---- the window never flashes (Cora, 16 Dec): the bar's mode and the hiding for dialogs ---------------------------


def test_the_bar_changes_mode_at_most_once_a_step():
    bar = pw.Bar()
    assert bar.moving and not bar.step()  # a step starts moving: nothing to redraw
    assert bar.document(1, 3) and not bar.moving
    assert not bar.activity()  # "Making the charts" after documents: the count stays
    assert bar.document(2, 3) and (bar.value, bar.maximum) == (1, 3)
    assert not bar.document(2, 3)  # the same document again: nothing drawn
    assert bar.step_done() and bar.value == 3
    assert not bar.activity() and not bar.moving
    assert bar.step() and bar.moving  # the next step moves again
    assert not bar.activity() and not bar.document(1, 1)  # one document: no count, still moving


def test_a_step_with_no_documents_never_stops_moving():
    bar = pw.Bar()
    assert not any([bar.activity(), bar.activity(), bar.step_done(), bar.activity()]) and bar.moving


def test_a_dialog_hides_the_window_only_when_it_stays_open():
    seen = pw.Visibility()
    seen.dialog(True, 10.0)
    assert seen.tick(10.1) is None  # a box closed at once never makes the window blink
    seen.dialog(False, 10.2)
    assert seen.tick(10.5) is None
    seen.dialog(True, 11.0)
    assert seen.tick(11.0 + pw.Visibility.HIDE_AFTER) == "hide"
    assert seen.tick(12.0) is None  # hidden once, not again and again
    seen.dialog(False, 13.0)
    assert seen.tick(13.0) == "show"


def test_closed_by_the_user_stays_closed_until_the_result():
    seen = pw.Visibility()
    seen.closed_by_user = True
    assert seen.tick(1.0) == "hide"
    seen.dialog(True, 2.0)
    seen.dialog(False, 3.0)
    assert seen.tick(4.0) is None
    seen.closed_by_user = False
    assert seen.tick(5.0) == "show"


def test_step_names_start_with_a_capital(opened):
    pw.with_progress_window(lambda: now().message("Started running the lemma/filter algorithm at"))()
    assert sent(opened[0], "step") == ["The lemma/filter algorithm"]


def test_the_moving_bar_moves_slowly_and_stays_in_its_trough():
    import progress_window as window

    width, block = 420, 105
    frames = [window.sweep_position(i * window.FRAME_MS / 1000, width, block) for i in range(400)]
    assert min(frames) >= 0 and max(frames) <= width - block
    assert max(abs(b - a) for a, b in zip(frames, frames[1:], strict=False)) < 8  # pixels per 40 ms frame


def test_step_names_lose_the_brackets_of_a_python_list():
    assert pw.first_capital("Stanza ['NER'] annotator") == "Stanza NER annotator"


def test_no_window_in_the_frozen_menu_and_the_old_box_shows(monkeypatch):
    monkeypatch.setattr(pw.sys, "frozen", True, raising=False)
    run = pw.ProgressRun()
    assert run.message("Started running X at") is False and run.process is None
    assert run.files(3, 3, 3, ".") is False


def test_nested_lists_of_output_files_count_their_files():
    assert pw.count(["a", ["b", "c"], ("d",)]) == 4


def test_documents_read_together_are_shown_as_one_batch(opened):
    def tool():
        now().message("Started running Stanza depparse annotator at")
        print("Processing documents 1-30/300")  # noqa: T201

    pw.with_progress_window(tool)()
    assert sent(opened[0], "batch") == [[1, 30, 300]]


def test_a_tool_without_OpenOutputFiles_gives_its_folder(opened, tmp_path):
    (tmp_path / "sub").mkdir()
    for name in ("a.csv", "sub/b.html", "sub/c.png"):
        (tmp_path / name).write_text("x")

    def tool():
        now().message("Started running the Corpus Profiler at")
        assert pw.report_folder(str(tmp_path), opened=1)

    pw.with_progress_window(tool)()
    (done,) = sent(opened[0], "done")
    assert done["text"].startswith("3 files produced, 1 of them opened now") and done["folder"] == str(tmp_path)
    assert pw.report_folder(str(tmp_path)) is False  # no run under way
