<h1 align="center">🧰 Tool Guides</h1>

<p align="center">
  <em>One page per tool: what it flags, the export it needs, its options and what it can't see.</em>
</p>

<p align="center">
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="../README.md"><img src="https://img.shields.io/badge/↩-docs_home-6B7280?style=for-the-badge" alt="Back to docs"></a>
</p>

---

## Guides

| Tool | Kind | Reads | Guide |
|:---|:---|:---|:---|
| `iiqt catalog-lint` | CLI | Console export | [catalog-lint.md](catalog-lint.md) |
| `iiqt orphans` | CLI | Console export, SCIM 2.0 | [orphans.md](orphans.md) |
| `iiqt role-integrity` | CLI | Console export | [role-integrity.md](role-integrity.md) |
| `iiqt mover-residue` | CLI | Console export | [mover-residue.md](mover-residue.md) |
| `iiqt stuck-tasks` | CLI | Console export, SCIM 2.0 | [stuck-tasks.md](stuck-tasks.md) |
| Aggregation freshness | Browser | Saved SCIM task results | [aggregation-freshness.md](aggregation-freshness.md) |
| Provisioning recovery | Browser | Console export | [provisioning-recovery.md](provisioning-recovery.md) |
| Joiner readiness | Browser | Console export | [joiner-readiness.md](joiner-readiness.md) |
| SoD exceptions | Browser | Console export | [sod-exceptions.md](sod-exceptions.md) |
| Workflow case x-ray | Browser | Console export | [workflow-case-xray.md](workflow-case-xray.md) |

## Shared flags

Every CLI tool reads from one of three sources and prints a report:

| Flag | What it does |
|:---|:---|
| `--source demo` | The default: a fictional estate with the tool's problems planted |
| `--source xml --input FILE` | Read `iiq console` exports; repeat `--input` for several files |
| `--source rest` | Read IdentityIQ's SCIM 2.0 API with GET calls only (tools that support it) |
| `--json`, `--csv` | Print the findings as JSON or CSV instead of text |
| `--fail-on low\|medium\|high\|never` | Exit 1 when a finding is at least this severe (default `high`); bad input exits 2 |

## Settings for `--source rest`

Put them in a `.env` file in the directory you run from ([`.env.example`](../../.env.example)
lists them); a real environment variable wins over the file.

| Setting | Meaning |
|:---|:---|
| `IIQ_BASE_URL` | Your IdentityIQ URL, e.g. `https://iiq.example.com/identityiq` |
| `IIQ_TOKEN` | A bearer token, or instead: |
| `IIQ_USERNAME`, `IIQ_PASSWORD` | A read-only service account |
| `IIQ_VERIFY_TLS` | `false` turns off certificate checks: a lab instance only |

## Adding a guide

A new tool gets a page here in the same PR, with the same sections, and a row in this table and
in the root README's tool table. See [the porting contract](../porting.md).

---

<p align="center">
  <a href="../README.md">← Docs home</a> ·
  <a href="../../README.md">Repo home</a>
</p>
