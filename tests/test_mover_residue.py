import io
import json
import unittest
from pathlib import Path

from iiq_toolkit.cli import main

CLEAN = str(Path(__file__).parent / "fixtures" / "mover_residue" / "clean.xml")


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    code = main(["mover-residue", *argv], out=out)
    return code, out.getvalue()


class MoverResidueTest(unittest.TestCase):
    def test_demo_catches_every_planted_problem(self) -> None:
        code, out = run("--json")
        self.assertEqual(code, 1)
        found = {(f["name"], f["detail"].split(" ")[2]): f["severity"]
                 for f in json.loads(out)["findings"]}
        self.assertEqual(found, {
            ("riley.alvarez", "AP_PAYMENT_RUN_EXECUTE"): "HIGH",
            ("riley.alvarez", "AP_INVOICE_APPROVE"): "MEDIUM",
            ("dana.kowalski", "FIELD_SUPPORT_L2"): "LOW",
        })

    def test_quiet_on_a_clean_export(self) -> None:
        code, out = run("--source", "xml", "--input", CLEAN, "--as-of", "2026-12-01", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["findings"], [])

    def test_lookback_and_peer_floor(self) -> None:
        _, out = run("--lookback-days", "30", "--json")
        self.assertEqual({f["name"] for f in json.loads(out)["findings"]}, {"dana.kowalski"})
        _, out = run("--min-peers", "5", "--json")
        doc = json.loads(out)
        self.assertEqual(doc["findings"], [])
        self.assertIn("fewer than 5 peers", doc["notes"][0])

    def test_bad_input_exits_2(self) -> None:
        self.assertEqual(run("--source", "xml")[0], 2)
        self.assertEqual(run("--min-support", "2")[0], 2)


if __name__ == "__main__":
    unittest.main()
