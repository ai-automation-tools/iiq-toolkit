<h1 align="center">⏳ iiqt stuck-tasks</h1>

<p align="center">
  <em>Task results stuck in Pending that will cancel, or duplicate, the next scheduled run.</em>
</p>

<p align="center">
  <a href="https://github.com/ai-automation-tools/iiq-toolkit/blob/main/iiq_toolkit/tools/stuck_tasks.py"><img src="https://img.shields.io/badge/source-code-3776AB?style=for-the-badge" alt="Source"></a>
  <a href="https://iiq-toolkit-demo.ai-automation-tools.dev/"><img src="https://img.shields.io/badge/live_demo-open-EAB308?style=for-the-badge" alt="Live demo"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/↩-all_tools-6B7280?style=for-the-badge" alt="All tools"></a>
</p>

---

## Why it matters

A task result with no completion time shows as Pending on the Task Results page. If the server
died mid-run, it can stay that way for good. When the task's definition doesn't allow
concurrency, IdentityIQ cancels a new launch while an earlier one looks like it's still running,
so a stuck aggregation quietly stops the nightly run instead of failing loudly.

## What it flags

A running result is **stuck** once it has run longer than `--multiplier` times its definition's
average run length, or longer than `--max-hours` when there's no average yet.

| Severity | When |
|:---|:---|
| high | Concurrency off, and the next launch is within `--lookahead-hours` (or already missed) |
| medium | Concurrency off and the next launch is later or unknown; or concurrency unknown |
| low | Concurrency allowed: the next run starts as a duplicate instead |

It prints a list for a person to clear from the Task Results page or the console. It terminates
nothing.

## Run it

```bash
python -m iiq_toolkit stuck-tasks         # demo: four fictional stuck results, judged at a fixed time
```

```text
> export -clean tasks.xml TaskResult TaskDefinition TaskSchedule
```

```bash
iiqt stuck-tasks --source xml --input tasks.xml
```

Or from IdentityIQ's SCIM 2.0 API, read-only (see [settings](README.md#settings-for---source-rest)).
SCIM has no task definitions or schedules, so every running result is judged against
`--max-hours` and ranked medium:

```bash
iiqt stuck-tasks --source rest --max-hours 12 --fail-on medium
```

## Options

| Flag | Default | Does |
|:---|:---|:---|
| `--multiplier N` | 3 | Stuck after N times the definition's average run length |
| `--max-hours H` | 24 | Stuck after H hours when there's no average to judge by |
| `--lookahead-hours H` | 24 | A next launch within H hours makes a blocking result high |
| `--as-of YYYY-MM-DD[THH:MM]` | now | The moment to judge against, UTC unless an offset is given |

Plus the [shared flags](README.md#shared-flags).

## What it can't see

- Whether the task is really dead: check the host before you terminate anything.
- With `--source rest`, concurrency and schedules (SCIM doesn't expose them).
- That a stuck result counts as a running instance for the concurrency check is a reading of
  the documented Allow Concurrency behaviour, not something the documentation states outright.
- **Assumed, not verified:** TaskResult `launched`, `completed` and `host` attributes and its
  `<Definition>` reference; TaskDefinition `concurrent` and `runLengthAverage` (seconds);
  TaskSchedule `nextExecution` and its `TaskSchedule.definition` argument. Dates are read as
  epoch milliseconds or ISO 8601.

---

<p align="center">
  <a href="README.md">← All tools</a> ·
  <a href="../../README.md">Repo home</a>
</p>
