import io
import json
import unittest
from pathlib import Path

from iiq_toolkit.cli import main

FIXTURES = Path(__file__).parent / "fixtures" / "owners"


def run(*argv: str) -> tuple[int, dict]:
    out = io.StringIO()
    code = main(["owners", "--json", *argv], out=out)
    return code, json.loads(out.getvalue())


def found(doc: dict) -> dict[tuple[str, str], str]:
    return {(f["rule"], f["name"]): f["severity"] for f in doc["findings"]}


class OwnersTest(unittest.TestCase):
    def test_demo_catches_every_planted_problem(self) -> None:
        code, doc = run()
        self.assertEqual(code, 1)
        self.assertEqual(found(doc), {
            ("inactive-owner", "Finance ERP"): "HIGH",
            ("no-owner", "Treasury Analyst"): "MEDIUM",
            ("inactive-manager", "casey.nguyen"): "LOW",
        })
        self.assertEqual(doc["summary"]["workgroups"], 1)
        self.assertTrue(any("not judged: alex.romero" in n for n in doc["notes"]))

    def test_quiet_on_a_clean_export(self) -> None:
        code, doc = run("--source", "xml", "--input", str(FIXTURES / "clean.xml"))
        self.assertEqual((code, doc["findings"], doc["notes"]), (0, [], []))

    def test_bad_input_exits_2(self) -> None:
        self.assertEqual(main(["owners", "--source", "xml"], out=io.StringIO()), 2)


if __name__ == "__main__":
    unittest.main()
