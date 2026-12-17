#!/usr/bin/env python3
#######################################################################
#   RRRRRR    OOOOOO   SSSSSS  EEEEEEEE TTTTTTTT TTTTTTTT    AA       #
#   RR   RR  OO    OO SS       EE          TT       TT      AAAA      #
#   RR   RR  OO    OO SS       EE          TT       TT     AA  AA     #
#   RRRRRR   OO    OO  SSSSSS  EEEEEE      TT       TT    AA    AA    #
#   RR   RR  OO    OO       SS EE          TT       TT    AAAAAAAA    #
#   RR   RR  OO    OO       SS EE          TT       TT    AA    AA    #
#   RR    RR  OOOOOO   SSSSSS  EEEEEEEE    TT       TT    AA    AA    #
#                                                                     #
#                         Rosetta                                     #
#######################################################################
#
# File:
#   tools/build_manual.py (RosettaSupportManual repo)
#
# Purpose:
#   Refreshes the parts of the Support Manual (Rosetta_Support_Manual/)
#   that are made from the pages themselves. Run it after editing,
#   adding or renaming a page:
#
#       python3 tools/build_manual.py
#
#   It writes:
#     - search-index.js: every page's title, headings and text, for the
#       search box in the header (rosetta-docs.js). A script file, not
#       JSON, so it also works when a page is opened from disk.
#     - each page's Previous / Next links (between <!--pager--> and
#       <!--/pager-->), in the order of the contents page (index.html).
#       Pages the contents page doesn't link get none.
#   Running it twice changes nothing the second time. Standard library
#   only. The same as the Rosetta repo's docs/build_manuals.py (User
#   Manual and G-code Library).
#
#   This manual has no software of its own to read a version from (it
#   isn't shipped to the Pi - see the README), so its version line
#   (between <!--version--> and <!--/version-->, same place as the
#   other two manuals') is only ever set when asked for explicitly:
#
#       python3 tools/build_manual.py --version "O/S 1.0 Beta 1.25 - 06 December 2026"
#
#   Whenever Rosetta's version changes (the five O/S labels in the
#   Rosetta repo, and docs/build_manuals.py run there), run this with
#   the exact same text so the two stay in step - there is no automatic
#   link between the two repositories. Run without --version and the
#   version line already on each page is left exactly as it is.
#
# Version
#   1.0 - 21 November 2026
#   1.1 - 03 December 2026 - "Rosetta" in its own font: a
#         <span class="rosetta"> joins its word to the text either side
#         in the search index, and the Previous / Next links show it too
#   1.2 - 06 December 2026 - --version, to set the header's version
#         line by hand (kept in step with Rosetta's own by whoever
#         bumps it, not read from anywhere automatically)
#
# Copyright (c) 2026 Colvin Tools and Brainwave Embedded.
#
# The MIT/X Consortium License applies.
#######################################################################

import html
import json
import os
import re
import sys
from html.parser import HTMLParser

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER, NAME = "Rosetta_Support_Manual", "Support Manual"

# The system's name, shown in its logo's font (rosetta-docs.css, class
# "rosetta") - not in file names, paths or addresses (Rosetta.ini,
# ~/linuxcnc/configs/Rosetta, Rosetta_User_Manual/) or "the Rosetta login".
ROSETTA_WORD = re.compile(r"(?<![\w\-./\\~])Rosetta(?![\w\-/\\]|\.\w| login)")


def styled(title):
    '''A page title as HTML, with "Rosetta" in its own font.'''
    return ROSETTA_WORD.sub('<span class="rosetta">Rosetta</span>', html.escape(title))


class Page(HTMLParser):
    '''Title, headings (id, text) and plain text of a page's
    <div class="content"> (plus its <h1>), and its links in order.'''

    SKIP = {"script", "style", "nav", "math"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.heads, self.text, self.links = "", [], [], []
        self._in_h1 = 0
        self._content = False
        self._depth = 0
        self._skip = 0
        self._head = None
        self._glue = False                # the next text joins the last
        self._after_data = False          # the last thing read was text
        self._in_rosetta = False          # inside <span class="rosetta">
        self._rosetta_end = False         # just after its </span>

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        adjacent, self._after_data = self._after_data, False
        if self._rosetta_end:             # another tag after </span>: not joined
            self._glue = self._rosetta_end = False
        if tag == "span" and "rosetta" in (a.get("class") or "").split():
            self._in_rosetta = True
            self._glue = self._glue or adjacent   # "Rosetta" joins text right before it
        if tag == "div" and "content" in (a.get("class") or "").split():
            self._content, self._depth = True, 0
        if self._content and tag == "div":
            self._depth += 1
        if tag in self.SKIP:
            self._skip += 1
        if tag == "h1" and not self._content and not self.title:
            self._in_h1 = 1
        if self._content and tag in ("h1", "h2", "h3") and a.get("id"):
            self._head = [a["id"], ""]
        if self._content and tag == "a" and a.get("href"):
            self.links.append(a["href"])

    def handle_endtag(self, tag):
        self._after_data = False
        if self._rosetta_end:
            self._glue = self._rosetta_end = False
        if tag == "span" and self._in_rosetta:
            self._in_rosetta = False
            self._glue = self._rosetta_end = True # text right after it joins "Rosetta"
        if tag in self.SKIP and self._skip:
            self._skip -= 1
        if tag == "h1" and self._in_h1:
            self._in_h1 = 0
        if self._head and tag in ("h1", "h2", "h3"):
            self.heads.append((self._head[0], " ".join(self._head[1].split())))
            self._head = None
        if self._content and tag == "div":
            self._depth -= 1
            if self._depth == 0:
                self._content = False

    def handle_data(self, data):
        if self._in_h1:
            self.title += data
        if self._content and not self._skip:
            if self._glue and self.text:
                self.text[-1] += data
            else:
                self.text.append(data)
            if self._head:
                self._head[1] += data
        self._glue = self._rosetta_end = False
        self._after_data = True


def parse(path):
    p = Page()
    p.feed(open(path, encoding="utf-8").read())
    p.title = " ".join(p.title.split())
    return p


def main():
    version = None
    args = sys.argv[1:]
    if args:
        if args[0] == "--version" and len(args) == 2:
            version = args[1]
        else:
            sys.exit("Usage: build_manual.py [--version \"O/S 1.0 Beta 1.25 - 06 December 2026\"]")

    base = os.path.join(REPO, FOLDER)
    pages = {f: parse(os.path.join(base, f)) for f in sorted(os.listdir(base)) if f.endswith(".html")}

    entries = [{"u": f, "m": NAME, "t": p.title, "h": p.heads, "x": " ".join(" ".join(p.text).split())}
               for f, p in pages.items()]
    js = ("// Made by tools/build_manual.py - don't edit; run it again instead.\n"
          "window.ROSETTA_SEARCH = " + json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + ";\n")
    open(os.path.join(base, "search-index.js"), "w", encoding="utf-8").write(js)

    order = []
    for href in pages["index.html"].links:
        if "/" in href or href.startswith(("http", "mailto", "#")):
            continue
        name = href.split("#")[0]
        if name.endswith(".html") and name != "index.html" and name in pages and name not in order:
            order.append(name)

    for f in pages:
        path = os.path.join(base, f)
        text = open(path, encoding="utf-8").read()
        pager = ""
        if f in order:
            i = order.index(f)
            links = []
            if i > 0:
                links.append('<a class="pager-prev" href="%s"><span>Previous</span>%s</a>'
                             % (order[i - 1], styled(pages[order[i - 1]].title)))
            links.append('<a class="pager-contents" href="index.html"><span>%s</span>Contents</a>' % NAME)
            if i < len(order) - 1:
                links.append('<a class="pager-next" href="%s"><span>Next</span>%s</a>'
                             % (order[i + 1], styled(pages[order[i + 1]].title)))
            pager = '<nav class="pager" aria-label="Previous and next page">%s</nav>' % "".join(links)
        new = text
        if "<!--pager-->" not in new:
            new = new.replace("</main>", "<!--pager--><!--/pager-->\n</main>", 1)
        new = re.sub(r"<!--pager-->.*?<!--/pager-->", lambda m: "<!--pager-->" + pager + "<!--/pager-->", new, flags=re.S)
        if version is not None and "<!--version-->" in new:
            stamp = html.escape(version)
            new = re.sub(r"<!--version-->.*?<!--/version-->",
                         lambda m: "<!--version-->" + stamp + "<!--/version-->", new, flags=re.S)
        if new != text:
            open(path, "w", encoding="utf-8").write(new)
    print("%s: %d pages, %d in contents order, search index %d KB" % (FOLDER, len(pages), len(order), len(js) // 1024))
    if version is not None:
        print("Version line set to:", version)


if __name__ == "__main__":
    main()
