"""#1841: Shape of Stories subplots, the title over each document's panel.

The document field is the spreadsheet formula =hyperlink("…/The Three Little Pigs.txt"), and os.path.basename of
it kept the formula's tail, so each title read 'The Three Little Pigs.txt")'.
"""

import ast
import os
import re
from typing import Any

_SRC = os.path.join(os.path.dirname(__file__), "..", "src", "shape_of_stories_visualization_util.py")

# the module imports matplotlib and scikit-learn at top; the helper needs only os and re
_tree = ast.parse(open(_SRC, encoding="utf-8").read())
_ns: dict[str, Any] = {"os": os, "re": re}
exec(compile(ast.Module([n for n in _tree.body if getattr(n, "name", "") == "document_title"], []), _SRC, "exec"), _ns)
document_title = _ns["document_title"]


def test_a_hyperlinked_document_gives_its_file_name():
    assert document_title('=hyperlink("/Users/me/corpus/The Three Little Pigs.txt")') == "The Three Little Pigs.txt"
    assert document_title('=HYPERLINK("C:\\\\corpus\\\\Dry September.txt")') == "Dry September.txt"


def test_a_plain_path_gives_its_file_name():
    assert document_title("/Users/me/corpus/Bunin - Gentle breath.txt") == "Bunin - Gentle breath.txt"
