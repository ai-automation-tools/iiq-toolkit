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
  <a href="https://ai-automation-tools.dev/iiq-toolkit/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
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
> **Early days.** Five tools work so far: `iiqt catalog-lint`, `iiqt orphans`, `iiqt role-integrity`, `iiqt mover-residue` and the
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
| `iiqt role-integrity` | CLI | Roles whose profile constraints name entitlements that no longer exist, and roles that inherit a role that is gone | Ready. Reads a console export; the Filter shape of profile constraints is assumed, not verified |
| `iiqt mover-residue` | CLI | Access a mover kept from their old job that their new department's peers don't hold | Ready. Reads a console export; the original's Access History database read is dropped. The IdentityEntitlement `created` date, the ManagedAttribute `privileged` flag and a transfer-date attribute you populate are assumed, not verified |
| `iiqt stuck-tasks` | CLI | Task results stuck in Pending that block the next scheduled run | Planned |
| …and 17 more | | Browser tools, reports and integration designs | See the [roadmap](docs/ROADMAP.md) |

## 🚀 Getting started

Python 3.10 or later. No dependencies.

```bash
git clone https://github.com/ai-automation-tools/iiq-toolkit.git
cd iiq-toolkit
python -m iiq_toolkit catalog-lint        # runs on built-in fictional data
```

Run from the clone with `python -m iiq_toolkit`, or `python -m pip install .` once to get an
`iiqt` command. Both take the same arguments; `iiqt --help` lists the tools.

## 🧭 Usage

Every CLI tool reads from one of three sources and prints a report:

| Flag | What it does |
|:---|:---|
| `--source demo` | The default: a fictional estate with the tool's problems planted |
| `--source xml --input FILE` | Read `iiq console` exports; repeat `--input` for several files |
| `--source rest` | Read IdentityIQ's SCIM 2.0 API with GET calls only (tools that support it) |
| `--json`, `--csv` | Print the findings as JSON or CSV instead of text |
| `--fail-on low\|medium\|high\|never` | Exit 1 when a finding is at least this severe (default `high`); bad input exits 2 |

### `iiqt catalog-lint`

Requestable entitlements and enabled roles that requesters can't understand or approvals can't
reach. Export the catalog with the objects it needs to judge owners and holders, from `iiq
console` on an IdentityIQ server:

```text
> export -clean catalog.xml ManagedAttribute Bundle Identity IdentityEntitlement
```

```bash
iiqt catalog-lint --source xml --input catalog.xml
```

`--skip-rule RULE` turns a rule off (repeatable), `--min-description N` sets the shortest
acceptable description (25), and `--privileged-words LIST` sets the comma-separated words that
make an entry look privileged. Without `Identity` objects the inactive-owner rule is skipped;
without `IdentityEntitlement` objects the unused rule is; the report says so.

### `iiqt orphans`

Active accounts on leavers, and accounts never correlated to an identity:

```text
> export -clean identities.xml Identity Link
```

```bash
iiqt orphans --source xml --input identities.xml --ignore '^svc-'
iiqt orphans --source rest --termination-attribute terminationDate
```

`--ignore REGEX` skips accounts whose native identity matches, such as service accounts
(repeatable). `--termination-attribute NAME` treats an identity as a leaver once the date in
that attribute has passed, judged against `--as-of YYYY-MM-DD` (default today). SCIM doesn't
say whether an account was correlated, so uncorrelated accounts need `--source xml`.

### `iiqt role-integrity`

Roles whose profiles ask for entitlements that no longer exist, and roles that inherit a role
missing from the export:

```text
> export -clean roles.xml Bundle ManagedAttribute
```

```bash
iiqt role-integrity --source xml --input roles.xml --role-type it
```

`--role-type TYPE` limits the check to one role type (repeatable). A role is high when over
half of its judged constraints are stale, medium from 10% to 50%, low below that. Only
attributes the export's catalog covers are judged; the report lists the rest.

### `iiqt mover-residue`

Entitlements a recent mover acquired before the transfer that few peers in the new department hold:

```text
> export -clean movers.xml Identity IdentityEntitlement ManagedAttribute
```

```bash
iiqt mover-residue --source xml --input movers.xml --transfer-attribute departmentChangeDate
```

IdentityIQ doesn't keep a department-change date by default: `--transfer-attribute NAME` names an
identity attribute you populate with one. `--lookback-days` (90), `--min-support` (0.6), `--min-peers` (2),
`--department-attribute` and `--as-of` tune it. Privileged and over 30 days is high; privileged or over
60 days is medium. It prints a list for review and revokes nothing.
### Aggregation freshness (browser)

Open it in the [live demo](https://ai-automation-tools.dev/iiq-toolkit/tools/aggregation-freshness/)
(or `site/tools/aggregation-freshness/index.html` locally) and open a saved SCIM task-results response with **Open your task results**:

```bash
curl -s -H "Authorization: Bearer $IIQ_TOKEN" "$IIQ_BASE_URL/scim/v2/TaskResults?count=1000" > task-results.json
```

### Settings for `--source rest`

Put them in a `.env` file in the directory you run from ([`.env.example`](.env.example) lists
them); a real environment variable wins over the file.

| Setting | Meaning |
|:---|:---|
| `IIQ_BASE_URL` | Your IdentityIQ URL, e.g. `https://iiq.example.com/identityiq` |
| `IIQ_TOKEN` | A bearer token, or instead: |
| `IIQ_USERNAME`, `IIQ_PASSWORD` | A read-only service account |
| `IIQ_VERIFY_TLS` | `false` turns off certificate checks: a lab instance only |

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
