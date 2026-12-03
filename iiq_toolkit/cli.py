"""The `iiqt` command. Each ported tool adds one subcommand, listed in tools.TOOLS."""

from __future__ import annotations

import argparse
import sys
from typing import TextIO

from iiq_toolkit import __version__
from iiq_toolkit.errors import InputError
from iiq_toolkit.tools import TOOLS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="iiqt",
        description="Read-only audit and troubleshooting tools for SailPoint IdentityIQ. "
        "Every tool runs on built-in fictional data unless you give it a source.",
    )
    parser.add_argument("--version", action="version", version=f"iiqt {__version__}")
    sub = parser.add_subparsers(dest="tool", metavar="TOOL")
    for tool in TOOLS:
        doc = (tool.__doc__ or "").split("\n", 1)[-1].strip()
        p = sub.add_parser(
            tool.NAME, help=tool.HELP, description=doc,
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        tool.configure(p)
        p.set_defaults(run=tool.run)
    return parser


def main(argv: list[str] | None = None, out: TextIO | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.tool:
        parser.print_help(out or sys.stdout)
        return 0
    try:
        return args.run(args, out or sys.stdout)
    except InputError as exc:
        print(f"iiqt {args.tool}: {exc}", file=sys.stderr)
        return 2
