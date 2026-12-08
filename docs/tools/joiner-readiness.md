<h1 align="center">🚪 Joiner readiness</h1>

<p align="center">
  <em>Everyone starting this week, checked against the access their roles promise. Runs in the browser.</em>
</p>

<p align="center">
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/blob/main/site/tools/joiner-readiness/index.html"><img src="https://img.shields.io/badge/source-code-3776AB?style=for-the-badge" alt="Source"></a>
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/tools/joiner-readiness/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-all_tools-6B7280?style=for-the-badge" alt="All tools"></a>
</p>

---

## What it shows

Every identity whose start date falls between two days ago and the end of the window (7 days by
default), least ready and soonest first. For each one:

- **Expected applications**: the applications in the profiles of their assigned roles, and of
  every role those roles require or inherit.
- **Each application's state**:

  | State | When |
  |:---|:---|
  | ready | They hold an account on it, or a transaction for it succeeded and the account isn't aggregated yet |
  | failed | The latest provisioning transaction for it failed (the message is shown) |
  | in progress | The latest transaction is pending or retrying |
  | not started | No account and no transaction |

- **Status**: **Failed** if any application failed; **Ready** when every one is ready; **Not
  started** when nothing is provisioned, queued or waiting on a work item, which usually means the
  joiner event never fired; **Partial** otherwise. A joiner who isn't ready and starts within
  24 hours is **at risk**.
- **Open work items** that name the joiner, with their owners, and a suggested next step.
- **Totals**, **filters** by department and status, and **Download CSV** with one row per joiner
  and application.

## Run it

Open it in the [live demo](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/joiner-readiness/),
or `site/tools/joiner-readiness/index.html` from a clone. Export from `iiq console`:

```text
> export -clean joiners.xml Identity Bundle ProvisioningTransaction WorkItem
```

Then choose **Open your export**. The file is read in the tab. Nothing is uploaded.

| Option | Default | What it does |
|:---|:---|:---|
| Starting within (days) | 7 | How far ahead to look |
| Start date attribute | `startDate` | The identity attribute that holds the start date. Name your own if HR feeds it under another key |

Provisioning transactions are only kept when transaction logging is turned on. Without them, every
application without an account reads as not started.

## What it can't see

- It changes nothing. Fix, retry or chase each gap from IdentityIQ itself.
- Entitlements inside an account: an account counts as ready even if a group it should carry is
  missing.
- Access no role models, and birthright provisioning that doesn't come from a role.
- Whether the joiner lifecycle event is configured at all. "Not started" is a hint, not a
  diagnosis.
- The original idea read IdentityIQ REST endpoints that aren't documented for customers, and its
  database tables by name. Both are dropped for the console export.
- **Assumed, not verified:** the start date is an identity attribute holding an ISO date or epoch
  milliseconds (read as UTC midnight); roles are listed under `AssignedRoles`, applications under
  each role's `Profiles/Profile/ApplicationRef`, and required and inherited roles under
  `Requirements` and `Inheritance`; accounts are `Link` objects, nested in the identity or
  pointing back with `IdentityRef`; a work item names its identity in `targetName` and its owner
  in `Owner`, and finished work items leave the export; and the transaction attributes are the
  ones [provisioning recovery](provisioning-recovery.md) reads.

---

<p align="center">
  <a href="README.md">← All tools</a> ·
  <a href="../../README.md">Repo home</a>
</p>
