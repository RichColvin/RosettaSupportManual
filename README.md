# Rosetta Support Manual

The Support Manual for the Rosetta system: more technical topics (hardware build,
installation, HAL files, Mesa card, diagnostics, …). It is not the starting place
for the general user — that is the
[User Manual](https://rosetta.colvintools.com/Rosetta_User_Manual/).

This manual is for the website only; unlike the User Manual and G-code Library
(which live in the [Rosetta](https://github.com/RichColvin/Rosetta) repo and are
installed on every Rosetta), it is not copied to the Raspberry Pi.

## What's here

| Path | What it is |
|---|---|
| `Rosetta_Support_Manual/` | The manual: plain HTML pages, `index.html` is the contents page. Open any page in a browser — no web server needed. |
| `Rosetta_Support_Manual/rosetta-docs.css`, `rosetta-docs.js` | The look and the search / picture zoom, the same as the User Manual's except for the **dark grey header** (the User Manual's is navy, so readers can tell at a glance which manual they're in). |
| `Rosetta_Support_Manual/search-index.js` | Made by the build tool — don't edit. |
| `tools/build_manual.py` | Rebuilds the search index and each page's Previous / Next links, and (with `--version`) the header's version line. |

## Editing

1. Edit the HTML pages in `Rosetta_Support_Manual/` directly. Each page carries its
   own header and footer; links between pages and to pictures are relative; links
   that need the Internet are `https://` links with `class="online"` (shown with ↗).
   "Rosetta" meaning the system is written `<span class="rosetta">Rosetta</span>`,
   shown in Libre Baskerville (the logo's font, in `Rosetta_Support_Manual/fonts/`) -
   not in `<title>`, code, file names, paths or addresses.
2. After editing, adding or renaming a page, run:

   ```bash
   python3 tools/build_manual.py
   ```

   Running it again changes nothing. A page gets Previous / Next links only if the
   contents page (`index.html`) links to it.
3. If you change `rosetta-docs.css` or `rosetta-docs.js`, make the same change in the
   Rosetta repo's `Rosetta_User_Manual/` and `Rosetta_Gcode_Library/` copies (apart
   from the header colour, `--header`), so the manuals stay alike.
4. This manual's header shows the same version line as the other two, but there's no
   automatic link between the two repositories - it isn't shipped to the Pi, so there's
   nothing on a machine to read a version from. Whenever Rosetta's version changes (the
   five O/S labels, and `docs/build_manuals.py` run in the Rosetta repo), run this here
   too, with the exact same text:

   ```bash
   python3 tools/build_manual.py --version "O/S 1.0 Beta 1.25 - 06 December 2026"
   ```

   Leaving off `--version` (step 2, above) never changes the version line already on a
   page - only an explicit `--version` does.

## History

Converted on 21 November 2026 from the PmWiki Support Manual at
`rosetta.colvintools.com/Support/`. Ten pages from before the Rose Engine Butler →
Rosetta renaming (`REBBackup`, `REBLaunch`, `UpdatingRoseEngineButler`, …), which no
current page linked to, were left out. Pictures were re-compressed (about 5.1 MB →
3.1 MB) only where the result is visually the same.

Published 22 November 2026 at https://rosetta.colvintools.com/Rosetta_Support_Manual/
(uploaded by hand through cPanel's File Manager). The old `/Support/` folder now holds
only the version-report scripts (`reb_report.php`, `reb_report_view.php`) and their
data - never empty it - plus an `.htaccess` whose redirects send the old PmWiki
addresses here; those lines are kept in `tools/Support_htaccess_redirects.txt`.
