<h1 align="center">📡 Aggregation freshness</h1>

<p align="center">
  <em>Applications whose aggregation is stale, failing or finishing with warnings. Runs in the browser.</em>
</p>

<p align="center">
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/blob/main/site/tools/aggregation-freshness/index.html"><img src="https://img.shields.io/badge/source-code-3776AB?style=for-the-badge" alt="Source"></a>
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/tools/aggregation-freshness/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-all_tools-6B7280?style=for-the-badge" alt="All tools"></a>
</p>

---

## What it flags

Each application's latest aggregation, from the task results IdentityIQ already keeps: failing,
stale, finishing with warnings, or ageing. The demo opens with one application that quietly
stopped aggregating.

## Run it

Open it in the [live demo](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/aggregation-freshness/),
or `site/tools/aggregation-freshness/index.html` from a clone. Save your task results with a
read-only account, then choose **Open your task results**:

```bash
curl -s -H "Authorization: Bearer $IIQ_TOKEN" "$IIQ_BASE_URL/scim/v2/TaskResults?count=1000" > task-results.json
```

The file is read in the tab. Nothing is uploaded.

## What it can't see

- **Assumed, not verified:** reading the application from the task result's `applications`
  attribute.

---

<p align="center">
  <a href="README.md">← All tools</a> ·
  <a href="../../README.md">Repo home</a>
</p>
