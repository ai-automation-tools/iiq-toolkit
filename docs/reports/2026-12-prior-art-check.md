<h1 align="center">🔎 Prior-Art Check, December 2026</h1>

<p align="center">
  <em>Is there already a maintained open-source IdentityIQ toolkit that covers this repo's MVP?</em>
</p>

<p align="center">
  <a href="../README.md"><img src="https://img.shields.io/badge/↩-docs_home-6B7280?style=for-the-badge" alt="Back to docs"></a>
</p>

---

**Answer: no.** Several projects cover one of the three MVP checks, but each is a plugin
installed inside IdentityIQ. None runs outside the product, read-only, on an export or a
SCIM read, and none bundles catalog lint, orphan sweeps and aggregation freshness together.
This repo goes ahead, and the projects below are linked from the README as alternatives
worth knowing.

Checked on 2026-12-03: the vendor's `sailpoint-oss` GitHub org (every `colab-*` repo whose
name mentions IdentityIQ), the CoLab community-tools listing on the vendor's developer forum,
and a GitHub search for `identityiq` sorted by recent updates.

## What exists

| Project | Licence | What it covers | MVP overlap |
|:---|:---|:---|:---|
| [`sailpoint-oss/colab-IIQ-account-correlation-assistant-plugin`](https://github.com/sailpoint-oss/colab-IIQ-account-correlation-assistant-plugin) | MIT | An in-product plugin that lists uncorrelated accounts per application, suggests owners by fuzzy match, and correlates or routes them for approval | Part of `orphans` (uncorrelated accounts). It writes (correlates); it doesn't cover active accounts on inactive or terminated identities |
| [`nilsmoe/IIQ-Connection-Health-Dashboard`](https://github.com/nilsmoe/IIQ-Connection-Health-Dashboard) | none stated | An in-product plugin showing green, yellow or red per application from the last aggregation, counts and errors | Close to aggregation freshness, but installed in IdentityIQ and unlicensed, so it can't be reused |
| [`sailpoint-oss/colab-iiq-roles-with-deleted-entitlements`](https://github.com/sailpoint-oss/colab-iiq-roles-with-deleted-entitlements) | MIT | Finds roles whose profiles point at entitlements that no longer exist | None in the MVP; overlaps the later `role-integrity` port, which should link it |
| [`sailpoint-oss/colab-reports`](https://github.com/sailpoint-oss/colab-reports) | MIT | Community report definitions to import into IdentityIQ | None directly; reports run inside the product |
| [`sailpoint-oss/colab-siem-plugin`](https://github.com/sailpoint-oss/colab-siem-plugin) | MIT | An in-product plugin exposing audit events, syslog and task results over REST for a SIEM | None; a possible future data source |
| [`instrumental-id/iiq-common-public`](https://github.com/instrumental-id/iiq-common-public) | Apache-2.0 | A Java utility library for rules and plugins running inside IdentityIQ | None; it's a developer library, not an audit tool |

Nothing found covers request-catalog linting at all.

## How this repo differs

- **Outside the product.** Nothing is installed into IdentityIQ: no plugin, no rule, no
  change-control ticket to try it. It reads a console export or a read-only REST or SCIM
  account, so a reviewer or auditor can run it without admin rights.
- **Read-only by construction.** The REST client can only send `GET`. The plugins above
  correlate, approve or provision; this repo only prints drafts.
- **One tool library.** Every check shares one input layer and one report format, instead
  of a separate plugin per problem.
- **Fictional demo.** Each tool runs on planted demo data, in the CLI and in the browser,
  so it can be judged before it touches a real system.

---

<p align="center">
  <a href="../README.md">← Docs home</a> ·
  <a href="../ROADMAP.md">Roadmap →</a>
</p>
