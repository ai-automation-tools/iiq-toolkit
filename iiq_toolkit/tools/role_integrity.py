"""iiqt role-integrity: find role profiles that point at entitlements that no longer exist.

Reads roles (Bundle) and the entitlement catalog (ManagedAttribute) from console exports. A
role profile constraint is stale when its application and attribute have catalog entries but
none carries the value the constraint asks for. A role is also flagged when it inherits from
a role that isn't in the export. Severity follows the share of a role's constraints that are
stale: over half is high, 10% to 50% medium, anything less low; an inheritance gap is medium.

What it can't see: it only judges attributes the export's catalog covers for that application
(an application or attribute with no ManagedAttribute objects is skipped, and the report says
so), so export every ManagedAttribute. It doesn't check that a role is correct, only that the
things it references exist.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from typing import TextIO
from xml.etree.ElementTree import Element

from iiq_toolkit import report, sources
from iiq_toolkit.report import Finding, Severity
from iiq_toolkit.sources import xmlexport

NAME = "role-integrity"
HELP = "flag roles whose profiles or inheritance point at entitlements or roles that are gone"
DEMO_FILE = "roles.xml"

RULES = {"stale-profile": None, "missing-inherited-role": Severity.MEDIUM}


@dataclass
class Role:
    name: str
    type: str
    # (application, attribute, value) for every value a profile constraint asks for
    constraints: list[tuple[str, str, str]] = field(default_factory=list)
    inherits: list[str] = field(default_factory=list)


def configure(parser: argparse.ArgumentParser) -> None:
    sources.add_source_args(parser)
    report.add_output_args(parser)
    parser.add_argument(
        "--role-type", action="append", default=[], metavar="TYPE",
        help="only check roles of this type (repeat for several); default is every role",
    )


def run(args: argparse.Namespace, out: TextIO) -> int:
    roots = sources.xml_roots(args, DEMO_FILE)
    roles: list[Role] = []
    live: set[tuple[str, str, str]] = set()
    for root in roots:
        roles += [_role(el) for el in xmlexport.objects(root, "Bundle")]
        for el in xmlexport.objects(root, "ManagedAttribute"):
            live.add((xmlexport.ref_name(el, "ApplicationRef") or el.get("application", ""),
                      el.get("attribute", ""), el.get("value", "")))
    known_roles = {r.name for r in roles}
    covered = {(app, attr) for app, attr, _ in live}
    checked = [r for r in roles if not args.role_type or r.type in args.role_type]

    findings: list[Finding] = []
    unjudged: set[tuple[str, str]] = set()
    judged = 0
    for role in checked:
        stale = []
        n = 0  # this role's constraints the catalog can judge
        for app, attr, value in role.constraints:
            if (app, attr) not in covered:
                unjudged.add((app, attr))
                continue
            n += 1
            if (app, attr, value) not in live:
                stale.append((app, attr, value))
        judged += n
        if stale:
            pct = 100 * len(stale) / n
            sev = Severity.HIGH if pct > 50 else Severity.MEDIUM if pct >= 10 else Severity.LOW
            shown = "; ".join(f"{a}/{t} = {v}" for a, t, v in stale)
            findings.append(Finding(
                "stale-profile", sev, "Role", role.name, ", ".join(sorted({s[0] for s in stale})),
                f"{len(stale)} of {n} constraints ({pct:.0f}%) match no catalog entry: "
                f"{shown[:300]}",
            ))
        for parent in role.inherits:
            if parent not in known_roles:
                findings.append(Finding(
                    "missing-inherited-role", RULES["missing-inherited-role"], "Role",
                    role.name, "", f"Inherits '{parent}', which is not in the export."))

    notes = []
    if unjudged:
        notes.append("not judged, no ManagedAttribute objects in the export for: "
                     + ", ".join(f"{a}/{t}" for a, t in sorted(unjudged)))
    summary = {
        "source": args.source if args.source != "demo" else "demo (fictional data)",
        "roles checked": len(checked),
        "constraints judged": judged,
        "roles with findings": len({f.name for f in findings}),
    }
    return report.emit(args, out, "IIQ role integrity", findings, summary, notes)


# --- reading the export -----------------------------------------------------------------


def _role(el: Element) -> Role:
    role = Role(name=el.get("name", ""), type=el.get("type", ""))
    for ref in el.findall("Inheritance/Reference"):
        if ref.get("name"):
            role.inherits.append(ref.get("name", ""))
    for profile in el.findall("Profiles/Profile"):
        app = xmlexport.ref_name(profile, "ApplicationRef") or ""
        # Assumed, not verified against a live export: constraints are <Filter> elements
        # under <Constraints> with the attribute in `property` and the value either in a
        # `value` attribute (EQ) or as <String> items under <Value> (CONTAINS_ALL and kin).
        for flt in profile.iter("Filter"):
            attr = flt.get("property", "")
            values = [flt.get("value", "")] if flt.get("value") else [
                (s.text or "").strip() for s in flt.iter("String")]
            role.constraints += [(app, attr, v) for v in values if app and attr and v]
    return role
