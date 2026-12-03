"""The `iiqt` command. Each ported tool adds one subcommand here."""

from __future__ import annotations

import argparse

from iiq_toolkit import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="iiqt",
        description="Read-only audit and troubleshooting tools for SailPoint IdentityIQ.",
    )
    parser.add_argument("--version", action="version", version=f"iiqt {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    build_parser().parse_args(argv)
    return 0
