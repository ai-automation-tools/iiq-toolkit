"""One module per CLI tool. Each has NAME, HELP, configure(parser) and run(args, out)."""

from iiq_toolkit.tools import catalog_lint, mover_residue, orphans, role_integrity, stuck_tasks

TOOLS = [catalog_lint, orphans, role_integrity, mover_residue, stuck_tasks]
