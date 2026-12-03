<h1 align="center">🧱 IIQ Toolkit Build Plan</h1>

<p align="center">
  <em>How the toolkit gets built: a shared core, three MVP tools, then one port per run.</em>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-product-6B7280?style=for-the-badge" alt="Back to product docs"></a>
</p>

---

The [roadmap](../ROADMAP.md) is the live version of this plan. This page says why it's shaped
the way it is.

## MVP: what goes public

The repo goes public once it proves the shape end to end, not once every idea is ported:

1. **Shared core and the first CLI tool.** The input layer (`demo`, `xml`, `rest`), the
   output layer (text, JSON, CSV, exit-code gate), the `.env` loader, and `iiqt catalog-lint`
   ported on top of them. Catalog lint goes first because it needs only exports, so it pins
   the XML path without any network.
2. **The second CLI tool, on the REST path.** `iiqt orphans` (orphan accounts on leavers)
   proves the read-only SCIM/REST source and the credential handling. It's also the check
   people ask for most.
3. **The demo.** A hub page in `site/` listing every tool, the first browser tool
   (aggregation freshness) running on fictional data, and the CLI tools' sample output.

Then the release checklist: README usage verified, the responsible-use section, the live demo.

## After release: one port per run

Every other idea becomes one roadmap item under **Next slices**, ordered CLI tools first (most
reusable), then browser tools, then reports, then integration designs. The intake job adds new
ideas to the end of that list as the library grows. Each port follows the
[porting contract](../porting.md).

## Risks

| Risk | Answer |
|:---|:---|
| A generated idea assumed an attribute or endpoint that doesn't exist | The porting contract makes each port check its idea's "unverified assumptions" against public docs and drop or flag what it can't confirm |
| Vendor material slips in with a port | `tests/test_repo_hygiene.py` fails on vendor files, doc references and local paths; the contract forbids copying doc text |
| A tool reads too much | REST source is `GET`-only by construction; a test asserts no other verb is possible |

## Stop test

90 days after going public: fewer than 15 stars and no outside issue or discussion means stop
adding tools and keep the repo as a reference.

---

<p align="center">
  <a href="spec.md">← Spec</a> ·
  <a href="README.md">Product docs →</a>
</p>
