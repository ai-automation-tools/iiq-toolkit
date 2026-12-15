"""iiqt retention: the history IdentityIQ keeps forever because nothing tells it to prune.

IdentityIQ prunes old identity snapshots, task results, certifications, requests, syslog
events and provisioning transactions when its maintenance task runs, but only those whose
maximum age is set. A max age of 0, or none at all, means that history is never removed, so
its tables grow from go-live onward and slow maintenance and backups down.

Rules: a pruning setting that is 0 or absent never prunes (medium); one above --max-days
(1095) keeps more than you may mean to (low); one that isn't a number can't be judged (low).
Every setting prints with its value, so the output doubles as the written retention
statement an auditor asks for. Choose the values with whoever owns your retention policy;
it edits no configuration.

Reads a console export of Configuration objects (it uses the one named SystemConfiguration).

What it can't see: whether the maintenance task actually runs, and any history kept outside
IdentityIQ's own pruning (a separate archive database, for one).
"""

from __future__ import annotations

import argparse
import re
from typing import TextIO
from xml.etree.ElementTree import Element

from iiq_toolkit import report, sources
from iiq_toolkit.errors import InputError
from iiq_toolkit.report import Finding, Severity
from iiq_toolkit.sources import xmlexport

NAME = "retention"
HELP = "flag pruning settings left at zero or unset, so that history is never removed"
DEMO_FILE = "retention.xml"
CONFIG_NAME = "SystemConfiguration"

# Assumed, not verified against a live export: the SystemConfiguration keys holding each
# max age, in days. Any other key ending in MaxAge or PruneAge is read too.
SETTINGS = {
    "identitySnapshotMaxAge": "identity snapshots",
    "taskResultMaxAge": "task results",
    "certificationArchiveMaxAge": "certification archives",
    "identityRequestMaxAge": "access requests",
    "syslogMaxAge": "syslog events",
    "provisioningTransactionLogMaxAge": "provisioning transactions",
    "auditMaxAge": "audit events",
}
EXTRA_KEY = re.compile(r"(MaxAge|PruneAge)$")


def configure(parser: argparse.ArgumentParser) -> None:
    sources.add_source_args(parser)
    report.add_output_args(parser)
    parser.add_argument(
        "--max-days", type=int, default=1095, metavar="D",
        help="flag settings that keep history longer than D days (default 1095, three years)",
    )


def run(args: argparse.Namespace, out: TextIO) -> int:
    if args.max_days <= 0:
        raise InputError("--max-days must be above zero")
    values = from_exports(sources.xml_roots(args, DEMO_FILE))
    findings, statement = check(values, args.max_days)
    notes = statement + [
        "pruning happens when the maintenance task runs; iiqt changed no configuration",
    ]
    summary = {
        "source": args.source if args.source != "demo" else "demo (fictional data)",
        "settings read": len(statement),
        "never pruned": sum(f.rule == "never-pruned" for f in findings),
    }
    return report.emit(args, out, "IIQ retention", findings, summary, notes)


def check(values: dict[str, str | None], max_days: int) -> tuple[list[Finding], list[str]]:
    findings: list[Finding] = []
    statement: list[str] = []
    for key in [*SETTINGS, *sorted(k for k in values if k not in SETTINGS)]:
        label = SETTINGS.get(key, key)
        named = f"{label} ({key})" if label != key else key
        raw = (values.get(key) or "").strip()

        def add(rule: str, sev: Severity, detail: str, key: str = key, label: str = label) -> None:
            findings.append(Finding(rule, sev, "Configuration", label, key, detail))

        if not raw or raw == "0":
            add("never-pruned", Severity.MEDIUM,
                ("Set to 0" if raw else "Not set") + f": {label} are never pruned.")
            statement.append(f"{named}: {'0' if raw else 'not set'}, kept forever")
            continue
        try:
            days = int(raw)
        except ValueError:
            add("unreadable", Severity.LOW, f"'{raw}' isn't a whole number of days.")
            statement.append(f"{named}: '{raw}', unreadable")
            continue
        statement.append(f"{named}: {days} days")
        if days > max_days:
            add("long-retention", Severity.LOW,
                f"Kept {days} days, past the {max_days}-day threshold.")
    return findings, statement


# --- console exports --------------------------------------------------------------------
# Assumed, not verified against a live export: SystemConfiguration is a Configuration object
# whose settings are <Attributes><Map><entry key=... value=...> entries.


def from_exports(roots: list[Element]) -> dict[str, str | None]:
    for root in roots:
        for el in xmlexport.objects(root, "Configuration"):
            if el.get("name") == CONFIG_NAME:
                return {k: e.get("value") for k, e in xmlexport.attribute_entries(el).items()
                        if k in SETTINGS or EXTRA_KEY.search(k)}
    raise InputError(f"no Configuration named {CONFIG_NAME} in the export")
