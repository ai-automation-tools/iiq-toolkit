<h1 align="center">👻 iiqt orphans</h1>

<p align="center">
  <em>Accounts still active on leavers, and accounts that never correlated to an identity.</em>
</p>

<p align="center">
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/blob/main/iiq_toolkit/tools/orphans.py"><img src="https://img.shields.io/badge/source-code-3776AB?style=for-the-badge" alt="Source"></a>
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-all_tools-6B7280?style=for-the-badge" alt="All tools"></a>
</p>

---

## What it flags

| Rule | Severity | Means |
|:---|:---|:---|
| `leaver-active-account` | high | Active account on an inactive identity, or one past the termination date you name |
| `uncorrelated-account` | medium | Never correlated to a real identity, so nobody owns it |

The high findings print as a draft disable list for a person to review. Nothing is changed.

## Run it

```bash
python -m iiq_toolkit orphans             # demo: fictional leavers and uncorrelated accounts
```

From a console export:

```text
> export -clean identities.xml Identity Link
```

```bash
iiqt orphans --source xml --input identities.xml --ignore '^svc-'
```

Or straight from IdentityIQ's SCIM 2.0 API, read-only (see [settings](README.md#settings-for---source-rest)):

```bash
iiqt orphans --source rest --termination-attribute terminationDate
```

## Options

| Flag | Default | Does |
|:---|:---|:---|
| `--ignore REGEX` | none | Skips accounts whose native identity matches, e.g. service accounts; repeatable |
| `--termination-attribute NAME` | none | An identity past the date in this attribute counts as a leaver |
| `--as-of YYYY-MM-DD` | today | The date termination dates are judged against |

Plus the [shared flags](README.md#shared-flags).

## What it can't see

- SCIM doesn't say whether an account was correlated, so uncorrelated accounts need `--source xml`.
- Service accounts usually have no human owner by design: leave them out with `--ignore`.
- **Assumed, not verified:** the export shape of Links (nested under `Identity`, `IIQDisabled`
  marking a disabled account).

---

<p align="center">
  <a href="README.md">← All tools</a> ·
  <a href="../../README.md">Repo home</a>
</p>
