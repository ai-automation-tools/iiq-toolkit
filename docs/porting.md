<h1 align="center">🔁 Porting Contract</h1>

<p align="center">
  <em>How an idea from the IAM Ideas library becomes a tool in this repo.</em>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-docs_home-6B7280?style=for-the-badge" alt="Back to docs"></a>
</p>

---

Each tool here starts as an idea folder in the IAM Ideas library: a generated prototype with a
README, a `metadata.md`, a requirements or spec file, sample data, and a script, page or report.
The prototypes are a starting point, not trusted code. A port rewrites the idea to this repo's
standards and checks its claims. The [intake ledger](intake/LEDGER.md) records every idea and
where it went.

## What a port brings over

- **The check itself**: the problem the idea catches, its rules and thresholds, reworded in
  your own words.
- **The planted problem**: the sample data, rebuilt as a fictional fixture (`example.com`
  addresses, made-up names) under `tests/fixtures/<tool>/` and, for the demo, `site/`.
- **Links** to the public documentation pages the idea cited, so a reader can check the claim.

## What a port leaves behind

- **The prototype's code as-is.** Rewrite it on the shared input and output layers. One tool,
  one module (`iiq_toolkit/tools/<tool>.py`) or one page folder (`site/tools/<tool>/`).
- **Any text copied from vendor documentation**, even a short quote. Paraphrase and link.
- **Any reference to local documentation files** (the ideas sometimes cite PDFs on the
  author's machine). Link the public page instead, or drop the citation.
- **Per-tool config files.** Settings are CLI flags; credentials come from `.env`.
- **Database reads.** An idea that reads IdentityIQ's database or an internal table gets an
  export-file input instead (a report export, a console export or a CSV the user produces).
  If there's no documented way to get the data, the item goes to `- [!]` with the reason.
- **Writes of any kind.** An idea that "remediates" becomes one that prints a draft.
- **Cover images and model metadata.**

## Check the idea's assumptions

Every `metadata.md` lists **unverified assumptions**: attribute names, endpoint paths, status
values the generator couldn't confirm. Before you build on one, confirm it against IdentityIQ's
public documentation or community answers. Anything you can't confirm goes in the tool's
guide as "assumed, not verified" and in a code comment where it's used. Never present a
guess as product behavior.

## Done means

- `iiqt <tool> --source demo` (or the demo page) shows the planted problem on first run.
- A test fires on the planted fixture and stays quiet on a clean one.
- `--help` (CLI) or the page itself says what the tool checks and what it can't see.
- `tools.json` has its entry (the homepage's card comes from it), and the README tool table has its row, linking its guide, source and demo; its guide on the docs site (`docs/<tool>.html` in `iiq-toolkit-site`)
  says what it flags, the export it needs, its options and what it can't see; the ledger row
  says `ported` with the tool's home.
- A CLI tool's demo output is on the demo hub (a card plus a `DEMO_RUNS` entry in
  `tests/test_site.py`). A browser tool has a hub card and a test in `tests/test_site.py` that
  finds its planted problem in the page's inline demo export.
- `tests/test_repo_hygiene.py` still passes.

---

<p align="center">
  <a href="README.md">← Docs home</a> ·
  <a href="intake/README.md">Intake →</a>
</p>
