# Upstreams

Every external service, platform and tool IIQ Toolkit depends on, what the code assumes about
each, and where to check whether that assumption still holds. The biweekly **IIQ-Toolkit
Upstream Check** routine (`upstream/auto-*` PRs) works from this file. Keep it current by hand
too: a new API call is a new row.

The toolkit is standard-library Python with no runtime dependencies, so there is no package
registry to track. It never ships or reads vendor software, so the vendor's own pages are
the only source for what the product accepts and returns.

**Last checked** is filled in by the routine, and only with a date it actually read the
source. `—` means never checked.

## IdentityIQ (the product the tools read)

| Upstream | What the code assumes | Code | Check at | Last checked |
|:---|:---|:---|:---|:---|
| **IdentityIQ SCIM 2.0 API** *(customer-documented REST interface)* | `GET {IIQ_BASE_URL}/scim/v2/{resource}?startIndex=N&count=100` with `Accept: application/scim+json, application/json`; list responses carry `Resources` and `totalResults`; paging by `startIndex`/`count`. Auth is `Authorization: Bearer <token>` or HTTP Basic with a service account (the public API spec lists HTTP Basic; IdentityIQ 9.0 also documents OAuth 2.0 client credentials, whose token is what the Bearer path carries). Only GET is ever sent (a test proves it). The `/scim/v2/TaskResults` shape used by the browser tool (the `applications` attribute naming the application) is assumed, not verified | `iiq_toolkit/sources/rest.py`, `site/tools/aggregation-freshness/` | SailPoint's public developer documentation for IdentityIQ SCIM; one `GET` against a lab instance when the owner has one; developer.sailpoint.com/docs/api/iiq (the spec lists a `TaskResults` resource; its attributes were not readable as page text); documentation.sailpoint.com/identityiq/9.0/help/system_configuration/identityiq_global_settings/api_authentication.html | 2026-12-24 |
| **`iiq console` export XML** *(the `export -clean` command)* | Output is an `<sailpoint>` XML document of `Identity`, `Link`, `Bundle`, `ManagedAttribute`, `IdentityEntitlement` objects. The parser tolerates a DOCTYPE naming the product's DTD (nothing fetches it) and refuses any entity declaration. Object and attribute names each tool reads are listed in its README section; the shapes marked "assumed" there (IdentityEntitlement holder counts, Link shape, profile constraint Filter, `created` date, `privileged` flag) are not verified against a live export | `iiq_toolkit/sources/xmlexport.py`, `iiq_toolkit/tools/*.py`, `iiq_toolkit/demo/` | SailPoint's public IdentityIQ console reference (the `export` command: `export [-clean[=id,created...]] filename [classname ...]` confirmed in the 9.0 console commands page, documentation.sailpoint.com/identityiq/9.0/help/iiq_console/console_commands.html) and object model pages | 2026-12-24 |
| **IdentityIQ API authentication (9.0)** | The REST source takes a bearer token or a Basic service account; it never mints a token. The 9.0 docs describe OAuth 2.0 client credentials with a proxy user, a token lifetime and scopes, set in Global Settings | `iiq_toolkit/sources/rest.py`, `.env.example` | documentation.sailpoint.com/identityiq/9.0/help/system_configuration/identityiq_global_settings/api_authentication.html | 2026-12-24 |
| **IdentityIQ release notes** | The read-only surface above stays available in the IdentityIQ releases customers run; a release that renames an object class, an attribute or a SCIM resource breaks a tool silently | `README.md` (the tools table), `docs/porting.md` | SailPoint's public release notes for IdentityIQ. Unreachable 2026-12-10: the 9.0 docs have no release-notes page and the community release-notes URL redirects to a sign-in. IdentityIQ 9.0, 8.5 and 8.4 docs are all live | — |

## Third parties named in the integration designs

Designs only: no code calls these.

| Upstream | What the design assumes | Code | Check at | Last checked |
|:---|:---|:---|:---|:---|
| **PagerDuty Events API v2** | `POST /v2/enqueue` with `routing_key`, `event_action`, `dedup_key` and `payload`; about 120 events a minute per key | `docs/integrations/leaver-sla-pagerduty.md` | docs.pagerduty.com/developer/send-alert-event | 2026-12-30 |
| **Slack incoming webhooks** | `200 ok` on success, about one message a second, `429` with `Retry-After` | `docs/integrations/provisioning-pending-sentinel.md` | docs.slack.dev/messaging/sending-messages-using-incoming-webhooks | 2026-12-30 |
| **ServiceNow Table and Attachment APIs** | Paths and status codes, assumed, not verified | `docs/integrations/cmdb-access-bridge.md`, `cert-grc-evidence-bridge.md` | ServiceNow API reference | — |
| **CyberArk PVWA REST API** | Safe, member and group paths, assumed, not verified | `docs/integrations/cyberark-safe-access-bridge.md` | Your version's REST documentation | — |

## Platform

| Upstream | What the code assumes | Code | Check at | Last checked |
|:---|:---|:---|:---|:---|
| **Python 3.11+ standard library** | `urllib.request`, `ssl`, `xml.parsers.expat` (`EntityDeclHandler`) and `xml.etree.ElementTree.TreeBuilder` behave as in 3.11 to 3.15; CI runs 3.11, 3.13 and 3.15 on Ubuntu and Windows. When the minimum Python moves, `requires-python`, `target-version` and the CI matrix move together | `pyproject.toml`, `iiq_toolkit/`, `.github/workflows/ci.yml` | docs.python.org (What's New for the newest release); devguide.python.org/versions. **3.10 reached end of life 2026-10-01**; the floor is 3.11 since 2026-12-16 | 2026-12-24 |
| **ruff** *(installed unpinned in CI)* | `python -m ruff check .` passes with the rule set in `pyproject.toml`; a new ruff release can add rules that fail CI | `pyproject.toml`, `.github/workflows/ci.yml` | github.com/astral-sh/ruff/releases (latest 0.17.8, 2026-12-17; CI installs unpinned and passed with 0.17.8 on 2026-12-24) | 2026-12-24 |
| **GitHub Actions and Pages** | `actions/checkout@v7`, `actions/setup-python@v7`, `actions/upload-pages-artifact@v5` (leaves dotfiles out of the artifact) and `actions/deploy-pages@v5` keep their inputs; the demo is served from `site/` copied to `_site/`. Dependabot moves minor and patch versions only (majors are ignored), so this check moves the majors | `.github/workflows/ci.yml`, `.github/workflows/pages.yml` | github.com/actions/*/releases; docs.github.com (Pages); github.blog/changelog (Actions). The workflows are hold paths | 2026-12-24 |
