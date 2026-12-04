"""iiqt orphans: accounts that outlived their owner, and accounts with no owner at all.

Flags every account that is still active (not disabled) on an identity that is inactive, or
whose termination date has passed (with --termination-attribute), and every account
IdentityIQ never correlated to a real identity. The high findings are a draft disable list
for a human to review. iiqt changes nothing.

Reads console exports (Identity objects with their Links), or the SCIM 2.0 API
(/scim/v2/Users and /scim/v2/Accounts, read-only).

What it can't see: SCIM doesn't say whether an account was correlated, so uncorrelated
accounts need --source xml. Service accounts usually have no human owner by design; leave
them out with --ignore.
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from datetime import date
from typing import Any, TextIO
from xml.etree.ElementTree import Element

from iiq_toolkit import report, sources
from iiq_toolkit.errors import InputError
from iiq_toolkit.report import Finding, Severity
from iiq_toolkit.sources import rest, xmlexport

NAME = "orphans"
HELP = "flag active accounts on leavers, and accounts never correlated to an identity"
DEMO_FILE = "orphans.xml"
SAILPOINT_USER = "urn:ietf:params:scim:schemas:sailpoint:1.0:User"


@dataclass
class Account:
    application: str
    native_identity: str
    active: bool
    owner: str  # identity name
    owner_inactive: bool
    correlated: bool | None  # None when the source can't say
    terminated_on: date | None = None


def configure(parser: argparse.ArgumentParser) -> None:
    sources.add_source_args(parser, rest=True)
    report.add_output_args(parser)
    parser.add_argument(
        "--termination-attribute", metavar="NAME",
        help="identity attribute holding a termination date (YYYY-MM-DD...); an identity "
        "past it counts as a leaver even if still active",
    )
    parser.add_argument(
        "--as-of", type=date.fromisoformat, default=None, metavar="YYYY-MM-DD",
        help="the date to judge termination dates against (default: today)",
    )
    parser.add_argument(
        "--ignore", action="append", default=[], type=_regex, metavar="REGEX",
        help="skip accounts whose native identity matches, e.g. service accounts; repeatable",
    )


def run(args: argparse.Namespace, out: TextIO) -> int:
    notes: list[str] = []
    if args.source == "rest":
        client = rest.ReadOnlyClient(rest.load_settings())
        accounts = accounts_from_scim(client, args.termination_attribute)
        notes.append("uncorrelated accounts not checked: SCIM doesn't expose correlation")
    else:
        accounts = accounts_from_exports(sources.xml_roots(args, DEMO_FILE),
                                         args.termination_attribute)
    as_of = args.as_of or date.today()
    kept = [a for a in accounts if not any(p.search(a.native_identity) for p in args.ignore)]
    findings = check(kept, as_of)
    summary = {
        "source": args.source if args.source != "demo" else "demo (fictional data)",
        "accounts checked": len(kept),
        "ignored": len(accounts) - len(kept),
        "as of": as_of.isoformat(),
    }
    if any(f.severity is Severity.HIGH for f in findings):
        notes.append("the high findings are a draft disable list: review each one; "
                     "iiqt changed nothing")
    return report.emit(args, out, "IIQ orphan accounts", findings, summary, notes)


def check(accounts: list[Account], as_of: date) -> list[Finding]:
    findings: list[Finding] = []
    for a in accounts:
        if a.correlated is False:
            findings.append(Finding(
                "uncorrelated-account", Severity.MEDIUM, "Account", a.native_identity,
                a.application, "Never correlated to a real identity, so nobody owns it.",
            ))
            continue
        if not a.active:
            continue
        if a.owner_inactive:
            why = f"Still active, but its owner '{a.owner}' is inactive."
        elif a.terminated_on and a.terminated_on <= as_of:
            why = f"Still active, but its owner '{a.owner}' left on {a.terminated_on}."
        else:
            continue
        findings.append(Finding("leaver-active-account", Severity.HIGH, "Account",
                                a.native_identity, a.application, why))
    return findings


# --- console exports --------------------------------------------------------------------
# Assumed, not verified against a live export: Identity carries `inactive` and `correlated`
# attributes and nests its accounts as <Links><Link nativeIdentity=...>; a disabled account
# has IIQDisabled=true in its attributes. A Link exported on its own points back with
# <IdentityRef>.


def accounts_from_exports(roots: list[Element], term_attr: str | None) -> list[Account]:
    identities: dict[str, Element] = {}
    links: list[tuple[Element, str]] = []
    for root in roots:
        for ident in xmlexport.objects(root, "Identity"):
            name = ident.get("name", "")
            identities[name] = ident
            links += [(link, name) for link in ident.findall("Links/Link")]
        for link in xmlexport.objects(root, "Link"):
            links.append((link, xmlexport.ref_name(link, "IdentityRef") or ""))

    accounts = []
    for link, owner in links:
        ident = identities.get(owner)
        disabled = xmlexport.attribute_entries(link).get("IIQDisabled")
        accounts.append(Account(
            application=xmlexport.ref_name(link, "ApplicationRef") or "",
            native_identity=link.get("nativeIdentity", ""),
            active=not (disabled is not None and xmlexport.is_true(disabled.get("value"))),
            owner=owner,
            owner_inactive=ident is not None and xmlexport.is_true(ident.get("inactive")),
            correlated=None if ident is None or ident.get("correlated") is None
            else xmlexport.is_true(ident.get("correlated")),
            terminated_on=_xml_term_date(ident, term_attr),
        ))
    return accounts


def _xml_term_date(ident: Element | None, attr: str | None) -> date | None:
    if ident is None or not attr:
        return None
    entry = xmlexport.attribute_entries(ident).get(attr)
    return _parse_date(entry.get("value") if entry is not None else None)


# --- SCIM ------------------------------------------------------------------------------
# From the public SCIM API reference: a User has `active`; an Account has `active`,
# `nativeIdentity`, and `application` and `identity` references with `value` and
# `displayName`. A custom termination attribute, when configured, may sit on the User or
# in its SailPoint extension.


def accounts_from_scim(client: rest.ReadOnlyClient, term_attr: str | None) -> list[Account]:
    users = {u.get("id"): u for u in client.scim_resources("Users")}
    accounts = []
    for acct in client.scim_resources("Accounts"):
        owner_ref = acct.get("identity") or {}
        user = users.get(owner_ref.get("value"))
        if user is None:
            raise InputError(f"account {acct.get('id')} points at a user the API didn't list")
        accounts.append(Account(
            application=(acct.get("application") or {}).get("displayName", ""),
            native_identity=acct.get("nativeIdentity", ""),
            active=acct.get("active") is not False,
            owner=user.get("userName") or owner_ref.get("displayName", ""),
            owner_inactive=user.get("active") is False,
            correlated=None,
            terminated_on=_scim_term_date(user, term_attr),
        ))
    return accounts


def _scim_term_date(user: dict[str, Any], attr: str | None) -> date | None:
    if not attr:
        return None
    value = user.get(attr, (user.get(SAILPOINT_USER) or {}).get(attr))
    return _parse_date(value if isinstance(value, str) else None)


def _parse_date(value: str | None) -> date | None:
    try:
        return date.fromisoformat((value or "").strip()[:10])
    except ValueError:
        return None


def _regex(text: str) -> re.Pattern[str]:
    try:
        return re.compile(text)
    except re.error as exc:
        raise argparse.ArgumentTypeError(f"bad regex {text!r}: {exc}") from exc
