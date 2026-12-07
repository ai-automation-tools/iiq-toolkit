import io
import json
import os
import unittest
from pathlib import Path
from unittest import mock

from iiq_toolkit.cli import main

FIXTURES = Path(__file__).parent / "fixtures" / "stuck_tasks"
AS_OF = "2026-12-01T06:00Z"


def run(*argv: str) -> tuple[int, dict]:
    out = io.StringIO()
    code = main(["stuck-tasks", "--json", *argv], out=out)
    return code, json.loads(out.getvalue())


def severities(doc: dict) -> dict[str, str]:
    return {f["application"]: f["severity"] for f in doc["findings"]}


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def scim_opener(req, **_kw):
    assert req.get_method() == "GET"
    assert "/scim/v2/TaskResults" in req.full_url
    return FakeResponse((FIXTURES / "scim_page.json").read_bytes())


class StuckTasksTest(unittest.TestCase):
    def test_demo_catches_every_planted_problem(self) -> None:
        code, doc = run()
        self.assertEqual(code, 1)
        self.assertEqual(severities(doc), {
            "Aggregate Directory (delta)": "HIGH",
            "Aggregate Legacy Mainframe": "HIGH",
            "Refresh Identity Cube": "MEDIUM",
            "Aggregate Ticketing": "LOW",
        })
        self.assertEqual(doc["summary"]["running results"], 5)
        self.assertTrue(any("terminated nothing" in n for n in doc["notes"]))

    def test_quiet_on_a_clean_export_with_epoch_dates(self) -> None:
        code, doc = run("--source", "xml", "--input", str(FIXTURES / "clean.xml"), "--as-of", AS_OF)
        self.assertEqual((code, doc["findings"]), (0, []))
        self.assertEqual(doc["summary"]["running results"], 1)

    def test_thresholds(self) -> None:
        # A wider lookahead pulls the cube refresh's Thursday run into range.
        _, doc = run("--lookahead-hours", "48")
        self.assertEqual(severities(doc)["Refresh Identity Cube"], "HIGH")
        # A looser limit clears the result that has no average to judge by.
        _, doc = run("--max-hours", "48")
        self.assertNotIn("Aggregate Legacy Mainframe", severities(doc))
        # Later, the 08:00 run has come and gone.
        _, doc = run("--as-of", "2026-12-01T09:00Z")
        detail = next(f["detail"] for f in doc["findings"]
                      if f["application"] == "Aggregate Directory (delta)")
        self.assertIn("likely cancelled", detail)

    def test_scim_source_judges_by_max_hours(self) -> None:
        env = {**{k: v for k, v in os.environ.items() if not k.startswith("IIQ_")},
               "IIQ_BASE_URL": "https://iiq.example.com/identityiq", "IIQ_TOKEN": "t"}  # noqa: S106 - fake
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch("urllib.request.urlopen", scim_opener):
            code, doc = run("--source", "rest", "--as-of", AS_OF)
        self.assertEqual(code, 0)  # medium only, below the default --fail-on high
        self.assertEqual(severities(doc), {"Aggregate Directory (delta)": "MEDIUM"})
        self.assertTrue(any("SCIM has no task definitions" in n for n in doc["notes"]))

    def test_bad_input_exits_2(self) -> None:
        self.assertEqual(main(["stuck-tasks", "--source", "xml"], out=io.StringIO()), 2)
        self.assertEqual(main(["stuck-tasks", "--multiplier", "0"], out=io.StringIO()), 2)


if __name__ == "__main__":
    unittest.main()
