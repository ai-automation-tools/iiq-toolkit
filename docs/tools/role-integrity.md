<h1 align="center">🧩 iiqt role-integrity</h1>

<p align="center">
  <em>Roles whose profiles ask for entitlements that no longer exist, and roles that inherit a role that is gone.</em>
</p>

<p align="center">
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/blob/main/iiq_toolkit/tools/role_integrity.py"><img src="https://img.shields.io/badge/source-code-3776AB?style=for-the-badge" alt="Source"></a>
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-all_tools-6B7280?style=for-the-badge" alt="All tools"></a>
</p>

---

## What it flags

| Rule | Severity | Means |
|:---|:---|:---|
| `stale-profile` | high over 50% stale, medium 10–50%, low below | Profile constraints name entitlement values missing from the catalog |
| `missing-inherited-role` | medium | Inherits a role that isn't in the export |

## Run it

```bash
python -m iiq_toolkit role-integrity      # demo: fictional roles with stale constraints
```

```text
> export -clean roles.xml Bundle ManagedAttribute
```

```bash
iiqt role-integrity --source xml --input roles.xml --role-type it
```

## Options

| Flag | Default | Does |
|:---|:---|:---|
| `--role-type TYPE` | every role | Only checks roles of this type; repeatable |

Plus the [shared flags](README.md#shared-flags).

## What it can't see

- Only attributes the export's catalog covers are judged: an application or attribute with no
  ManagedAttribute objects is skipped and listed in the report. Export every ManagedAttribute.
- It checks that what a role references exists, not that the role is right.
- **Assumed, not verified:** the Filter shape of profile constraints.

---

<p align="center">
  <a href="README.md">← All tools</a> ·
  <a href="../../README.md">Repo home</a>
</p>
