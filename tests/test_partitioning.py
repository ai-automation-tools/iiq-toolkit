import io
import json
import unittest
from pathlib import Path

from iiq_toolkit.cli import main

FIXTURES = Path(__file__).parent / "fixtures" / "partitioning"


def run(*argv: str) -> tuple[int, dict]:
    out = io.StringIO()
    code = main(["partitioning", "--json", *argv], out=out)
    return code, json.loads(out.getvalue())


def found(doc: dict) -> dict[str, tuple[str, str]]:
    return {f["name"]: (f["severity"], f["application"]) for f in doc["findings"]}


class PartitioningTest(unittest.TestCase):
    def test_demo_catches_every_planted_problem(self) -> None:
        code, doc = run()
        self.assertEqual(code, 1)
        self.assertEqual(found(doc), {
            "Refresh Identity Cube": ("MEDIUM", "iiq-app01, iiq-app02"),
            "Aggregate Legacy Mainframe": ("HIGH", "iiq-app03"),
        })
        self.assertEqual(doc["summary"]["aggregation and refresh definitions"], 5)
        self.assertTrue(any("Aggregate Ticketing" in n for n in doc["notes"]))

    def test_quiet_on_a_clean_export(self) -> None:
        code, doc = run("--source", "xml", "--input", str(FIXTURES / "clean.xml"))
        self.assertEqual((code, doc["findings"]), (0, []))

    def test_hours(self) -> None:
        _, doc = run("--hours", "1")
        self.assertEqual(found(doc)["Refresh Identity Cube"][0], "HIGH")
        _, doc = run("--hours", "4")
        self.assertEqual(set(found(doc)), {"Aggregate Legacy Mainframe"})

    def test_bad_input_exits_2(self) -> None:
        self.assertEqual(main(["partitioning", "--source", "xml"], out=io.StringIO()), 2)
        self.assertEqual(main(["partitioning", "--hours", "0"], out=io.StringIO()), 2)


if __name__ == "__main__":
    unittest.main()
