#!/usr/bin/env python3
"""Write the documentation site's pages (docs-site/docs/, not kept in git) from their one source each: the TIPS
(`TIPS md/*.md`, also built into the pdfs each GUI's TIPS menu opens) and the wiki (`docs/wiki/*.md`).

    python docs-site/sync.py          # then, in docs-site: npm install, npm run build
    python docs-site/sync.py --offline-build TIPS   # the offline copy the TIPS menus open (after npm ci in docs-site)

Each TIPS file goes in one section, picked by the first rule in SECTIONS its title matches; a title no rule matches
fails the run, so a new TIPS file gets a section on purpose. The wiki's pages go in Getting started and About.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import quote, unquote

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "TIPS md"))
import build_tips  # noqa: E402 (last_changed: the date a page's source last changed, as on its pdf)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TIPS = os.path.join(ROOT, "TIPS md")
WIKI = os.path.join(ROOT, "docs", "wiki")
OUT = os.path.join(HERE, "docs")
# the pdf -> page map the app reads (TIPS_util); written by each run, kept in git so the zip has it
PAGE_MAP = os.path.join(ROOT, "lib", "tips_pages.json")

# The site's sections, in the order of the sidebar, each with the line its index page shows. A folder with a slash is a
# group inside a section, listed after the section's own pages.
CATEGORIES = [
    ("getting-started", "Getting started", "Install the NLP Suite, set it up, and find your way around it."),
    ("getting-started/troubleshooting", "Troubleshooting", "When a file, an encoding or a program gets in the way."),
    (
        "ideas",
        "Ideas: things to do with words",
        "What social scientists and humanists do with text, and where the tools fit.",
    ),
    ("files", "Files and corpora", "Build, check, clean, split, merge and rename the files of a corpus."),
    ("words-and-style", "Words and style", "Counting words, and what the counts say about how a text is written."),
    ("words-and-style/n-grams", "N-grams", "Sequences of words and characters, and their frequency over time."),
    ("words-and-style/sentences", "Sentences and readability", "Sentence length, complexity and readability."),
    ("words-and-style/statistics", "Statistics", "The statistical tools and measures the windows use."),
    ("meaning", "Topics and meaning", "What a corpus is about, and what its words mean in it."),
    ("meaning/embeddings", "Word and document embeddings", "Word2Vec, BERT and document similarity."),
    (
        "meaning/annotators",
        "Annotators, dictionaries and ontologies",
        "Tagging words from dictionaries, DBpedia, YAGO and WordNet.",
    ),
    (
        "parsers",
        "Parsers and the CoNLL table",
        "Parsing a corpus, and searching what the parser found: parts of speech, names, coreference.",
    ),
    ("parsers/corenlp", "Stanford CoreNLP", "Installing and running Stanford CoreNLP, and its annotators."),
    ("narrative", "Narrative and networks", "Who does what to whom: SVO, characters and networks."),
    ("maps", "Maps", "From the places in a text to maps."),
    ("maps/google-earth", "Google Earth Pro", "Maps in Google Earth Pro."),
    ("maps/qgis", "QGIS", "Finishing maps in QGIS."),
    ("sentiment", "Sentiment and emotion", "Sentiment and emotion analysis, and the shape of stories."),
    ("charts", "Charts", "The charts the tools draw, and Excel's."),
    ("pc-ace", "PC-ACE and databases", "PC-ACE's data and SQL queries."),
    (
        "reference",
        "Reference: tag sets and benchmarks",
        "Tag sets, ontology classes and benchmark scores to look things up in.",
    ),
    ("about", "About", "Who makes the NLP Suite, and how to cite it."),
    (
        "about/running-from-source",
        "Running from source",
        "For developers: Python, Java and the NLP environment. The downloaded NLP Suite needs none of this.",
    ),
]

# Each TIPS file goes in the folder of the first rule its title (the file name without TIPS_NLP_ and .md) matches.
SECTIONS = [
    ("about/running-from-source", r"^Running from source"),
    ("getting-started", r"^Setup external software"),
    ("getting-started", r"^NLP Suite Package description"),
    ("reference", r"^NLP software options"),
    ("getting-started/troubleshooting", r"^(csv files|Text encoding|Excel Enabling|Stanford CoreNLP memory)"),
    ("about", r"^Acknowledgments"),
    (
        "reference",
        r"^(DEPREL|POSTAG|Universal dependencies|NER tags across|English Language Benchmarks|Annotator DBpedia ontology|Annotator YAGO \(schema\.org\))",
    ),
    (
        "getting-started",
        r"^(Setup |Java |Python |Anaconda|Stanford CoreNLP download|NLP Suite |NLP software options|File handling in|Questions & answers)",
    ),
    ("ideas", r"^(Things to do with words|NLP Basic language|Corpus text analysis|The world of emotions|Find the )"),
    (
        "files",
        r"^(File|Filename|Date embedded|pdf converters|Newspaper title|Spelling checker|Corpus checker|Data manipulation|Web scraping|Wikipedia|Filtering Function)",
    ),
    ("words-and-style/n-grams", r"^Ngram"),
    ("words-and-style/sentences", r"^(Sentence|Text readability|Clause analysis)"),
    ("words-and-style", r"^Wordclouds"),
    ("words-and-style/statistics", r"^(Statistical|Corpus profiler)"),
    (
        "words-and-style",
        r"^(Stopwords|Style analysis|Yule|Function Words|Nominalization|Noun analysis|Verb analysis|Iconic language|Language concreteness|Word similarity|Multi-Word|Objectivity)",
    ),
    ("meaning", r"^Topic modeling"),
    ("meaning/embeddings", r"^(Word2Vec|BERT (Brief|word)|Semantic similarity)"),
    ("meaning/annotators", r"^(Annotator|YAGO|W3C|WordNet|Lexical databases)"),
    ("meaning", r"^Data reduction"),
    ("meaning", r"^(Word Sense|Text classifier)"),
    ("parsers/corenlp", r"^Stanford CoreNLP"),
    ("parsers", r"^(NLP searches|Coreference|NER|Quote attribution)"),
    ("narrative", r"^(SVO|Character|Gephi)"),
    ("maps/google-earth", r"^GIS_Google"),
    ("maps/qgis", r"^QGIS"),
    ("maps", r"^GIS"),
    ("sentiment", r"^(Sentiment analysis|BERT Sentiment|SEANCE|Shape of stories)"),
    ("charts", r"^(Charts|Excel )"),
    ("pc-ace", r"^(PC-ACE|DB SQL|SQL Template)"),
]
WIKI_SECTIONS = {
    "getting-started": [
        "Home",
        "Installation-of-the-NLP-Suite",
        "Supported-Systems-Languages",
    ],
    "getting-started/troubleshooting": ["Troubleshooting"],
    "about": [
        "About",
        "A-Brief-History-of-the-NLP-Suite",
        "The-NLP-Suite-Team",
        "How-to-Cite-the-NLP-Suite",
        "License",
        "Watch-YouTube-Videos",
    ],
    "about/running-from-source": ["NLP-Suite-Architecture"],
}

# wiki pages merged into a TIPS page: left off the site, and links to them go to the TIPS page (its section and slug)
WIKI_MERGED = {
    "Install-External-Software": ("getting-started", "setup-external-software"),
    "What-the-NLP-Suite-Does": ("getting-started", "what-the-nlp-suite-does"),
}

# TIPS pages whose address (slug) and place in their section are not those of their file name: the package description
# is the page the menu's About opens and the site's "What the NLP Suite does", second in Getting started
TIPS_PLACES = {"TIPS_NLP_NLP Suite Package description": ("what-the-nlp-suite-does", 1.5)}

# the wiki's page names in sentence case, as the Suite's windows write names (docs/copy-style.md)
WIKI_TITLES = {
    "Home": "Welcome",
    "Supported-Systems-Languages": "Supported systems & languages",
    "Installation-of-the-NLP-Suite": "Installing the NLP Suite",
    "Install-External-Software": "Installing external software",
    "Watch-YouTube-Videos": "Videos on YouTube",
    "A-Brief-History-of-the-NLP-Suite": "A brief history of the NLP Suite",
    "The-NLP-Suite-Team": "The NLP Suite team",
    "How-to-Cite-the-NLP-Suite": "How to cite the NLP Suite",
    "NLP-Suite-Architecture": "How the NLP Suite is built",
}


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def split_front(md):
    """The TIPS file's own front matter (title: "Stopwords", the title its pdf shows) and the text after it."""
    m = re.match(r"---\n(.*?)\n---\n+", md, re.S)
    if not m:
        return {}, md
    meta = dict(re.findall(r'^(\w+):\s*"?(.*?)"?\s*$', m.group(1), re.M))
    return meta, md[m.end() :]


def drop_banner(md):
    """The wiki's pages open with a heading holding the release badge ("NLP Suite ![GitHub release (latest by
    date)]..."): on the site its alt text became a heading of its own; the top bar links to the releases."""
    return re.sub(r"\A#+ NLP Suite\s+!\[[^\]]*\]\([^)]*\)\s*\n+", "", md)


def first_heading(title, md):
    """The page's title is shown above it: a first heading that says the same goes; one that says more stays, a
    level down."""
    m = re.match(r"# (.+)\n+", md)
    if not m:
        return md
    if m.group(1).strip().lower() == title.lower():
        return md[m.end() :]
    return "## " + md[2:]


def headings_down(md):
    """The TIPS use # for their sections; on the site the page title is the only top-level heading (Docusaurus
    drops the title of a page with a # heading of its own), so each heading goes one level down, outside code."""
    if not re.search(r"^# ", md, re.M):
        return md
    out, fence = [], False
    for line in md.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        elif not fence and re.match(r"#{1,5} ", line):
            line = "#" + line
        out.append(line)
    return "\n".join(out)


# "Edit this page" opens the page's own source on roberto in GitHub's editor (students edit the TIPS there and open a
# pull request from their fork): TIPS md/<name>.md or docs/wiki/<name>.md, not the copy sync.py writes
EDIT_URL = "https://github.com/NLP-Suite/NLP-Suite/edit/roberto/"


def edit_url(source):
    """The GitHub editor's address for a page's source file (TIPS md/TIPS_NLP_Stopwords.md -> .../TIPS%20md/...)."""
    rel = os.path.relpath(source, ROOT).replace(os.sep, "/")
    return EDIT_URL + quote(rel)


def front(title, position, extra="", source=None, offline=False):
    # last_update: the date the page's source (TIPS md/ or docs/wiki/) last changed, shown at the foot of the page;
    # the generated files are not in git, so Docusaurus could not find it itself
    updated = f"last_update:\n  date: {build_tips.last_changed(source)}\n" if source else ""
    # the offline copy (in the zip) has no edit link: it needs GitHub, and the copy is not where the text is kept
    edit = f"custom_edit_url: {json.dumps(edit_url(source))}\n" if source and not offline else ""
    return f"---\ntitle: {json.dumps(title)}\nsidebar_position: {position}\n{extra}{updated}{edit}---\n\n"


# The site has four tabs, each with its own sidebar (sidebars.js): a section is a folder under its tab's folder.
TABS = [
    ("start", "Get started", ("getting-started",)),
    (
        "tools",
        "Tools",
        ("files", "words-and-style", "meaning", "parsers", "narrative", "maps", "sentiment", "charts", "pc-ace"),
    ),
    ("ideas", "Ideas", ("ideas",)),
    ("reference", "Reference", ("reference", "about")),
]
# a tab whose one section is the tab itself: its pages sit at the top of the tab's sidebar
TAB_ROOT = {"getting-started": "start", "ideas": "ideas", "reference": "reference"}


def path(folder):
    """The folder of a section on disk: start/troubleshooting for getting-started/troubleshooting, tools/maps/qgis for
    maps/qgis, reference/about for about."""
    top, _, rest = folder.partition("/")
    if top in TAB_ROOT:
        return TAB_ROOT[top] + ("/" + rest if rest else "")
    tab = next(t for t, _, tops in TABS if top in tops)
    return tab + "/" + folder


def link(src_folder, folder, page, anchor=""):
    """A Markdown link from a page in src_folder to folder/page.md, relative, as Docusaurus resolves file links."""
    target = os.path.join(path(folder), page + ".md")
    return "](" + os.path.relpath(target, path(src_folder)).replace(os.sep, "/") + anchor + ")"


def place_tips():
    """Each TIPS file (TIPS_NLP_Stopwords) and where its page goes: (section folder, slug)."""
    unplaced, placed = [], {}
    for name in sorted(f[:-3] for f in os.listdir(TIPS) if f.endswith(".md")):
        short = re.sub(r"^TIPS_NLP_", "", name)
        folder = next((f for f, rule in SECTIONS if re.search(rule, short)), None)
        if folder is None:
            unplaced.append(name)
        else:
            placed[name] = (folder, TIPS_PLACES.get(name, (slug(short.replace("_", ": ")), 0))[0])
    if unplaced:
        sys.exit("TIPS with no section (add a rule to SECTIONS): " + ", ".join(unplaced))
    return placed


def page_map(placed):
    """Each TIPS pdf and the address of its page under the site's base URL: what the TIPS menus open when the site
    can be reached (TIPS_util), the pdf when not."""
    # a page named as its folder (charts/charts.md) is the folder's index: Docusaurus serves it at the folder
    return {
        name + ".pdf": path(folder) + ("" if s == path(folder).rsplit("/", 1)[-1] else "/" + s)
        for name, (folder, s) in sorted(placed.items())
    }


def write_page_map(placed):
    with open(PAGE_MAP, "w", encoding="utf-8", newline="\n") as f:
        json.dump(page_map(placed), f, indent=1, ensure_ascii=False)
        f.write("\n")


def open_page(page):
    """The file the TIPS menus open offline for a page (tools/narrative/svo): it sends the browser to the page in the
    offline copy, index.html#/tools/narrative/svo. A file, not a URL with a '#', since the systems' "open this file"
    drop what follows a '#'. It sits beside index.html: Safari lets a page opened from disk load only files in its
    own folder and below, so a redirect from a subfolder up to ../index.html is refused."""
    return (
        '<!doctype html><meta charset="utf-8"><title>NLP Suite TIPS</title>'
        f'<script>location.replace("index.html#/{page}")</script>'
        f'<a href="index.html#/{page}">Open the TIPS</a>\n'
    )


def write_open_pages(build_dir, pages):
    """One file per TIPS pdf name (TIPS_NLP_Stopwords.html) in the offline copy; returns how many."""
    for pdf, page in pages.items():
        with open(os.path.join(build_dir, pdf[: -len(".pdf")] + ".html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(open_page(page))
    return len(pages)


def offline_build(dest):
    """Build the offline copy of the site (DOCS_SITE_OFFLINE=1: hash router, no search, no edit links) and copy it
    into dest with the files the TIPS menus open. Needs node_modules (npm ci in docs-site/). Built in a temporary
    folder and copied over, so files already in dest stay."""
    if not os.path.isdir(os.path.join(HERE, "node_modules")):
        sys.exit("docs-site/node_modules is missing: run npm ci in docs-site/ first")
    main(offline=True)
    npm = shutil.which("npm") or sys.exit("npm not found: install Node.js (see .github/workflows/build-installers.yml)")
    with tempfile.TemporaryDirectory() as tmp:
        built = os.path.join(tmp, "site")
        env = dict(os.environ, DOCS_SITE_OFFLINE="1")
        subprocess.run([npm, "run", "build", "--", "--out-dir", built], cwd=HERE, env=env, check=True)
        n = write_open_pages(built, page_map(place_tips()))
        shutil.copytree(built, dest, dirs_exist_ok=True)
    sys.stdout.write(f"offline copy in {dest}: {n} TIPS\n")


def main(offline=False):
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    order = [f for f, _, _ in CATEGORIES]
    for tab, label, _ in TABS:
        os.makedirs(os.path.join(OUT, tab))
        with open(os.path.join(OUT, tab, "_category_.json"), "w") as f:
            json.dump({"label": label, "position": [t for t, _, _ in TABS].index(tab) + 1}, f)
    for folder, label, description in CATEGORIES:
        if folder in TAB_ROOT:
            continue
        # a group sorts after the pages of the folder it is in (their sidebar_position is small); Tools' sections
        # have no pages beside them and keep the list's order
        position = order.index(folder) + (
            0 if path(folder).count("/") == 1 and path(folder).startswith("tools/") else 200
        )
        os.makedirs(os.path.join(OUT, path(folder)))
        category = {"label": label, "position": position, "collapsed": True}
        if not folder.startswith("about"):  # a page with a card for each of the section's pages
            category["link"] = {"type": "generated-index", "description": description}
        with open(os.path.join(OUT, path(folder), "_category_.json"), "w") as f:
            json.dump(category, f)

    # where each TIPS page goes (written after the wiki's pages, alphabetical by title in each folder); the wiki links to
    # some of them
    placed = place_tips()
    write_page_map(placed)

    # the wiki: its links are page names (Installation-of-the-NLP-Suite); they become links to the page's file
    where = {name: (folder, slug(name.replace("-", " "))) for folder, names in WIKI_SECTIONS.items() for name in names}
    missing = sorted(
        set(f[:-3] for f in os.listdir(WIKI) if f.endswith(".md") and not f.startswith("_"))
        - set(where)
        - set(WIKI_MERGED)
    )
    if missing:
        sys.exit("wiki pages with no section in WIKI_SECTIONS: " + ", ".join(missing))
    pages_written = dict(where)
    where.update(WIKI_MERGED)
    for name, (folder, s) in pages_written.items():
        md = drop_banner(open(os.path.join(WIKI, name + ".md"), encoding="utf-8").read())
        md = re.sub(
            r"\]\((?:https://github\.com/NLP-Suite/NLP-Suite/wiki/)?([A-Z][\w-]*)(#[\w-]+)?\)",
            lambda m, src=folder: (
                link(src, *where[m.group(1)], m.group(2) or "") if m.group(1) in where else m.group(0)
            ),
            md,
        )
        # a TIPS pdf on GitHub (the wiki's way to link to one) goes to its page
        md = re.sub(
            r"\]\(https://github\.com/NLP-Suite/NLP-Suite/blob/[\w.-]+/TIPS/(TIPS_NLP_[^)\s]+?)\.pdf\)",
            lambda m, src=folder: (
                link(src, *placed[unquote(m.group(1))]) if unquote(m.group(1)) in placed else m.group(0)
            ),
            md,
        )
        title = WIKI_TITLES.get(name, name.replace("-", " "))
        md = headings_down(first_heading(title, md))
        pos = WIKI_SECTIONS[folder].index(name) + 1
        with open(os.path.join(OUT, path(folder), s + ".md"), "w", encoding="utf-8") as f:
            source = os.path.join(WIKI, name + ".md")
            f.write(front(title, pos, "slug: /\n" if name == "Home" else "", source, offline) + md)

    pages = []
    for name, (folder, s) in placed.items():
        md = open(os.path.join(TIPS, name + ".md"), encoding="utf-8").read()
        for d in set(re.findall(r"\]\(media/([^/)]+)/", md)):
            shutil.copytree(
                os.path.join(TIPS, "media", d), os.path.join(OUT, path(folder), "media", d), dirs_exist_ok=True
            )

        def tips_link(m, src=folder):
            # a link to another TIPS pdf (TIPS_NLP_Statistical%20measures.pdf) goes to its page
            target = placed.get(unquote(m.group(1)))
            return link(src, *target) if target else m.group(0)

        md = re.sub(r"\]\(<(?:\.\./TIPS/)?(TIPS_NLP_[^>]+?)\.pdf>\)", tips_link, md)
        md = re.sub(r"\]\((?:\.\./TIPS/)?(TIPS_NLP_[^)\s]+?)\.pdf\)", tips_link, md)
        # a link to a wiki page goes to its page on the site
        md = re.sub(
            r"\]\(https://github\.com/NLP-Suite/NLP-Suite/wiki/([A-Z][\w-]*)(#[\w-]+)?\)",
            lambda m, src=folder: (
                link(src, *where[m.group(1)], m.group(2) or "") if m.group(1) in where else m.group(0)
            ),
            md,
        )
        meta, md = split_front(md)
        page_title = meta.get("title") or re.sub(r"^TIPS_NLP_", "", name).replace("_", ": ")
        pages.append((folder, page_title.lower(), page_title, s, headings_down(first_heading(page_title, md)), name))
    counts = {}
    for folder, _, page_title, s, md, name in sorted(pages):
        counts[folder] = counts.get(folder, 0) + 1
        with open(os.path.join(OUT, path(folder), s + ".md"), "w", encoding="utf-8") as f:
            position = TIPS_PLACES[name][1] if name in TIPS_PLACES else 100 + counts[folder]
            f.write(front(page_title, position, source=os.path.join(TIPS, name + ".md"), offline=offline) + md)
    summary = ", ".join(f"{folder} {n}" for folder, n in counts.items())
    sys.stdout.write(f"{sum(counts.values())} TIPS and {len(pages_written)} wiki pages: {summary}\n")


if __name__ == "__main__":
    # a folder's name in a message must not stop the run on a Windows console that cannot show it (cp1252 and 文)
    sys.stdout.reconfigure(errors="replace")  # type: ignore[union-attr]
    args = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    args.add_argument("--offline-build", metavar="DEST", help="build the offline copy into DEST (the zip's TIPS/)")
    a = args.parse_args()
    if a.offline_build:
        offline_build(os.path.abspath(a.offline_build))
    else:
        main()
