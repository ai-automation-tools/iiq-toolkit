import io
import json
import unittest
from pathlib import Path

from iiq_toolkit.cli import main

CLEAN = str(Path(__file__).parent / "fixtures" / "role_integrity" / "clean.xml")


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    code = main(["role-integrity", *argv], out=out)
    return code, out.getvalue()


class RoleIntegrityTest(unittest.TestCase):
    def test_demo_catches_every_planted_problem(self) -> None:
        code, out = run("--json")
        self.assertEqual(code, 1)
        doc = json.loads(out)
        found = {f["name"]: (f["rule"], f["severity"]) for f in doc["findings"]}
        self.assertEqual(found, {
            "Finance Controller": ("stale-profile", "HIGH"),
            "Payroll Admin": ("stale-profile", "MEDIUM"),
            "Support Agent": ("stale-profile", "MEDIUM"),
            "Regional Lead": ("missing-inherited-role", "MEDIUM"),
        })
        self.assertIn("3 of 4 constraints (75%)", doc["findings"][0]["detail"])
        self.assertEqual(len(doc["notes"]), 1)
        self.assertIn("Wiki/group", doc["notes"][0])

    def test_quiet_on_a_clean_export(self) -> None:
        code, out = run("--source", "xml", "--input", CLEAN, "--json")
        self.assertEqual(code, 0)
        doc = json.loads(out)
        self.assertEqual(doc["findings"], [])
        self.assertEqual(doc["notes"], [])

    def test_role_type_filter_and_fail_on(self) -> None:
        _, out = run("--role-type", "business", "--json")
        self.assertEqual([f["name"] for f in json.loads(out)["findings"]], ["Regional Lead"])
        self.assertEqual(run("--fail-on", "never")[0], 0)

    def test_bad_input_exits_2(self) -> None:
        self.assertEqual(run("--source", "xml")[0], 2)


if __name__ == "__main__":
    unittest.main()
