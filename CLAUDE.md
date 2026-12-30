# CLAUDE.md — NLP Suite

How to work in this repo. What to do before the next tag and the future-work list live in **[PLAN.md](PLAN.md)**; what is known about each item in **[docs/future-work.md](docs/future-work.md)**; how releases go, past decisions and measurements in **[docs/reference.md](docs/reference.md)**. Keep them current, and keep future-work to work still to do, in plain words.

## What it is

A Tkinter-GUI toolkit for text analysis in the social sciences and humanities. A research codebase, not a library. Entry point: **`src/NLP_menu_main.py`**. About 220 modules in `src/`: ~55 `*_main.py` (GUIs), ~140 `*_util.py` (logic), plus shared helpers.

| Path | Contents |
|---|---|
| `src/` | All code |
| `lib/` | Data: word lists (`lib/wordLists`), dictionaries, reference CSVs, `release_version.txt`, the app icons (`lib/images/NLP_Suite.icns`, `.ico`). Resolve via `GUI_IO_util.libPath` |
| `TIPS md/` | The TIPS, the help each GUI's TIPS menu opens, in Markdown: the menu opens each as a page of the documentation site, online or from the offline copy in the zip's `TIPS/` (built, not in git). Edit the `.md` and nothing else; `TIPS/` and pdfs (`python "TIPS md/build_tips.py" <name>`, pandoc + Typst, for printing) are not kept. A TIPS is still named after its old pdf (`TIPS_NLP_Stopwords.pdf`) in the GUIs' `TIPS_lookup` |
| `tests/` | pytest suite plus standalone GUI checks |
| `docs-site/` | The documentation site (Docusaurus): `python docs-site/sync.py` writes its pages from `TIPS md/` and `docs/wiki/`, and `lib/tips_pages.json`, the map the TIPS menus open pages by (commit it); `docs-site.yml` publishes it to GitHub Pages. `sync.py --offline-build TIPS` builds the copy the zip carries in `TIPS/` (hash router, opened from disk when the site cannot be reached; `build-installers.yml`), checked in Edge and Chrome by `docs-offline.yml` |
| `docs/` | Design notes, `future-work.md` and `reference.md`. `docs/wiki/` is the source of the documentation site's Getting started and About pages (one file per page, under the old wiki page names; link between them by page name); the GitHub wiki is off |
| `NLP_Suite.spec` | PyInstaller build (`dist/`, `build/` are output) |
| `CHANGELOG.md` | Release notes; the top section becomes the GitHub release text |

## Architecture

- **A tool is a pair:** `X_main.py` (GUI + `run()`) and `X_util.py` (logic). `run_script_command = lambda: run(widget.get(), ...)` is bound to `GUI_util.run_button`; read widgets inside the lambda so values are current at RUN. Open another tool with `run_script_util.run_script("Y_main.py")`.
- **Layout is hand-placed** with `GUI_IO_util.placeWidget(...)` and its x/y constants. Change callbacks and logic, not placement, unless asked. Give a row its ⓘ with `placeWidget(..., row_help="...")` on one widget of the row; `help_buttons`, which placed the marks by row order apart from the widgets, goes when a window is converted to the new look (a window may not have both; `tests/gui_layout_gate.py` fails on an ⓘ alone on a row). The help text itself goes in `lib/help_text.json` (window -> row, plus a `read_me` section with each window's Read Me and a `shared` one with the `msg_` strings; a string or a list of paragraphs; `{msg_Esc}` and the other shared `msg_` strings fill in by name), read with `row_help=GUI_IO_util.help_text("window", "row")`: copy is edited there, not in the code, and `tests/test_help_text.py` checks keys, placeholders, length and doubled words.
- **Importing a module has side effects.** `GUI_util` creates a `tkinter.Tk()` at import; most modules call `IO_libraries_util.install_all_Python_packages(...)`, which runs `pip` and may `sys.exit(0)`. Tests stub these (see Testing). Never run a `*_util.py` directly; the GUI is the entry point.
- **Parsers:** the user picks the package (Stanford CoreNLP, Stanza, spaCy) and language in `NLP_setup_package_language_main`; read them with `config_util.read_NLP_package_language_config()`. Never hardcode a parser. Flow: text → configured parser → CoNLL table (csv) → analysis. Work on CoNLL tables through `CoNLL_util`.
- **SRL** runs in its own Python 3.8 env (`transformer_srl`) via subprocess. Keep it out of the main env.

## Conventions

- **No silent failures.** Report problems with `tkinter.messagebox.showwarning/showerror`. No bare `except:`, no `except: pass`.
- A Run shows one progress window (`progress_window_util`, 1.6.62): it reads `timed_alert`'s "Started/Finished running X" as the step and a printed `Processing file i/n name` as the document, and its last screen replaces the "Output files" box. A popup the Suite draws itself is built with `GUI_theme_util.popup`.
- Output files are named `NLP_...`, go to the configured output folder, and open via `IO_files_util.OpenOutputFiles`. Each label is added once.
- Table/column identifiers: lowercase with underscores.
- Cross-platform (Windows + Mac): use `os.path` / `os.sep`. Tests must pass on Linux (CI).

## Fixing an issue

1. Write a minimal failing test first, with synthetic data if needed.
2. Before changing a shared structure (CoNLL columns, DataFrame schemas, chart inputs, `GUI_IO_util` layout constants), grep the whole repo for every use and list them in the plan.
3. Fix it. Pull testable logic out of GUI callbacks into a `_util` function.
4. Run `pytest tests/`. After any GUI edit, also run `tests/gui_smoke.py`, and after a layout change, `tests/gui_layout_gate.py`.
5. One branch per issue, `fix/<issue-number>-<slug>`, PR against `roberto`. Reference the issue in the PR body (`Fixes #N`) so GitHub closes it on merge.
6. Add a user-facing line to CHANGELOG.md in the same PR (a merged PR with no CHANGELOG line is how #1705 nearly shipped unannounced), then remove the item from PLAN.md and docs/future-work.md.

## Testing

- **New code comes with tests.** Target pure helpers; full GUI flows aren't unit-testable here.
- `pytest tests/`: `tests/conftest.py` puts `MagicMock` stubs for `GUI_util`, `IO_libraries_util` and the heavy NLP libs into `sys.modules` before import, so production code needs no changes. Stdlib stays real. `tests/_real_pandas.py` gives a test real pandas when it needs it.
- `python tests/gui_smoke.py`: imports every `src/*_main.py` in a subprocess under fake Tk to catch construction crashes, plus GOLDEN widget-label checks that catch a silently dropped row. GUIs in `KNOWN_SKIP` must be checked by launching.
- `python tests/gui_layout_gate.py`: builds each GUI under real Tk and fails on widgets that overflow the window or overlap. It measures this machine's fonts and screen only (a window wider than the screen is squeezed and counts as overflow); Mac needs a person to look. It and `tests/gui_gallery.py` (a screenshot page of every GUI, and of the popups the Suite draws) answer every dialog and start nothing a GUI launches (`tests/gui_harness_util.py`), so they run unattended.
- **Release candidate checks** (`.github/workflows/release-checks.yml`): before a tag, run it from the Actions tab on the release branch with the last published version as `baseline`. It builds both zips and, on Windows (at 1920x1080) and the Mac, runs against that release's zips the tool sweep and compare, `bundle_gate.py`, the self-updater (the baseline's own updater installs the candidate), the layout gate, the gallery and Tk/DPI probes. Results are its artifacts; each `check` job ends with a summary, including the GUIs whose screenshots differ from the baseline's (`.github/release-checks/gallery_diff.py`, smallest changes first). Set `sweep` off only for a candidate that changes no analysis code and no `python-env`. About 1.5 h.
- `python tests/bundle_gate.py`: checks a built, unzipped zip with the bundle's own Python: every third-party import in `src/` (also inside functions), every `*_main.py` built under real Tk with windows hidden and launches recorded, and the frozen menu (run, and its archive against what the menu can reach). `snapshot` the last release and the candidate, then `compare`; it fails on anything the candidate lost. Run it before tagging, and on any change to `NLP_Suite.spec` or the requirements. Set `DO_NOT_TRACK=1`, or the first-run usage question sits in front of the frozen menu for the whole check.
- `python tests/tool_sweep.py run <unzipped zip> -o <dir>`: runs each tool's real `run()` (one recipe per tool and option, `tests/tool_sweep_recipes.py`) on `lib/sampleData`, on the zip's own `python-env`, each recipe in its own process; `compare <base dir> <candidate dir>` fails on outputs the candidate lost and lists changed contents, and recipes that fail in both, for review. Run it on the last release and the candidate before tagging a release that changes analysis code or `python-env` (docs/reference.md, Release checks). A new `*_main.py` needs a recipe or a `NOT_COVERED` reason, or `test_tool_sweep.py` fails.
- The two GUI checks need the NLP env with the real libraries (on Windows, Anaconda's with `Library/bin` on PATH).
- CI (`.github/workflows/tests.yml`): pytest on Ubuntu, Python 3.13, on push/PR to `roberto`.

## Lint and types

Ruff (lint + format, line length 120, target py313) and Pyright (standard mode, missing imports off) run through pre-commit on touched files only. Config: `pyproject.toml`, `pyrightconfig.json`, `.pre-commit-config.yaml`. Changed code must pass both.

## Environment

- Use an environment on the release's Python: python-build-standalone 3.13.18 (`20261124`, Tcl/Tk 9 on the Mac), the file `build-installers.yml` downloads, with `requirements.txt` and `requirements-<os>.txt` installed into it. Anaconda's 3.13 also passes the tests, but its Tk is 8.6, so on the Mac it does not show what the zip (Tk 9) shows. On Cora's Mac it is `~/envs/NLP313` (`~/envs/NLP313/bin/python3`). Library versions are pinned in `requirements*.txt` (see the comments there for why).
- Run: `python src/NLP_menu_main.py`, or one tool: `python src/X_main.py`.

## Branches and releases

- **`roberto`** is the integration branch: all PRs, yours and collaborators', target it. **`current-stable`** is what users get. The app's update check (`GUI_util.get_GitHub_release_version`) and `NLP_setup_update_util` read it. Roberto and Cora both own releases: either may promote `roberto` → `current-stable` and tag.
- Don't edit files already changed by an open PR.
- **Release:** promote to `current-stable`, set `lib/release_version.txt` to the version (tag minus the `v`; CI fails the build if they differ), put the version's section at the top of `CHANGELOG.md`, then tag `v*` on `current-stable`. The tag builds nothing: `build-installers.yml` publishes the zips of the passing release-checks run for the tagged commit and refuses when there is none, so run the checks on the release branch first. Before tagging, unzip the built artifacts and confirm the Windows entry point, the Mac `Launch NLP Suite (Mac).command`, and that the app imports. When a release changes analysis code, also run the changed tools on the candidate's own `python-env`, not only the dev env, whose versions may differ (on 17 Nov the dev env had transformers 4.51.3, the zip the pinned 4.41.2). The zip's libraries are held by `requirements-lock.txt` (1.6.64); a new or changed requirement needs its line there, and `.github/lock_versions.py` says how.
