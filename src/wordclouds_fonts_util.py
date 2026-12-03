"""The fonts the Wordclouds GUI offers, read without importing wordclouds_util (matplotlib, wordcloud, pandas),
so the GUI opens without them. wordclouds_util imports these names from here."""

import os


# written by Tony Chen Gu Feb 22, 2022
# this function is to tell whether the machine is Mac or Windows
def get_os_type():
    if os.name == "posix":
        return "Mac"
    else:
        return "Windows"


# get the font installation location on the machine base on the OS
def get_font_installed():
    if get_os_type() == "Mac":
        return "/Library/Fonts/"  # where macOS stores the fonts
    return "C:/Windows/Fonts/"  # where Windows stores the fonts


def get_font_list():
    """'Default' (no font given to the word cloud, so its own), then the installed .ttf and .otf fonts.
    Just 'Default' when the font folder cannot be read."""
    try:
        files = os.listdir(get_font_installed())
    except OSError:
        files = []
    return ["Default"] + [f[:-4] for f in files if f.lower().endswith((".ttf", ".otf"))]
