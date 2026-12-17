"""The progress window's own process: what a tool is doing, shown while its Run works (#580, #1616; 1.6.62).

progress_window_util starts it beside the tool and writes one JSON object per line to its stdin; it is a process of
its own so that its bar and its clock keep moving while the tool is busy inside a library, when the tool's own window
cannot draw. Never run by hand. It ends when its stdin closes, that is when the tool does.

Messages, any of: title, step, note, document [i, n, name], batch [first, last, n], activity, step_done, hidden (a dialog of the tool is
open), done {headline, text, folder}, quit.

It must never flash (Cora, 16 Dec): the window keeps one size, a line is set only when its text changes, the bar is
drawn on a canvas (ttk's native bar on the Mac animates on its own and blinked when start() drove it too) and moves
slowly, changes between moving and counting at most once a step (progress_window_util.Bar), and a dialog hides the
window only when it stays open (progress_window_util.Visibility).
"""

import json
import math
import os
import queue
import subprocess
import sys
import threading
import time

import GUI_theme_util as theme
import progress_window_util as pw

WIDTH = 460
HEIGHT = 250
BAR_HEIGHT = 6
BUTTON_GAP = 10  # GUI_IO_util.BUTTON_GAP, between the tools' bottom-row buttons (not imported: it imports GUI_util)
SWEEP_SECONDS = 3.0  # one way across, for the moving bar
FRAME_MS = 40
OFF_SCREEN = -20000


def open_folder(folder):
    if sys.platform == "win32":
        os.startfile(folder)
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", folder])


def no_dock_icon():
    """On a Mac, no second Python icon in the Dock and no menu bar of its own (NSApplicationActivationPolicyAccessory)."""
    if sys.platform != "darwin":
        return
    import ctypes

    objc = ctypes.CDLL("/usr/lib/libobjc.dylib")
    objc.objc_getClass.restype = objc.sel_registerName.restype = ctypes.c_void_p
    objc.objc_getClass.argtypes = objc.sel_registerName.argtypes = [ctypes.c_char_p]
    send = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(("objc_msgSend", objc))
    send_int = ctypes.CFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long)(("objc_msgSend", objc))
    app = send(objc.objc_getClass(b"NSApplication"), objc.sel_registerName(b"sharedApplication"))
    send_int(app, objc.sel_registerName(b"setActivationPolicy:"), 1)


def theme_font_family():
    """The family the tools' CTk text uses (customtkinter's theme: SF Display on the Mac, Roboto elsewhere)."""
    import customtkinter as ctk

    return ctk.ThemeManager.theme["CTkFont"]["family"]


def sweep_position(seconds, width, block):
    """Where the moving bar's block starts: back and forth across the trough, slowing at each end."""
    phase = (seconds / SWEEP_SECONDS) % 2.0
    there = phase if phase <= 1 else 2 - phase
    eased = (1 - math.cos(math.pi * there)) / 2
    return eased * (width - block)


class Window:
    def __init__(self, root, messages, x=None, y=None):
        import tkinter as tk

        self.root, self.messages = root, messages
        self.started = time.time()
        self.finished = False
        self.folder = ""
        self.place = None
        self.bar_state = pw.Bar()
        self.visibility = pw.Visibility()
        root.title("NLP Suite")
        root.configure(background=theme.WINDOW_BG)
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.geometry(f"{WIDTH}x{HEIGHT}")
        root.pack_propagate(False)  # one size, whatever the lines say
        family = theme_font_family()
        inner = WIDTH - 2 * theme.PAD

        def line(size, lines=1, colour=theme.TEXT, weight="normal", pady=0):
            # the tools' font at the tools' sizes (theme.font: CTk sizes are pixels, one step smaller)
            widget = tk.Label(
                root, text="", font=(family, -(size + theme.TEXT_STEP), weight), foreground=colour,
                background=theme.WINDOW_BG, justify="left", anchor="nw", wraplength=inner, height=lines,
            )  # fmt: skip
            widget.pack(fill="x", padx=theme.PAD, pady=pady)
            return widget

        self.buttons = tk.Frame(root, background=theme.WINDOW_BG, height=34)
        self.buttons.pack(side="bottom", fill="x", padx=theme.PAD, pady=(0, theme.PAD))
        self.buttons.pack_propagate(False)
        tk.Frame(root, height=theme.PAD - 4, background=theme.WINDOW_BG).pack()
        self.step = line(16, 2, weight="bold")
        self.where = line(13, 2)
        self.trough_width = inner
        self.canvas = tk.Canvas(
            root, width=inner, height=BAR_HEIGHT, background=theme.WINDOW_BG, highlightthickness=0, bd=0
        )
        self.canvas.pack(padx=theme.PAD, pady=(4, 10), anchor="w")
        middle = BAR_HEIGHT / 2  # round ends, as the tools' buttons have round corners
        self.trough = self.canvas.create_line(
            middle, middle, inner - middle, middle, width=BAR_HEIGHT, capstyle="round", fill=theme.FIELD_HOVER
        )
        self.fill = self.canvas.create_line(0, middle, 0, middle, width=BAR_HEIGHT, capstyle="round", fill=theme.ACCENT)
        self.clock = line(12, 1, theme.MUTED)
        self.note = line(12, 2, theme.MUTED)
        self.set(self.step, "Starting")
        if x is not None and y is not None:
            x = min(max(0, x - WIDTH // 2), max(0, root.winfo_screenwidth() - WIDTH))
            y = min(max(30, y), max(30, root.winfo_screenheight() - HEIGHT - 40))
            root.geometry(f"{WIDTH}x{HEIGHT}+{x}+{y}")
        self.draw_bar()
        self.tick()
        self.animate()
        self.poll()

    @staticmethod
    def set(widget, text):
        """A line changed only when its text does."""
        if widget.cget("text") != text:
            widget.configure(text=text)

    def close(self):
        """The window's own close button: the analysis goes on, and the window comes back with the result."""
        if self.finished:
            self.root.destroy()
        else:
            self.visibility.closed_by_user = True

    def tick(self):
        if not self.finished:
            self.set(self.clock, "Time so far: " + pw.duration(time.time() - self.started))
            self.root.after(500, self.tick)

    def draw_bar(self):
        bar, middle, width = self.bar_state, BAR_HEIGHT / 2, self.trough_width - BAR_HEIGHT
        if self.finished:
            self.canvas.itemconfigure(self.fill, state="hidden")
            self.canvas.itemconfigure(self.trough, state="hidden")
            return
        if bar.moving:
            block = width // 4
            left = sweep_position(time.time() - self.started, width, block)
            right = left + block
        else:
            left, right = 0, width * bar.value / max(1, bar.maximum)
        self.canvas.itemconfigure(self.fill, state="normal" if right > left else "hidden")
        self.canvas.coords(self.fill, middle + left, middle, middle + right, middle)

    def animate(self):
        if self.finished:
            return
        if self.bar_state.moving:
            self.draw_bar()
        self.root.after(FRAME_MS, self.animate)

    def show(self, message):
        if "title" in message:
            self.root.title(message["title"])
        if "step" in message:
            self.set(self.step, message["step"])
            self.set(self.where, "")
            if self.bar_state.step():
                self.draw_bar()
        if "note" in message:
            self.set(self.note, message["note"])
        if "activity" in message:
            if message["activity"]:
                self.set(self.where, message["activity"])
            if self.bar_state.activity():
                self.draw_bar()
        if "document" in message:
            i, n, name = message["document"]
            self.set(self.where, f"Document {i} of {n}: {pw.shorten(name)}")
            if self.bar_state.document(i, n):
                self.draw_bar()
        if "batch" in message:
            first, last, n = message["batch"]
            text = f"Document {first} of {n}" if first == last else f"Documents {first} to {last} of {n}, read together"
            self.set(self.where, text)
            if self.bar_state.document(first, n):
                self.draw_bar()
        if message.get("step_done"):
            self.set(self.where, "")
            if self.bar_state.step_done():
                self.draw_bar()
        if "hidden" in message:
            self.visibility.dialog(bool(message["hidden"]), time.time())
        if "done" in message:
            self.done(message["done"])

    def done(self, result):
        self.finished = True
        self.visibility.closed_by_user = False
        self.visibility.dialog(False, time.time())
        self.folder = result.get("folder", "")
        self.draw_bar()
        self.set(self.step, result["headline"])
        self.set(self.where, result.get("text", ""))
        self.canvas.pack_forget()  # the window keeps its size (pack_propagate off); the folder moves up, under the count
        self.clock.pack_forget()
        self.set(self.note, self.folder)
        # the tools' outlined buttons, as their bottom row's Close (GUI_util): Open folder, then Close, at the right
        theme.init()
        close = theme.button(self.buttons, "Close", command=self.root.destroy, width=92)
        close.configure(height=34, font=theme.font(14))  # as GUI_util's Close
        close.pack(side="right")
        if self.folder:
            folder = theme.button(self.buttons, "Open folder", command=lambda: open_folder(self.folder), width=120)
            folder.configure(height=34, font=theme.font(14))
            folder.pack(side="right", padx=(0, BUTTON_GAP))
        self.apply(self.visibility.tick(time.time()))

    def apply(self, action):
        """Out of sight and back by moving the window (and making it transparent), not by withdraw and deiconify:
        deiconify makes the window the active one on the Mac, and would take the keyboard from the tool's dialog or
        from whatever the user is in."""
        if action == "hide":
            self.place = self.root.winfo_x(), self.root.winfo_y()
            self.root.attributes("-alpha", 0.0)  # the Mac keeps a strip of a window moved off the screen
            self.root.geometry(f"+{OFF_SCREEN}+{OFF_SCREEN}")
        elif action == "show" and self.place is not None:
            self.root.geometry(f"+{self.place[0]}+{self.place[1]}")
            self.root.attributes("-alpha", 1.0)

    def poll(self):
        try:
            while True:
                message = self.messages.get_nowait()
                if message is None or "quit" in message:
                    self.root.destroy()
                    return
                self.show(message)
        except queue.Empty:
            pass
        self.apply(self.visibility.tick(time.time()))
        self.root.after(80, self.poll)


def main():
    import tkinter as tk

    messages = queue.Queue()

    def read():
        for line in sys.stdin:
            messages.put(json.loads(line))
        messages.put(None)

    threading.Thread(target=read, daemon=True).start()
    root = tk.Tk()
    root.withdraw()  # shown once, where and how big it belongs: no blink of an empty window in a corner first
    no_dock_icon()
    if sys.platform == "darwin":  # shown without taking the keyboard from the tool
        root.tk.call("::tk::unsupported::MacWindowStyle", "style", str(root), "document", "noActivates closeBox")
    place = [int(a) for a in sys.argv[1:3]] if len(sys.argv) > 2 else [None, None]
    Window(root, messages, *place)
    root.update_idletasks()
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()
