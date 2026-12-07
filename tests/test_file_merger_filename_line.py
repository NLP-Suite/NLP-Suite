"""File merger: the filename line before each document is wrapped in the begin/end strings only when
"Embed filename in separators" is ticked (#1826)."""

import file_merger_util


def test_embedded_in_separators():
    assert file_merger_util.filename_line("a.txt", True, "<@#", "#@>") == "\n<@#a.txt#@>.\n"


def test_not_embedded():
    assert file_merger_util.filename_line("a.txt", False, "<@#", "#@>") == "\na.txt.\n"
