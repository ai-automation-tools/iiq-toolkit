"""iiqt catalog-lint: score the access-request catalog for what confuses requesters.

Reads requestable entitlements (ManagedAttribute) and enabled roles (Bundle) from console
exports and flags the entries a requester can't make sense of or an approval can't reach:
no description, a raw DN or GUID for a name, no owner or an inactive one, a privileged-looking
entry with no classification, duplicate names, and entries nobody holds.

What it can't see: which role types your deployment makes requestable (the export doesn't
say), so every enabled role is checked. Owner status needs the owners' Identity objects in
the export, and holder counts need IdentityEntitlement objects; without them those two
rules are skipped and the report says so.
"""

from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TextIO
from xml.etree.ElementTree import Element

from iiq_toolkit import report, sources
from iiq_toolkit.report import Finding, Severity
from iiq_toolkit.sources import xmlexport

NAME = "catalog-lint"
HELP = "flag request-catalog entries requesters can't understand or approvals can't reach"
DEMO_FILE = "catalog.xml"

RULES = {
    "missing-description": Severity.HIGH,
    "cryptic-name": Severity.HIGH,
    "missing-owner": Severity.HIGH,
    "inactive-owner": Severity.HIGH,
    "unclassified-privileged": Severity.MEDIUM,
    "duplicate-name": Severity.MEDIUM,
    "unused": Severity.MEDIUM,
    "short-description": Severity.LOW,
}

DEFAULT_PRIVILEGED_WORDS = "admin,root,owner,privileged,superuser,sudo,dba,break-glass"

_DN = re.compile(r"(?:^|,)\s*(?:CN|OU|DC|O)=", re.IGNORECASE)
_GUID = re.compile(r"^\{?[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\}?$", re.IGNORECASE)
_SID = re.compile(r"^S-1-\d+(?:-\d+)+$", re.IGNORECASE)


@dataclass
class Item:
    kind: str  # "Entitlement" or "Role"
    name: str  # the entitlement value, or the role name
    display_name: str | None
    description: str | None
    application: str
    owner: str | None
    classifications: list[str] = field(default_factory=list)

    @property
    def shown(self) -> str:
        return self.display_name or self.name


def configure(parser: argparse.ArgumentParser) -> None:
    sources.add_source_args(parser)
    report.add_output_args(parser)
    parser.add_argument(
        "--skip-rule", action="append", default=[], choices=sorted(RULES), metavar="RULE",
        help="turn a rule off; repeat for several (" + ", ".join(RULES) + ")",
    )
    parser.add_argument(
        "--min-description", type=int, default=25, metavar="N",
        help="descriptions shorter than N characters get a short-description finding (25)",
    )
    parser.add_argument(
        "--privileged-words", default=DEFAULT_PRIVILEGED_WORDS, metavar="LIST",
        help="comma-separated words that make an entry look privileged",
    )


def run(args: argparse.Namespace, out: TextIO) -> int:
    roots = sources.xml_roots(args, DEMO_FILE)
    catalog = Catalog.from_exports(roots)
    findings, notes = lint(catalog, args)
    summary = {
        "source": args.source if args.source != "demo" else "demo (fictional data)",
        "catalog entries checked": len(catalog.items),
        "clean entries": len(catalog.items) - len({(f.object_type, f.application, f.name)
                                                  for f in findings}),
    }
    return report.emit(args, out, "IIQ catalog lint", findings, summary, notes)


class Catalog:
    def __init__(self) -> None:
        self.items: list[Item] = []
        self.inactive: dict[str, bool] = {}  # identity name -> inactive
        self.holders: Counter[tuple[str, str]] | None = None

    @classmethod
    def from_exports(cls, roots: list[Element]) -> Catalog:
        cat = cls()
        for root in roots:
            for el in _objects(root, "Identity"):
                cat.inactive[el.get("name", "")] = xmlexport.is_true(el.get("inactive"))
            for el in _objects(root, "ManagedAttribute"):
                if xmlexport.is_true(el.get("requestable")):
                    cat.items.append(_entitlement(el))
            for el in _objects(root, "Bundle"):
                if not xmlexport.is_true(el.get("disabled")):
                    cat.items.append(_role(el))
            held = _objects(root, "IdentityEntitlement")
            if held:
                cat.holders = cat.holders if cat.holders is not None else Counter()
                for el in held:
                    cat.holders[_holding_key(el)] += 1
        return cat


def lint(cat: Catalog, args: argparse.Namespace) -> tuple[list[Finding], list[str]]:
    on = {rule for rule in RULES if rule not in args.skip_rule}
    words = [w.strip().lower() for w in args.privileged_words.split(",") if w.strip()]
    findings: list[Finding] = []
    notes: list[str] = []

    def add(rule: str, item: Item, detail: str) -> None:
        if rule in on:
            findings.append(Finding(rule, RULES[rule], item.kind, item.name, item.application,
                                    detail))

    for item in cat.items:
        desc = (item.description or "").strip()
        if not desc:
            add("missing-description", item, "Requesters see no description.")
        elif len(desc) < args.min_description or _norm(desc) == _norm(item.shown):
            add("short-description", item,
                f"The description is {len(desc)} characters or repeats the name.")

        if _cryptic(item):
            add("cryptic-name", item, f"Requesters see a raw name: '{item.shown[:80]}'.")

        if not item.owner:
            add("missing-owner", item,
                "No owner: approvals fall back to the application owner or stall.")
        elif cat.inactive.get(item.owner):
            add("inactive-owner", item,
                f"The owner '{item.owner}' is inactive, so approvals route to a leaver.")

        text = f"{_norm(item.name)} {_norm(item.display_name)}"
        if not item.classifications and any(w in text for w in words):
            add("unclassified-privileged", item,
                "Looks privileged but has no classification, so classification-based "
                "reviews and filters miss it.")

        if cat.holders is not None and cat.holders[_item_key(item)] == 0:
            add("unused", item, "Nobody holds it; it may be a leftover catalog entry.")

    groups: defaultdict[str, list[Item]] = defaultdict(list)
    for item in cat.items:
        groups[_norm(item.shown)].append(item)
    for group in groups.values():
        for item in group if len(group) > 1 else []:
            others = ", ".join(_label(o) for o in group if o is not item)
            add("duplicate-name", item, f"Shares its display name with {others[:120]}.")

    if not cat.inactive and "inactive-owner" in on:
        notes.append("inactive-owner skipped: no Identity objects in the export")
    if cat.holders is None and "unused" in on:
        notes.append("unused skipped: no IdentityEntitlement objects in the export")
    return findings, notes


# --- reading the export -----------------------------------------------------------------


def _objects(root: Element, tag: str) -> list[Element]:
    """Top-level objects of a class; an export of a single object has it as the root."""
    return [root] if root.tag == tag else root.findall(tag)


def _entitlement(el: Element) -> Item:
    return Item(
        kind="Entitlement",
        name=el.get("value", ""),
        display_name=el.get("displayName") or None,
        description=xmlexport.description(el),
        application=xmlexport.ref_name(el, "ApplicationRef") or "",
        owner=xmlexport.ref_name(el, "Owner"),
        classifications=xmlexport.classifications(el),
    )


def _role(el: Element) -> Item:
    return Item(
        kind="Role",
        name=el.get("name", ""),
        display_name=el.get("displayName") or None,
        description=xmlexport.description(el),
        application="",
        owner=xmlexport.ref_name(el, "Owner"),
        classifications=xmlexport.classifications(el),
    )


# Assumed, not verified against a live export: an IdentityEntitlement records one holding,
# with the entitlement value in `value` and its application in ApplicationRef; role
# holdings use name="assignedRoles" or "detectedRoles" with the role name as the value.
_ROLE_HOLDINGS = {"assignedRoles", "detectedRoles"}


def _holding_key(el: Element) -> tuple[str, str]:
    if el.get("name") in _ROLE_HOLDINGS:
        return ("", el.get("value", ""))
    return (xmlexport.ref_name(el, "ApplicationRef") or "", el.get("value", ""))


def _label(item: Item) -> str:
    return f"{item.application}:{item.name}" if item.application else item.name


def _item_key(item: Item) -> tuple[str, str]:
    return (item.application, item.name)


# --- rules helpers ----------------------------------------------------------------------


def _norm(text: str | None) -> str:
    return " ".join((text or "").split()).lower()


def _cryptic(item: Item) -> bool:
    shown = item.shown.strip()
    # An entitlement whose display name was never set shows its raw value.
    if item.kind == "Entitlement" and (not item.display_name or shown == item.name):
        return True
    return bool(_DN.search(shown) or _GUID.match(shown) or _SID.match(shown))
