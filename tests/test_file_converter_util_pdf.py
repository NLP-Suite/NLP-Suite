"""Tests for the pdf converters in file_converter_util.

Covers the path bug that could write converted files OUTSIDE the user's output directory, and the
new pdf --> docx converter that keeps the text AND the images embedded in the pdf.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

# pypdf reads PIL.__version__ at import time, and conftest has replaced PIL with a MagicMock (whose
# __version__ raises AttributeError). Lift the PIL stubs for the duration of these imports, then put
# them back so the other test modules -- which never touch a real image -- keep their stubs.
_PIL_stubs = {name: sys.modules.pop(name) for name in ("PIL", "PIL.Image") if name in sys.modules}

# CI installs pytest and nothing else; skip the whole module rather than abort collection when the
# pdf/docx stack is absent. conftest stubs GUI_util & friends, so the import itself is Tk-free.
try:
    pytest.importorskip("PIL")
    pytest.importorskip("pdfminer")
    pytest.importorskip("docx")
    pytest.importorskip("pypdf")
    pytest.importorskip("striprtf")

    import file_converter_util as fc  # noqa: E402
except BaseException:
    # the real stack is not installed (pytest.importorskip raises Skipped, a BaseException):
    # hand the other test modules their stubs back before bowing out
    sys.modules.update(_PIL_stubs)
    raise
# on success the REAL PIL stays in sys.modules: pypdf decodes the embedded images through it at
# call time, and any other module importing PIL now gets a working one.

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# a real pdf exported from Word that embeds 3 images (2 png + 1 jpg): the TIPS file on the dictionary annotator as
# it was before the TIPS were built from Markdown (1.6.51), kept here because these tests rely on its layout
TIPS_PDF = os.path.join(REPO, "tests", "fixtures", "word_export_annotator_dictionary.pdf")


class TestGetConvertedOutputPath:
    def test_a_sibling_directory_sharing_a_name_prefix_stays_inside_the_output_dir(self):
        """os.path.commonprefix compared STRINGS: 'C:/data/corpus' vs a doc in 'C:/data/corpus2'
        yielded a relative path of '../corpus2/a.pdf', writing the output OUTSIDE outputDir."""
        out = fc.get_converted_output_path(
            os.path.join("C:", os.sep, "data", "corpus2", "a.pdf"),
            os.path.join("C:", os.sep, "data", "corpus"),
            os.path.join("C:", os.sep, "out"),
            ".txt",
        )
        assert os.pardir not in out.split(os.sep)
        assert os.path.basename(out) == "a.txt"

    def test_a_subdirectory_is_mirrored_under_the_output_dir(self):
        doc = os.path.join("C:", os.sep, "corpus", "novels", "1920", "a.pdf")
        out = fc.get_converted_output_path(
            doc, os.path.join("C:", os.sep, "corpus"), os.path.join("C:", os.sep, "out"), ".txt"
        )
        assert out == os.path.join("C:", os.sep, "out", "novels", "1920", "a.txt")

    def test_a_file_directly_in_the_input_dir_lands_directly_in_the_output_dir(self):
        out = fc.get_converted_output_path(
            os.path.join("C:", os.sep, "corpus", "a.pdf"),
            os.path.join("C:", os.sep, "corpus"),
            os.path.join("C:", os.sep, "out"),
            ".txt",
        )
        assert out == os.path.join("C:", os.sep, "out", "a.txt")

    def test_no_input_dir_falls_back_to_the_basename(self):
        out = fc.get_converted_output_path(
            os.path.join("C:", os.sep, "x", "y", "a.pdf"), "", os.path.join("C:", os.sep, "out"), ".txt"
        )
        assert out == os.path.join("C:", os.sep, "out", "a.txt")

    def test_the_docx_extension_is_used_when_asked_for(self):
        out = fc.get_converted_output_path(
            os.path.join("C:", os.sep, "corpus", "a.pdf"),
            os.path.join("C:", os.sep, "corpus"),
            os.path.join("C:", os.sep, "out"),
            ".docx",
        )
        assert out.endswith("a.docx")

    def test_an_upper_case_PDF_keeps_its_name(self):
        out = fc.get_converted_output_path(
            os.path.join("C:", os.sep, "corpus", "A.PDF"),
            os.path.join("C:", os.sep, "corpus"),
            os.path.join("C:", os.sep, "out"),
            ".txt",
        )
        assert os.path.basename(out) == "A.txt"

    def test_a_dot_in_the_filename_is_not_mistaken_for_the_extension(self):
        out = fc.get_converted_output_path(
            os.path.join("C:", os.sep, "c", "v1.2 draft.pdf"),
            os.path.join("C:", os.sep, "c"),
            os.path.join("C:", os.sep, "out"),
            ".txt",
        )
        assert os.path.basename(out) == "v1.2 draft.txt"


class TestGetDocxImageWidth:
    def test_a_pdf_width_is_converted_from_points_to_inches(self):
        from docx.shared import Inches

        assert fc.get_docx_image_width(144) == Inches(2)  # 144 pt = 2 in

    def test_an_over_wide_image_is_capped_to_the_text_column(self):
        from docx.shared import Inches

        assert fc.get_docx_image_width(1440) == Inches(6)  # 20 in -> capped

    def test_a_zero_or_negative_width_falls_back_to_the_cap(self):
        from docx.shared import Inches

        assert fc.get_docx_image_width(0) == Inches(6)
        assert fc.get_docx_image_width(-10) == Inches(6)

    def test_a_non_numeric_width_falls_back_to_the_cap(self):
        from docx.shared import Inches

        assert fc.get_docx_image_width(None) == Inches(6)
        assert fc.get_docx_image_width("wide") == Inches(6)


class _FakeChar:
    """Stands in for a pdfminer LTChar: font name, size and colour are all it is asked for."""

    def __init__(self, fontname="TimesNewRomanPSMT", size=12.0, ncolor=None):
        self.fontname = fontname
        self.size = size
        self.graphicstate = type("gs", (), {"ncolor": ncolor})()


class TestGetCharStyle:
    """A pdf has no bold/italic flag: the typeface lives in the font NAME."""

    def test_bold_is_read_from_the_font_name(self):
        bold, italic, size, colour = fc.get_char_style(_FakeChar("TimesNewRomanPS-BoldMT"))
        assert (bold, italic) == (True, False)

    def test_italic_is_read_from_the_font_name(self):
        bold, italic, size, colour = fc.get_char_style(_FakeChar("TimesNewRomanPS-ItalicMT"))
        assert (bold, italic) == (False, True)

    def test_bold_italic_is_read_from_the_font_name(self):
        bold, italic, size, colour = fc.get_char_style(_FakeChar("TimesNewRomanPS-BoldItalicMT"))
        assert (bold, italic) == (True, True)

    def test_a_plain_font_is_neither(self):
        bold, italic, size, colour = fc.get_char_style(_FakeChar("TimesNewRomanPSMT"))
        assert (bold, italic) == (False, False)

    def test_the_size_comes_through(self):
        assert fc.get_char_style(_FakeChar(size=14.04))[2] == 14.0


class TestGetCharColour:
    def test_rgb_red_is_converted_to_0_255(self):
        assert fc.get_char_colour(_FakeChar(ncolor=[1, 0, 0])) == (255, 0, 0)

    def test_plain_black_is_left_to_the_docx_default(self):
        assert fc.get_char_colour(_FakeChar(ncolor=[0])) is None
        assert fc.get_char_colour(_FakeChar(ncolor=0)) is None

    def test_a_single_value_is_read_as_grayscale(self):
        assert fc.get_char_colour(_FakeChar(ncolor=[0.5])) == (128, 128, 128)

    def test_four_values_are_read_as_cmyk(self):
        assert fc.get_char_colour(_FakeChar(ncolor=[0, 1, 1, 0])) == (255, 0, 0)

    def test_a_missing_or_unusable_colour_is_ignored(self):
        assert fc.get_char_colour(_FakeChar(ncolor=None)) is None
        assert fc.get_char_colour(_FakeChar(ncolor=[1, 2])) is None
        assert fc.get_char_colour(_FakeChar(ncolor=["red", "green", "blue"])) is None


class TestGetLineSeparator:
    """A pdf breaks lines wherever the page ran out of room; copied over verbatim those breaks land
    in the middle of sentences."""

    def test_lines_are_joined_with_a_blank(self):
        assert fc.get_line_separator("has then been") == " "

    def test_a_line_already_ending_in_a_blank_gets_no_second_one(self):
        assert fc.get_line_separator("has then been ") == ""

    def test_an_end_of_line_hyphen_joins_tight(self):
        assert fc.get_line_separator("dictionar-") == ""

    def test_a_dash_standing_on_its_own_is_not_hyphenation(self):
        assert fc.get_line_separator("a word -") == " "

    def test_an_empty_line_adds_nothing(self):
        assert fc.get_line_separator("") == ""


def _box(kind="text", text="some text", x0=104.0, y1=300.0, height=12.0):
    runs = [(text, False, False, 12.0, None)]
    return {
        "kind": kind,
        "payload": runs if kind == "text" else ("Im0", 100),
        "x0": x0,
        "y0": y1 - height,
        "y1": y1,
        "line_height": height,
    }


class TestShouldJoinTextBoxes:
    """pdfminer reports the wrapped lines of an indented list as SEPARATE boxes, so joining the
    lines inside a box is not enough -- the pdf's line breaks came back as paragraph breaks.
    The numbers below are the real geometry of TIPS_NLP_Annotator dictionary.pdf page 2.
    """

    def test_a_hanging_indent_continuation_is_joined(self):
        first = _box(x0=104.0, y1=301.4, height=12.3)  # '3. You could use WordNet...'
        second = _box(x0=122.0, y1=287.6, text="ethnic/racial groups...")  # gap 1.5 pt
        assert fc.should_join_text_boxes(first, second) is True

    def test_the_next_numbered_item_is_not_joined(self):
        first = _box(x0=122.0, y1=315.2)  # a continuation line
        second = _box(x0=104.0, y1=301.4, text="3.  You could use WordNet GOING DOWN")
        assert fc.should_join_text_boxes(first, second) is False

    def test_table_of_contents_lines_are_not_joined(self):
        """They sit 6.8 pt apart -- tight, but not as tight as a wrapped line."""
        first = _box(x0=86.0, y1=658.7, height=12.0)
        second = _box(x0=86.0, y1=639.9, text="Dictionary file: Where do I get one? ....")
        assert fc.should_join_text_boxes(first, second) is False

    def test_separate_paragraphs_are_not_joined(self):
        first = _box(x0=86.0, y1=466.7)
        second = _box(x0=86.0, y1=439.4)  # gap 15.3 pt
        assert fc.should_join_text_boxes(first, second) is False

    def test_a_line_starting_further_left_is_not_joined(self):
        first = _box(x0=122.0, y1=300.0)
        second = _box(x0=86.0, y1=286.5)
        assert fc.should_join_text_boxes(first, second) is False

    def test_an_image_is_never_joined_to_text(self):
        first = _box(x0=104.0, y1=300.0)
        second = _box(kind="image", x0=104.0, y1=286.5)
        assert fc.should_join_text_boxes(first, second) is False
        assert fc.should_join_text_boxes(second, first) is False

    def test_the_first_box_on_a_page_has_nothing_to_join_to(self):
        assert fc.should_join_text_boxes(None, _box()) is False


class TestIsListMarker:
    def test_numbered_and_lettered_and_bulleted_items_are_recognised(self):
        assert fc.is_list_marker("3.  You could use WordNet") is True
        assert fc.is_list_marker("1) first") is True
        assert fc.is_list_marker("b. second") is True
        assert fc.is_list_marker("• a bullet") is True

    def test_ordinary_text_is_not_a_list_marker(self):
        assert fc.is_list_marker("ethnic/racial groups and then use the list") is False
        assert fc.is_list_marker("index as a dictionary to be then used") is False


class TestOCRRequirements:
    """OCR needs FOUR pieces: two Python modules and two binaries the installers cannot bundle.

    The previous OCR code was unreachable (the menu entry ran pdfminer, and image_to_string was
    imported inside another function, so it would have raised NameError on the first call).
    """

    def test_every_missing_piece_is_named_with_the_way_to_install_it(self, monkeypatch):
        monkeypatch.setattr(fc, "get_tesseract_path", lambda: None)
        monkeypatch.setattr(fc, "get_poppler_path", lambda: None)
        missing = fc.get_OCR_missing_requirements()
        assert any("esseract" in m for m in missing)
        assert any("poppler" in m for m in missing)
        # each entry has to tell the user what to actually do
        assert all(("pip install" in m or "brew install" in m or "http" in m) for m in missing)

    def test_nothing_is_reported_missing_when_all_four_are_present(self, monkeypatch):
        monkeypatch.setattr(fc, "get_tesseract_path", lambda: "/usr/bin/tesseract")
        monkeypatch.setattr(fc, "get_poppler_path", lambda: "/usr/bin")
        missing = [m for m in fc.get_OCR_missing_requirements() if "Python module" not in m]
        assert missing == []

    def test_the_binaries_are_looked_for_beyond_PATH(self, tmp_path, monkeypatch):
        """A Mac app launched from the Finder does not see /opt/homebrew/bin, which is why the old
        code carried a commented-out hard-coded homebrew path."""
        monkeypatch.setattr(fc.shutil, "which", lambda name: None)
        (tmp_path / "tesseract").write_text("")
        assert fc.find_executable("tesseract", [str(tmp_path)]) == str(tmp_path / "tesseract")

    def test_a_windows_exe_is_found_too(self, tmp_path, monkeypatch):
        monkeypatch.setattr(fc.shutil, "which", lambda name: None)
        (tmp_path / "tesseract.exe").write_text("")
        assert fc.find_executable("tesseract", [str(tmp_path)]) == str(tmp_path / "tesseract.exe")

    def test_an_absent_binary_is_reported_as_absent(self, tmp_path, monkeypatch):
        monkeypatch.setattr(fc.shutil, "which", lambda name: None)
        assert fc.find_executable("tesseract", [str(tmp_path / "nowhere")]) is None

    def test_PATH_wins_over_the_search_paths(self, tmp_path, monkeypatch):
        monkeypatch.setattr(fc.shutil, "which", lambda name: "/on/the/path/" + name)
        assert fc.find_executable("tesseract", [str(tmp_path)]) == "/on/the/path/tesseract"


class TestOCRRendersOnePageAtATime:
    """Handing the whole pdf to convert_from_path returns EVERY page as an uncompressed image at
    once: 24 MB per page at 300 dpi, i.e. over 7 GB for a 300-page book, before a single character
    is read. The pages must be rendered one at a time."""

    def test_pages_are_rendered_one_at_a_time(self, monkeypatch):
        pytest.importorskip("pytesseract")
        pytest.importorskip("pdf2image")
        import pdf2image

        calls = []

        class _FakePage:
            def close(self):
                calls.append("closed")

        def fake_convert(path, dpi=200, poppler_path=None, first_page=None, last_page=None, **kw):
            calls.append((first_page, last_page))
            return [_FakePage()]

        monkeypatch.setattr(pdf2image, "convert_from_path", fake_convert)
        monkeypatch.setattr(pdf2image, "pdfinfo_from_path", lambda p, poppler_path=None: {"Pages": 4})
        import pytesseract

        monkeypatch.setattr(pytesseract, "image_to_string", lambda page, lang="eng": "page text")

        text = fc.OCR_pdf_text("anything.pdf")
        rendered = [c for c in calls if isinstance(c, tuple)]
        assert rendered == [(1, 1), (2, 2), (3, 3), (4, 4)]  # never the whole document at once
        assert calls.count("closed") == 4  # and each page is released
        assert text == "page text\npage text\npage text\npage text"

    def test_an_unreadable_page_count_still_converts(self, monkeypatch):
        pytest.importorskip("pytesseract")
        pytest.importorskip("pdf2image")
        import pdf2image
        import pytesseract

        def fake_info(path, poppler_path=None):
            raise RuntimeError("pdfinfo failed")

        monkeypatch.setattr(pdf2image, "pdfinfo_from_path", fake_info)
        monkeypatch.setattr(pdf2image, "convert_from_path", lambda path, dpi=200, poppler_path=None, **kw: ["p1", "p2"])
        monkeypatch.setattr(pytesseract, "image_to_string", lambda page, lang="eng": str(page))
        assert fc.OCR_pdf_text("anything.pdf") == "p1\np2"


class TestTesseractLanguage:
    def test_the_suite_language_names_map_to_tesseract_codes(self):
        assert fc.tesseract_language_codes["italian"] == "ita"
        assert fc.tesseract_language_codes["english"] == "eng"

    def test_an_installed_pack_is_used(self, monkeypatch):
        pytesseract = pytest.importorskip("pytesseract")
        monkeypatch.setattr(fc, "get_tesseract_path", lambda: None)
        monkeypatch.setattr(pytesseract, "get_languages", lambda config="": ["eng", "ita"])
        assert fc.get_tesseract_languages("Italian") == ("ita", [])

    def test_several_languages_are_read_in_one_pass(self, monkeypatch):
        """Tesseract takes them joined with a +, the first one being the primary."""
        pytesseract = pytest.importorskip("pytesseract")
        monkeypatch.setattr(fc, "get_tesseract_path", lambda: None)
        monkeypatch.setattr(pytesseract, "get_languages", lambda config="": ["eng", "ita", "fra"])
        assert fc.get_tesseract_languages("English, Italian") == ("eng+ita", [])
        assert fc.get_tesseract_languages("Italian and French") == ("ita+fra", [])

    def test_a_language_is_not_asked_for_twice(self, monkeypatch):
        pytesseract = pytest.importorskip("pytesseract")
        monkeypatch.setattr(fc, "get_tesseract_path", lambda: None)
        monkeypatch.setattr(pytesseract, "get_languages", lambda config="": ["eng", "ita"])
        assert fc.get_tesseract_languages("English, English, Italian") == ("eng+ita", [])

    def test_a_missing_pack_is_dropped_and_named(self, monkeypatch):
        pytesseract = pytest.importorskip("pytesseract")
        monkeypatch.setattr(fc, "get_tesseract_path", lambda: None)
        monkeypatch.setattr(pytesseract, "get_languages", lambda config="": ["eng"])
        code, missing = fc.get_tesseract_languages("English, Italian")
        assert code == "eng"  # the run goes ahead with what IS installed
        assert missing == ["ita"]  # and the user is told WHICH pack to install

    def test_falling_back_to_english_when_nothing_asked_for_is_installed(self, monkeypatch):
        pytesseract = pytest.importorskip("pytesseract")
        monkeypatch.setattr(fc, "get_tesseract_path", lambda: None)
        monkeypatch.setattr(pytesseract, "get_languages", lambda config="": ["eng"])
        code, missing = fc.get_tesseract_languages("Italian")
        assert code == "eng"
        assert missing == ["ita"]

    def test_an_unknown_language_does_not_crash(self, monkeypatch):
        monkeypatch.setattr(fc, "get_tesseract_path", lambda: None)
        code, missing = fc.get_tesseract_languages("Klingon")
        assert code.startswith("eng")


class TestPypdfIsOptional:
    """pypdf must stay OPTIONAL: it is needed only by the pdf --> docx option.

    It was briefly added to IO_libraries_util.install_all_Python_packages, which is a FATAL ERROR
    that exits the Suite and runs at MODULE IMPORT -- so an installation predating pypdf was locked
    out of the csv, docx, rtf and pdf --> txt converters too.
    """

    def test_pypdf_is_not_in_the_fatal_import_gate(self):
        source = open(os.path.join(REPO, "src", "file_converter_util.py"), encoding="utf-8").read()
        gate = source.split("install_all_Python_packages(", 1)[1].split(")", 1)[0]
        assert "pypdf" not in gate

    def test_the_converter_checks_for_pypdf_itself(self):
        assert fc.is_pypdf_available() in (True, False)


@pytest.mark.skipif(not os.path.isfile(TIPS_PDF), reason="TIPS pdf fixture not available")
class TestPdfToDocx:
    def test_the_text_is_extracted(self):
        text = fc.extract_pdf_text(TIPS_PDF)
        assert "Annotation via Dictionary" in text
        assert len(text) > 1000

    def test_the_layout_keeps_text_and_images_in_reading_order(self):
        pages = fc.get_pdf_layout_items(TIPS_PDF)
        assert len(pages) == 4
        kinds = [kind for page in pages for kind, payload in page]
        assert kinds.count("image") == 3
        assert kinds.count("text") > 20
        # the first page opens with its title, NOT with the picture halfway down it
        assert pages[0][0][0] == "text"

    def test_the_docx_holds_both_the_text_and_every_image(self, tmp_path):
        out = str(tmp_path / "sub" / "rebuilt.docx")
        placed, lost = fc.build_docx_from_pdf(TIPS_PDF, out)
        assert (placed, lost) == (3, 0)
        assert os.path.isfile(out)  # the sub-directory was created for us

        from docx import Document

        document = Document(out)
        assert len(document.inline_shapes) == 3
        text = "\n".join(p.text for p in document.paragraphs)
        assert "Annotation via Dictionary" in text
        assert "IMAGE could not be" not in text

    def test_the_output_is_single_spaced_like_the_pdf(self, tmp_path):
        """A new python-docx document inherits Word's docDefaults -- 10 pt after every paragraph
        and 1.15 line spacing -- which read as double spacing next to a single spaced pdf."""
        out = str(tmp_path / "spacing.docx")
        fc.build_docx_from_pdf(TIPS_PDF, out)

        from docx import Document
        from docx.shared import Pt

        paragraph_format = Document(out).styles["Normal"].paragraph_format
        assert paragraph_format.space_before == Pt(0)
        assert paragraph_format.space_after == Pt(0)
        assert paragraph_format.line_spacing == 1.0

    def test_the_pdf_formatting_survives_into_the_docx(self, tmp_path):
        out = str(tmp_path / "styled.docx")
        fc.build_docx_from_pdf(TIPS_PDF, out)

        from docx import Document

        document = Document(out)
        runs = [r for p in document.paragraphs for r in p.runs]
        assert any(r.bold for r in runs)
        assert any(r.italic for r in runs)
        # the red heading of the TIPS file
        assert any(
            r.font.color is not None and r.font.color.rgb is not None and str(r.font.color.rgb) == "FF0000"
            for r in runs
        )
        # 'Dry September', a book title, is italic in the pdf
        italics = "".join(r.text for r in runs if r.italic)
        assert "Dry September" in italics

    def test_the_line_breaks_of_the_pdf_do_not_land_mid_sentence(self, tmp_path):
        out = str(tmp_path / "joined.docx")
        fc.build_docx_from_pdf(TIPS_PDF, out)

        from docx import Document

        document = Document(out)
        paragraph = [p for p in document.paragraphs if "third case" in p.text][0]
        assert "\n" not in paragraph.text
        # 'has then been' / 're-annotated' sit on two different lines of the pdf; the join must put
        # exactly ONE blank between them.
        assert "has then been re-annotated" in paragraph.text

        # NOT "the paragraph contains no doubled space anywhere". This document is full of them --
        # pdfminer's own extraction reports 105 runs of two or more spaces, 23 of them after a
        # sentence period ('dictionary.    In the second case'), because that is how the pdf is
        # typeset. Asserting them away demanded that the converter destroy the source's own spacing,
        # and it failed on a paragraph the converter had in fact joined correctly. Pin the join
        # instead: every stitch this paragraph contains is single-spaced.
        for tail, head in (("has then been", "re-annotated"), ("originally annotated", "via a dictionary")):
            assert tail + " " + head in paragraph.text

    def test_a_wrapped_list_item_becomes_one_paragraph(self, tmp_path):
        """Each wrapped line of the numbered list is its own pdfminer box; they must not turn into
        separate paragraphs."""
        out = str(tmp_path / "list.docx")
        fc.build_docx_from_pdf(TIPS_PDF, out)

        from docx import Document

        paragraphs = [p.text for p in Document(out).paragraphs]
        item = [p for p in paragraphs if "GOING DOWN" in p]
        assert len(item) == 1
        assert item[0].endswith("use the list as a dictionary.")
        assert "countries, or ethnic/racial groups" in item[0]
        # and the next numbered item stayed a paragraph of its own
        assert any(p.strip().startswith("4.") for p in paragraphs)

    def test_the_table_of_contents_stays_line_per_line(self, tmp_path):
        out = str(tmp_path / "toc.docx")
        fc.build_docx_from_pdf(TIPS_PDF, out)

        from docx import Document

        paragraphs = [p.text for p in Document(out).paragraphs]
        assert sum(1 for p in paragraphs if "...." in p) >= 5

    def test_joining_the_lines_loses_no_text(self, tmp_path):
        import re

        out = str(tmp_path / "complete.docx")
        fc.build_docx_from_pdf(TIPS_PDF, out)

        from docx import Document

        def norm(s):
            return re.sub(r"\s+", " ", s).strip()

        pdf_words = norm(fc.extract_pdf_text(TIPS_PDF)).split(" ")
        docx_text = norm("\n".join(p.text for p in Document(out).paragraphs))
        assert [w for w in pdf_words if w and w not in docx_text] == []

    def test_an_unreadable_pdf_raises_rather_than_writing_a_truncated_file(self, tmp_path):
        broken = tmp_path / "broken.pdf"
        broken.write_bytes(b"%PDF-1.4 this is not a pdf")
        with pytest.raises(Exception):
            fc.build_docx_from_pdf(str(broken), str(tmp_path / "broken.docx"))


class TestControlCharactersDoNotKillTheDocument:
    """python-docx writes XML, and XML 1.0 cannot hold most control characters. add_run() raises on
    one, and since that happens part-way through, the ENTIRE document was lost -- a 20-page file
    reduced to nothing by an invisible byte. Found by converting all 176 TIPS pdfs: one of them,
    TIPS_NLP_Universal dependencies.pdf, carries 186 NULs and was the only failure in the corpus.
    """

    def test_a_nul_is_dropped_and_counted(self):
        clean, dropped = fc.strip_xml_incompatible("before\x00after")
        assert clean == "beforeafter"
        assert dropped == 1

    def test_ordinary_text_is_untouched(self):
        clean, dropped = fc.strip_xml_incompatible("Universal dependencies")
        assert clean == "Universal dependencies"
        assert dropped == 0

    def test_tab_newline_and_carriage_return_survive(self):
        """The three control characters XML does allow. Stripping them would eat real layout."""
        clean, dropped = fc.strip_xml_incompatible("a\tb\nc\rd")
        assert clean == "a\tb\nc\rd"
        assert dropped == 0

    def test_accents_and_astral_characters_survive(self):
        """Faulkner's curly apostrophe and anything above the BMP are valid XML and must stay."""
        clean, dropped = fc.strip_xml_incompatible("Faulkner’s café \U0001f600")
        assert clean == "Faulkner’s café \U0001f600"
        assert dropped == 0

    def test_the_other_c0_controls_are_dropped(self):
        clean, dropped = fc.strip_xml_incompatible("a\x01b\x0cc\x1fd")
        assert clean == "abcd"
        assert dropped == 3

    def test_the_pdf_full_of_nuls_now_converts(self, tmp_path):
        """The regression itself: this file raised ValueError and produced nothing. It is the TIPS pdf on Universal
        dependencies as built before 1.6.61, kept here since the TIPS are no longer pdfs."""
        src = os.path.join(REPO, "tests", "fixtures", "tips_universal_dependencies_nul_bytes.pdf")
        out = str(tmp_path / "universal.docx")
        fc.build_docx_from_pdf(src, out)

        from docx import Document

        text = "\n".join(p.text for p in Document(out).paragraphs)
        assert "\x00" not in text
        assert len(text) > 10000  # the document really is there, not an empty shell
        assert "dependencies" in text.lower()


def test_an_adobe_jpeg_is_re_saved_so_word_takes_it(tmp_path):
    # a CMYK JPEG opens with an Adobe APP14 marker (FF D8 FF EE), which python-docx does not recognise: the TIPS
    # pdf's third picture was lost this way
    import io

    from docx import Document
    from PIL import Image

    jpeg = io.BytesIO()
    Image.new("CMYK", (20, 10), (0, 255, 255, 0)).save(jpeg, format="JPEG")
    assert jpeg.getvalue()[:4] == b"\xff\xd8\xff\xee"
    document = Document()
    document.add_picture(fc.as_docx_picture(jpeg.getvalue()))
    assert len(document.inline_shapes) == 1
