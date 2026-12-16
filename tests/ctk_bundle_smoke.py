"""Build every GUI_theme_util widget with a given Python, under the real Tk: the check before any window uses CTk.

Run it with a built zip's own Python (release-checks does, on Windows and the Mac), or the dev env:

    <unzipped>/NLP_Suite/python-env/bin/python3 tests/ctk_bundle_smoke.py
    ~/envs/NLP313/bin/python tests/ctk_bundle_smoke.py

It imports src/GUI_theme_util.py from this checkout, builds a hidden window with a card, a menu button, a checkbox,
an ⓘ with its tooltip pinned, a path line, the logo as a CTkImage (July's bundle needed a patch for CTkImage; the
3.13.18 one does not) and Run/Close, draws it, and exits 0, or prints what failed and exits 1.
"""

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))


def build():
    import tkinter as tk

    import customtkinter as ctk
    from PIL import Image

    import GUI_theme_util as theme

    print("Python", sys.version.split()[0], "| Tk", tk.TkVersion, "| customtkinter", ctk.__version__)
    root = ctk.CTk(fg_color=theme.WINDOW_BG)
    root.withdraw()
    try:
        card = theme.card(root)
        card.pack(fill="x", padx=theme.PAD, pady=theme.PAD)
        body = getattr(card, "body")  # noqa: B009 (CTkFrame declares no body)
        var = tk.StringVar(value="Excel")
        menu = theme.menu_button(body, ["Excel", "Plotly", None, "No charts"], var)
        menu.grid(row=0, column=1, sticky="w")
        var.set("Plotly")
        assert menu.cget("text") == theme.menu_text("Plotly"), menu.cget("text")
        theme.checkbox(body, "Open output files").grid(row=1, column=1, sticky="w")
        mark = theme.info(body, "help")
        mark.grid(row=1, column=0)
        theme.path_line(body, "INPUT DIR", os.path.join(ROOT, "lib", "sampleData")).grid(row=2, column=1, sticky="ew")
        logo = Image.open(os.path.join(ROOT, "lib", "images", "logo.png"))
        ctk.CTkLabel(body, image=ctk.CTkImage(logo, size=(66, 66)), text="").grid(row=3, column=1, sticky="w")
        bar, run, reason = theme.run_close_bar(root, close_command=root.destroy)
        bar.pack(anchor="e", padx=theme.PAD, pady=(0, theme.PAD))
        theme.set_run_state(run, reason, "Set the Input files directory")
        root.update()
        tip = theme.Tooltip(mark, "help")
        tip.toggle_pinned()
        root.update()
        assert tip.tip is not None and tip.tip.winfo_exists()
        tip.toggle_pinned()
        theme.set_run_state(run, reason, "")
        root.update()
        assert run.cget("state") == "normal"
    finally:
        root.destroy()


if __name__ == "__main__":
    try:
        build()
    except Exception:
        traceback.print_exc()
        print("ctk_bundle_smoke: FAILED")
        sys.exit(1)
    print("ctk_bundle_smoke: ok")
