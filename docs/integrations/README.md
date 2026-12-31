<h1 align="center">🔌 Integration Designs</h1>

<p align="center">
  <em>How to connect what IdentityIQ knows to the other tools a team already runs, without writing to IdentityIQ.</em>
</p>

<p align="center">
  <a href="../README.md"><img src="https://img.shields.io/badge/↩-docs_home-6B7280?style=for-the-badge" alt="Back to docs"></a>
</p>

---

These are reference designs, not shipped code. Each reads IdentityIQ (or, for CyberArk, the other
system) through a documented read path and lists what was assumed and not verified.

| Design | What it does | Reads |
|:---|:---|:---|
| [CMDB access bridge](cmdb-access-bridge.md) | Puts who has access on each ServiceNow configuration item | SCIM 2.0 |
| [Leaver SLA to PagerDuty](leaver-sla-pagerduty.md) | Pages when a leaver's account is still active past the deadline | SCIM 2.0, via `iiqt orphans` |
| [Certification evidence to GRC](cert-grc-evidence-bridge.md) | Files a finished campaign and its decisions as evidence | Console export |
| [CyberArk Safe access](cyberark-safe-access-bridge.md) | Lists the people behind each Safe, groups expanded | CyberArk REST |
| [Stuck provisioning to Slack](provisioning-pending-sentinel.md) | Reports pending and failed provisioning to a channel | Console export |

---

<p align="center">
  <a href="../README.md">← Docs home</a> ·
  <a href="cmdb-access-bridge.md">CMDB access bridge →</a>
</p>
