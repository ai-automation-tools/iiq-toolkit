<h1 align="center">📥 Intake</h1>

<p align="center">
  <em>How new IdentityIQ ideas reach this repo's roadmap without anyone copying them over.</em>
</p>

<p align="center">
  <a href="../README.md"><img src="https://img.shields.io/badge/↩-docs_home-6B7280?style=for-the-badge" alt="Back to docs"></a>
</p>

---

The IAM Ideas library gains new idea folders twice a month. A scheduled intake job, run by the
maintainer's automation fleet (it isn't part of this repo), checks the library every week and
compares it with the [ledger](LEDGER.md). For each folder the ledger doesn't list yet:

| The idea's platform | What the job does |
|:---|:---|
| IdentityIQ only | Adds a ledger row `queued` and a `Port …` item at the end of **Next slices** in the [roadmap](../ROADMAP.md) |
| IdentityIQ as one adapter among several | Adds a ledger row `review` and a `🔒 Needs owner` item: the owner decides whether an IdentityIQ-only port is worth it |
| No IdentityIQ at all | Adds a ledger row `skipped: vendor-neutral` and nothing else |

It opens all of that as one `intake/auto-<date>` pull request, which the org's PR sweep reviews
like any routine PR. It never ports anything itself: the roadmap routine does, one item per
run, following the [porting contract](../porting.md).

The job sorts ideas by their files: a `script.py` is a CLI tool, an `integration-spec.md` an
integration design, a `report-template.md` a report, and an `index.html` a browser tool.

| Document | What's in it |
|:---|:---|
| [**LEDGER.md**](LEDGER.md) | Every idea seen, its type, its status and its home in the toolkit |

---

<p align="center">
  <a href="../porting.md">← Porting contract</a> ·
  <a href="LEDGER.md">Ledger →</a>
</p>
