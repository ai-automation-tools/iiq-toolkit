<h1 align="center">🗺️ Roadmap</h1>

<p align="center">
  <em>From an empty CLI to every IdentityIQ idea in the library, ported, tested and read-only.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/now-ports-F59E0B?style=for-the-badge" alt="Now: ports">
  <img src="https://img.shields.io/badge/stage-incubating-2ea44f?style=for-the-badge" alt="Stage: incubating">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-docs_home-6B7280?style=for-the-badge" alt="Back to docs"></a>
</p>

---

The iiq-toolkit roadmap routine works this file top to bottom, one item per run (or up to six
`small` ones). The intake job appends new ideas to **Next slices**. **Every item above
`## After public release` is a go-live gate.** Ticking an item adds its line to the
[changelog](CHANGELOG.md) and updates any doc it made stale, in the same commit.

Markers: `- [ ]` open, `- [-]` claimed by a run in progress, `- [x]` done, `- [!]` blocked
(the reason follows on the line). `small` marks an item a check verifies; `🔒 Needs owner`
marks one only the owner can do.

> [!NOTE]
> **Where we are, 2026-12-07.** Every release gate is done, including the live demo at
> https://iiq-toolkit-demo.ai-automation-tools.dev/. Ten tools work: five CLI tools
> (`catalog-lint`, `orphans`, `role-integrity`, `mover-residue`, `stuck-tasks`) and five browser
> tools (aggregation freshness, provisioning recovery, joiner readiness, SoD exceptions, workflow
> case x-ray). Next are three browser tools, five reports and five integration designs. The
> browser ports so far read `iiq console` exports, not the JSON the items assumed, and the open
> browser items now say "export" to match. Going public is the graduate stage's call.

## 🧭 Phase 0: Gate check

- [x] `small` **Is this already built?** Write `docs/reports/2026-12-prior-art-check.md`: is there a maintained open-source IdentityIQ toolkit that already covers most of the MVP (look at least at the vendor's own `sailpoint-oss` GitHub org and its CoLab listings, and community IdentityIQ utility libraries)? Name what each covers. If one covers the MVP, add a `🔒 Needs owner` item asking whether to contribute there instead, and build no feature until it's answered; otherwise say how this repo differs and tick. — done 2026-12-03: nothing covers the MVP; the closest projects are in-product plugins (orphan correlation, connection health), listed under Related projects in the README

## 🔨 Phase 1: Core and the first tool

- [x] **Shared core with `iiqt catalog-lint` on top** (MVP feature 1). `iiq_toolkit/sources/`: `demo` (fictional fixtures shipped in the package), `xml` (an `iiq console` export parsed with `xml.etree.ElementTree`, refusing any DOCTYPE that declares entities), `rest` (read-only, `GET` only by construction, base URL and credentials from the environment or `.env` read by a small stdlib loader, the real environment winning; TLS verification on unless `IIQ_VERIFY_TLS=false`). `iiq_toolkit/report.py`: a text summary, `--json` and `--csv` output, and `--fail-on <severity>` setting the exit code (0 clean, 1 over threshold, 2 bad input). Then port catalog lint from `June_2026/iiq-request-catalog-linter_2026-06-01` on top, per [the porting contract](porting.md). Tests: each source on a fixture, the XML entity refusal, a test proving the REST client can't send anything but `GET`, and catalog lint firing on its planted fixture and staying quiet on a clean one. — done 2026-12-03: demo data ships as a fictional export in `iiq_toolkit/demo/`, so the demo runs the XML path; entity declarations are refused at the parser; the REST client has no method but `get_json` and pages SCIM lists; eight catalog rules
- [x] **`iiqt orphans` on the REST path** (MVP feature 2). Port `May_2026/iiq-orphan-account-sweeper_2026-05-10`: accounts still active on identities that are inactive or past their termination date, plus uncorrelated accounts, from the demo, an XML export, or SCIM 2.0 (`/scim/v2/Users` and `/scim/v2/Accounts`, paged). Prints a draft disable list for a human, never submits one. Tests on the planted fixture, the clean fixture, and a recorded SCIM page (no live calls in tests). — done 2026-12-03: SCIM field names checked against the vendor's public SCIM API reference; SCIM doesn't expose correlation, so uncorrelated accounts are XML-only and the report says so; termination dates come from an attribute the user names

## 🖥️ Phase 2: The demo

- [x] **Demo hub and the first browser tool** (MVP feature 3). `site/index.html` becomes the hub in the org house style (the `web-house-style` skill): one card per tool, CLI tools showing their demo output, browser tools opening their page. First browser tool: port `May_2026/iiq-aggregation-freshness-radar_2026-05-10` to `site/tools/aggregation-freshness/`, flagging its planted stale application on load. No network calls after load; the source bar and favicon stay. — done 2026-12-03: the page reads a saved SCIM `TaskResults` response (fields checked against the public SCIM API reference) and judges failing, stale, warnings and ageing; the hub's CLI demo output is pinned to the real CLI by `tests/test_site.py`, which also fails on any remote resource; checked in Chrome at desktop and phone widths in both themes. The JS has no unit test (the repo has no JS runner)

## 🚦 Public release

Pillar A project. The agent-inventory schema gate doesn't apply: these tools read IdentityIQ objects, not agent inventories.

- [x] `small` **CI.** `.github/workflows/ci.yml` runs `ruff check`, the unit tests and a CLI smoke test on Ubuntu and Windows, Python 3.10 and 3.13, on push to `main` and every PR. — done 2026-12-03: shipped with the scaffold
- [x] `small` **Security.** `SECURITY.md` says how to report a vulnerability and what counts as one here (any write to IdentityIQ, a leaked credential). — done 2026-12-03: shipped with the scaffold
- [x] `small` **Vendor safety.** `NOTICE.md` (not affiliated with or endorsed by the vendor, trademarks named, no vendor material in the repo) and `tests/test_repo_hygiene.py` failing on vendor binaries, schemas, PDFs, doc-library references and local paths. — done 2026-12-03: shipped with the scaffold
- [x] `small` **Demo shell.** `site/index.html` with the org source bar, a build stamp and a "coming soon" body, and `site/favicon.svg`, the app icon (a gold key on the shared dark tile). — done 2026-12-03: shipped with the scaffold
- [x] `small` **Secret scan.** `gitleaks git . --log-opts=--all` comes back clean on the full history. — done 2026-12-03: clean on the scaffold commit
- [x] `small` **README usage matches the code.** Install line, every command and flag, the `.env` settings, and one copy-paste `iiq console` export command per tool that reads exports, all checked against the code from a clean clone. — done 2026-12-03: export syntax checked against the public console-command reference; every command run from a fresh clone and a fresh venv install
- [x] `small` **Responsible use.** A README section: read-only by design, run it only against IdentityIQ instances and exports you own or are authorized to review, use a read-only service account, keep exports off shared drives because they hold real identities, and the demo uses fictional data only. — done 2026-12-03
- [x] **Live demo at `https://ai-automation-tools.dev/iiq-toolkit/`.** An `actions/deploy-pages` workflow publishes `site/` from `main`, replacing `__BUILD_SHA__` with the commit SHA, showing the MVP tools on fictional data with the source bar and app-icon favicon, no network calls needing secrets, and the README hero's Live Demo badge pointing at it. — done 2026-12-03: PR #6 merged by the owner; the Pages run deployed, and the hub, the freshness page, the favicon and the fonts all answer 200 with the commit's SHA in the build stamp

## After public release

Nothing below blocks go-live.

## 🧩 Next slices

One port per run, in this order. The intake job appends new ideas at the end of this list.

- [ ] **Docs site.** Move the user docs onto `https://iiq-toolkit.ai-automation-tools.dev/docs/` (`iiq-toolkit-site` repo `docs/`), per the org docs-site playbook (`org-docs/Docs/Playbooks/docs-site.md`) and the `docs-site` skill's "Move a repo's docs onto its site": convert the user guides, give the homepage a Docs link and card, delete the repo's copies and point every link at the pages, and add the *Docs site* section with its page map to `AGENTS.md`. Done when `https://iiq-toolkit.ai-automation-tools.dev/docs/` answers 200 and lists every guide, `grep` finds no link to a deleted guide in either repo, and the PR body has its `Docs site:` line.
- [ ] **Cronsole template catalog** (Registry v1, per the org's Cronsole catalog playbook): the CLI tools a user would run unattended on a schedule against their own IdentityIQ (`iiqt orphans --source rest`, and any other tool that supports `--source rest`) published as templates, ids `iiq-toolkit-<job>`. A builder script `site/scripts/build-registry.mjs` modelled on edge-spectrum's: deterministic LF bytes with a sha256 index, one pack named `iiq-toolkit`, a `--check` mode, and a README link to each template's gallery page (`https://cronsole.ai-automation-tools.dev/#/t/<id>`). Served at `/registry/` on the homepage host (`iiq-toolkit.ai-automation-tools.dev`, the private `iiq-toolkit-site` repo: build the catalog here and mirror it into that repo at publish time, as cronsole's `publish-registry.yml` does) with `Access-Control-Allow-Origin: *`. CI runs the builder's `--check`, plus a daily *Registry drift* workflow copied from edge-spectrum (`.github/workflows/registry-drift.yml`, `scripts/check-registry-published.mjs`). The homepage gets a **Schedule it** section that reads `registry/index.json` live. Templates take credentials from the environment, never a flag. `🔒 Needs owner`: the deploy-key secret that lets this repo push to `iiq-toolkit-site`.
- [x] **Port `role-integrity`** (CLI tool, from `June_2026/iiq-role-profile-integrity-checker_2026-06-29`): `iiqt role-integrity` on the shared input layer, with a demo fixture that plants the problem, a test that catches it and stays quiet on a clean fixture, and its README row. Follow [the porting contract](porting.md). — done 2026-12-04: `iiqt role-integrity` on a Bundle and ManagedAttribute export (stale profile constraints by percentage, missing inherited roles); the original REST path is dropped as undocumented; the Filter shape of constraints is assumed, not verified
- [x] **Port `mover-residue`** (CLI tool, from `July_2026/iiq-mover-entitlement-residue-auditor_2026-07-27`): `iiqt mover-residue` on the shared input layer, with a demo fixture that plants the problem, a test that catches it and stays quiet on a clean fixture, and its README row. Follow [the porting contract](porting.md). — done 2026-12-05: `iiqt mover-residue` on Identity, IdentityEntitlement and ManagedAttribute exports (entitlements acquired before the transfer that new-department peers don't hold, by severity); the Access History database read is dropped, and the acquisition date, privileged flag and transfer-date attribute are assumed, not verified
- [x] **Port `stuck-tasks`** (CLI tool, from `August_2026/iiq-zombie-task-guard_2026-08-17`): `iiqt stuck-tasks` on the shared input layer, with a demo fixture that plants the problem, a test that catches it and stays quiet on a clean fixture, and its README row. Follow [the porting contract](porting.md). — done 2026-12-07: `iiqt stuck-tasks` on TaskResult, TaskDefinition and TaskSchedule exports or SCIM `TaskResults` (stuck past 3x the average run length, or 24h with no average; high when concurrency is off and the next launch is within 24h); SCIM has no definitions, so the REST path judges by age alone and ranks medium; the export attribute names are assumed, not verified
- [x] **Port `provisioning-recovery`** (browser tool, from `May_2026/iiq-provisioning-recovery-console_2026-05-11`): a page under `site/tools/provisioning-recovery/` linked from the demo hub, running on fictional data with the planted problem visible on load and able to open the user's own JSON export, plus its README row. Follow [the porting contract](porting.md). — done 2026-12-07: reads a console export of ProvisioningTransaction and Identity objects (XML, the documented route, instead of the JSON the item assumed); urgency (leaver, past SLA, failed, retrying, pending), a cause guessed from the failure message with a next step, totals, filters and a CSV download; the original's retry and abandon actions are dropped as writes, and its local vendor-file citations with them; the export attribute names are assumed, not verified
- [x] **Port `joiner-readiness`** (browser tool, from `June_2026/iiq-joiner-day1-readiness-tracker_2026-06-15`): a page under `site/tools/joiner-readiness/` linked from the demo hub, running on fictional data with the planted problem visible on load and able to open the user's own JSON export, plus its README row. Follow [the porting contract](porting.md). — done 2026-12-07: reads a console export of Identity, Bundle, ProvisioningTransaction and WorkItem objects (XML instead of the JSON the item assumed; the original's REST endpoints aren't documented); expected applications come from assigned roles and the roles they require or inherit; each joiner in the window is Ready, Partial, Failed or Not started (no account, transaction or work item: the joiner event likely never fired), at risk inside 24 hours, with filters and a CSV download; the start-date attribute is a field on the page; the export shapes are assumed, not verified
- [x] **Port `sod-exceptions`** (browser tool, from `July_2026/iiq-sod-exception-tracker_2026-07-13`): a page under `site/tools/sod-exceptions/` linked from the demo hub, running on fictional data with the planted problem visible on load and able to open the user's own JSON export, plus its README row. Follow [the porting contract](porting.md). — done 2026-12-07: reads a console export of PolicyViolation objects (XML instead of the JSON the item assumed; the original read the violation table and a REST endpoint that only returns the caller's own violations); flags lapsed, expiring (14 days by default) and no-end-date exceptions and open or delegated violations by age, with owner, conflict, comment, a next step, filters and a CSV download; compensating controls are dropped (IdentityIQ has no field for them); the attribute names, including the exception end date, are assumed, not verified
- [x] **Port `workflow-case-xray`** (browser tool, from `August_2026/iiq-workflow-case-xray_2026-08-03`): a page under `site/tools/workflow-case-xray/` linked from the demo hub, running on fictional data with the planted problem visible on load and able to open the user's own JSON export, plus its README row. Follow [the porting contract](porting.md). — done 2026-12-07: reads a console export of WorkflowCase and WorkItem objects (the console export the idea's own sources name, instead of JSON); flags failed, stalled (no open work item, quiet past 8 hours by default), approval overdue (72 hours), waiting on a person, running and complete, each with its steps (passed, current, not reached), open work items, errors and variables, filters and a CSV download; per-step timings are dropped because the case doesn't keep them, and the illustrative-XML view with them; the case and work-item shapes are assumed, not verified
- [ ] **Port `request-status`** (browser tool, from `August_2026/iiq-request-status-decoder_2026-08-31`): a page under `site/tools/request-status/` linked from the demo hub, running on fictional data with the planted problem visible on load and able to open the user's own export, plus its README row. Follow [the porting contract](porting.md).
- [ ] **Port `role-overlap`** (browser tool, from `September_2026/iiq-role-mining-overlap-triage_2026-09-05`): a page under `site/tools/role-overlap/` linked from the demo hub, running on fictional data with the planted problem visible on load and able to open the user's own export, plus its README row. Follow [the porting contract](porting.md).
- [ ] **Port `rule-graph`** (browser tool, from `October_2026/iiq-rule-reference-graph_2026-10-05`): a page under `site/tools/rule-graph/` linked from the demo hub, running on fictional data with the planted problem visible on load and able to open the user's own export, plus its README row. Follow [the porting contract](porting.md).
- [ ] **Port `cert-velocity`** (report, from `May_2026/cert-decision-velocity-report_2026-05-10`): `iiqt report cert-velocity` renders the Markdown report from a JSON export or the demo fixture, with a test against the planted sample and its README row. Follow [the porting contract](porting.md).
- [ ] **Port `privileged-spread`** (report, from `May_2026/iiq-privileged-entitlement-spread-report_2026-05-18`): `iiqt report privileged-spread` renders the Markdown report from a JSON export or the demo fixture, with a test against the planted sample and its README row. Follow [the porting contract](porting.md).
- [ ] **Port `workflow-health`** (report, from `June_2026/iiq-workflow-health-report_2026-06-22`): `iiqt report workflow-health` renders the Markdown report from a JSON export or the demo fixture, with a test against the planted sample and its README row. Follow [the porting contract](porting.md).
- [ ] **Port `cert-coverage`** (report, from `July_2026/iiq-app-cert-coverage-ledger_2026-07-20`): `iiqt report cert-coverage` renders the Markdown report from a JSON export or the demo fixture, with a test against the planted sample and its README row. Follow [the porting contract](porting.md).
- [ ] **Port `connector-changes`** (report, from `August_2026/iiq-connector-config-change-ledger_2026-08-11`): `iiqt report connector-changes` renders the Markdown report from a JSON export or the demo fixture, with a test against the planted sample and its README row. Follow [the porting contract](porting.md).
- [ ] `small` **Port `cmdb-access-bridge`** (integration design, from `May_2026/iiq-cmdb-access-bridge_2026-05-11`): `docs/integrations/cmdb-access-bridge.md` with the sequence and sample request and response, in your own words with links to public docs, linked from the docs hub and its README row. Follow [the porting contract](porting.md).
- [ ] `small` **Port `leaver-sla-pagerduty`** (integration design, from `June_2026/iiq-leaver-sla-pagerduty_2026-06-06`): `docs/integrations/leaver-sla-pagerduty.md` with the sequence and sample request and response, in your own words with links to public docs, linked from the docs hub and its README row. Follow [the porting contract](porting.md).
- [ ] `small` **Port `cert-grc-evidence-bridge`** (integration design, from `July_2026/iiq-cert-grc-evidence-bridge_2026-07-06`): `docs/integrations/cert-grc-evidence-bridge.md` with the sequence and sample request and response, in your own words with links to public docs, linked from the docs hub and its README row. Follow [the porting contract](porting.md).
- [ ] `small` **Port `cyberark-safe-access-bridge`** (integration design, from `August_2026/iiq-cyberark-safe-access-bridge_2026-08-01`): `docs/integrations/cyberark-safe-access-bridge.md` with the sequence and sample request and response, in your own words with links to public docs, linked from the docs hub and its README row. Follow [the porting contract](porting.md).
- [ ] `small` **Port `provisioning-pending-sentinel`** (integration design, from `August_2026/iiq-provisioning-pending-sentinel_2026-08-24`): `docs/integrations/provisioning-pending-sentinel.md` with the sequence and sample request and response, in your own words with links to public docs, linked from the docs hub and its README row. Follow [the porting contract](porting.md).
- [ ] **Decide on `agent-trifecta-breaker`** (from `December_2026/agent-trifecta-breaker_2026-12-05`, vendor-neutral with IdentityIQ as one adapter among several): port only its IdentityIQ part here, or leave it to its own repo? Set its ledger row to `queued` or `skipped` and replace this item with a Port item if it's queued. 🔒 Needs owner

### 📣 Publish and promote

- [x] `small` `CONTRIBUTING.md` saying how to run the tests, add a tool with its fixtures, and follow the porting contract. — done 2026-12-07: setup and the three checks, the six steps of adding a tool (module, demo, tests, guide, hub card, changelog), the porting contract and the vendor rules
- [ ] Tag v0.1 and publish to PyPI as `iiq-toolkit` (name checked free first). 🔒 Needs owner
- [ ] Launch post built on the demo, sent where IdentityIQ practitioners read (the vendor's developer community forum, IAM groups). 🔒 Needs owner
- [ ] 90 days after the repo goes public, run the build plan's stop test. 🔒 Needs owner

### 🔭 Later

- [ ] A `iiqt doctor` command that runs every CLI tool against one source and prints one summary, if users ask for it in issues.

---

<p align="center">
  <a href="README.md">← Docs home</a> ·
  <a href="CHANGELOG.md">Changelog →</a>
</p>
