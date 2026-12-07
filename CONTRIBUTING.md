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
   A browser tool is a folder, `site/tools/<tool>/`, with no network calls after load.
2. **A demo** in `iiq_toolkit/demo/`: a fictional export that plants the problem the tool
   catches. Names are made up, addresses use `example.com`. Never a real export.
3. **Tests** in `tests/test_<tool>.py`, with fixtures in `tests/fixtures/<tool>/`: one that fires
   on the planted problem and one that stays quiet on a clean fixture. No live calls; record a
   SCIM page instead.
4. **A guide**, `docs/tools/<tool>.md`, and a row in the README tool table and the
   [guides index](docs/tools/README.md).
5. **The demo hub**: a CLI tool gets a card in `site/index.html` and an entry in `DEMO_RUNS` in
   `tests/test_site.py`; regenerate its output with
   `UPDATE_SITE=1 python -m unittest discover -s tests -p test_site.py`.
6. **A changelog line** in [`docs/CHANGELOG.md`](docs/CHANGELOG.md).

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
