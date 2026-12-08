<h1 align="center">🩻 Workflow case x-ray</h1>

<p align="center">
  <em>Stuck workflow cases, told apart from ones waiting on a person. Runs in the browser.</em>
</p>

<p align="center">
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/blob/main/site/tools/workflow-case-xray/index.html"><img src="https://img.shields.io/badge/source-code-3776AB?style=for-the-badge" alt="Source"></a>
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/tools/workflow-case-xray/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-all_tools-6B7280?style=for-the-badge" alt="All tools"></a>
</p>

---

## What it shows

Every workflow case in a console export, with one flag, most urgent first:

| Flag | When |
|:---|:---|
| failed | The case finished with an error, or carries an error message |
| stalled | No open work item, and no change for longer than the stall threshold (8 hours by default) |
| approval overdue | An open work item older than its threshold (72 hours by default) |
| waiting on a person | An open work item inside its threshold |
| running | No work item, changed within the stall threshold |
| complete | Finished without an error |

Each case opens into its steps in order (passed, current, not reached), its open work items with
their owners and ages, any errors, a few of its variables, and a suggested next step. For a
stalled case that step is the usual checklist: turn on the workflow's `trace` variable, read the
server log for a rule exception, look for a work item that finished without resuming the case,
and check that background workflow processing runs.

Totals sit above the table, which has filters by workflow and flag and a **Download CSV** button.

## Run it

Open it in the [live demo](https://iiq-toolkit-demo.ai-automation-tools.dev/tools/workflow-case-xray/),
or `site/tools/workflow-case-xray/index.html` from a clone. Export from `iiq console`:

```text
> export -clean cases.xml WorkflowCase WorkItem
```

Then choose **Open your export**. The file is read in the tab. Nothing is uploaded. Without the
work items every quiet case looks stalled.

| Option | Default | What it does |
|:---|:---|:---|
| Stalled after (hours) | 8 | How long a case with no open work item may sit unchanged |
| Approval overdue after (hours) | 72 | How long a work item may stay open |

The 8-hour default is a starting point, not an IdentityIQ value. A step that is slow by design
(an overnight batch, say) reads as stalled until you raise it.

## What it can't see

- It changes nothing. Trace, retry or terminate the case from IdentityIQ itself.
- How long each finished step took: the case doesn't keep step timings, so the original idea's
  per-step durations and its generated "illustrative XML" view are left out.
- Rule exceptions that never reached the case's messages, and cases already pruned.
- **Assumed, not verified:** a case carries `name`, `targetName`, `created`, `modified`, a
  `complete` flag, a `completionStatus` and its errors as `Messages/Message`; the workflow it
  runs is nested as a `Workflow` element listing its `Step`s, with the current step in
  `currentStep` on the case or the workflow and its variables in the workflow's attributes map;
  a work item points at its case with `WorkflowCaseRef` and names its owner in `Owner`.

---

<p align="center">
  <a href="README.md">← All tools</a> ·
  <a href="../../README.md">Repo home</a>
</p>
