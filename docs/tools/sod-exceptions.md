<h1 align="center">⚖️ SoD exceptions</h1>

<p align="center">
  <em>Every policy violation in one exception register, lapsed and expiring exceptions first. Runs in the browser.</em>
</p>

<p align="center">
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/blob/main/site/tools/sod-exceptions/index.html"><img src="https://img.shields.io/badge/source-code-3776AB?style=for-the-badge" alt="Source"></a>
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/tools/sod-exceptions/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-all_tools-6B7280?style=for-the-badge" alt="All tools"></a>
</p>

---

## What it shows

Every policy violation in a console export that isn't remediated, each with one flag, most
urgent first:

| Flag | When |
|:---|:---|
| lapsed | An allowed exception whose end date has passed |
| expiring | An allowed exception that ends within the window (14 days by default) |
| open > 90 days | Open for more than 90 days |
| no end date | Allowed with no end date, so it never comes back for review |
| open 30–90 days | Open for 30 to 90 days |
| delegated | Handed to someone else to decide |
| open, allowed | Open under 30 days, or allowed with an end date outside the window |

Each row carries the policy, the rule, the conflicting roles, the owner, the comment left when it
was allowed, and a suggested next step. Above the table are totals (open, allowed, lapsed,
expiring, no end date, oldest open); there are filters by policy and flag, and **Download CSV**
saves the filtered register.

A lapsed exception should reopen at the next identity refresh. If the violation is still marked
allowed after one, the tool shows it as lapsed. Check it in IdentityIQ.

## Run it

Open it in the [live demo](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/sod-exceptions/),
or `site/tools/sod-exceptions/index.html` from a clone. Export the violations from `iiq console`:

```text
> export -clean violations.xml PolicyViolation
```

Then choose **Open your export**. The file is read in the tab. Nothing is uploaded.

| Option | Default | What it does |
|:---|:---|:---|
| Expiring within (days) | 14 | How soon an exception's end date must be to flag it as expiring |

## What it can't see

- It changes nothing. Renew, revoke or remediate from IdentityIQ itself.
- Compensating controls. IdentityIQ has no field for them; the original idea joined a custom
  attribute, which this tool leaves out.
- Violations the last identity refresh hasn't found yet, and the history of an exception before
  its latest decision.
- The original idea read the violation table directly, or a REST endpoint that only returns the
  caller's own violations. Both are dropped for the console export.
- **Assumed, not verified:** a violation names its identity in `IdentityRef` (or an
  `identityName` attribute) and its owner in `Owner`; it carries `policyName`, `constraintName`,
  `status` (`Open`, `Mitigated` for an allowed exception, `Delegated`, `Remediated`) and
  `created`; the exception's end date is an `allowedUntil` or `expiration` value and its comment
  a `comments` value, on the element or in its attributes map; a role conflict lists its roles in
  `leftBundles` and `rightBundles`.

---

<p align="center">
  <a href="README.md">← All tools</a> ·
  <a href="../../README.md">Repo home</a>
</p>
