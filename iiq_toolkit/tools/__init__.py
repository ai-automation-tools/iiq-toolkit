"""One module per CLI tool. Each has NAME, HELP, configure(parser) and run(args, out)."""

from iiq_toolkit.tools import catalog_lint, orphans

TOOLS = [catalog_lint, orphans]
