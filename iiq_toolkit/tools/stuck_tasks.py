"""iiqt stuck-tasks: task results stuck in Pending that will block the next scheduled run.

A task result with no completion time is still "Pending" on the Task Results page. If the
server died mid-run it can stay that way for good. When its task definition doesn't allow
concurrency, IdentityIQ cancels the next launch while the earlier one looks like it's still
running, so a stuck aggregation quietly stops the nightly run instead of failing loudly.

A result is stuck when it has run longer than --multiplier times its definition's average
run length (3x), or longer than --max-hours (24) when the definition has no average yet.
Severity: concurrency off and the next launch within --lookahead-hours (24) is high (that run
is about to be cancelled); concurrency off and a later or unknown launch is medium;
concurrency on is low (the next run starts as a duplicate instead). It prints a list for a
person to clear from the Task Results page or the console. It terminates nothing.

Reads console exports (TaskResult, TaskDefinition, TaskSchedule), or SCIM 2.0
(/scim/v2/TaskResults, read-only).

What it can't see: SCIM has no task definitions or schedules, so --source rest judges every
running result against --max-hours and can't rank it by concurrency (all medium). That a
stuck result counts as a running instance for the concurrency check is a reading of the
documented behaviour, not something the documentation states outright.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, TextIO
from xml.etree.ElementTree import Element

from iiq_toolkit import report, sources
from iiq_toolkit.errors import InputError
from iiq_toolkit.report import Finding, Severity
from iiq_toolkit.sources import rest, xmlexport

NAME = "stuck-tasks"
HELP = "flag task results stuck in Pending that will cancel or duplicate the next scheduled run"
DEMO_FILE = "tasks.xml"
DEMO_AS_OF = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)  # the demo's dates are fixed


@dataclass
class Definition:
    name: str
    concurrent: bool | None  # None when the source can't say
    average: timedelta | None
    next_launch: datetime | None = None


@dataclass
class Running:
    name: str
    definition: str
    host: str
    launched: datetime


def configure(parser: argparse.ArgumentParser) -> None:
    sources.add_source_args(parser, rest=True)
    report.add_output_args(parser)
    parser.add_argument(
        "--multiplier", type=float, default=3.0, metavar="N",
        help="stuck once a result has run N times its definition's average (default 3)",
    )
    parser.add_argument(
        "--max-hours", type=float, default=24.0, metavar="H",
        help="stuck after H hours when there's no average to judge by (default 24)",
    )
    parser.add_argument(
        "--lookahead-hours", type=float, default=24.0, metavar="H",
        help="a next launch within H hours makes a blocking result high (default 24)",
    )
    parser.add_argument(
        "--as-of", type=_instant, default=None, metavar="YYYY-MM-DD[THH:MM]",
        help="the moment to judge against, UTC unless an offset is given (default: now)",
    )


def run(args: argparse.Namespace, out: TextIO) -> int:
    for flag in ("multiplier", "max_hours", "lookahead_hours"):
        if getattr(args, flag) <= 0:
            raise InputError(f"--{flag.replace('_', '-')} must be above zero")
    notes: list[str] = []
    if args.source == "rest":
        client = rest.ReadOnlyClient(rest.load_settings())
        running, definitions = from_scim(client.scim_resources("TaskResults"))
        notes.append("SCIM has no task definitions or schedules: every result is judged "
                     f"against --max-hours ({args.max_hours:g}) and ranked medium")
    else:
        running, definitions = from_exports(sources.xml_roots(args, DEMO_FILE))
    as_of = args.as_of or (DEMO_AS_OF if args.source == "demo" else datetime.now(timezone.utc))
    findings = check(running, definitions, as_of, args.multiplier,
                     timedelta(hours=args.max_hours), timedelta(hours=args.lookahead_hours))
    missing = sorted({r.definition for r in running} - set(definitions))
    if args.source != "rest" and missing:
        notes.append("no TaskDefinition in the export for: " + ", ".join(missing)
                     + " (judged against --max-hours)")
    if findings:
        notes.append("clear each stuck result from the Task Results page or the console "
                     "after checking it isn't running; iiqt terminated nothing")
    summary = {
        "source": args.source if args.source != "demo" else "demo (fictional data)",
        "running results": len(running),
        "stuck": len(findings),
        "as of": as_of.strftime("%Y-%m-%d %H:%M UTC"),
    }
    return report.emit(args, out, "IIQ stuck tasks", findings, summary, notes)


def check(
    running: list[Running],
    definitions: dict[str, Definition],
    as_of: datetime,
    multiplier: float,
    max_age: timedelta,
    lookahead: timedelta,
) -> list[Finding]:
    findings: list[Finding] = []
    for r in running:
        d = definitions.get(r.definition) or Definition(r.definition, None, None)
        elapsed = as_of - r.launched
        limit = d.average * multiplier if d.average else max_age
        if elapsed <= limit:
            continue
        basis = (f"{multiplier:g}x its {_hours(d.average)} average" if d.average
                 else f"the {_hours(max_age)} limit (no average run length)")
        detail = f"Pending for {_hours(elapsed)}, past {basis}, on {r.host or 'an unknown host'}."
        if d.concurrent is None:
            sev = Severity.MEDIUM
            detail += " Concurrency unknown: the next run may be cancelled."
        elif d.concurrent:
            sev = Severity.LOW
            detail += " Concurrency is allowed, so the next run starts as a duplicate."
        elif d.next_launch is None:
            sev = Severity.MEDIUM
            detail += " Concurrency is off, so its next run will be cancelled (no schedule seen)."
        else:
            until = d.next_launch - as_of
            sev = Severity.HIGH if until <= lookahead else Severity.MEDIUM
            when = (f"was due {_hours(-until)} ago and was likely cancelled" if until < timedelta(0)
                    else f"is due in {_hours(until)} and will be cancelled")
            detail += f" Concurrency is off: the next run ({_stamp(d.next_launch)}) {when}."
        findings.append(Finding("stuck-task", sev, "TaskResult", r.name, r.definition, detail))
    return findings


# --- console exports --------------------------------------------------------------------
# Assumed, not verified against a live export: a TaskResult carries `launched`, `completed`
# and `host` attributes and names its definition in <Definition><Reference/></Definition>; a
# TaskDefinition carries `concurrent` and `runLengthAverage` (seconds); a TaskSchedule
# carries `nextExecution` and names its definition in the `TaskSchedule.definition`
# argument. Dates may be epoch milliseconds or ISO 8601; both are read.


def from_exports(roots: list[Element]) -> tuple[list[Running], dict[str, Definition]]:
    running: list[Running] = []
    definitions: dict[str, Definition] = {}
    schedules: list[tuple[str, datetime]] = []
    for root in roots:
        for el in xmlexport.objects(root, "TaskResult"):
            launched = _parse_time(el.get("launched"))
            if launched is None or el.get("completed"):
                continue
            running.append(Running(
                name=el.get("name", ""),
                definition=(xmlexport.ref_name(el, "Definition")
                            or xmlexport.ref_name(el, "TaskDefinitionRef") or ""),
                host=el.get("host", ""),
                launched=launched,
            ))
        for el in xmlexport.objects(root, "TaskDefinition"):
            avg = _seconds(el.get("runLengthAverage"))
            definitions[el.get("name", "")] = Definition(
                name=el.get("name", ""),
                concurrent=xmlexport.is_true(el.get("concurrent")),
                average=timedelta(seconds=avg) if avg else None,
            )
        for el in xmlexport.objects(root, "TaskSchedule"):
            args = {e.get("key", ""): e.get("value", "")
                    for e in el.findall("Arguments/Map/entry")}
            target, nxt = args.get("TaskSchedule.definition"), _parse_time(el.get("nextExecution"))
            if target and nxt:
                schedules.append((target, nxt))
    for target, nxt in schedules:
        d = definitions.get(target)
        if d is not None and (d.next_launch is None or nxt < d.next_launch):
            d.next_launch = nxt
    return running, definitions


# --- SCIM ------------------------------------------------------------------------------
# From the public SCIM API reference: a TaskResult has `name`, `launched`, `completed` and
# `taskDefinition` (its definition's name). `host` isn't documented; it's read if present.


def from_scim(resources: Any) -> tuple[list[Running], dict[str, Definition]]:
    running = []
    for r in resources:
        launched = _parse_time(r.get("launched"))
        if launched is None or r.get("completed"):
            continue
        running.append(Running(r.get("name", ""), r.get("taskDefinition", ""),
                               r.get("host", ""), launched))
    return running, {}


# --- helpers ----------------------------------------------------------------------------


def _parse_time(value: str | None) -> datetime | None:
    text = (value or "").strip()
    if not text:
        return None
    if text.isdigit():
        return datetime.fromtimestamp(int(text) / 1000, tz=timezone.utc)
    try:
        moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def _seconds(value: str | None) -> float:
    try:
        return max(float(value or 0), 0.0)
    except ValueError:
        return 0.0


def _hours(span: timedelta) -> str:
    hours = span.total_seconds() / 3600
    return f"{hours * 60:.0f}m" if hours < 1 else f"{hours:.1f}h"


def _stamp(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _instant(text: str) -> datetime:
    moment = _parse_time(text)
    if moment is None or text.strip().isdigit():
        raise argparse.ArgumentTypeError(f"not a date or date-time: {text!r}")
    return moment

