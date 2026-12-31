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

- Five integration designs in `docs/integrations/`: CMDB access bridge, leaver SLA to PagerDuty, certification evidence to GRC, CyberArk Safe access and stuck provisioning to Slack. _Next slices_
- CI also runs on Python 3.15. _Next slices_
- Role overlap browser tool: mined role candidates checked against existing roles (duplicate, extend, create or noise). _Next slices_
- Intake: 1 new idea folder(s) from the IAM Ideas library added to the ledger (`keyless-ci-cutover`); 0 queued on the roadmap.

**Changed**
- The minimum Python is now 3.11 (3.10 reached end of life 2026-10-01): `requires-python`, ruff's `target-version`, the CI matrix (3.11 and 3.13), the README badge and install line, and the docs that name the floor. *Next slices*
- CI and Pages actions moved to their current majors (`checkout@v7`, `setup-python@v7`, `upload-pages-artifact@v5`, `deploy-pages@v5`): GitHub removed Node 20, which the old versions target, from its runners. Upstream check 2026-12-24.
- Docs sweep: fixed the `SECURITY.md` link to the README's Responsible use section, added a centred footer to `README.md` and linked `docs/UPSTREAMS.md` from `docs/README.md`.
- Intake: 1 new idea folder(s) from the IAM Ideas library added to the ledger (`nhi-owner-succession`); 1 queued on the roadmap.

**Added**
- README *Related projects* links NHI Toolkit, the org's non-human-identity hub.
- `iiqt cluster-map`: maps each service to the servers it runs on and flags servers whose heartbeat went stale, services with no live host (they run nowhere), services pinned to one server and host lists naming a server the export doesn't hold, from a console export of Server and ServiceDefinition objects. *Next slices*
- `iiqt retention`: flags pruning settings in SystemConfiguration left at 0 or unset (that history is never removed) and those kept past `--max-days`, listing every setting with its value as a retention statement. It edits no configuration. *Next slices*
- `iiqt partitioning`: flags account aggregations and identity refreshes averaging over `--hours` with partitioning off, naming the servers they ran on, from a console export of task definitions and results. It changes no task definition. *Next slices*
- `iiqt owners`: flags applications, enabled roles, workgroups and policies with no owner (medium) or an inactive one (high), and active identities whose manager is inactive (low). It prints a reassignment list and reassigns nothing. *Next slices*
- Demo hub cards, with pinned demo output, for the four new CLI tools.
- `tools.json`, one entry per tool. The demo deploy publishes it and the homepage draws its tool cards and count from it, so a new tool reaches the homepage with its PR. `tests/test_tools_manifest.py` fails when a tool in the code, a browser page or a README row is missing from it.
- Request status decoder, the sixth browser tool: opens a console export of access requests and identities and decodes each one into done, in progress, false failure (verification timed out but the access is on the person's account, so no action) or needs escalation, with a sentence for the help desk, the raw statuses, a configurable verification window, search, filters and a CSV download. The idea's simulated "confirmed on target" flag is worked out from the identity's accounts instead; the export attribute names are assumed, not verified. *Next slices*
- Workflow case x-ray, the fifth browser tool: opens a console export of workflow cases and work items and ranks each case failed, stalled (no open work item and no change past the threshold), approval overdue, waiting on a person, running or complete, laying out its steps with the current one marked, plus open work items, errors and variables. The demo plants a joiner stalled at provisioning and a leaver that failed on a rule exception. *Next slices*
- SoD exceptions, the fourth browser tool: opens a console export of policy violations and lists them as one exception register, ranked lapsed, expiring (within 14 days by default), open over 90 days, allowed with no end date, open 30 to 90 days, delegated, then open and allowed, with the owner, the conflicting roles, the comment and a next step. The demo plants a lapsed finance exception and one ending this week. *Next slices*
- Joiner readiness, the third browser tool: opens a console export of identities, roles, provisioning transactions and work items, and lists everyone starting within the window (7 days by default) with the applications their assigned roles call for, which have an account, which failed or wait on a work item, and which never started. Joiners not ready within 24 hours are flagged at risk. The demo plants a finance hire whose ERP account failed on a missing cost center and a sales hire with nothing provisioned. *Next slices*
- Provisioning recovery, the second browser tool: opens a console export of provisioning transactions and lists every one that isn't `Success`, ranked leaver, past SLA, failed, retrying, pending, with a cause guessed from the failure message, a suggested next step, totals, filters and a CSV download. Read-only: the original idea's retry and abandon actions are dropped. The demo plants a connector outage and two leavers. *Next slices*

**Docs**
- Roadmap: four operations checks queued under *Next slices*, each on console exports: `iiqt cluster-map` (which service runs on which server, flagging services pinned to one host or to a dead one), `iiqt retention` (pruning settings left at zero, so history grows forever), `iiqt partitioning` (long aggregations and refreshes running unpartitioned on one node) and `iiqt owners` (applications, roles, workgroups and policies owned by nobody or by an inactive identity).
- Roadmap: `iiqt capabilities` queued under *Next slices*, listing who holds the debug-page and administrator capabilities, because the vendor's CVE-2026-4857 advisory says to unassign debug-page rights until its fix is installed and nothing in the toolkit finds every holder.
- Roadmap: `iiqt temp-access` queued under *Next slices*, flagging time-limited access still held past its end date, because IdentityIQ 9.0 (October 2026) adds start and end times with a time zone to role and entitlement assignments.
- The upstream worklist now records that IdentityIQ 9.0 documents OAuth 2.0 client-credentials API authentication next to HTTP Basic, and that Python 3.10 is end of life (roadmap item to raise the floor). *Next slices*
- The user docs moved to `https://iiq-toolkit.ai-automation-tools.dev/docs/`: an intro, the shared options and one guide per tool, with a Docs link on the homepage. The repo's `docs/tools/` is gone, every link points at the pages, and `AGENTS.md` has a *Docs site* section with the page map. *Next slices*
- Docs brought up to date with the five browser tools: CONTRIBUTING and the porting contract say how a browser tool is built and tested, the spec says browser tools read console exports, the roadmap's status note is current, and its open browser items say "export" instead of "JSON export".
- `CONTRIBUTING.md`: how to run the checks, the six steps of adding a tool, the porting contract and the vendor rules. *Publish and promote*
- The README is now a front page: one tool table with Guide, Source and Demo links per tool, a getting-started block and a *Where things live* map. Each tool's usage moved to its own guide (since moved to the docs site), with the shared flags and `.env` settings on the guides index. The demo links point at `iiq-toolkit-demo.ai-automation-tools.dev`.

- Intake: 1 new idea folder(s) from the IAM Ideas library added to the ledger (`agent-trifecta-breaker`); 1 queued on the roadmap.

**Added**
- `iiqt stuck-tasks`: flags task results stuck in Pending past 3x their definition's average run length (or 24h with none), high when the definition disallows concurrency and its next scheduled launch is within 24h, from a console export or SCIM 2.0. It prints a list to clear by hand and terminates nothing. *Next slices*
- Demo hub cards, with pinned demo output, for `role-integrity`, `mover-residue` and `stuck-tasks`.
- `docs/UPSTREAMS.md` (what the code assumes about IdentityIQ, Python, ruff and GitHub Actions) and a weekly Dependabot config for the workflow actions.
- Live demo at https://ai-automation-tools.dev/iiq-toolkit/, published from `main` by a GitHub Pages workflow that stamps each page with its commit. *Public release*

**Docs**
- README Usage section: the shared flags, each tool's flags with a copy-paste `iiq console` export command (checked against the public console reference), and the `.env` settings, all run from a fresh clone. *Public release*
- README Responsible use section: read-only by design, authorized use only, a read-only service account, exports kept off shared drives, fictional demo data. *Public release*

**Added**
- The demo hub in `site/`, in the org house style with a Light | Dark switch: one card per tool, the CLI tools showing their real demo output, self-hosted fonts and no request after load. *Phase 2*
- Aggregation freshness, the first browser tool: opens a saved SCIM `TaskResults` response in the browser and flags applications whose aggregation is failing, stale, finishing with warnings or ageing. The demo plants a stale application. *Phase 2*
- `iiqt mover-residue`: flags entitlements a recent mover acquired before a transfer that fewer than 60% of the new department's peers hold (high if privileged and over 30 days, medium if privileged or over 60, else low), from a console export or the demo. The Access History database read of the original idea is dropped; it works from each entitlement's acquisition date and a transfer-date attribute you name. *Next slices*
- `iiqt role-integrity`: flags roles whose profile constraints name entitlements missing from the catalog (high over 50% stale, medium 10 to 50%, low below) and roles that inherit a role missing from the export, from a console export or the demo. The REST path of the original idea is dropped: it relied on an endpoint IdentityIQ does not document for customers. *Next slices*
- `iiqt orphans`: flags accounts still active on inactive identities (or past a termination date read from an attribute you name) and accounts never correlated to an identity, from a console export or SCIM 2.0. The high findings print as a draft disable list; nothing is changed. `--ignore` skips service accounts. *Phase 1*
- `iiqt catalog-lint`: flags requestable entitlements and roles with no description, a raw DN or GUID for a name, a missing or inactive owner, a privileged look but no classification, a duplicate name, or no holders. Runs on fictional demo data by default or on `iiq console` exports. *Phase 1*
- The shared core every tool uses: demo and XML sources (the XML parser refuses any document that declares entities), a GET-only SCIM client reading settings from the environment or `.env`, and one report format with `--json`, `--csv` and `--fail-on` (exit 0 clean, 1 over the threshold, 2 bad input). *Phase 1*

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
