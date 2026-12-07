<h1 align="center">🏷️ iiqt catalog-lint</h1>

<p align="center">
  <em>Requestable entitlements and roles a requester can't understand or an approval can't reach.</em>
</p>

<p align="center">
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/blob/main/iiq_toolkit/tools/catalog_lint.py"><img src="https://img.shields.io/badge/source-code-3776AB?style=for-the-badge" alt="Source"></a>
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-all_tools-6B7280?style=for-the-badge" alt="All tools"></a>
</p>

---

## What it flags

| Rule | Severity | Means |
|:---|:---|:---|
| `missing-description` | high | Requesters see no description |
| `cryptic-name` | high | The display name is a raw DN or GUID |
| `missing-owner` | high | No owner, so approvals fall back or stall |
| `inactive-owner` | high | The owner is inactive, so approvals route to a leaver |
| `unclassified-privileged` | medium | Looks privileged but has no classification |
| `duplicate-name` | medium | Shares its display name with another entry |
| `unused` | medium | Nobody holds it |
| `short-description` | low | Shorter than `--min-description` or repeats the name |

## Run it

```bash
python -m iiq_toolkit catalog-lint        # demo: a fictional catalog with every rule planted
```

Export the catalog with the objects it needs to judge owners and holders, from `iiq console` on
an IdentityIQ server:

```text
> export -clean catalog.xml ManagedAttribute Bundle Identity IdentityEntitlement
```

```bash
iiqt catalog-lint --source xml --input catalog.xml
```

## Options

| Flag | Default | Does |
|:---|:---|:---|
| `--skip-rule RULE` | none | Turns a rule off; repeatable |
| `--min-description N` | 25 | Shortest acceptable description |
| `--privileged-words LIST` | built in | Comma-separated words that make an entry look privileged |

Plus the [shared flags](README.md#shared-flags).

## What it can't see

- Which role types your deployment makes requestable: the export doesn't say, so every
  enabled role is checked.
- Without `Identity` objects the `inactive-owner` rule is skipped; without
  `IdentityEntitlement` objects `unused` is. The report says so.
- **Assumed, not verified:** the IdentityEntitlement shape used for holder counts.

---

<p align="center">
  <a href="README.md">← All tools</a> ·
  <a href="../../README.md">Repo home</a>
</p>
