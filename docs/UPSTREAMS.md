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
| **IdentityIQ SCIM 2.0 API** *(customer-documented REST interface)* | `GET {IIQ_BASE_URL}/scim/v2/{resource}?startIndex=N&count=100` with `Accept: application/scim+json, application/json`; list responses carry `Resources` and `totalResults`; paging by `startIndex`/`count`. Auth is `Authorization: Bearer <token>` or HTTP Basic with a service account. Only GET is ever sent (a test proves it). The `/scim/v2/TaskResults` shape used by the browser tool (the `applications` attribute naming the application) is assumed, not verified | `iiq_toolkit/sources/rest.py`, `site/tools/aggregation-freshness/` | SailPoint's public developer documentation for IdentityIQ SCIM; one `GET` against a lab instance when the owner has one | — |
| **`iiq console` export XML** *(the `export -clean` command)* | Output is an `<sailpoint>` XML document of `Identity`, `Link`, `Bundle`, `ManagedAttribute`, `IdentityEntitlement` objects. The parser tolerates a DOCTYPE naming the product's DTD (nothing fetches it) and refuses any entity declaration. Object and attribute names each tool reads are listed in its README section; the shapes marked "assumed" there (IdentityEntitlement holder counts, Link shape, profile constraint Filter, `created` date, `privileged` flag) are not verified against a live export | `iiq_toolkit/sources/xmlexport.py`, `iiq_toolkit/tools/*.py`, `iiq_toolkit/demo/` | SailPoint's public IdentityIQ console reference (the `export` command) and object model pages | — |
| **IdentityIQ release notes** | The read-only surface above stays available in the IdentityIQ releases customers run; a release that renames an object class, an attribute or a SCIM resource breaks a tool silently | `README.md` (the tools table), `docs/porting.md` | SailPoint's public release notes for IdentityIQ | — |

## Platform

| Upstream | What the code assumes | Code | Check at | Last checked |
|:---|:---|:---|:---|:---|
| **Python 3.10+ standard library** | `urllib.request`, `ssl`, `xml.parsers.expat` (`EntityDeclHandler`) and `xml.etree.ElementTree.TreeBuilder` behave as in 3.10 to 3.13; CI runs 3.10 and 3.13 on Ubuntu and Windows. When the minimum Python moves, `requires-python`, `target-version` and the CI matrix move together | `pyproject.toml`, `iiq_toolkit/`, `.github/workflows/ci.yml` | docs.python.org (What's New for the newest release); devguide.python.org/versions | — |
| **ruff** *(installed unpinned in CI)* | `python -m ruff check .` passes with the rule set in `pyproject.toml`; a new ruff release can add rules that fail CI | `pyproject.toml`, `.github/workflows/ci.yml` | github.com/astral-sh/ruff/releases | — |
| **GitHub Actions and Pages** | `actions/checkout@v4`, `actions/setup-python@v5`, `actions/upload-pages-artifact@v3`, and the Pages deploy action keep their inputs; the demo is served from `site/` copied to `_site/`. Dependabot moves the action versions | `.github/workflows/ci.yml`, `.github/workflows/pages.yml` | github.com/actions/*/releases; docs.github.com (Pages) | — |
