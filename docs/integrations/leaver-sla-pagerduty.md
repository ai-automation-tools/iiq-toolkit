<h1 align="center">🚨 Leaver SLA to PagerDuty</h1>

<p align="center">
  <em>Page the on-call engineer when a leaver's account is still active past the deadline, and close the incident when it isn't.</em>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-integrations-6B7280?style=for-the-badge" alt="Back to integration designs"></a>
</p>

---

A design, not shipped code. Nothing here has run against a live IdentityIQ or PagerDuty account.

## Problem

A leaver event can fire late, or fire on time and stall on one connector. The account stays
live and nobody is told.

## Data flow

One way, IdentityIQ to PagerDuty. The detection already exists: run
[`iiqt orphans`](https://iiq-toolkit.ai-automation-tools.dev/docs/orphans.html) over SCIM (`GET`
only) and forward its `leaver-active-account` findings.

```
scheduler ── iiqt orphans --source rest --json ──▶ IdentityIQ (read)
forwarder ── trigger / resolve ──▶ PagerDuty Events API v2
```

```bash
iiqt orphans --source rest --termination-attribute terminationDate --json > findings.json
```

The forwarder keeps a small state file: for each open account, its key and when it was first seen.

1. Add new `leaver-active-account` findings to the state with the current time.
2. Once one is older than the SLA (say 4 hours), send `trigger`.
3. When an account in the state is no longer reported, send `resolve` and drop it.

The clock starts when the forwarder first sees the account, not at termination, so it never pages
early. If `iiqt` exits `2` (bad input or config), send nothing: an empty result from a failed run
would resolve every incident.

## Sample request and response

The key is one per application and account, so repeat triggers fold into the open alert.

```http
POST https://events.pagerduty.com/v2/enqueue
Content-Type: application/json

{
  "routing_key": "<routing-key>",
  "event_action": "trigger",
  "dedup_key": "iiq-leaver:Finance ERP:bortiz",
  "payload": {
    "summary": "Leaver account still active after 4h: bortiz on Finance ERP",
    "source": "iiq-forwarder.example.com",
    "severity": "warning",
    "component": "Finance ERP",
    "class": "leaver-sla-breach"
  }
}
```

```http
HTTP/1.1 202 Accepted

{ "status": "success", "message": "Event processed", "dedup_key": "iiq-leaver:Finance ERP:bortiz" }
```

To close it, send the same `routing_key` and `dedup_key` with `"event_action": "resolve"`.

## Failures

| What happens | What the forwarder does |
|:---|:---|
| `400` | Log it and go on to the next account. |
| `429` or `5xx` | Wait and retry. Keep the state unchanged so the next run sends it. |
| `iiqt` exits `2` | Send nothing and alert on the scheduled job itself. |

PagerDuty allows about 120 events a minute per integration key. A first run over a large backlog
should send one summary incident instead.

## Assumed, not verified

- The SCIM attribute that holds a termination date depends on your identity mappings.
- Whether a repeat `trigger` can raise the severity of an open alert isn't documented, so the
  design sends one severity.
- The `202` response body above is illustrative.

## References

- [PagerDuty: send an alert event](https://docs.pagerduty.com/developer/send-alert-event)
- [IdentityIQ SCIM API](https://developer.sailpoint.com/docs/api/iiq)

---

<p align="center">
  <a href="cmdb-access-bridge.md">← CMDB access bridge</a> ·
  <a href="cert-grc-evidence-bridge.md">Certification evidence to GRC →</a>
</p>
