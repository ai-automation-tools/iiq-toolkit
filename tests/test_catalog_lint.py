import io
import json
import unittest
from pathlib import Path

from iiq_toolkit.cli import main

CLEAN = str(Path(__file__).parent / "fixtures" / "catalog_lint" / "clean.xml")


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    code = main(["catalog-lint", *argv], out=out)
    return code, out.getvalue()


def rules_by_name(output: str) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for f in json.loads(output)["findings"]:
        found.setdefault(f["name"], set()).add(f["rule"])
    return found


class CatalogLintTest(unittest.TestCase):
    def test_demo_catches_every_planted_problem(self) -> None:
        code, out = run("--json")
        self.assertEqual(code, 1)
        found = rules_by_name(out)
        self.assertEqual(found, {
            "CN=FIN-GL-RW,OU=Groups,DC=example,DC=com": {"cryptic-name"},
            "grp-payroll-admins": {"missing-description", "missing-owner",
                                   "unclassified-privileged"},
            "LEDGER_POST": {"short-description"},
            "5f2a1c44-7b9e-4d31-9a02-1e6b5c0f9d77": {"cryptic-name", "inactive-owner", "unused"},
            "Finance Analyst": {"duplicate-name", "short-description"},
            "Finance Analyst (Legacy)": {"duplicate-name", "missing-description",
                                         "missing-owner", "unused"},
        })

    def test_quiet_on_a_clean_export(self) -> None:
        code, out = run("--source", "xml", "--input", CLEAN, "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["findings"], [])
        self.assertEqual(json.loads(out)["notes"], [])

    def test_skipped_rules_and_fail_on(self) -> None:
        all_rules = ["missing-description", "cryptic-name", "missing-owner", "inactive-owner",
                     "unclassified-privileged", "duplicate-name", "unused", "short-description"]
        skips = [a for r in all_rules for a in ("--skip-rule", r)]
        self.assertEqual(run(*skips, "--json")[0], 0)
        self.assertEqual(run("--fail-on", "never")[0], 0)

    def test_notes_when_the_export_lacks_identities(self) -> None:
        bare = Path(__file__).parent / "fixtures" / "catalog_lint" / "bare.xml"
        code, out = run("--source", "xml", "--input", str(bare), "--json")
        notes = json.loads(out)["notes"]
        self.assertEqual(len(notes), 2)

    def test_text_and_csv_output(self) -> None:
        _, text = run()
        self.assertIn("demo (fictional data)", text)
        self.assertIn("[HIGH  ] missing-owner", text)
        _, csv_out = run("--csv")
        self.assertTrue(csv_out.startswith("severity,rule,object_type,name,application,detail"))

    def test_xml_source_needs_input_and_bad_input_exits_2(self) -> None:
        self.assertEqual(run("--source", "xml")[0], 2)
        self.assertEqual(run("--source", "xml", "--input", "missing.xml")[0], 2)


if __name__ == "__main__":
    unittest.main()
