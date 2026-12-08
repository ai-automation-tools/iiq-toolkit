<h1 align="center">🩹 Provisioning recovery</h1>

<p align="center">
  <em>Failed, retrying and stuck provisioning in one triage list, leavers first. Runs in the browser.</em>
</p>

<p align="center">
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/blob/main/site/tools/provisioning-recovery/index.html"><img src="https://img.shields.io/badge/source-code-3776AB?style=for-the-badge" alt="Source"></a>
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/tools/provisioning-recovery/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-all_tools-6B7280?style=for-the-badge" alt="All tools"></a>
</p>

---

## What it shows

Every provisioning transaction that isn't `Success`, from a console export, with:

- **Urgency**, most urgent first:

  | Urgency | When |
  |:---|:---|
  | leaver | The identity is inactive: a leaver change that failed may have left access live |
  | past SLA | Older than the SLA threshold (24 hours by default) |
  | failed | Failed within the SLA |
  | retrying, pending | Still in IdentityIQ's hands |

- **Cause**, guessed from words in the failure message: connector unreachable, authentication,
  attribute or schema, duplicate, policy or role, manual work, or other. Each comes with a
  suggested next step. The guess can be wrong: read the message.
- **Totals**: open transactions, failed, past SLA, leavers affected, and the application with the
  most open failures (a connector outage shows up here first).
- **Filters** by application and cause, and **Download CSV** for the filtered triage list.

## Run it

Open it in the [live demo](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/provisioning-recovery/),
or `site/tools/provisioning-recovery/index.html` from a clone. Export the transactions, and the
identities so leavers can be spotted, from `iiq console`:

```text
> export -clean provisioning.xml ProvisioningTransaction Identity
```

Then choose **Open your export**. The file is read in the tab. Nothing is uploaded.

IdentityIQ only keeps provisioning transactions when transaction logging is turned on; check your
instance's logging level if the export comes back empty.

## What it can't see

- It changes nothing. Retry, cancel or hand off each transaction from IdentityIQ itself once the
  cause is fixed. The original idea's retry and abandon buttons are left out on purpose.
- The access request or workflow case behind each transaction.
- Failures that were never logged.
- **Assumed, not verified:** the transaction attributes `applicationName`, `identityName`,
  `nativeIdentity`, `operation`, `status` (`Success`, `Failed`, `Pending`, `Retry`) and `created`
  (epoch milliseconds or ISO 8601), and `errorMessages` and `retryCount` in its attributes map.

---

<p align="center">
  <a href="README.md">← All tools</a> ·
  <a href="../../README.md">Repo home</a>
</p>
