<h1 align="center">📒 Intake Ledger</h1>

<p align="center">
  <em>Every idea folder the intake job has seen in the IAM Ideas library, and where it went.</em>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-intake-6B7280?style=for-the-badge" alt="Back to intake"></a>
</p>

---

The intake job appends rows; a port changes its row's Status to `ported` and fills in the home.
A row's Source is the job's memory: delete a row and the idea is queued again on the next run.
Status values: `queued`, `queued (MVP)`, `ported`, `review` (IdentityIQ is one adapter among
several; the owner decides), `skipped: <why>`.

<!-- intake:ledger -->
| Source | Type | Status | Toolkit home |
|:---|:---|:---|:---|
| `May_2026/cert-decision-velocity-report_2026-05-10` | Report | queued | `iiqt report cert-velocity` |
| `May_2026/iiq-aggregation-freshness-radar_2026-05-10` | App | ported | `site/tools/aggregation-freshness/` |
| `May_2026/iiq-cmdb-access-bridge_2026-05-11` | Integration | queued | `docs/integrations/cmdb-access-bridge.md` |
| `May_2026/iiq-orphan-account-sweeper_2026-05-10` | Utility | ported | `iiqt orphans` |
| `May_2026/iiq-privileged-entitlement-spread-report_2026-05-18` | Report | queued | `iiqt report privileged-spread` |
| `May_2026/iiq-provisioning-recovery-console_2026-05-11` | App | ported | `site/tools/provisioning-recovery/` |
| `June_2026/iiq-joiner-day1-readiness-tracker_2026-06-15` | App | ported | `site/tools/joiner-readiness/` |
| `June_2026/iiq-leaver-sla-pagerduty_2026-06-06` | Integration | queued | `docs/integrations/leaver-sla-pagerduty.md` |
| `June_2026/iiq-request-catalog-linter_2026-06-01` | Utility | ported | `iiqt catalog-lint` |
| `June_2026/iiq-role-profile-integrity-checker_2026-06-29` | Utility | ported | `iiqt role-integrity` |
| `June_2026/iiq-workflow-health-report_2026-06-22` | Report | queued | `iiqt report workflow-health` |
| `July_2026/iiq-app-cert-coverage-ledger_2026-07-20` | Report | queued | `iiqt report cert-coverage` |
| `July_2026/iiq-cert-grc-evidence-bridge_2026-07-06` | Integration | queued | `docs/integrations/cert-grc-evidence-bridge.md` |
| `July_2026/iiq-mover-entitlement-residue-auditor_2026-07-27` | Utility | ported | `iiqt mover-residue` |
| `July_2026/iiq-sod-exception-tracker_2026-07-13` | App | ported | `site/tools/sod-exceptions/` |
| `August_2026/iiq-connector-config-change-ledger_2026-08-11` | Report | queued | `iiqt report connector-changes` |
| `August_2026/iiq-cyberark-safe-access-bridge_2026-08-01` | Integration | queued | `docs/integrations/cyberark-safe-access-bridge.md` |
| `August_2026/iiq-provisioning-pending-sentinel_2026-08-24` | Integration | queued | `docs/integrations/provisioning-pending-sentinel.md` |
| `August_2026/iiq-request-status-decoder_2026-08-31` | App | ported | `site/tools/request-status/` |
| `August_2026/iiq-workflow-case-xray_2026-08-03` | App | ported | `site/tools/workflow-case-xray/` |
| `August_2026/iiq-zombie-task-guard_2026-08-17` | Utility | ported | `iiqt stuck-tasks` |
| `September_2026/iiq-role-mining-overlap-triage_2026-09-05` | App | ported | `site/tools/role-overlap/` |
| `October_2026/iiq-rule-reference-graph_2026-10-05` | App | queued | `site/tools/rule-graph/` |
| `November_2026/elevation-window-auditor_2026-11-05` | Web App | skipped: vendor-neutral (PIM / JIT access) | - |
| `November_2026/scope-drift-trimmer_2026-11-05` | Web App | skipped: vendor-neutral; became its own repo, ai-automation-tools/scope-drift-trimmer | - |
| `November_2026/revocation-residue-verifier_2026-11-19` | Web App | skipped: vendor-neutral (Entra ID first; IdentityIQ only as a record source) | - |
| `December_2026/agent-trifecta-breaker_2026-12-05` | App | review | - |
| `December_2026/nhi-owner-succession_2026-12-10` | App | review | - |
| `December_2026/keyless-ci-cutover_2026-12-19` | App | skipped: vendor-neutral (GitHub, AWS IAM, Entra ID) | - |

---

<p align="center">
  <a href="README.md">← Intake</a> ·
  <a href="../ROADMAP.md">Roadmap →</a>
</p>
