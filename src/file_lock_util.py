"""A file another program holds open (#572, and the crash in #1561): on Windows, a csv or xlsx open in Excel cannot be
read or written by the NLP Suite, and the run stopped with "PermissionError: [Errno 13] Permission denied" in the
terminal, with no word in the window.

GUI_util sends every error that ends a Run (Tk's report_callback_exception) through held_by_another_program: one
place, so the user gets one dialog naming the file, whichever function was reading or writing it. Only a file that
Windows reports as held by another program (a sharing or lock violation) gets that dialog; any other PermissionError
(a read-only file, a folder the user may not write to) goes on as before.
"""

import contextlib
import os
import sys

# the Windows errors for a file another program holds: opened without sharing it, or a part of it locked
SHARING_VIOLATION = 32
LOCK_VIOLATION = 33
HELD = (SHARING_VIOLATION, LOCK_VIOLATION)


def _windows_probe(path):
    """The Windows error code of opening path to read and write, sharing it every way, and reading its first byte:
    32 or 33 when another program holds it, 5 when the user may not, 0 when nothing is in the way."""
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)  # type: ignore[attr-defined]  # Windows only
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]
    generic_read_write = 0x80000000 | 0x40000000
    share_all = 0x1 | 0x2 | 0x4
    open_existing = 3
    handle = kernel32.CreateFileW(path, generic_read_write, share_all, None, open_existing, 0, None)
    if handle == wintypes.HANDLE(-1).value:
        return ctypes.get_last_error()  # type: ignore[attr-defined]
    try:
        buffer, read = ctypes.create_string_buffer(1), wintypes.DWORD()
        if kernel32.ReadFile(handle, buffer, 1, ctypes.byref(read), None):
            return 0
        return ctypes.get_last_error()  # type: ignore[attr-defined]
    finally:
        kernel32.CloseHandle(handle)


def held_by_another_program(error, probe=None, platform=None):
    """The file an error names when the error is that another program holds it, else None.

    error: what stopped a run. Only a PermissionError naming an existing file counts; its own Windows error code
    decides when it has one, else the file is probed (Python's open() and read() on Windows report a sharing violation
    as errno 13 with no Windows code). Never on another system: there, files are not locked this way."""
    if not isinstance(error, PermissionError):
        return None
    path = getattr(error, "filename", None)
    if not path or not os.path.isfile(path):
        return None
    if getattr(error, "winerror", None) in HELD:
        return path
    if (platform or sys.platform) != "win32":
        return None
    return path if (probe or _windows_probe)(path) in HELD else None


@contextlib.contextmanager
def naming(path):
    """Put the file's name on a PermissionError raised while reading or writing it: one raised by read() or write()
    (a locked part of the file) names no file, and the dialog could not say which to close."""
    try:
        yield
    except PermissionError as error:
        if not getattr(error, "filename", None):
            error.filename = path
        raise


def message(path, then="click Run again"):
    return (
        "The file\n\n"
        + path
        + "\n\nis open in another program (Excel, for one), and Windows does not let the NLP Suite read or write it "
        "while it is.\n\nClose the file in that program, then " + then + "."
    )


def could_not(path, error, doing="write"):
    """The message for an error opening, reading or writing path: the file held by another program when it is, else
    what the system said (a folder the user may not write to, a name Windows refuses, a file that is not there). The
    old messages called every such error "a file with the same name is already open"."""
    if held_by_another_program(error if getattr(error, "filename", None) else named(error, path)):
        return message(path)
    reason = getattr(error, "strerror", None) or str(error)
    return "Could not " + doing + " the file\n\n" + path + "\n\n" + reason + "."


def named(error, path):
    """The error, with path as its file when it names none."""
    if isinstance(error, OSError) and not getattr(error, "filename", None):
        error.filename = path
    return error


def tell_user(path, showwarning=None):
    """The dialog: once, for the run that stopped."""
    if showwarning is None:
        import tkinter.messagebox as mb

        showwarning = mb.showwarning
    showwarning(title="File open in another program", message=message(path))
