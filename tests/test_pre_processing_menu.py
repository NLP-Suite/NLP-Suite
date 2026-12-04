"""The main menu's Pre-processing category lists all its tools (#1832: a stray tuple dropped half of them)."""

import constants_util


def test_pre_processing_menu_lists_the_file_tools():
    menu = constants_util.NLP_Suite_pre_processing_tools_menu
    for tool in (
        "File merger (file content)",
        "File splitter (file content)",
        "File-type converter (csv, docx, pdf, rtf --> txt)",
        "Language detection",
        "Similarities between documents (via TF-IDF)",
        "Spelling checkers",
    ):
        assert tool in menu


def test_no_tool_listed_twice():
    menu = [m for m in constants_util.NLP_Suite_pre_processing_tools_menu if m and not m.startswith("---")]
    assert len(menu) == len(set(menu))
