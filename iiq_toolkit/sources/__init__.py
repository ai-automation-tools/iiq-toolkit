"""The shared input layer: every tool reads IdentityIQ objects through here.

Three sources:

- ``demo``: fictional exports shipped in ``iiq_toolkit/demo/``, each planting the problem
  its tool catches. Needs no setup.
- ``xml``: files the user exported with ``iiq console`` (``export -clean <file> <Class>``).
- ``rest``: read-only GET calls to IdentityIQ's SCIM 2.0 API (see ``rest.py``), for the
  tools that support it.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from xml.etree.ElementTree import Element

from iiq_toolkit.errors import InputError
from iiq_toolkit.sources import xmlexport

__all__ = ["DEMO_DIR", "InputError", "add_source_args", "instant", "xml_roots"]

DEMO_DIR = Path(__file__).resolve().parent.parent / "demo"


def add_source_args(parser: argparse.ArgumentParser, *, rest: bool = False) -> None:
    choices = ["demo", "xml", "rest"] if rest else ["demo", "xml"]
    parser.add_argument(
        "--source",
        choices=choices,
        default="demo",
        help="where to read from: built-in fictional data (default), console exports"
        + (", or the SCIM API" if rest else ""),
    )
    parser.add_argument(
        "--input",
        action="append",
        type=Path,
        default=[],
        metavar="FILE",
        help="an `iiq console` export to read with --source xml; repeat for several files",
    )


def xml_roots(args: argparse.Namespace, demo_file: str) -> list[Element]:
    """The root element of each export the tool should read."""
    if args.source == "demo":
        paths = [DEMO_DIR / demo_file]
    elif args.input:
        paths = args.input
    else:
        raise InputError("--source xml needs at least one --input FILE")
    return [xmlexport.parse(p) for p in paths]


def instant(text: str) -> datetime:
    """argparse type for --as-of: a date or date-time, UTC unless an offset is given."""
    moment = xmlexport.parse_time(text)
    if moment is None or text.strip().isdigit():
        raise argparse.ArgumentTypeError(f"not a date or date-time: {text!r}")
    return moment
