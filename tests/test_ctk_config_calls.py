"""No CustomTkinter widget is called with .config(): CTk widgets accept only .configure() and raise AttributeError on
.config ("'config' is not implemented for CTk widgets"). Found by the 1.6.62 Windows tool sweep (19 Dec 2026): GIS
raised it while checking a csv's headers (the Geocode checkbox was never disabled), and Word clouds' Clear raised it.

A widget counts as CTk when its file assigns it from a GUI_theme_util helper (theme.checkbox(...), theme.button(...))
or from ctk.CTk*(...). theme.file_field is excepted: its FileField takes config() on purpose, as the Tk Entry it
replaced did (GUI_theme_util.file_field)."""

import glob
import os
import re

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
ACCEPTS_CONFIG = ("file_field",)  # theme helpers whose widget takes .config( as well as .configure(


def _ctk_config_calls():
    hits = []
    for path in sorted(glob.glob(os.path.join(SRC, "*.py"))):
        text = open(path, encoding="utf-8", errors="replace").read()
        ctk = {
            name
            for name, helper in re.findall(r"^\s*([A-Za-z_]\w*)\s*=\s*(?:theme|GUI_theme_util)\.(\w+)\(", text, re.M)
            if helper not in ACCEPTS_CONFIG
        }
        ctk |= set(re.findall(r"^\s*([A-Za-z_]\w*)\s*=\s*(?:ctk|customtkinter)\.CTk\w*\(", text, re.M))
        for n, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("#"):
                continue
            for m in re.finditer(r"\b([A-Za-z_]\w*)\.config\(", line):
                if m.group(1) in ctk:
                    hits.append("%s:%d %s" % (os.path.basename(path), n, line.strip()))
    return hits


def test_no_ctk_widget_is_called_with_config():
    assert _ctk_config_calls() == []
