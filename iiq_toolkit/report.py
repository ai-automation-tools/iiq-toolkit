"""One finding format and one way to print it, shared by every CLI tool.

Exit codes: 0 when nothing reaches ``--fail-on``, 1 when something does, 2 for bad input
(raised as ``InputError`` and handled in ``cli.main``).
"""

from __future__ import annotations

import argparse
import csv
import io
import json
from collections import Counter
from dataclasses import asdict, dataclass
from enum import IntEnum
from typing import TextIO


class Severity(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


@dataclass(frozen=True)
class Finding:
    rule: str
    severity: Severity
    object_type: str
    name: str
    application: str
    detail: str

    def as_dict(self) -> dict[str, str]:
        row = asdict(self)
        row["severity"] = self.severity.name
        return row


FIELDS = ["severity", "rule", "object_type", "name", "application", "detail"]


def add_output_args(parser: argparse.ArgumentParser) -> None:
    fmt = parser.add_mutually_exclusive_group()
    fmt.add_argument("--json", action="store_true", help="print findings as JSON")
    fmt.add_argument("--csv", action="store_true", help="print findings as CSV")
    parser.add_argument(
        "--fail-on",
        choices=["low", "medium", "high", "never"],
        default="high",
        help="exit 1 when any finding is at least this severe (default: high)",
    )


def emit(
    args: argparse.Namespace,
    out: TextIO,
    title: str,
    findings: list[Finding],
    summary: dict[str, object],
    notes: list[str] | None = None,
) -> int:
    """Print the findings in the chosen format and return the exit code."""
    findings = sorted(findings, key=lambda f: (-f.severity, f.rule, f.application, f.name))
    if args.json:
        doc = {"tool": title, "summary": summary, "notes": notes or [],
               "findings": [f.as_dict() for f in findings]}
        out.write(json.dumps(doc, indent=2) + "\n")
    elif args.csv:
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(f.as_dict() for f in findings)
        out.write(buf.getvalue())
    else:
        out.write(render_text(title, findings, summary, notes or []))
    return exit_code(findings, args.fail_on)


def render_text(
    title: str, findings: list[Finding], summary: dict[str, object], notes: list[str]
) -> str:
    counts = Counter(f.severity for f in findings)
    lines = [title, "=" * len(title)]
    lines += [f"{key}: {value}" for key, value in summary.items()]
    lines.append(
        f"findings: {len(findings)} (high {counts[Severity.HIGH]}, "
        f"medium {counts[Severity.MEDIUM]}, low {counts[Severity.LOW]})"
    )
    lines += [f"note: {n}" for n in notes]
    if findings:
        lines.append("")
        by_rule = Counter(f.rule for f in findings)
        width = max(len(r) for r in by_rule)
        lines += [f"  {rule:<{width}}  {n}" for rule, n in by_rule.most_common()]
        lines.append("")
        for f in findings:
            where = f" @ {f.application}" if f.application else ""
            lines.append(f"[{f.severity.name:<6}] {f.rule}: {f.object_type} '{f.name}'{where}")
            lines.append(f"         {f.detail}")
    return "\n".join(lines) + "\n"


def exit_code(findings: list[Finding], fail_on: str) -> int:
    if fail_on == "never":
        return 0
    threshold = Severity[fail_on.upper()]
    return 1 if any(f.severity >= threshold for f in findings) else 0
