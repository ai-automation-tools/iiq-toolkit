<h1 align="center">📋 IIQ Toolkit Changelog</h1>

<p align="center">
  <em>What changed in IIQ Toolkit, newest first.</em>
</p>

<p align="center">
  <a href="ROADMAP.md"><img src="https://img.shields.io/badge/plan-ROADMAP-8B5CF6?style=for-the-badge" alt="Roadmap"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-docs-6B7280?style=for-the-badge" alt="Docs home"></a>
</p>

---

Entries that close a roadmap item carry the roadmap phase in italics.

## Unreleased

**Docs**
- Prior-art check: no open-source IdentityIQ toolkit covers the MVP; the closest are in-product plugins, now listed under Related projects in the README. *Phase 0*

## 2026-12-03

**Added**
- Repo scaffold: a Python package with an `iiqt` CLI that prints its version, standard library only, with `ruff check` and the unit tests passing, an MIT licence, and an `.env.example` naming the IdentityIQ connection settings.
- CI on push to `main` and on every PR, on Ubuntu and Windows with Python 3.10 and 3.13: lint, tests and a CLI smoke test. *Public release*
- `SECURITY.md` with private reporting through GitHub and what counts as a vulnerability here, starting with any write to IdentityIQ. *Public release*
- `NOTICE.md` and a repo-hygiene test that fails on vendor binaries, schemas, PDFs, doc-library references and local paths. *Public release*
- Demo shell in `site/`: the org source bar, a build stamp, a "coming soon" body, and the app icon (a gold key on the shared dark tile) as its favicon. *Public release*

**Docs**
- Root README, the docs hub, this changelog, the spec and build plan in `docs/product/`, and the porting contract.
- The intake ledger, seeded with the 26 idea folders in the IAM Ideas library: 23 IdentityIQ ideas queued (three of them for the MVP) and 3 vendor-neutral ones skipped.
- A roadmap with the shared core, two CLI tools and the demo above the release line, and the other 20 ports below it.
- A full-history secret scan came back clean. *Public release*
