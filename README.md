<a id="readme-top"></a>

<h1 align="center">🔑 IIQ Toolkit</h1>

<p align="center">
  <em>Read-only audit and troubleshooting tools for SailPoint IdentityIQ:<br>the checks admins keep scripting by hand, in one CLI and one browser demo.</em>
</p>

<p align="center">
  <a href="docs/README.md"><strong>Explore the docs »</strong></a>
</p>

<p align="center">
  <a href="docs/ROADMAP.md">Roadmap</a>
  ·
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/issues">Report Bug</a>
  ·
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/issues">Request Feature</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-incubating-F59E0B?style=for-the-badge" alt="Status: incubating">
  <a href="docs/ROADMAP.md"><img src="https://img.shields.io/badge/plan-ROADMAP-8B5CF6?style=for-the-badge" alt="Roadmap"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea44f?style=for-the-badge" alt="License: MIT"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-none-6B7280?style=flat-square" alt="Dependencies: none">
  <img src="https://img.shields.io/badge/writes_to_IdentityIQ-zero-6B7280?style=flat-square" alt="Writes to IdentityIQ: zero">
</p>

---

> [!WARNING]
> **Early days.** Three tools work so far: `iiqt catalog-lint`, `iiqt orphans` and the
> aggregation-freshness page in the demo (`site/`). The rest arrive one roadmap item at a time. The [roadmap](docs/ROADMAP.md) says what's next.

## 🎯 What it's for

IdentityIQ records almost everything an auditor asks about, but its UI answers one object at a
time. So admins write throwaway scripts: which leavers still have live accounts, which
requestable entitlements have no owner, which task has said "Pending" since Tuesday, which roles
a rule change will touch. IIQ Toolkit is those scripts, written once, tested, and shared.

Every tool is **read-only**. It reads an export you made, or calls IdentityIQ's documented
read endpoints, and it reports. Where a fix is obvious it prints a draft for you to review and
apply yourself. Nothing is ever written back.

## 🧰 The tools

In roadmap order. Each one comes with a demo fixture that plants the problem it catches.

| Tool | Kind | Catches | Status |
|:---|:---|:---|:---|
| `iiqt catalog-lint` | CLI | Requestable entitlements and roles with no description, cryptic names, missing or inactive owners, privileged entries with no classification, duplicate names, entries nobody holds | Ready. Reads a console export; the IdentityEntitlement shape used for holder counts is assumed, not verified |
| `iiqt orphans` | CLI | Accounts still active on leavers (inactive, or past a termination date you name), and accounts that never correlated to an identity | Ready. Reads a console export or SCIM 2.0; SCIM can't show correlation. The export shape of Links is assumed, not verified |
| Aggregation freshness | Browser | Applications whose aggregation is stale, failing or finishing with warnings | Ready, in `site/tools/aggregation-freshness/`. Opens a saved `/scim/v2/TaskResults` response; reading the application from the `applications` attribute is assumed, not verified |
| `iiqt role-integrity` | CLI | Roles whose profiles, inheritance or entitlements no longer line up | Planned |
| `iiqt mover-residue` | CLI | Access a mover kept from their old job | Planned |
| `iiqt stuck-tasks` | CLI | Task results stuck in Pending that block the next scheduled run | Planned |
| …and 17 more | | Browser tools, reports and integration designs | See the [roadmap](docs/ROADMAP.md) |

## 🚀 Getting started

```bash
git clone https://github.com/ai-automation-tools/iiq-toolkit.git
cd iiq-toolkit
python -m iiq_toolkit catalog-lint            # runs on built-in fictional data
```

Every tool runs on fictional demo data until you point it at your own export:

```bash
python -m iiq_toolkit catalog-lint --source xml --input catalog.xml
python -m iiq_toolkit orphans --source rest --ignore '^svc-'   # SCIM 2.0, settings in .env
```

Make the export with `iiq console`, one class at a time (`export -clean ma.xml ManagedAttribute`,
then `Bundle`, `Identity`, and optionally `IdentityEntitlement`), and pass each file with its
own `--input`. Every tool takes `--json` or `--csv` for machine output and `--fail-on
low|medium|high|never` to set when it exits 1 (default `high`); bad input exits 2.

No dependencies to install. Settings, when a tool needs them, go in a `.env` file at the repo
root; [`.env.example`](.env.example) lists each one.

## 🔗 Related projects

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

<p align="right">(<a href="#readme-top">back to top</a>)</p>
