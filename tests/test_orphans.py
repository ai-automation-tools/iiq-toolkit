import io
import json
import os
import unittest
from pathlib import Path
from unittest import mock

from iiq_toolkit.cli import main

FIXTURES = Path(__file__).parent / "fixtures" / "orphans"


def run(*argv: str) -> tuple[int, list[tuple[str, str, str]], dict]:
    out = io.StringIO()
    code = main(["orphans", "--json", "--as-of", "2026-12-01", *argv], out=out)
    doc = json.loads(out.getvalue())
    found = sorted((f["rule"], f["application"], f["name"]) for f in doc["findings"])
    return code, found, doc


def env_without_iiq(**extra: str) -> dict[str, str]:
    """The real environment minus IIQ_* (OpenSSL on Windows needs SYSTEMROOT and friends)."""
    return {**{k: v for k, v in os.environ.items() if not k.startswith("IIQ_")}, **extra}


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def scim_opener():
    pages = json.loads((FIXTURES / "scim_pages.json").read_text())
    served = {"Users": 0, "Accounts": 0}

    def opener(req, **_kw):
        assert req.get_method() == "GET"
        resource = req.full_url.split("/scim/v2/")[1].split("?")[0]
        page = pages[resource][served[resource]]
        served[resource] += 1
        return FakeResponse(json.dumps(page).encode())

    return opener


class OrphansTest(unittest.TestCase):
    def test_demo_catches_leavers_and_uncorrelated_accounts(self) -> None:
        code, found, doc = run()
        self.assertEqual(code, 1)
        self.assertEqual(found, [
            ("leaver-active-account", "Directory", "CN=Blake Ortiz,OU=Staff,DC=example,DC=com"),
            ("leaver-active-account", "Finance ERP", "bortiz"),
            ("uncorrelated-account", "Cloud Platform", "tmp-admin-7"),
            ("uncorrelated-account", "Finance ERP", "svc-reporting"),
        ])
        self.assertTrue(any("draft disable list" in n for n in doc["notes"]))

    def test_termination_attribute_and_ignore(self) -> None:
        _, found, doc = run("--termination-attribute", "terminationDate", "--ignore", "^svc-")
        self.assertIn(("leaver-active-account", "Finance ERP", "dpatel"), found)
        self.assertNotIn("svc-reporting", [name for _, _, name in found])
        self.assertEqual(doc["summary"]["ignored"], 1)
        # Before the termination date, the same identity is fine.
        _, found, _ = run("--termination-attribute", "terminationDate", "--as-of", "2026-11-19")
        self.assertNotIn("dpatel", [name for _, _, name in found])

    def test_quiet_on_a_clean_export(self) -> None:
        code, found, _ = run("--source", "xml", "--input", str(FIXTURES / "clean.xml"))
        self.assertEqual((code, found), (0, []))

    def test_scim_source_on_recorded_pages(self) -> None:
        env = env_without_iiq(IIQ_BASE_URL="https://iiq.example.com/identityiq", IIQ_TOKEN="t")  # noqa: S106 - fake
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch("urllib.request.urlopen", scim_opener()):
            code, found, doc = run("--source", "rest",
                                   "--termination-attribute", "terminationDate")
        self.assertEqual(code, 1)
        self.assertEqual(found, [
            ("leaver-active-account", "Finance ERP", "bortiz"),
            ("leaver-active-account", "Finance ERP", "dpatel"),
        ])
        self.assertEqual(doc["summary"]["accounts checked"], 4)
        self.assertTrue(any("SCIM doesn't expose correlation" in n for n in doc["notes"]))

    def test_rest_without_settings_exits_2(self) -> None:
        with mock.patch.dict(os.environ, env_without_iiq(), clear=True), \
                mock.patch("iiq_toolkit.sources.rest.Path.cwd", return_value=FIXTURES):
            self.assertEqual(main(["orphans", "--source", "rest"], out=io.StringIO()), 2)


if __name__ == "__main__":
    unittest.main()
