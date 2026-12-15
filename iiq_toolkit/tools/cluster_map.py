"""iiqt cluster-map: which service runs on which server, and which run nowhere.

Every IdentityIQ server records a heartbeat, and every service (task scheduling, request
processing and the rest) names the hosts it may run on. A service whose only host is down
doesn't fail loudly: tasks or requests just stop being picked up. A service pinned to one
host is a single point of failure even while everything is up.

Rules: a server whose heartbeat is older than --stale-minutes (10) is stale (high). A service
with no live host, because its hosts are missing from the export, marked inactive or stale,
runs nowhere (high). A service with one live host while the cluster has more is pinned
(medium). A service that names a server the export doesn't hold is flagged low when other
hosts still cover it. The map itself (each server, its heartbeat and its services) prints
as notes. It changes no host list.

Reads console exports (Server, ServiceDefinition).

What it can't see: thread counts per server aren't read, because no export attribute for
them is documented; a service's own enabled or suspended state isn't judged.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import TextIO
from xml.etree.ElementTree import Element

from iiq_toolkit import report, sources
from iiq_toolkit.errors import InputError
from iiq_toolkit.report import Finding, Severity
from iiq_toolkit.sources import xmlexport

NAME = "cluster-map"
HELP = "map services to servers and flag services pinned to one host or running nowhere"
DEMO_FILE = "cluster.xml"
DEMO_AS_OF = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)  # the demo's dates are fixed
EVERY_HOST = {"", "global"}  # assumed: no host list, or "global", means every server


@dataclass
class Server:
    name: str
    heartbeat: datetime | None
    inactive: bool


@dataclass
class Service:
    name: str
    hosts: list[str]  # empty means every server


def configure(parser: argparse.ArgumentParser) -> None:
    sources.add_source_args(parser)
    report.add_output_args(parser)
    parser.add_argument(
        "--stale-minutes", type=float, default=10.0, metavar="M",
        help="a heartbeat older than M minutes marks a server down (default 10)",
    )
    parser.add_argument(
        "--as-of", type=sources.instant, default=None, metavar="YYYY-MM-DD[THH:MM]",
        help="the moment to judge against, UTC unless an offset is given (default: now)",
    )


def run(args: argparse.Namespace, out: TextIO) -> int:
    if args.stale_minutes <= 0:
        raise InputError("--stale-minutes must be above zero")
    servers, services = from_exports(sources.xml_roots(args, DEMO_FILE))
    if not servers:
        raise InputError("no Server objects in the export")
    as_of = args.as_of or (DEMO_AS_OF if args.source == "demo" else datetime.now(timezone.utc))
    stale = timedelta(minutes=args.stale_minutes)
    live = {s.name for s in servers.values() if is_live(s, as_of, stale)}
    findings = check(servers, services, live, as_of)
    notes = cluster_map(servers, services, live, as_of)
    summary = {
        "source": args.source if args.source != "demo" else "demo (fictional data)",
        "servers": len(servers),
        "live servers": len(live),
        "services": len(services),
        "as of": as_of.strftime("%Y-%m-%d %H:%M UTC"),
    }
    return report.emit(args, out, "IIQ cluster map", findings, summary, notes)


def is_live(server: Server, as_of: datetime, stale: timedelta) -> bool:
    return (not server.inactive and server.heartbeat is not None
            and as_of - server.heartbeat <= stale)


def hosts_of(service: Service, servers: dict[str, Server]) -> list[str]:
    """The servers a service may run on: its own list, or every server not marked inactive."""
    return service.hosts or sorted(n for n, s in servers.items() if not s.inactive)


def check(
    servers: dict[str, Server], services: list[Service], live: set[str], as_of: datetime
) -> list[Finding]:
    findings: list[Finding] = []
    for s in servers.values():
        if s.inactive or s.name in live:
            continue
        seen = f"last heartbeat {_ago(as_of - s.heartbeat)} ago" if s.heartbeat else "no heartbeat"
        findings.append(Finding("stale-server", Severity.HIGH, "Server", s.name, "",
                                f"Not marked inactive, but {seen}: it may be down."))
    for svc in services:
        hosts = hosts_of(svc, servers)
        up = [h for h in hosts if h in live]
        unknown = [h for h in svc.hosts if h not in servers]
        scope = ", ".join(svc.hosts) or "every server"
        if not up:
            among = f"among {scope}" if svc.hosts else "in the cluster"
            findings.append(Finding("service-down", Severity.HIGH, "ServiceDefinition", svc.name,
                                    scope, f"No live host {among}: it runs nowhere."))
            continue
        if len(up) == 1 and len(live) > 1:
            findings.append(Finding(
                "single-host", Severity.MEDIUM, "ServiceDefinition", svc.name, up[0],
                f"Only {up[0]} runs it while {len(live)} servers are live: losing that one "
                "server stops the service."))
        if unknown:
            findings.append(Finding(
                "unknown-host", Severity.LOW, "ServiceDefinition", svc.name, ", ".join(unknown),
                "Names a server the export doesn't hold (renamed, removed, or not exported)."))
    return findings


def cluster_map(
    servers: dict[str, Server], services: list[Service], live: set[str], as_of: datetime
) -> list[str]:
    lines = []
    for s in sorted(servers.values(), key=lambda s: s.name):
        state = ("inactive" if s.inactive else "live" if s.name in live else "stale")
        beat = f"heartbeat {_ago(as_of - s.heartbeat)} ago" if s.heartbeat else "no heartbeat"
        names = [svc.name for svc in services if s.name in hosts_of(svc, servers)]
        lines.append(f"{s.name} ({state}, {beat}): {', '.join(names) or 'no services'}")
    return lines


# --- console exports --------------------------------------------------------------------
# Assumed, not verified against a live export: a Server carries `heartbeat` and `inactive`
# attributes; a ServiceDefinition carries `hosts`, a comma-separated list of server names,
# where an empty list or "global" means every server. Dates may be epoch milliseconds or
# ISO 8601; both are read.


def from_exports(roots: list[Element]) -> tuple[dict[str, Server], list[Service]]:
    servers: dict[str, Server] = {}
    services: list[Service] = []
    for root in roots:
        for el in xmlexport.objects(root, "Server"):
            name = el.get("name", "")
            servers[name] = Server(name, xmlexport.parse_time(el.get("heartbeat")),
                                   xmlexport.is_true(el.get("inactive")))
        for el in xmlexport.objects(root, "ServiceDefinition"):
            raw = (el.get("hosts") or "").strip()
            hosts = [] if raw.lower() in EVERY_HOST else [
                h.strip() for h in raw.split(",") if h.strip()]
            services.append(Service(el.get("name", ""), hosts))
    return servers, services


def _ago(span: timedelta) -> str:
    minutes = span.total_seconds() / 60
    if minutes < 60:
        return f"{minutes:.0f}m"
    return f"{minutes / 60:.1f}h" if minutes < 48 * 60 else f"{minutes / 1440:.0f}d"
