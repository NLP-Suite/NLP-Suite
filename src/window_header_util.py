"""The window title and the release label beside the logo, in every window (GUI_util).

The release label showed "Release 1.6.49/1.6.54" with no word on what the two numbers were (docs/future-work.md 6.2 #4); the
hover text that explained them was lost in the grid layout. No third-party imports; tested in
tests/test_window_header_util.py.
"""


def parse_release_version(version_string):
    """'1.6.22' -> (1, 6, 22), so releases can be compared numerically.

    The previous parser sliced every SECOND character ([i:i+1] for i in range(0, len, 2)), which silently
    assumed SINGLE-DIGIT parts: it read '5.3.4' correctly but truncated '1.6.22' to ('1','6','2') -- making
    1.6.21 and 1.6.22 indistinguishable and any two-digit release un-announceable.

    Returns (0, 0, 0) for anything unparseable (empty file, 'Not Found', '0.0.0' offline sentinel) so a
    malformed value NEVER nags the user -- this is a non-essential check. Tolerates a leading 'v' and
    trailing whitespace/newlines, and pads short versions ('1.7' -> (1, 7, 0))."""
    s = str(version_string or "").strip().lstrip("vV")
    parts = []
    for p in s.split("."):
        p = p.strip()
        if not p.isdigit():
            return (0, 0, 0)
        parts.append(int(p))
    if not parts:
        return (0, 0, 0)
    parts = (parts + [0, 0, 0])[:3]
    return tuple(parts)


def label(local, GitHub=None):
    """The label's text: this install's version, and the newest on GitHub when it is newer.

    GitHub is None while the check is running, "0.0.0" when it could not be made (no internet).
    Two lines, the version and its status, so the label is about as wide as the logo above it.
    """
    local = str(local or "").strip()
    shown = "Version " + local
    if GitHub is None:
        return shown + "\nchecking…"
    GitHub = str(GitHub).strip()
    if GitHub == "0.0.0":
        return shown + "\noffline"
    local_parsed, GitHub_parsed = parse_release_version(local), parse_release_version(GitHub)
    if (0, 0, 0) in (local_parsed, GitHub_parsed):
        return shown
    if update_available(local, GitHub):
        return shown + "\n" + GitHub + " available"
    return shown + "\nup to date"


def update_available(local, GitHub):
    """True when GitHub has a newer release than this install (red label); False also when it is unknown."""
    local_parsed, GitHub_parsed = parse_release_version(local), parse_release_version(GitHub)
    return (0, 0, 0) not in (local_parsed, GitHub_parsed) and local_parsed < GitHub_parsed


def colour(local, GitHub=None):
    return "red" if update_available(local, GitHub) else "gray40"


_TITLE_PREFIX = "graphical user interface (gui) for "


def window_title(label):
    """The window title: the tool's name, without the "Graphical User Interface (GUI) for" every GUI_label starts with.

    "Graphical User Interface (GUI) for the Corpus checker (PC-ACE data)" -> "Corpus checker (PC-ACE data)".
    A label without the prefix is returned as it is.
    """
    label = " ".join(str(label or "").split())
    # no em dashes in titles: "Space — from Text to Narrative-Space Map" -> "Space: from Text to ..."
    label = label.replace(" \u2014 ", ": ").replace("\u2014", "-")
    if not label.lower().startswith(_TITLE_PREFIX):
        return label
    name = label[len(_TITLE_PREFIX) :]
    for article in ("a ", "an ", "the "):
        if name.lower().startswith(article):
            name = name[len(article) :]
            break
    return name[:1].upper() + name[1:]


def with_corpus(title, name):
    """The title with the corpus (input folder or database) it is working on: "Wordclouds (newspaperArticles)"."""
    return title + " (" + name + ")" if name else title


# (key, button text) for the I/O row's open buttons, in order (6.2 #3)
_OPEN_BUTTONS = [
    ("input_file", "Input file", "File"),
    ("input_dir", "Input folder", "Input"),
    ("output_dir", "Output folder", "Output"),
    ("config", "Config file", "Config"),
]


def open_buttons(numeric_options, short=False):
    """The open buttons a tool shows, from its config_input_output_numeric_options [input file, input folder,
    secondary folder, output folder]: only what it uses, so the labelled buttons fit the I/O row. short: one-word
    labels, for the GUIs on the old fixed layout, where the buttons sit beside the I/O text."""
    opts = list(numeric_options or []) + [0, 0, 0, 0]
    wanted = {"input_file": opts[0], "input_dir": opts[1], "output_dir": opts[3], "config": True}
    return [(key, brief if short else text) for key, text, brief in _OPEN_BUTTONS if wanted[key]]
