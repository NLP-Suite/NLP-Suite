"""One progress window for a tool's Run (#580, #1616; 1.6.62), in place of a box at the start and end of each step.

GUI_theme_util.run_button wraps every tool's Run command in with_progress_window. Nothing shows until the run says what
it is doing, so a run stopped by a message ("no option selected") opens no window. What it shows comes from what
the tools already say:
  - IO_user_interface_util.timed_alert's "Started running X at" and "Finished running X at": the step;
  - the line every tool prints for each document, "Processing file 12/300 name.txt", read as it is printed: the
    document, and how far the bar is;
  - IO_files_util.OpenOutputFiles: the last screen's count of files and its Open folder button.
A step that names no documents has a moving bar. The window is a process of its own (progress_window.py).

Without a run under way (a setup window, the tool sweep, NLP_SILENT) `current()` is None and the callers do what they
did before. No third-party imports; tkinter only inside functions. Tested in tests/test_progress_window_util.py.
"""

import contextlib
import functools
import json
import os
import re
import subprocess
import sys
import time

_current = None
_last_window = None  # the window left open on its last screen, closed by the next Run

DOCUMENT = re.compile(r"^\s*(?:OCR p|P)rocessing (?:file|document)\s+(\d+)\s*[/\\]\s*(\d+)\s*(.*)$")
BATCH = re.compile(r"^\s*Processing documents\s+(\d+)\s*-\s*(\d+)\s*/\s*(\d+)\s*$")  # text_batches_util
STEP = re.compile(r"^\s*(Started|Finished)\s+(?:running\s+)?(.*?)(?:\s+at)?[\s:.]*$", re.S)
WAIT = re.compile(r"(Depending upon corpus size.*|Please,? be patient.*)$", re.S | re.I)
DOCUMENT_EVERY = 0.1  # seconds between two documents shown


def current():
    """The run under way, or None."""
    return _current


def duration(seconds):
    """Seconds as a person says them: 42 s, 4 min 10 s, 1 h 5 min."""
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds} s"
    if seconds < 3600:
        return f"{seconds // 60} min {seconds % 60} s"
    return f"{seconds // 3600} h {seconds % 3600 // 60} min"


def shorten(name, limit=48):
    name = str(name).strip()
    return name if len(name) <= limit else name[: limit // 2 - 1] + "…" + name[-(limit // 2) :]


def step_of(text):
    """("Started" or "Finished", what) from a timed_alert's text, or None for a message of another kind."""
    found = STEP.match(str(text))
    return (found[1], " ".join(found[2].split())) if found else None


def count(files):
    """How many files a list given to OpenOutputFiles names; some tools nest a list in it."""
    return sum(count(f) if isinstance(f, (list, tuple)) else 1 for f in files)


def report_folder(folder, opened=0):
    """A tool that makes its files without OpenOutputFiles (the corpus profiler) gives its folder to the last screen:
    every file in it and its subfolders counts as made by this run."""
    run = current()
    if run is None or not folder or not os.path.isdir(folder):
        return False
    made = sum(len(files) for _, _, files in os.walk(folder))
    return run.files(made, opened, made, folder)


def result_text(produced, opened, in_folder):
    """The last screen's words: how many files this run made, and which of them opened."""
    if not produced:
        return ""
    text = "1 file produced" if produced == 1 else f"{produced} files produced"
    if opened and opened == produced:
        text += ", opened now" if produced == 1 else ", all opened now"
    elif opened:
        text += f", {opened} of them opened now"
    elif produced > 10:
        text += ", too many to open at once"
    text += "."
    if in_folder > produced:
        text += f" The folder holds {in_folder} files in all."
    return text


def first_capital(text):
    """A step as the tools name it ("the lemma/filter algorithm for ...", "Stanza ['NER'] annotator") made a heading."""
    text = re.sub(r"\[((?:'[^']*'(?:, )?)+)\]", lambda m: m[1].replace("'", ""), str(text).strip())
    return text[:1].upper() + text[1:]


class Bar:
    """The window's bar: what it shows, changed only when it must, so it never flashes.

    A step starts with a moving bar. Once the step has counted documents the bar stays a count until the next step,
    whatever short activity ("Making the charts") follows; a step's end fills a count. Each method returns True when
    what the bar shows changed, the only time the window draws it again.
    """

    def __init__(self):
        self.moving, self.value, self.maximum, self.counted = True, 0, 0, False

    def _set(self, moving, value=0, maximum=0):
        changed = (moving, value, maximum) != (self.moving, self.value, self.maximum)
        self.moving, self.value, self.maximum = moving, value, maximum
        return changed

    def step(self):
        self.counted = False
        return self._set(True)

    def document(self, i, n):
        if n > 1:
            self.counted = True
            return self._set(False, max(0, i - 1), n)  # i is being read, not done
        return False if self.counted else self._set(True)

    def activity(self):
        return False if self.counted else self._set(True)

    def step_done(self):
        return self._set(False, self.maximum, self.maximum) if self.counted else False


class Visibility:
    """The window hides for a dialog of the tool only when the dialog is still open after HIDE_AFTER seconds: a box
    that closes at once, or a window the tool waits on for a moment, does not make it blink. tick() returns "hide",
    "show" or None, what the window must do now."""

    HIDE_AFTER = 0.4

    def __init__(self):
        self.dialog_since = None  # when the dialog under way opened
        self.withdrawn = False
        self.closed_by_user = False

    def dialog(self, open_now, now):
        self.dialog_since = now if open_now else None

    def tick(self, now):
        hide = self.closed_by_user or (self.dialog_since is not None and now - self.dialog_since >= self.HIDE_AFTER)
        if hide != self.withdrawn:
            self.withdrawn = hide
            return "hide" if hide else "show"
        return None


class _Reader:
    """sys.stdout during a run: passes everything on, and tells the window of each "Processing file i/n" line."""

    def __init__(self, stream, run):
        self._stream, self._run, self._line = stream, run, ""

    def write(self, text):
        written = self._stream.write(text) if self._stream is not None else len(text)
        self._line += text
        *lines, self._line = self._line.split("\n")
        self._line = self._line[-2000:]
        for line in lines:
            found = DOCUMENT.match(line)
            if found:
                self._run.document(int(found[1]), int(found[2]), found[3])
                continue
            found = BATCH.match(line)
            if found:
                self._run.batch(int(found[1]), int(found[2]), int(found[3]))
        return written

    def flush(self):
        if self._stream is not None:
            self._stream.flush()

    def __getattr__(self, name):
        return getattr(self._stream, name)


class ProgressRun:
    def __init__(self, title="", place=None):
        self.title, self.place = title, place
        self.started = time.time()
        self.process = None
        self.finished_a_step = False
        self.error_shown = False  # an error box: a run that made nothing then just closes, with no "Finished"
        self.produced = self.opened = self.in_folder = 0
        self.folder = ""
        self._last_document = 0.0
        self._hidden = 0

    # the window's process ------------------------------------------------------------------------------

    def _open(self):
        """Start the window's process. Inside the frozen menu sys.executable is the menu itself, not a Python: no
        window there, and the old boxes show, as they do when the process cannot start."""
        if getattr(sys, "frozen", False):
            return
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "progress_window.py")
        command = [sys.executable, script, *(str(p) for p in self.place or ())]
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            self.process = subprocess.Popen(
                command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, creationflags=flags, text=True,
                encoding="utf-8",
            )  # fmt: skip
        except OSError as e:
            print("The progress window could not open: " + str(e))  # noqa: T201
            return
        self.send(title=self.title or "NLP Suite")

    def send(self, **message):
        """Write one message; a window that is gone (its process ended) is no reason to stop the analysis."""
        if self.process is None or self.process.stdin is None:
            return False
        try:
            self.process.stdin.write(json.dumps(message) + "\n")
            self.process.stdin.flush()
            return True
        except (OSError, ValueError):
            return False

    def quit(self):
        if self.process is not None and self.process.stdin is not None:
            self.send(quit=True)
            with contextlib.suppress(OSError, ValueError):
                self.process.stdin.close()

    # what the run says ---------------------------------------------------------------------------------

    def message(self, text, extra=""):
        """A timed_alert's text: True when it was a step's start or end and is shown here, so no box is needed."""
        step = step_of(text)
        if step is None:
            if self.process is not None and str(text).startswith("Opening"):
                self.activity("Opening the output files")  # OpenOutputFiles' own (silent) message
            return False
        kind, what = step
        if self.process is None:
            self._open()
            if self.process is None:
                return False  # no window: the old box
        if kind == "Started":
            self.send(step=first_capital(what or self.title), note=WAIT.sub("", str(extra)).strip())
        else:
            self.finished_a_step = True
            self.send(step_done=True, note=str(extra).strip())
        return True

    def document(self, i, n, name=""):
        if self.process is None:
            return
        now = time.time()
        if now - self._last_document >= DOCUMENT_EVERY or i in (1, n):
            self._last_document = now
            self.send(document=[i, n, str(name)])

    def batch(self, first, last, n):
        """Documents read together (a model given several at a time): the bar stays at the first until they are done."""
        if self.process is not None:
            self.send(batch=[first, last, n])

    def activity(self, text):
        self.send(activity=text)

    def files(self, produced, opened, in_folder, folder):
        """OpenOutputFiles' report. True when the last screen will show it."""
        if self.process is None:  # a run that announced no step still ends on the window's last screen
            self._open()
        if self.process is None or self.process.poll() is not None:
            return False
        self.produced += produced
        self.opened += opened
        self.in_folder, self.folder = in_folder, folder
        return True

    @contextlib.contextmanager
    def hidden(self):
        """Out of the way while a dialog of the tool waits for an answer."""
        self._hidden += 1
        if self._hidden == 1:
            self.send(hidden=True)
        try:
            yield
        finally:
            self._hidden -= 1
            if self._hidden == 0:
                self.send(hidden=False)

    def finish(self, default_folder=""):
        """The last screen; a run that neither made files nor finished a step was stopped, and just closes."""
        if self.process is None:
            return
        if not self.produced and (not self.finished_a_step or self.error_shown):
            self.quit()
            return
        folder = self.folder or default_folder
        took = duration(time.time() - self.started)
        self.send(
            done={
                "headline": ("Stopped by an error after " if self.error_shown else "Finished in ") + took,
                "text": result_text(self.produced, self.opened, self.in_folder),
                "folder": folder if folder and os.path.isdir(folder) else "",
            }
        )


@contextlib.contextmanager
def _hide_for_dialogs(run):
    """The tool's dialogs (message boxes, file choosers, windows it waits for) hide the progress window."""
    import tkinter as tk
    from tkinter import commondialog

    def hiding(original):
        @functools.wraps(original)
        def call(*args, **kwargs):
            dialog = args[0] if args else None
            if "error" in (str(getattr(dialog, "options", {}).get("icon", "")), str(kwargs.get("icon", ""))):
                run.error_shown = True
            with run.hidden():
                return original(*args, **kwargs)

        return call

    show, wait = commondialog.Dialog.show, tk.Misc.wait_window
    commondialog.Dialog.show, tk.Misc.wait_window = hiding(show), hiding(wait)
    try:
        yield
    finally:
        commondialog.Dialog.show, tk.Misc.wait_window = show, wait


def _silent():
    return os.environ.get("NLP_SILENT", "").strip().lower() not in ("", "0", "false", "no", "off")


def with_progress_window(command, window=None, output_folder=None):
    """`command` (a tool's Run) with the progress window around it."""

    @functools.wraps(command)
    def run(*args, **kwargs):
        global _current, _last_window
        if _current is not None or _silent():
            return command(*args, **kwargs)
        if _last_window is not None:
            _last_window.quit()
            _last_window = None
        title, place = "", None
        if window is not None:
            title = str(window.title())
            place = (
                window.winfo_rootx() + window.winfo_width() // 2,
                window.winfo_rooty() + window.winfo_height() // 3,
            )
        this = _current = ProgressRun(title, place)
        stdout = sys.stdout
        sys.stdout = _Reader(stdout, this)
        done = False
        try:
            with _hide_for_dialogs(this):
                result = command(*args, **kwargs)
            done = True
            return result
        finally:
            sys.stdout = stdout
            _current = None
            if done:
                this.finish(output_folder() if output_folder else "")
                _last_window = this
            else:
                this.quit()

    return run
