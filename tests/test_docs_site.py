"""The documentation site (docs-site/) is written from the TIPS and the wiki by docs-site/sync.py: each page needs a
section, or the site's build fails."""

import importlib.util
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _sync():
    spec = importlib.util.spec_from_file_location("docs_site_sync", os.path.join(ROOT, "docs-site", "sync.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def test_every_tips_file_has_a_section():
    sync = _sync()
    names = [f[:-3].removeprefix("TIPS_NLP_") for f in os.listdir(sync.TIPS) if f.endswith(".md")]
    unplaced = [n for n in names if not any(re.search(rule, n) for _, rule in sync.SECTIONS)]
    assert not unplaced, "add a rule to SECTIONS in docs-site/sync.py for: " + ", ".join(unplaced)


def test_every_wiki_page_has_a_section():
    sync = _sync()
    pages = {f[:-3] for f in os.listdir(sync.WIKI) if f.endswith(".md") and not f.startswith("_")}
    placed = {name for names in sync.WIKI_SECTIONS.values() for name in names}
    assert pages == placed | set(sync.WIKI_MERGED)


def test_a_merged_wiki_page_goes_to_a_tips_page_that_exists():
    sync = _sync()
    tips = {sync.slug(f[:-3].removeprefix("TIPS_NLP_")) for f in os.listdir(sync.TIPS) if f.endswith(".md")}
    tips |= {page for page, _ in sync.TIPS_PLACES.values()}
    for name, (_, page) in sync.WIKI_MERGED.items():
        assert name not in {n for names in sync.WIKI_SECTIONS.values() for n in names}
        assert page in tips, name + " is merged into " + page + ", which is no TIPS page"


def test_headings_go_one_level_down_outside_code():
    sync = _sync()
    md = "# Section\n\ntext\n\n```bash\n# a comment\n```\n\n## Sub"
    assert sync.headings_down(md) == "## Section\n\ntext\n\n```bash\n# a comment\n```\n\n### Sub"
    assert sync.headings_down("## Already second\n") == "## Already second\n"


def test_a_link_to_another_tips_pdf_becomes_a_link_to_its_page(tmp_path, monkeypatch):
    sync = _sync()
    monkeypatch.setattr(sync, "OUT", str(tmp_path / "docs"))
    monkeypatch.setattr(sync, "PAGE_MAP", str(tmp_path / "tips_pages.json"))
    sync.main()
    text = (tmp_path / "docs" / "ideas" / "things-to-do-with-words-frame-analysis.md").read_text(encoding="utf-8")
    assert "TIPS_NLP_Sentiment analysis.pdf" not in text
    assert "](../tools/sentiment/sentiment-analysis.md)" in text


def test_every_rule_goes_to_a_section_of_the_sidebar():
    sync = _sync()
    folders = {f for f, _, _ in sync.CATEGORIES}
    assert {f for f, _ in sync.SECTIONS} <= folders
    assert set(sync.WIKI_SECTIONS) <= folders


def test_a_link_between_groups_is_relative_to_the_page():
    sync = _sync()
    assert sync.link("maps/qgis", "sentiment", "sentiment-analysis") == "](../../sentiment/sentiment-analysis.md)"
    assert sync.link("maps", "maps", "gis-distances", "#a") == "](gis-distances.md#a)"


def test_the_wiki_banner_goes():
    sync = _sync()
    md = "### NLP Suite  ![GitHub release (latest by date)](https://img.shields.io/x)  \n\n**A freeware**"
    assert sync.drop_banner(md) == "**A freeware**"


def test_the_page_map_is_current_and_names_every_pdf():
    """lib/tips_pages.json is what the TIPS menus open on the site: written by sync.py, so a TIPS file added, moved
    or renamed without a run leaves it behind."""
    import json

    sync = _sync()
    with open(sync.PAGE_MAP, encoding="utf-8") as f:
        kept = json.load(f)
    assert kept == sync.page_map(sync.place_tips()), "run python docs-site/sync.py and commit lib/tips_pages.json"
    sources = {f[:-3] + ".pdf" for f in os.listdir(sync.TIPS) if f.endswith(".md")}
    assert set(kept) == sources  # every TIPS, named after its old pdf


def test_the_offline_copy_has_a_file_per_tips_beside_its_index(tmp_path):
    """The TIPS menus open TIPS/TIPS_NLP_X.html offline; it sends the browser to index.html#/<page>, in the same
    folder (Safari refuses a page opened from disk that goes up to a parent folder)."""
    sync = _sync()
    n = sync.write_open_pages(str(tmp_path), {"TIPS_NLP_Stop words é.pdf": "tools/words-and-style/stopwords"})
    assert n == 1
    text = (tmp_path / "TIPS_NLP_Stop words é.html").read_text(encoding="utf-8")
    assert 'location.replace("index.html#/tools/words-and-style/stopwords")' in text
    assert "../" not in text


def test_the_offline_build_has_no_search_and_uses_the_hash_router():
    """docusaurus.config.js with DOCS_SITE_OFFLINE=1: the settings the offline copy was tested with (1.6.61, file://
    in Chrome, Safari and Edge): hash router, base '/', no local search (its plugin fails this build), and the
    module that scrolls to a section."""
    with open(os.path.join(ROOT, "docs-site", "docusaurus.config.js"), encoding="utf-8") as f:
        config = f.read()
    assert "process.env.DOCS_SITE_OFFLINE === '1'" in config
    assert "offline ? {future: {experimental_router: 'hash'}}" in config
    assert "baseUrl: offline ? '/'" in config
    assert "themes: offline\n    ? []" in config
    assert "clientModules: offline ? ['./src/offline/scroll-to-section.js']" in config


def test_edit_this_page_opens_the_source_on_roberto():
    """Students edit a TIPS in GitHub's editor from the site's "Edit this page": the link goes to the Markdown the page
    is written from (TIPS md/, docs/wiki/), not to the copy sync.py writes, with the space in "TIPS md" escaped."""
    sync = _sync()
    url = sync.edit_url(os.path.join(sync.TIPS, "TIPS_NLP_SVO extraction and visualization.md"))
    assert url == (
        "https://github.com/NLP-Suite/NLP-Suite/edit/roberto/TIPS%20md/TIPS_NLP_SVO%20extraction%20and%20visualization.md"
    )
    assert sync.edit_url(os.path.join(sync.WIKI, "Home.md")).endswith("/edit/roberto/docs/wiki/Home.md")


def test_every_source_has_an_edit_link_on_the_site_and_none_offline():
    sync = _sync()
    source = os.path.join(sync.TIPS, "TIPS_NLP_Stopwords.md")
    assert "custom_edit_url:" in sync.front("Stopwords", 1, source=source)
    assert "custom_edit_url:" not in sync.front("Stopwords", 1, source=source, offline=True)
    assert "custom_edit_url:" not in sync.front("Tools", 1)  # a section's index page has no source of its own


def test_every_edit_link_names_a_file_in_the_repository():
    from urllib.parse import unquote

    sync = _sync()
    sources = [os.path.join(sync.TIPS, f) for f in os.listdir(sync.TIPS) if f.endswith(".md")]
    sources += [os.path.join(sync.WIKI, f) for f in os.listdir(sync.WIKI) if f.endswith(".md")]
    for source in sources:
        rel = unquote(sync.edit_url(source).removeprefix(sync.EDIT_URL))
        assert os.path.isfile(os.path.join(ROOT, rel)), rel
