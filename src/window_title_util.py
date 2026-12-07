"""Window titles: the tool's name, and the corpus it is working on."""

_TITLE_PREFIX = "graphical user interface (gui) for "


def window_title(label):
    """The window title: the tool's name, without the "Graphical User Interface (GUI) for" every GUI_label starts with.

    "Graphical User Interface (GUI) for the Corpus checker (PC-ACE data)" -> "Corpus checker (PC-ACE data)".
    A label without the prefix is returned as it is.
    """
    label = " ".join(str(label or "").split())
    # no em dashes in titles: "Space — from Text to Narrative-Space Map" -> "Space: from Text to ..."
    label = label.replace(" \u2014 ", ": ").replace("\u2014", "-")
    if not label.lower().startswith(_TITLE_PREFIX):
        return label
    name = label[len(_TITLE_PREFIX) :]
    for article in ("a ", "an ", "the "):
        if name.lower().startswith(article):
            name = name[len(article) :]
            break
    return name[:1].upper() + name[1:]


def with_corpus(title, name):
    """The title with the corpus (input folder or database) it is working on: "Wordclouds (newspaperArticles)"."""
    return title + " (" + name + ")" if name else title
