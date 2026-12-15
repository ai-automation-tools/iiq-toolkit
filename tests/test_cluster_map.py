import io
import json
import unittest
from pathlib import Path

from iiq_toolkit.cli import main

FIXTURES = Path(__file__).parent / "fixtures" / "cluster_map"


def run(*argv: str) -> tuple[int, dict]:
    out = io.StringIO()
    code = main(["cluster-map", "--json", *argv], out=out)
    return code, json.loads(out.getvalue())


def found(doc: dict) -> dict[tuple[str, str], str]:
    return {(f["rule"], f["name"]): f["severity"] for f in doc["findings"]}


class ClusterMapTest(unittest.TestCase):
    def test_demo_catches_every_planted_problem(self) -> None:
        code, doc = run()
        self.assertEqual(code, 1)
        self.assertEqual(found(doc), {
            ("service-down", "ResourceEvent"): "HIGH",
            ("stale-server", "iiq-app03"): "HIGH",
            ("single-host", "FullText"): "MEDIUM",
            ("unknown-host", "Request"): "LOW",
        })
        self.assertEqual(doc["summary"]["live servers"], 2)
        self.assertTrue(any(n.startswith("iiq-app03 (stale") for n in doc["notes"]))

    def test_quiet_on_a_clean_export_with_epoch_dates(self) -> None:
        code, doc = run("--source", "xml", "--input", str(FIXTURES / "clean.xml"),
                        "--as-of", "2026-12-01T06:00Z")
        self.assertEqual((code, doc["findings"]), (0, []))
        self.assertIn("node-old (inactive, heartbeat 765d ago): no services", doc["notes"])

    def test_a_looser_heartbeat_window_revives_the_stale_server(self) -> None:
        _, doc = run("--stale-minutes", "240")
        # iiq-app03 is live again, so its service is merely pinned, like full-text indexing.
        self.assertEqual(set(found(doc)), {("single-host", "ResourceEvent"),
                                           ("single-host", "FullText"),
                                           ("unknown-host", "Request")})

    def test_bad_input_exits_2(self) -> None:
        self.assertEqual(main(["cluster-map", "--source", "xml"], out=io.StringIO()), 2)
        self.assertEqual(main(["cluster-map", "--stale-minutes", "0"], out=io.StringIO()), 2)


if __name__ == "__main__":
    unittest.main()
