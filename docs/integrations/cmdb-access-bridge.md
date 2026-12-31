<h1 align="center">🗄️ CMDB Access Bridge</h1>

<p align="center">
  <em>Show who has access to an application on its ServiceNow configuration item, from a nightly read of IdentityIQ.</em>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-integrations-6B7280?style=for-the-badge" alt="Back to integration designs"></a>
</p>

---

A design, not shipped code. Nothing here has run against a live IdentityIQ or ServiceNow instance.

## Problem

A CMDB knows which applications exist and how critical they are, but not who can get into them.
An incident responder or an asset owner has to ask the IAM team for a list that is stale a week
later.

## Data flow

One way, IdentityIQ to ServiceNow. A script on a scheduler reads IdentityIQ with `GET` only and
writes to one custom ServiceNow table. It never writes to IdentityIQ and never touches `cmdb_ci`.

```
script ── GET /scim/v2/Accounts, /scim/v2/Users ──▶ IdentityIQ
script ── create and update rows ──▶ ServiceNow u_iiq_access
```

1. Read a mapping file the CMDB owner keeps: IdentityIQ application name to configuration item
   `sys_id`. Unmapped applications are skipped and counted.
2. Page through accounts and users, the same way `iiqt orphans --source rest` does.
3. Keep accounts that are active, belong to an identity and sit on a mapped application.
4. Compare with the rows already in ServiceNow. Create the new ones and update `u_last_seen` on
   the rest.
5. Mark rows that are no longer returned as `revoked`. Never delete them: they are the history.

Skip step 5 if any read failed or a page came back short, or a partial read revokes real access.

## Sample request and response

One row, sent to the ServiceNow Table API:

```http
POST https://example.service-now.com/api/now/table/u_iiq_access
Authorization: Bearer <token>
Content-Type: application/json

{
  "u_cmdb_ci": "<ci-sys-id>",
  "u_application": "Finance ERP",
  "u_account": "bortiz",
  "u_identity": "blake.ortiz",
  "u_status": "active",
  "u_last_seen": "2026-12-30 03:00:00"
}
```

```http
HTTP/1.1 201 Created

{ "result": { "sys_id": "<row-sys-id>", "u_account": "bortiz", "u_status": "active" } }
```

## Setup

- A read-only IdentityIQ service account, its credentials in `.env`.
- A ServiceNow OAuth client whose user can write `u_iiq_access` and nothing else.
- A unique index on (`u_cmdb_ci`, `u_application`, `u_account`), so a rerun can't duplicate rows.

## Failures

| What happens | What the script does |
|:---|:---|
| IdentityIQ read fails or is partial | Stop. Change nothing in ServiceNow. |
| `401` from ServiceNow | Get a new token once, then stop. |
| A row is rejected (`400`) | Log it, carry on, exit non-zero. |
| `429` or `5xx` | Retry with backoff, then exit non-zero. The next run catches up. |

## Assumed, not verified

- The SCIM account attributes (`active`, `nativeIdentity`, `application`, `identity`) come from
  the public API reference; no live instance was queried.
- Entitlements per account and a privileged flag are left out: their SCIM shape wasn't confirmed.
- The ServiceNow paths, status codes and OAuth flow were not confirmed against vendor pages.

## References

- [IdentityIQ SCIM API](https://developer.sailpoint.com/docs/api/iiq)
- [ServiceNow Table API](https://www.servicenow.com/docs/bundle/zurich-api-reference/page/integrate/inbound-rest/concept/c_TableAPI.html)

---

<p align="center">
  <a href="README.md">← Integration designs</a> ·
  <a href="leaver-sla-pagerduty.md">Leaver SLA to PagerDuty →</a>
</p>
