<h1 align="center">📐 IIQ Toolkit Spec</h1>

<p align="center">
  <em>What IIQ Toolkit is, who it's for, and what it will never do.</em>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-product-6B7280?style=for-the-badge" alt="Back to product docs"></a>
</p>

---

Source: the owner's decision of 2026-12-03 to gather the IdentityIQ ideas from the IAM Ideas
library (a private collection of generated prototypes) into one open-source repo instead of a
repo per idea. There is no business plan behind it: nothing here is for sale.

## The problem

IdentityIQ admins keep writing the same throwaway scripts: find the accounts a leaver still
holds, find the catalog entries with no owner, find the task that has said "Pending" since
Tuesday, find which roles a rule change will touch. The product records all of it, but its UI
answers one object at a time, and the answers rarely leave the admin's laptop.

## The product

One repo with three kinds of tools, all read-only:

| Kind | Where | Runs as |
|:---|:---|:---|
| **CLI tools** | `iiq_toolkit/` | `iiqt <tool>`, Python 3.10+, standard library only |
| **Browser tools** | `site/tools/<name>/` | static pages in the demo, opening a console export (or a saved SCIM response) in the browser |
| **Reports** | `iiqt report <name>` | Markdown reports rendered from an export |

Integration designs that need a second product (PagerDuty, CyberArk, a CMDB, a GRC tool) ship
as reference designs in `docs/integrations/`, not code.

## Who it's for

The IdentityIQ engineer or admin who owns a deployment and answers audit's questions about it.
Secondary: IAM consultants who need the same checks at every client.

## Musts

- Every CLI tool reads from one shared input layer with three sources:
  - `demo`: built-in fictional data with a planted problem, so the tool works with no setup;
  - `xml`: objects exported with `iiq console` (`export -clean <file> <Class>`);
  - `rest`: read-only `GET` calls to IdentityIQ's SCIM 2.0 or documented REST endpoints, with
    credentials from the environment or `.env`.
- Every CLI tool prints a human summary and can write JSON or CSV, and returns a non-zero exit
  code when findings cross a threshold the user sets, so it can run on a schedule or in CI.
- Every tool ships with a fixture that plants the problem it catches and a test that catches it,
  plus a clean fixture it stays quiet on.
- The demo runs every browser tool on fictional data with no network calls.
- Standard library only for the CLI. A dependency needs a one-line reason in its PR.

## Won't

- **Write to IdentityIQ.** No `POST`, `PUT`, `PATCH` or `DELETE`, no task launch, no workflow
  start, no provisioning plan submitted, no rule run. A fix is printed as a draft.
- **Read IdentityIQ's database directly.** Its schema is internal and undocumented. Data comes
  from exports and documented endpoints only.
- **Ship or copy vendor material**: no SailPoint jars, DTDs, XSDs, PDFs, documentation text,
  out-of-the-box XML objects or screenshots. Link to public docs instead.
- **Decompile, reverse engineer or call undocumented internal APIs** of IdentityIQ.
- **Store credentials** anywhere but the environment or a gitignored `.env`.
- **Telemetry, accounts, a hosted service or a paid tier.**
- **Other IGA products.** Vendor-neutral ideas from the same library get their own repos.
- **Claim certification or endorsement** by the vendor, or use its logo.

## Owner decisions

- 2026-12-03: build it as one repo, open source under MIT, in the `ai-automation-tools` org.
  It stays private until the release gates pass.
- 2026-12-03: new IdentityIQ ideas from the library are queued here automatically by the
  intake job ([intake](../intake/README.md)); vendor-neutral ideas are skipped.

---

<p align="center">
  <a href="README.md">← Product docs</a> ·
  <a href="build-plan.md">Build plan →</a>
</p>
