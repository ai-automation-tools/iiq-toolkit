<h1 align="center">🧾 Certification Evidence to GRC</h1>

<p align="center">
  <em>Turn a finished certification campaign into an evidence record with its decisions attached.</em>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-integrations-6B7280?style=for-the-badge" alt="Back to integration designs"></a>
</p>

---

A design, not shipped code. Nothing here has run against a live IdentityIQ or ServiceNow instance.

## Problem

Campaign results live in IdentityIQ. The compliance team works in a GRC tool. Each campaign close
starts a round of exporting, emailing and uploading.

## Data flow

One way, IdentityIQ to ServiceNow, from a console export. Nothing is installed in IdentityIQ: no
phase rule, workflow or work item.

```
scheduler ── iiq console: export ──▶ certifications.xml
script    ── record, then CSV attachment ──▶ ServiceNow
```

```
> export -clean certifications.xml Certification
```

1. Parse the export and keep campaigns that have ended and aren't in the script's sent list.
2. Count the decisions: approved, revoked, mitigated, undecided.
3. Write one CSV row per item: identity, application, entitlement or role, decision, certifier,
   date, comment.
4. Create the evidence record, attach the CSV, and record the campaign and record ids in the sent
   list.

A mapping file says which campaign feeds which GRC control. Unmapped campaigns are listed and
skipped. The script reports counts and leaves pass or fail to the control owner.

## Sample request and response

The table name `u_iiq_evidence` is a placeholder for whatever your GRC setup uses.

```http
POST https://example.service-now.com/api/now/table/u_iiq_evidence
Authorization: Bearer <token>
Content-Type: application/json

{
  "short_description": "Q4 2026 manager certification, ended 2026-12-18",
  "u_campaign": "Q4 2026 Manager Certification",
  "u_items": 1247,
  "u_approved": 891,
  "u_revoked": 298,
  "u_mitigated": 58,
  "u_undecided": 0
}
```

```http
HTTP/1.1 201 Created

{ "result": { "sys_id": "<evidence-sys-id>", "number": "EVD0000001" } }
```

Then the CSV goes to the Attachment API:

```http
POST https://example.service-now.com/api/now/attachment/file?table_name=u_iiq_evidence&table_sys_id=<evidence-sys-id>&file_name=decisions.csv
Authorization: Bearer <token>
Content-Type: text/csv

identity,application,access,decision,certifier,decided,comment
blake.ortiz,Finance ERP,AP Approver,Revoked,dana.kowalski,2026-12-12,Changed teams
```

## Failures

| What happens | What the script does |
|:---|:---|
| Record fails | Don't mark the campaign sent. The next run retries it. |
| Record succeeds, attachment fails | Keep the record id in the sent list and retry only the attachment. |
| CSV too large for the instance | Split it into numbered parts. |

The export and the CSV name real people and their decisions. Delete both after a successful send.

## Assumed, not verified

- The shape of a `Certification` export (entities, items, decisions and end date) isn't published.
  Check it against your own export first; large campaigns may be slow to export or archived.
- The ServiceNow paths, table and status codes were not confirmed against vendor pages.

## References

- [IdentityIQ console commands](https://documentation.sailpoint.com/identityiq/9.0/help/iiq_console/console_commands.html)
- [ServiceNow Table API](https://www.servicenow.com/docs/bundle/zurich-api-reference/page/integrate/inbound-rest/concept/c_TableAPI.html)

---

<p align="center">
  <a href="leaver-sla-pagerduty.md">← Leaver SLA to PagerDuty</a> ·
  <a href="cyberark-safe-access-bridge.md">CyberArk Safe access →</a>
</p>
