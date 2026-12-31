<a id="readme-top"></a>

<h1 align="center">🔑 IIQ Toolkit</h1>

<p align="center">
  <em>Read-only audit and troubleshooting tools for SailPoint IdentityIQ:<br>the checks admins keep scripting by hand, in one CLI and one browser demo.</em>
</p>

<p align="center">
  <a href="https://iiq-toolkit.ai-automation-tools.dev/docs/"><strong>Tool guides »</strong></a>
</p>

<p align="center">
  <a href="https://iiq-toolkit.ai-automation-tools.dev/">Homepage</a>
  ·
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/">Live demo</a>
  ·
  <a href="docs/README.md">Docs</a>
  ·
  <a href="docs/ROADMAP.md">Roadmap</a>
  ·
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/issues">Issues</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-incubating-F59E0B?style=for-the-badge" alt="Status: incubating">
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="docs/ROADMAP.md"><img src="https://img.shields.io/badge/plan-ROADMAP-8B5CF6?style=for-the-badge" alt="Roadmap"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea44f?style=for-the-badge" alt="License: MIT"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/dependencies-none-6B7280?style=flat-square" alt="Dependencies: none">
  <img src="https://img.shields.io/badge/writes_to_IdentityIQ-zero-6B7280?style=flat-square" alt="Writes to IdentityIQ: zero">
</p>

---

## 🎯 What it's for

IdentityIQ records almost everything an auditor asks about, but its UI answers one object at a
time. So admins write throwaway scripts: which leavers still have live accounts, which
requestable entitlements have no owner, which task has said "Pending" since Tuesday, which roles
point at entitlements that are gone. IIQ Toolkit is those scripts, written once, tested, and shared.

Every tool is **read-only**. It reads an export you made, or calls IdentityIQ's documented read
endpoints, and it reports. Where a fix is obvious it prints a draft for you to review and apply
yourself. Nothing is ever written back.

## 🧰 The tools

Each comes with a fictional demo that plants the problem it catches; the guide
has the export command, every option, and what the tool can't see.

| Tool | Catches | Reads | Links |
|:---|:---|:---|:---|
| `iiqt catalog-lint` | Requestable entitlements and roles with no description, cryptic names, missing or inactive owners, unclassified privileged entries, duplicates, entries nobody holds | Console export | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/catalog-lint.html) · [Source](iiq_toolkit/tools/catalog_lint.py) · [Demo output](https://iiq-toolkit-demo.ai-automation-tools.dev/#tools) |
| `iiqt orphans` | Active accounts on leavers, and accounts never correlated to an identity | Console export, SCIM 2.0 | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/orphans.html) · [Source](iiq_toolkit/tools/orphans.py) · [Demo output](https://iiq-toolkit-demo.ai-automation-tools.dev/#tools) |
| `iiqt role-integrity` | Roles whose profiles name entitlements that no longer exist, or inherit a role that is gone | Console export | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/role-integrity.html) · [Source](iiq_toolkit/tools/role_integrity.py) · [Demo output](https://iiq-toolkit-demo.ai-automation-tools.dev/#tools) |
| `iiqt mover-residue` | Access a mover kept from their old job that their new department's peers don't hold | Console export | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/mover-residue.html) · [Source](iiq_toolkit/tools/mover_residue.py) · [Demo output](https://iiq-toolkit-demo.ai-automation-tools.dev/#tools) |
| `iiqt stuck-tasks` | Task results stuck in Pending that will cancel (or duplicate) the next scheduled run | Console export, SCIM 2.0 | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/stuck-tasks.html) · [Source](iiq_toolkit/tools/stuck_tasks.py) · [Demo output](https://iiq-toolkit-demo.ai-automation-tools.dev/#tools) |
| `iiqt cluster-map` | Services pinned to one server or running nowhere because their hosts stopped heartbeating, with the service-to-server map | Console export | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/cluster-map.html) · [Source](iiq_toolkit/tools/cluster_map.py) · [Demo output](https://iiq-toolkit-demo.ai-automation-tools.dev/#tools) |
| `iiqt retention` | Pruning settings left at zero or unset, so that history is never removed | Console export | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/retention.html) · [Source](iiq_toolkit/tools/retention.py) · [Demo output](https://iiq-toolkit-demo.ai-automation-tools.dev/#tools) |
| `iiqt partitioning` | Long aggregations and identity refreshes running unpartitioned on one server | Console export | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/partitioning.html) · [Source](iiq_toolkit/tools/partitioning.py) · [Demo output](https://iiq-toolkit-demo.ai-automation-tools.dev/#tools) |
| `iiqt owners` | Applications, roles, workgroups and policies owned by nobody or by a leaver, and managers who left | Console export | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/owners.html) · [Source](iiq_toolkit/tools/owners.py) · [Demo output](https://iiq-toolkit-demo.ai-automation-tools.dev/#tools) |
| Aggregation freshness | Applications whose aggregation is stale, failing or finishing with warnings | Saved SCIM task results, in the browser | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/aggregation-freshness.html) · [Source](site/tools/aggregation-freshness/index.html) · [Open it](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/aggregation-freshness/) |
| Provisioning recovery | Failed, retrying and stuck provisioning grouped by cause, with leavers whose access may still be live first | Console export, in the browser | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/provisioning-recovery.html) · [Source](site/tools/provisioning-recovery/index.html) · [Open it](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/provisioning-recovery/) |
| Joiner readiness | Joiners starting this week who lack an account their roles call for, with the failure, work item or missing joiner event behind each gap | Console export, in the browser | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/joiner-readiness.html) · [Source](site/tools/joiner-readiness/index.html) · [Open it](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/joiner-readiness/) |
| SoD exceptions | Allowed policy exceptions that lapsed, expire soon or have no end date, and violations left open for months | Console export, in the browser | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/sod-exceptions.html) · [Source](site/tools/sod-exceptions/index.html) · [Open it](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/sod-exceptions/) |
| Workflow case x-ray | Workflow cases stalled with nobody to wait on, approvals overdue, and cases that ended in an error, each laid out by its steps | Console export, in the browser | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/workflow-case-xray.html) · [Source](site/tools/workflow-case-xray/index.html) · [Open it](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/workflow-case-xray/) |
| Request status decoder | Access requests decoded into done, in progress, false failure (verification timed out but the access is on the account) or needs escalation | Console export, in the browser | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/request-status.html) · [Source](site/tools/request-status/index.html) · [Open it](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/request-status/) |
| Role overlap | Mined role candidates checked against the roles you already have: duplicate, extend, create or too small to matter, with the entitlement difference | Console export and a candidate CSV, in the browser | [Guide](https://iiq-toolkit.ai-automation-tools.dev/docs/role-overlap.html) · [Source](site/tools/role-overlap/index.html) · [Open it](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/role-overlap/) |

**Next up:** `rule-graph` and five reports, one at a time. The [roadmap](docs/ROADMAP.md) has the
order.

## 🔌 Integration designs

Reference designs, not shipped code, for passing what IdentityIQ knows to other tools without
writing to IdentityIQ. Each says what it assumes and hasn't verified.

| Design | What it does |
|:---|:---|
| [CMDB access bridge](docs/integrations/cmdb-access-bridge.md) | Puts who has access on each ServiceNow configuration item |
| [Leaver SLA to PagerDuty](docs/integrations/leaver-sla-pagerduty.md) | Pages when a leaver's account is still active past the deadline |
| [Certification evidence to GRC](docs/integrations/cert-grc-evidence-bridge.md) | Files a finished campaign and its decisions as evidence |
| [CyberArk Safe access](docs/integrations/cyberark-safe-access-bridge.md) | Lists the people behind each Safe, groups expanded |
| [Stuck provisioning to Slack](docs/integrations/provisioning-pending-sentinel.md) | Reports pending and failed provisioning to a channel |

## 🚀 Getting started

Python 3.11 or later. No dependencies.

```bash
git clone https://github.com/ai-automation-tools/iiq-toolkit.git
cd iiq-toolkit
python -m iiq_toolkit catalog-lint        # runs on built-in fictional data
```

Run from the clone with `python -m iiq_toolkit`, or `python -m pip install .` once to get an
`iiqt` command. Both take the same arguments; `iiqt --help` lists the tools.

To run a tool on your own data, export what it needs with `iiq console` and point it at the file:

```bash
iiqt orphans --source xml --input identities.xml
iiqt orphans --source rest                # SCIM 2.0, GET only; settings in .env
```

Every CLI tool takes `--source demo|xml|rest`, `--json` or `--csv`, and `--fail-on` for its exit
code: see [shared flags](https://iiq-toolkit.ai-automation-tools.dev/docs/shared-options.html#flags) and the
[`--source rest` settings](https://iiq-toolkit.ai-automation-tools.dev/docs/shared-options.html#settings-for---source-rest).

## 🗂️ Where things live

| Path | What's there |
|:---|:---|
| [`iiq_toolkit/tools/`](iiq_toolkit/tools/) | One module per CLI tool |
| [`iiq_toolkit/sources/`](iiq_toolkit/sources/) | The shared input layer: demo, console-export and read-only SCIM sources |
| [`iiq_toolkit/demo/`](iiq_toolkit/demo/) | The fictional exports each demo runs on |
| [`site/`](site/) | The live demo: the hub and the browser tools under [`site/tools/`](site/tools/) |
| [`tools.json`](tools.json) | Every tool, one entry each: the homepage draws its tool cards from it |
| [`tests/`](tests/) | One test file per tool, fixtures in [`tests/fixtures/`](tests/fixtures/) |
| [`docs/`](docs/README.md) | Tool guides, roadmap, changelog, porting contract, spec |

Want to add a tool? [CONTRIBUTING.md](CONTRIBUTING.md) has the steps.

## 🛡️ Responsible use

- **Read-only by design.** The API client can only send GET, and a test proves it. Nothing is
  written to IdentityIQ; a suggested fix prints as a draft for a person to review and apply.
- **Only where you're authorized.** Run it against IdentityIQ instances and exports you own or
  have permission to review.
- **Least privilege.** Use a dedicated read-only service account for `--source rest`, and keep
  its credentials in `.env` or the environment, never on the command line.
- **Exports hold real identities.** Keep them off shared drives and out of tickets and chat,
  and delete them when the review is done. The same goes for `--json` and `--csv` output.
- **The demo is fictional.** Every name, account and group in it is made up.

## 🔗 Related projects

**From the same org:** [NHI Toolkit](https://github.com/ai-automation-tools/nhi-toolkit) covers
the non-human side: a read-only hub that syncs service accounts, keys and agent identities from
SailPoint Identity Security Cloud and other sources, with analyzers on top. IIQ Toolkit audits
IdentityIQ itself; use NHI Toolkit for the machine identities your governance platform doesn't
classify or own.

These run *inside* IdentityIQ as plugins or libraries; IIQ Toolkit runs outside it. If you'd
rather install something in the product, start here
([how we compared them](docs/reports/2026-12-prior-art-check.md)):

- [Account Correlation Assistant](https://github.com/sailpoint-oss/colab-IIQ-account-correlation-assistant-plugin): reviews and correlates uncorrelated accounts.
- [Roles with deleted entitlements](https://github.com/sailpoint-oss/colab-iiq-roles-with-deleted-entitlements): roles pointing at entitlements that are gone.
- [CoLab reports](https://github.com/sailpoint-oss/colab-reports): community report definitions.
- [IIQ Common](https://github.com/instrumental-id/iiq-common-public): a Java utility library for rules and plugins.

## 🤝 Not affiliated with SailPoint

IIQ Toolkit is an independent open-source project, not affiliated with, endorsed by or
sponsored by SailPoint Technologies. SailPoint and IdentityIQ are its trademarks. The repo
contains no SailPoint software or documentation; the tools work only through interfaces
IdentityIQ documents for its customers. See [NOTICE.md](NOTICE.md).

## 📄 License

MIT. See [LICENSE](LICENSE).

<p align="center">
  <a href="https://iiq-toolkit.ai-automation-tools.dev/docs/">Docs</a> · <a href="docs/CHANGELOG.md">Changelog</a> · <a href="LICENSE">License</a>
</p>

<p align="right">(<a href="#readme-top">back to top</a>)</p>
