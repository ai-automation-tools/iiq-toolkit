"""iiqt owners: applications, roles, workgroups and policies owned by nobody, or by a leaver.

Certifications, approvals and violation reviews route to an object's owner. When there is
no owner, or the owner has left, nothing errors: the work lands on a fallback or on nobody,
and stalls. The same goes for a manager who left while their reports stayed.

Rules: an application, enabled role, workgroup or policy with no owner is medium, and one
whose owner is an inactive identity is high. An active identity whose manager is inactive
is low. Owners that are workgroups count as owned. It prints a reassignment list for a
person; it reassigns nothing.

Reads console exports (Identity, with workgroups; Application; Bundle; Policy).

What it can't see: an owner whose Identity isn't in the export (counted in a note, not
judged), and whether a workgroup owner has any active members.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import TextIO
from xml.etree.ElementTree import Element

from iiq_toolkit import report, sources
from iiq_toolkit.report import Finding, Severity
from iiq_toolkit.sources import xmlexport

NAME = "owners"
HELP = "flag applications, roles, workgroups and policies owned by nobody or by a leaver"
DEMO_FILE = "owners.xml"


@dataclass
class Owned:
    kind: str  # Application, Bundle, Workgroup, Policy
    name: str
    owner: str | None


@dataclass
class Person:
    name: str
    inactive: bool
    workgroup: bool
    manager: str | None


def configure(parser: argparse.ArgumentParser) -> None:
    sources.add_source_args(parser)
    report.add_output_args(parser)


def run(args: argparse.Namespace, out: TextIO) -> int:
    people, owned = from_exports(sources.xml_roots(args, DEMO_FILE))
    findings, unknown = check(people, owned)
    notes = []
    if unknown:
        notes.append(f"{len(unknown)} owner or manager not in the export, not judged: "
                     + ", ".join(sorted(unknown)))
    if findings:
        notes.append("reassign each one in IdentityIQ after checking with its team; "
                     "iiqt reassigned nothing")
    summary = {
        "source": args.source if args.source != "demo" else "demo (fictional data)",
        "objects checked": len(owned),
        "identities": sum(not p.workgroup for p in people.values()),
        "workgroups": sum(p.workgroup for p in people.values()),
    }
    return report.emit(args, out, "IIQ owners", findings, summary, notes)


def check(people: dict[str, Person], owned: list[Owned]) -> tuple[list[Finding], set[str]]:
    findings: list[Finding] = []
    unknown: set[str] = set()
    for o in owned:
        if not o.owner:
            findings.append(Finding("no-owner", Severity.MEDIUM, o.kind, o.name, "",
                                    "No owner: its reviews and approvals have nobody to go to."))
            continue
        p = people.get(o.owner)
        if p is None:
            unknown.add(o.owner)
        elif p.inactive and not p.workgroup:
            findings.append(Finding("inactive-owner", Severity.HIGH, o.kind, o.name, o.owner,
                                    f"Owned by '{o.owner}', who is inactive: its reviews and "
                                    "approvals route to a leaver."))
    for p in people.values():
        if p.workgroup or p.inactive or not p.manager:
            continue
        m = people.get(p.manager)
        if m is None:
            unknown.add(p.manager)
        elif m.inactive:
            findings.append(Finding("inactive-manager", Severity.LOW, "Identity", p.name,
                                    p.manager, f"Active, but their manager '{p.manager}' is "
                                    "inactive: manager reviews and approvals have no one."))
    return findings, unknown


# --- console exports --------------------------------------------------------------------
# Assumed, not verified against a live export: an Identity carries `inactive` and, for a
# workgroup, `workgroup="true"`, and names its manager in <Manager><Reference/></Manager>;
# Application, Bundle, Policy and workgroup objects name their owner in
# <Owner><Reference/></Owner>; a disabled role carries `disabled="true"`.


def from_exports(roots: list[Element]) -> tuple[dict[str, Person], list[Owned]]:
    people: dict[str, Person] = {}
    owned: list[Owned] = []
    for root in roots:
        for el in xmlexport.objects(root, "Identity"):
            name = el.get("name", "")
            workgroup = xmlexport.is_true(el.get("workgroup"))
            people[name] = Person(name, xmlexport.is_true(el.get("inactive")), workgroup,
                                  xmlexport.ref_name(el, "Manager"))
            if workgroup:
                owned.append(Owned("Workgroup", name, xmlexport.ref_name(el, "Owner")))
        for tag in ("Application", "Bundle", "Policy"):
            for el in xmlexport.objects(root, tag):
                if tag == "Bundle" and xmlexport.is_true(el.get("disabled")):
                    continue
                owned.append(Owned(tag, el.get("name", ""), xmlexport.ref_name(el, "Owner")))
    return people, owned
