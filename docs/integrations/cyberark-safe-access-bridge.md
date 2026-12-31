<h1 align="center">🔐 CyberArk Safe Access</h1>

<p align="center">
  <em>List the people who can actually reach each Safe, including through groups, for certification review.</em>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-integrations-6B7280?style=for-the-badge" alt="Back to integration designs"></a>
</p>

---

A design, not shipped code. Nothing here has run against a live CyberArk or IdentityIQ instance.

## Problem

A Safe member can be a group. A certifier who sees the group name approves it without seeing the
people inside.

## Data flow

The script reads CyberArk and writes a CSV file. It has no IdentityIQ credential and feeds nothing
into IdentityIQ: a person reviews the file, and whether to load it as target data is their call.

```
script ── logon, list Safes, members, group members ──▶ CyberArk PVWA
script ── safe-access.csv ──▶ reviewer
```

1. Log on with an audit-only account. This `POST` only opens a session.
2. Page through the Safes in scope (a name pattern such as `PROD-*`).
3. For each Safe, list its members. Expand group members into people, up to three levels, and
   remember groups already visited.
4. Write one row per person, Safe and permission level, then log off.

## Sample request and response

```http
GET https://pvwa.example.com/PasswordVault/api/Safes/PROD-DB/Members
Authorization: <session-token>
```

```json
{
  "value": [
    { "memberName": "sam.okafor", "memberType": "User" },
    { "memberName": "DBA-OnCall", "memberType": "Group" }
  ]
}
```

The output, after expanding `DBA-OnCall`:

```csv
account,safe,permission,via,as_of
sam.okafor,PROD-DB,Use,direct,2026-12-30
priya.nair,PROD-DB,Use,group:DBA-OnCall,2026-12-30
```

## Failures

| What happens | What the script does |
|:---|:---|
| `401` mid-run | Log on again once, then stop. |
| `403` on one Safe | Skip it and name it in the run report. |
| A group nests past three levels | Write the group as a row marked `truncated`, so the gap shows. |
| The run fails partway | Keep the last complete file. Write to a temporary file and rename it at the end. |

A file missing a Safe looks like a Safe with no access. Read the run report before trusting it.

## Assumed, not verified

- None of the CyberArk paths, member types, group lookup or response shapes were confirmed: the
  vendor pages didn't load. Check them against your version's REST documentation.
- How directory-backed groups expand depends on your vault setup; some need a directory lookup.

---

<p align="center">
  <a href="cert-grc-evidence-bridge.md">← Certification evidence to GRC</a> ·
  <a href="provisioning-pending-sentinel.md">Stuck provisioning to Slack →</a>
</p>
