"""iiqt partitioning: long aggregations and refreshes that run on a single node.

An account aggregation or identity refresh without partitioning runs as one thread of work
on whichever server picked it up, however many task servers the cluster has. It takes as
long as one node can manage, and if that node is lost mid-run it starts again from the
beginning. Partitioning splits the work across the task servers.

Rules: an aggregation or refresh definition with partitioning off whose average run length
is over --hours (2) is medium, and over twice that is high. Each finding names the servers
its results ran on. Turn partitioning on after a trial in a lower environment, and watch the
target system and the database: many partitions at once can overload either. It changes no
task definition.

Reads console exports (TaskDefinition, plus TaskResult for the hosts).

What it can't see: a definition with no recorded average yet, and how many partitions a
partitioned task actually used.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import TextIO
from xml.etree.ElementTree import Element

from iiq_toolkit import report, sources
from iiq_toolkit.errors import InputError
from iiq_toolkit.report import Finding, Severity
from iiq_toolkit.sources import xmlexport

NAME = "partitioning"
HELP = "flag long aggregations and identity refreshes running unpartitioned on one node"
DEMO_FILE = "partitioning.xml"
KINDS = {"AccountAggregation": "account aggregation", "Identity": "identity refresh"}


@dataclass
class Definition:
    name: str
    kind: str
    partitioned: bool
    average_hours: float | None


def configure(parser: argparse.ArgumentParser) -> None:
    sources.add_source_args(parser)
    report.add_output_args(parser)
    parser.add_argument(
        "--hours", type=float, default=2.0, metavar="H",
        help="flag unpartitioned tasks averaging over H hours; high over 2H (default 2)",
    )


def run(args: argparse.Namespace, out: TextIO) -> int:
    if args.hours <= 0:
        raise InputError("--hours must be above zero")
    definitions, hosts = from_exports(sources.xml_roots(args, DEMO_FILE))
    findings = check(definitions, hosts, args.hours)
    unknown = sorted(d.name for d in definitions if d.average_hours is None)
    notes = []
    if unknown:
        notes.append("no average run length yet, not judged: " + ", ".join(unknown))
    if findings:
        notes.append("try partitioning in a lower environment first and watch the target "
                     "system and the database; iiqt changed no task definition")
    summary = {
        "source": args.source if args.source != "demo" else "demo (fictional data)",
        "aggregation and refresh definitions": len(definitions),
        "partitioned": sum(d.partitioned for d in definitions),
        "flagged": len(findings),
    }
    return report.emit(args, out, "IIQ partitioning", findings, summary, notes)


def check(definitions: list[Definition], hosts: dict[str, set[str]], hours: float
          ) -> list[Finding]:
    findings = []
    for d in definitions:
        if d.partitioned or d.average_hours is None or d.average_hours <= hours:
            continue
        sev = Severity.HIGH if d.average_hours > 2 * hours else Severity.MEDIUM
        ran = ", ".join(sorted(hosts.get(d.name, ()))) or "no results in the export"
        findings.append(Finding(
            "unpartitioned", sev, "TaskDefinition", d.name, ran,
            f"An {d.kind} averaging {d.average_hours:.1f}h with partitioning off: it runs on "
            "one server and restarts from the beginning if that server is lost."))
    return findings


# --- console exports --------------------------------------------------------------------
# Assumed, not verified against a live export: a TaskDefinition carries `type`
# (AccountAggregation for aggregations, Identity for identity refresh) and
# `runLengthAverage` (seconds), and turns partitioning on with an `enablePartitioning`
# entry in its <Attributes> map; a TaskResult carries `host` and names its definition in
# <Definition><Reference/></Definition>.


def from_exports(roots: list[Element]) -> tuple[list[Definition], dict[str, set[str]]]:
    definitions: list[Definition] = []
    hosts: dict[str, set[str]] = defaultdict(set)
    for root in roots:
        for el in xmlexport.objects(root, "TaskDefinition"):
            kind = KINDS.get(el.get("type", ""))
            if kind is None:
                continue
            flag = xmlexport.attribute_entries(el).get("enablePartitioning")
            definitions.append(Definition(
                name=el.get("name", ""),
                kind=kind,
                partitioned=flag is not None and xmlexport.is_true(flag.get("value")),
                average_hours=_hours(el.get("runLengthAverage")),
            ))
        for el in xmlexport.objects(root, "TaskResult"):
            definition = xmlexport.ref_name(el, "Definition")
            if definition and el.get("host"):
                hosts[definition].add(el.get("host", ""))
    return definitions, hosts


def _hours(seconds: str | None) -> float | None:
    try:
        value = float(seconds or 0)
    except ValueError:
        return None
    return value / 3600 if value > 0 else None
