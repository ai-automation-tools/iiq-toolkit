"""tools.json lists every tool, and only real ones: the homepage draws its cards from it."""

import json
import unittest
from pathlib import Path

from iiq_toolkit.tools import TOOLS

ROOT = Path(__file__).resolve().parent.parent
FIELDS = {"id", "name", "kind", "summary", "docs", "demo", "source"}
OPTIONAL = {"question", "icon", "color"}


class ToolsManifestTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tools = json.loads((ROOT / "tools.json").read_text(encoding="utf-8"))["tools"]

    def test_entries_are_well_formed(self) -> None:
        ids = [t["id"] for t in self.tools]
        self.assertEqual(len(ids), len(set(ids)), "duplicate id in tools.json")
        for t in self.tools:
            self.assertTrue(FIELDS <= set(t) <= FIELDS | OPTIONAL, t["id"])
            self.assertIn(t["kind"], {"CLI", "Browser"}, t["id"])
            self.assertTrue((ROOT / t["source"]).is_file(), f"{t['id']}: no {t['source']}")

    def test_lists_every_tool_in_the_code(self) -> None:
        by_kind = {k: {t["id"] for t in self.tools if t["kind"] == k} for k in ("CLI", "Browser")}
        self.assertEqual(by_kind["CLI"], {m.NAME for m in TOOLS})
        self.assertEqual(by_kind["Browser"],
                         {p.name for p in (ROOT / "site" / "tools").iterdir() if p.is_dir()})

    def test_readme_table_links_every_guide(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for t in self.tools:
            self.assertIn(f"/docs/{t['docs']})", readme, f"{t['id']} has no README row")


if __name__ == "__main__":
    unittest.main()
