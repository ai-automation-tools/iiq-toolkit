import io
import json
import unittest
from pathlib import Path

from iiq_toolkit.cli import main

FIXTURES = Path(__file__).parent / "fixtures" / "retention"


def run(*argv: str) -> tuple[int, dict]:
    out = io.StringIO()
    code = main(["retention", "--json", "--fail-on", "medium", *argv], out=out)
    return code, json.loads(out.getvalue())


def found(doc: dict) -> dict[tuple[str, str], str]:
    return {(f["rule"], f["application"]): f["severity"] for f in doc["findings"]}


class RetentionTest(unittest.TestCase):
    def test_demo_catches_every_planted_problem(self) -> None:
        code, doc = run()
        self.assertEqual(code, 1)
        self.assertEqual(found(doc), {
            ("never-pruned", "identitySnapshotMaxAge"): "MEDIUM",
            ("never-pruned", "auditMaxAge"): "MEDIUM",
            ("long-retention", "certificationArchiveMaxAge"): "LOW",
        })
        self.assertEqual(doc["summary"]["settings read"], 8)  # seven known plus one extra
        self.assertIn("workItemArchiveMaxAge: 365 days", doc["notes"])

    def test_quiet_on_a_clean_single_object_export(self) -> None:
        code, doc = run("--source", "xml", "--input", str(FIXTURES / "clean.xml"))
        self.assertEqual((code, doc["findings"]), (0, []))

    def test_max_days(self) -> None:
        _, doc = run("--max-days", "2000")
        self.assertNotIn(("long-retention", "certificationArchiveMaxAge"), found(doc))
        _, doc = run("--max-days", "300")
        self.assertIn(("long-retention", "identityRequestMaxAge"), found(doc))

    def test_bad_input_exits_2(self) -> None:
        self.assertEqual(main(["retention", "--source", "xml"], out=io.StringIO()), 2)
        self.assertEqual(main(["retention", "--max-days", "0"], out=io.StringIO()), 2)
        no_config = str(Path(__file__).parent / "fixtures" / "cluster_map" / "clean.xml")
        self.assertEqual(main(["retention", "--source", "xml", "--input", no_config],
                              out=io.StringIO()), 2)


if __name__ == "__main__":
    unittest.main()
