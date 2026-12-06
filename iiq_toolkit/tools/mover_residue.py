"""iiqt mover-residue: access a mover kept from their old job.

A mover is an identity whose transfer date (an identity attribute you name) falls inside the
lookback window. For each entitlement the mover acquired before the transfer, the tool asks
how many peers in the new department hold it. If fewer than --min-support of them do, and
there are at least --min-peers peers to compare with, it is residue. Severity: privileged and
held over 30 days past the transfer is high; privileged, or over 60 days, is medium; the rest
is low. Nothing is revoked; the findings are a list for the new manager's review.

Reads console exports (Identity, IdentityEntitlement and, for the privileged flag,
ManagedAttribute objects). The original idea read the Access History database for before and
after snapshots; that is not a documented interface, so this port works from the entitlement's
acquisition date instead.

What it can't see: an entitlement with no acquisition date can't be placed before or after
the transfer, so it is skipped and counted. IdentityIQ doesn't record a department change
date by default; you must populate an attribute with one (see --transfer-attribute).
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from typing import TextIO

from iiq_toolkit import report, sources
from iiq_toolkit.errors import InputError
from iiq_toolkit.report import Finding, Severity
from iiq_toolkit.sources import xmlexport

NAME = "mover-residue"
HELP = "flag access a mover kept from their old department that their new peers don't hold"
DEMO_FILE = "movers.xml"
DEMO_AS_OF = date(2026, 12, 1)  # the demo's dates are fixed, so its "today" is too
HIGH_DAYS, MEDIUM_DAYS = 30, 60

Key = tuple[str, str, str]  # application, attribute, value


@dataclass
class Person:
    name: str
    department: str
    transferred: date | None
    held: dict[Key, date | None] = field(default_factory=dict)  # key -> acquired on


def configure(parser: argparse.ArgumentParser) -> None:
    sources.add_source_args(parser)
    report.add_output_args(parser)
    parser.add_argument("--transfer-attribute", default="departmentChangeDate", metavar="NAME",
                        help="identity attribute holding the date of the last transfer "
                        "(default: departmentChangeDate)")
    parser.add_argument("--department-attribute", default="department", metavar="NAME",
                        help="identity attribute naming the department (default: department)")
    parser.add_argument("--lookback-days", type=int, default=90, metavar="N",
                        help="only look at transfers this recent (default: 90)")
    parser.add_argument("--min-support", type=float, default=0.6, metavar="FRACTION",
                        help="an entitlement held by at least this share of the new "
                        "department's peers is typical, not residue (default: 0.6)")
    parser.add_argument("--min-peers", type=int, default=2, metavar="N",
                        help="skip a mover whose new department has fewer peers (default: 2)")
    parser.add_argument("--as-of", type=date.fromisoformat, default=None, metavar="YYYY-MM-DD",
                        help="the date to judge against (default: today)")


def run(args: argparse.Namespace, out: TextIO) -> int:
    if not 0 <= args.min_support <= 1:
        raise InputError("--min-support must be between 0 and 1")
    as_of = args.as_of or (DEMO_AS_OF if args.source == "demo" else date.today())
    people, privileged = read(sources.xml_roots(args, DEMO_FILE),
                              args.department_attribute, args.transfer_attribute)
    since = as_of - timedelta(days=args.lookback_days)
    movers = [p for p in people if p.transferred and since <= p.transferred <= as_of]
    mover_names = {p.name for p in movers}

    findings: list[Finding] = []
    undated = small_depts = 0
    for m in movers:
        peers = [p for p in people if p.department == m.department
                 and p.name not in mover_names]
        if len(peers) < args.min_peers:
            small_depts += 1
            continue
        days = (as_of - m.transferred).days  # type: ignore[operator]
        for key, acquired in sorted(m.held.items()):
            if acquired is None:
                undated += 1
                continue
            if acquired >= m.transferred:  # type: ignore[operator]
                continue  # granted after the move: the new job's access
            support = sum(key in p.held for p in peers) / len(peers)
            if support >= args.min_support:
                continue
            app, attr, value = key
            priv = key in privileged
            sev = (Severity.HIGH if priv and days > HIGH_DAYS
                   else Severity.MEDIUM if priv or days > MEDIUM_DAYS else Severity.LOW)
            findings.append(Finding(
                "mover-residue", sev, "Identity", m.name, app,
                f"{attr} = {value}{' (privileged)' if priv else ''} predates the move to "
                f"'{m.department}' {days} days ago; {support:.0%} of {len(peers)} peers hold it."))

    notes = []
    if undated:
        notes.append(f"{undated} entitlements skipped: no acquisition date to compare with "
                     "the transfer date")
    if small_depts:
        notes.append(f"{small_depts} movers skipped: fewer than {args.min_peers} peers in the "
                     "new department to compare with")
    if findings:
        notes.append("a list for the new manager's review; iiqt revoked nothing")
    summary = {
        "source": args.source if args.source != "demo" else "demo (fictional data)",
        "identities": len(people),
        "movers in window": len(movers),
        "as of": as_of.isoformat(),
    }
    return report.emit(args, out, "IIQ mover residue", findings, summary, notes)


# --- reading the export -----------------------------------------------------------------
# Assumed, not verified against a live export: an IdentityEntitlement carries its holder in
# <IdentityRef>, the attribute in `name`, and when it was acquired in `created` (ISO date or
# epoch milliseconds); a ManagedAttribute marks a privileged entitlement with
# privileged="true". The transfer date and department are plain identity attributes.


def read(roots: list, dept_attr: str, transfer_attr: str) -> tuple[list[Person], set[Key]]:
    people: dict[str, Person] = {}
    privileged: set[Key] = set()
    grants = []
    for root in roots:
        for ident in xmlexport.objects(root, "Identity"):
            attrs = xmlexport.attribute_entries(ident)
            name = ident.get("name", "")
            people[name] = Person(
                name,
                _attr(attrs, dept_attr) or ident.get(dept_attr, ""),
                _date(_attr(attrs, transfer_attr) or ident.get(transfer_attr)))
        grants += xmlexport.objects(root, "IdentityEntitlement")
        for ma in xmlexport.objects(root, "ManagedAttribute"):
            if xmlexport.is_true(ma.get("privileged")):
                privileged.add(_key(ma, ma.get("attribute", "")))
    for g in grants:
        owner = people.get(xmlexport.ref_name(g, "IdentityRef") or "")
        if owner is not None:
            owner.held[_key(g, g.get("name", ""))] = _date(g.get("created"))
    return list(people.values()), privileged


def _key(el, attribute: str) -> Key:
    return (xmlexport.ref_name(el, "ApplicationRef") or "", attribute, el.get("value", ""))


def _attr(attrs: dict, name: str) -> str:
    entry = attrs.get(name)
    return (entry.get("value") or "") if entry is not None else ""


def _date(value: str | None) -> date | None:
    text = (value or "").strip()
    if text.isdigit() and len(text) >= 10:
        return datetime.fromtimestamp(int(text) / 1000, timezone.utc).date()
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return None
