"""What a click on a disabled RUN button says (GUI_util.run_button).

A disabled Tk button ignores clicks, so a user who clicked RUN got nothing; why it was disabled had been said only
in a popup when the window opened (future-work, UI overhaul #8). GUI_util keeps the last I/O check's result and,
on a click on the disabled button, shows reason(). No third-party imports; tested in
tests/test_run_disabled_reason_util.py.
"""

import re


def _lines(text):
    return [line.strip() for line in str(text or "").splitlines() if line.strip()]


def reason(missing_IO, input_problem):
    """The message for a click on a disabled RUN.

    missing_IO: config_util's list of missing I/O values, one label per line ("" if none).
    input_problem: GUI_util.activateRunButton's message about the input ("" if none).
    """
    parts = []
    missing = _lines(missing_IO)
    # a GUI that takes a file or a directory lists both when neither is set: either one will do
    files = [m for m in missing if "filename with path" in m]
    dirs = [m for m in missing if m.startswith("Input files directory")]
    if files and dirs:
        missing[missing.index(files[0])] = files[0] + ", or " + dirs[0]
        missing.remove(dirs[0])
    if missing:
        parts.append(
            "RUN is disabled until these I/O options are entered, with the Setup input/output configuration button:"
            "\n\n" + "\n".join("    " + m for m in missing)
        )
    problem = " ".join(_lines(input_problem))
    if problem:
        parts.append("RUN is disabled: " + problem.rstrip(".") + ".")
    if not parts:
        parts.append(
            "RUN is disabled until you choose what to run: tick an option (a checkbox or a menu choice) in this "
            "window, and fill in what it asks for."
        )
    return "\n\n".join(parts)


def short(missing_IO, input_problem):
    """One line for the label beside RUN (GUI_util), in place of the popups some GUIs showed on opening.

    The full message, reason(), is still shown by a click on the disabled RUN.
    """
    missing = _lines(missing_IO)
    if missing:
        return "RUN is disabled: set the " + "; ".join(missing) + " (Setup input/output configuration)."
    problem = _lines(input_problem)
    if problem:
        first = re.sub(r"^The script '[^']*' ", "this tool ", problem[0])
        return "RUN is disabled: " + first.rstrip(".") + "."
    return "RUN is disabled until you choose an option above."
