# Written by Jack Hester and Roberto Franzosi

import os
from subprocess import call
import sys
import tkinter.messagebox as mb
import webbrowser

import GUI_IO_util
import TIPS_site_util


def get_TIPS(selected_TIPS, lookup, menu_lb, dropdown_field):
    # lookup[selected_TIPS] would throw a keyError
    #   if there is a different spelling, even in letter case
    #   between TIPS_lookup and TIPS_options, for instance
    #   TIPS_lookup = {'NLP Searches': 'TIPS_NLP_NLP searches.pdf'}
    #   TIPS_options='NLP searches'
    try:
        if len(lookup[selected_TIPS]) == 0:
            pass
    except Exception:
        mb.showinfo(
            title="TIPS keyError",
            message="There was an error in the TIPS dictionary lookup for \n\n"
            + selected_TIPS
            + "\n\nPlease, report the issue to the NLP Suite developers.",
        )
        return False
    if selected_TIPS == "No TIPS available":
        mb.showinfo(title="TIPS Warning", message="There are no TIPS available for this script.")
        return False
    if menu_lb["state"] != "disabled":
        return open_TIPS(lookup[selected_TIPS])


# Trace and open TIPS files based on user selection
field = None
lookup = None
menu = None


def TIPS_Tracer(*args):
    if field is None:  # set by trace_open_tips before the menu can call this
        return
    if len(field.get()) == "No TIPS available":
        mb.showinfo(title="TIPS Warning", message="There are no TIPS available for this script.")
        return
    # no check that TIPS/ is there: the pages open from the documentation site, and open_TIPS says what to do when
    # neither the site nor an offline copy can be reached
    if field.get() != "Open TIPS files":
        get_TIPS(field.get(), lookup, menu, field)


"""
Use the following convention in GUI_util for those scripts that have no TIPS
TIPS_lookup = {'No TIPS available':''}
TIPS_options='No TIPS available'
"""


def trace_open_tips(field_local, menu_local, lookup_local):
    # print("field_local,menu_local,lookup_local ",field_local,menu_local,lookup_local)
    if lookup_local == {""}:
        mb.showinfo(title="TIPS Warning", message="There are no TIPS available for this script.")
        return
    global field, lookup, menu
    field = field_local
    lookup = lookup_local
    menu = menu_local
    field.trace_add("write", TIPS_Tracer)


def open_TIPS(selected_TIPS):
    """Open a TIPS (TIPS_NLP_Stopwords.pdf names it): its page on the documentation site when the site answers, else
    its page in the offline copy in TIPS/, else a pdf of that name there. With neither (running from source with no
    offline copy built), say so and offer the page's address."""
    url = TIPS_site_util.where_to_open(selected_TIPS, GUI_IO_util.libPath)
    if url:
        webbrowser.open(url)
        return True
    local = TIPS_site_util.offline_file(selected_TIPS, GUI_IO_util.TIPSPath)
    if local:
        if sys.platform in ["win32", "cygwin", "win64"]:
            os.startfile(local)  # type: ignore[attr-defined]  # Windows only
        else:
            call(["open", local])
        return True
    title = os.path.splitext(os.path.basename(selected_TIPS))[0].replace("TIPS_NLP_", "")
    page = TIPS_site_util.page_url(selected_TIPS, GUI_IO_util.libPath)
    message = (
        "The TIPS '"
        + title
        + "' could not be opened: the documentation site did not answer (are you online?), and this NLP Suite folder"
        " has no offline copy of the TIPS (the TIPS folder). Running from source, build it with"
        " python docs-site/sync.py --offline-build TIPS (after npm ci in docs-site)."
    )
    if page and mb.askyesno(
        title="TIPS not available offline",
        message=message + "\n\nYes opens the page in your browser anyway: " + page + "\nNo does nothing.",
    ):
        webbrowser.open(page)
        return True
    if not page:
        mb.showwarning(title="TIPS not available offline", message=message)
    return False
