# Contributing to IIQ Toolkit

Thanks for helping. Issues and pull requests are both welcome. Every tool here is read-only by
design, and a change that writes to IdentityIQ won't be merged.

## Set up and test

Python 3.10 or later, standard library only. From a clone:

```bash
python -m ruff check .                       # lint (pip install ruff once)
python -m unittest discover -s tests -v      # tests
python -m iiq_toolkit --version              # smoke test
```

All three must pass before a PR. CI runs them on Ubuntu and Windows, Python 3.10 and 3.13.

## Add a tool

1. **One module**, `iiq_toolkit/tools/<tool>.py`, with `NAME`, `HELP`, `configure(parser)` and
   `run(args, out)`. Read input through `iiq_toolkit.sources`, report through `report.emit`.
   [`catalog_lint.py`](iiq_toolkit/tools/catalog_lint.py) is the pattern. Add it to `TOOLS` in
   [`iiq_toolkit/tools/__init__.py`](iiq_toolkit/tools/__init__.py).
   A browser tool is one page, `site/tools/<tool>/index.html`, plain HTML, CSS and JS with no
   network calls after load. It reads the user's `iiq console` export with `DOMParser`, refusing
   entity declarations as the CLI does. Copy an existing page such as
   [`provisioning-recovery`](site/tools/provisioning-recovery/index.html) for the shared shell.
2. **A demo**: a fictional export that plants the problem the tool catches, in
   `iiq_toolkit/demo/` for a CLI tool or inline in the page (`<script type="application/xml"
   id="demo">`) for a browser tool. Names are made up, addresses use `example.com`. Never a
   real export.
3. **Tests**: a CLI tool gets `tests/test_<tool>.py`, with fixtures in `tests/fixtures/<tool>/`:
   one that fires on the planted problem and one that stays quiet on a clean fixture. No live
   calls; record a SCIM page instead. A browser tool gets a test in `tests/test_site.py` that
   parses its inline demo and checks the planted problem is there (the repo has no JS runner).
4. **A guide**: a page in the `iiq-toolkit-site` repo (`docs/<tool>.html`, see the *Docs site* section of
   `AGENTS.md`), a row in the README tool table, and an entry in `tools.json`, which the
   homepage draws its tool cards from (`tests/test_tools_manifest.py` checks all three).
5. **The demo hub**: every tool gets a card in `site/index.html`. A CLI tool also gets an entry
   in `DEMO_RUNS` in `tests/test_site.py`; regenerate its output with
   `UPDATE_SITE=1 python -m unittest discover -s tests -p test_site.py`.
6. **A changelog line** in [`docs/CHANGELOG.md`](docs/CHANGELOG.md), and for a port, its
   ledger row set to `ported` and its roadmap item ticked.

## Port an idea

Most tools start as an idea from the IAM Ideas library. Follow
[the porting contract](docs/porting.md): rewrite the check in your own words on the shared
layers, rebuild the sample data as a fictional fixture, check the idea's unverified assumptions
against public documentation, and mark what you couldn't confirm "assumed, not verified".

## Keep the vendor out of the repo

No vendor software, schemas, PDFs, screenshots or documentation text, not even a quoted
sentence: paraphrase and link the public page. Use only interfaces IdentityIQ documents for
customers (console exports, SCIM 2.0, the documented REST API). `tests/test_repo_hygiene.py`
enforces the mechanical part. See [NOTICE.md](NOTICE.md).

## Commits and security

Plain imperative commit subjects ("Add the stuck-tasks tool"). Report a vulnerability as
[SECURITY.md](SECURITY.md) describes, not in a public issue.
