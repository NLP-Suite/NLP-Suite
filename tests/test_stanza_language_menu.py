"""The menu Stanza shows when the documents are in several languages (1.6.64): Esc processes all languages, as its text
says. Esc did nothing, and closing the window raised an error or kept the answer of the menu before."""

import os
import sys
import tkinter as tk
import types

import pytest

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


class Top:
    def __init__(self):
        self.body, self.bound, self.closing = object(), {}, None

    def focus_force(self):
        pass

    def bind(self, key, command):
        self.bound[key] = command

    def protocol(self, _name, command):
        self.closing = command

    def destroy(self):
        pass


class Anything:
    def __init__(self, *a, **k):
        self.typed = ""

    def __setitem__(self, key, value):
        pass

    def grid(self, **k):
        pass

    def get(self):
        return CHOSEN["value"]


CHOSEN = {"value": ""}


def _ask(monkeypatch, do):
    """dropdown_menu_widget2's answer, its real code on a fake window; do(top, ok) is what the user does."""
    source = open(os.path.join(SRC, "GUI_IO_util.py"), encoding="utf-8").read()
    start = source.index("def dropdown_menu_widget2(")
    code = source[start : source.index("\ndef slider_widget(", start)]
    top, ok = Top(), []
    theme = types.SimpleNamespace(
        PAD=0,
        popup=lambda parent, title: top,
        popup_text=lambda body, text: Anything(),
        popup_buttons=lambda body, buttons: (ok.append(buttons[0][1]), (Anything(), []))[1],
    )
    monkeypatch.setitem(sys.modules, "GUI_theme_util", theme)
    ns = {"ttk": types.SimpleNamespace(Combobox=Anything), "tk": tk}
    exec(code, ns)
    window = types.SimpleNamespace(wait_window=lambda t: do(top, ok[0]))
    return ns["dropdown_menu_widget2"](window, "text", ["English", "Italian"], "", lambda chosen: None)


def test_ok_gives_the_language_chosen(monkeypatch):
    CHOSEN["value"] = "Italian"
    assert _ask(monkeypatch, lambda top, ok: ok()) == "Italian"


@pytest.mark.parametrize("leave", [lambda top, ok: top.bound["<Escape>"](None), lambda top, ok: top.closing()])
def test_esc_or_closing_the_window_gives_no_language(monkeypatch, leave):
    CHOSEN["value"] = "Italian"
    assert _ask(monkeypatch, leave) == ""


def test_the_table_of_one_language_is_written_only_when_one_is_chosen():
    source = open(os.path.join(SRC, "Stanza_util.py"), encoding="utf-8").read()
    after = source[source.index("selected_language = GUI_IO_util.dropdown_menu_widget2(") :]
    condition = after.index("if selected_language in language_list:")
    assert condition < after.index("selected_lang_df.to_csv(") < after.index('if "Lemma" in str(annotator_params)')
