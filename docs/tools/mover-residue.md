<h1 align="center">🚚 iiqt mover-residue</h1>

<p align="center">
  <em>Access a mover kept from their old job that their new department's peers don't hold.</em>
</p>

<p align="center">
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/blob/main/iiq_toolkit/tools/mover_residue.py"><img src="https://img.shields.io/badge/source-code-3776AB?style=for-the-badge" alt="Source"></a>
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-all_tools-6B7280?style=for-the-badge" alt="All tools"></a>
</p>

---

## What it flags

An entitlement a recent mover acquired **before** the transfer that fewer than `--min-support`
of the new department's peers hold.

| Severity | When |
|:---|:---|
| high | Privileged, and held over 30 days past the transfer |
| medium | Privileged, or held over 60 days |
| low | Everything else |

It prints a list for the new manager's review and revokes nothing.

## Run it

```bash
python -m iiq_toolkit mover-residue       # demo: two fictional movers with leftover access
```

```text
> export -clean movers.xml Identity IdentityEntitlement ManagedAttribute
```

```bash
iiqt mover-residue --source xml --input movers.xml --transfer-attribute departmentChangeDate
```

## Options

| Flag | Default | Does |
|:---|:---|:---|
| `--transfer-attribute NAME` | `departmentChangeDate` | Identity attribute holding the last transfer date |
| `--department-attribute NAME` | `department` | Identity attribute naming the department |
| `--lookback-days N` | 90 | Only transfers this recent |
| `--min-support FRACTION` | 0.6 | Held by at least this share of peers counts as typical, not residue |
| `--min-peers N` | 2 | Skips a mover whose new department has fewer peers |
| `--as-of YYYY-MM-DD` | today | The date to judge against |

Plus the [shared flags](README.md#shared-flags).

## What it can't see

- IdentityIQ doesn't keep a department-change date by default: populate an identity attribute
  with one and name it in `--transfer-attribute`.
- An entitlement with no acquisition date can't be placed before or after the transfer; it is
  skipped and counted.
- The original idea read the Access History database. That isn't a documented interface, so
  this port works from each entitlement's acquisition date instead.
- **Assumed, not verified:** the IdentityEntitlement `created` date and the ManagedAttribute
  `privileged` flag.

---

<p align="center">
  <a href="README.md">← All tools</a> ·
  <a href="../../README.md">Repo home</a>
</p>
