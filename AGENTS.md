# AGENTS.md: IIQ Toolkit

The one agent doc for this repo; Claude Code, Codex and Antigravity all read it. Never add a
`CLAUDE.md`.

## What it is

Read-only audit and troubleshooting tools for SailPoint IdentityIQ, gathered in one repo: CLI
tools (`iiqt <tool>`), browser tools in the demo (`site/tools/<name>/`), Markdown reports
(`iiqt report <name>`), and integration reference designs (`docs/integrations/`). Each tool is a
port of an idea from the IAM Ideas library; [`docs/intake/LEDGER.md`](docs/intake/LEDGER.md)
maps every idea to its home. Spec: [`docs/product/spec.md`](docs/product/spec.md).

## Stack

- Python 3.10+, **standard library only**. Flat layout: the package is `iiq_toolkit/` at the
  root, so `python -m iiq_toolkit` and the tests run from a clean checkout with no install.
- Tests: `unittest`, in `tests/test_*.py`, fixtures in `tests/fixtures/<tool>/`. No pytest.
- Lint: `ruff` (config in `pyproject.toml`).
- Demo: static HTML, CSS and plain JS in `site/`, no build step, no framework, no CDN.
- CI runs on Ubuntu and Windows: use `pathlib`, never hand-built path strings.

## Verify

```
python -m ruff check .
python -m unittest discover -s tests -v
python -m iiq_toolkit --version
```

All three must pass before a PR.

## Standards

- **Read-only is the product.** The REST source sends `GET` and nothing else, and a test
  proves it. No task launch, workflow start, provisioning plan or rule run. A suggested fix is
  printed as a draft for a human.
- **Inputs** go through `iiq_toolkit/sources/`: every CLI tool takes `--source demo|xml`, plus
  `rest` where the data has a SCIM endpoint. `demo` is a fictional export in
  `iiq_toolkit/demo/`, so it runs the same XML path; `xml` reads `iiq console` exports (the
  parser refuses entity declarations); `rest` uses `ReadOnlyClient` (SCIM 2.0, GET only).
- **A new CLI tool** is one module in `iiq_toolkit/tools/` with `NAME`, `HELP`,
  `configure(parser)` and `run(args, out)`, added to `TOOLS`; findings go out through
  `report.emit`. `catalog_lint.py` is the pattern.
- **Outputs**: a text summary by default, `--json` and `--csv` on request, `--fail-on
  <severity>` for the exit code (0 clean, 1 over threshold, 2 bad input or config).
- **Settings** live in a gitignored `.env` at the repo root, names in `.env.example`; the real
  environment wins. Credentials never come from a flag or a committed file, and never appear
  in output, logs or errors. Never mention Windows user environment variables or `setx`.
- **Fixtures are fictional**: `example.com` addresses, made-up names and application names.
  Never a real export.
- Logging through `logging`, not `print()`, except a tool's own report output.

## Vendor safety

These keep the project clear of the vendor's IP. `tests/test_repo_hygiene.py` enforces the
mechanical ones.

- Never commit vendor software, libraries (`identityiq.jar`), schemas (DTD, XSD), PDFs,
  documentation text, out-of-the-box XML objects or screenshots of the product.
- Never copy text from vendor documentation, even a sentence. Paraphrase and link the public
  page.
- Use only interfaces the vendor documents for customers: console exports, SCIM 2.0, the
  documented REST API, files the user exports. No database reads, no decompiling, no
  undocumented internal APIs.
- Say "for SailPoint IdentityIQ" or "IdentityIQ", never imply the vendor endorses the project,
  and never use its logo.

## Porting an idea

Follow [`docs/porting.md`](docs/porting.md). In short: rewrite the idea on the shared layers,
rebuild its sample data as a fictional fixture, check its "unverified assumptions" against
public docs, drop vendor quotes and local-file citations, and set its ledger row to `ported`
with the tool's home in the same PR.

## Done means

The item's tool or doc exists, `Verify` passes, the README tool table (with its Guide, Source
and Demo links), its guide in `docs/tools/` and the ledger row say so, the roadmap item is ticked with ` — done YYYY-MM-DD: <what landed>` and `docs/CHANGELOG.md`
has the matching line, all in one PR.

## Won't

Writes to IdentityIQ; direct database reads; vendor material of any kind; reverse
engineering; stored credentials outside `.env`; telemetry, accounts, a hosted service or a paid
tier; other IGA products; any claim of vendor endorsement.

## Git

- Work on `mike_desktop` (or a routine's worktree branch) and open a PR into `main`.
- Commit style: plain imperative sentences ("Add the catalog-lint tool"), no Conventional
  Commit prefixes.
- Commit identity is the GitHub noreply address already set in the repo config. Don't change it.
