<h1 align="center">⏳ Stuck Provisioning to Slack</h1>

<p align="center">
  <em>Say so in the IAM channel when a provisioning transaction has sat pending or failed for hours.</em>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-integrations-6B7280?style=for-the-badge" alt="Back to integration designs"></a>
</p>

---

A design, not shipped code. Nothing here has run against a live IdentityIQ or Slack workspace.

## Problem

IdentityIQ keeps a record of pending and failed provisioning, but someone has to go and look. A
joiner without an account, or a leaver not yet disabled, can wait for days.

## Data flow

One way, IdentityIQ to Slack, from a scheduled console export. Nothing runs inside IdentityIQ, and
the script retries and closes nothing.

```
scheduler ── iiq console: export ──▶ provisioning.xml
script    ── one message ──▶ Slack incoming webhook
```

```
> export -clean provisioning.xml ProvisioningTransaction
```

1. Keep transactions with status `Pending`, `Failed` or `Retry` older than the threshold
   (4 hours to start).
2. Drop those alerted in the last 4 hours, using a local state file keyed by transaction name.
3. Post one summary message, longest-waiting first, listing at most 20.
4. Record them as alerted only after Slack accepts the message.

The same export opens in the
[provisioning recovery tool](https://iiq-toolkit.ai-automation-tools.dev/docs/provisioning-recovery.html)
when someone needs the causes and next steps.

## Sample request and response

```http
POST https://hooks.slack.com/services/<workspace>/<channel>/<secret>
Content-Type: application/json

{ "text": "2 provisioning transactions stuck over 4h\n• blake.ortiz: Disable on Directory, Failed, 6h\n• blake.ortiz: Delete on Finance ERP, Pending, 6h" }
```

```http
HTTP/1.1 200 OK

ok
```

The webhook URL is a secret: keep it in `.env` or the environment.

## Failures

| What happens | What the script does |
|:---|:---|
| `404 channel_not_found`, `410 channel_is_archived` or `403` | Exit non-zero: no alert is getting through. |
| `429` | Wait for the `Retry-After` time and send again. Incoming webhooks allow about one message a second. |
| The export is missing or older than the schedule | Post that the check didn't run, so silence never means all clear. |

The export holds real identities. Keep it in a private directory and delete it after each run.

## Assumed, not verified

- The `ProvisioningTransaction` export attributes and status values.
- Which connectors and manual work items record transactions depends on your logging settings.
- A linked ITSM ticket id isn't shown: where it is stored wasn't confirmed.

## References

- [Slack incoming webhooks](https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks)
- [Slack rate limits](https://docs.slack.dev/apis/web-api/rate-limits)
- [IdentityIQ console commands](https://documentation.sailpoint.com/identityiq/9.0/help/iiq_console/console_commands.html)

---

<p align="center">
  <a href="cyberark-safe-access-bridge.md">← CyberArk Safe access</a> ·
  <a href="README.md">Integration designs →</a>
</p>
