"""The demo site: CLI output on the hub matches the CLI, and no page calls out.

Regenerate the hub's demo output after changing a tool:
    UPDATE_SITE=1 python -m unittest discover -s tests -p test_site.py
"""

import csv
import html
import io
import os
import re
import unittest
from pathlib import Path

from iiq_toolkit.cli import main
from iiq_toolkit.sources import xmlexport

SITE = Path(__file__).resolve().parent.parent / "site"
HUB = SITE / "index.html"
# The fixed date keeps the orphans demo output stable from day to day.
DEMO_RUNS = {
    "catalog-lint": ["catalog-lint", "--fail-on", "never"],
    "orphans": ["orphans", "--fail-on", "never", "--as-of", "2026-12-01"],
    "role-integrity": ["role-integrity", "--fail-on", "never"],
    "mover-residue": ["mover-residue", "--fail-on", "never"],
    "stuck-tasks": ["stuck-tasks", "--fail-on", "never"],
    "cluster-map": ["cluster-map", "--fail-on", "never"],
    "retention": ["retention", "--fail-on", "never"],
    "partitioning": ["partitioning", "--fail-on", "never"],
    "owners": ["owners", "--fail-on", "never"],
}
PRE = re.compile(r'(<pre data-tool="([a-z-]+)" tabindex="0">)(.*?)(</pre>)', re.S)
ALLOWED_HOSTS = {"github.com", "ai-automation-tools.dev"}


def demo_output(tool: str) -> str:
    out = io.StringIO()
    main(DEMO_RUNS[tool], out=out)
    return out.getvalue()


class SiteTest(unittest.TestCase):
    def test_hub_shows_current_demo_output(self) -> None:
        text = HUB.read_text(encoding="utf-8")
        if os.environ.get("UPDATE_SITE") == "1":
            text = PRE.sub(lambda m: m[1] + html.escape(demo_output(m[2])) + m[4], text)
            HUB.write_text(text, encoding="utf-8", newline="\n")
        shown = {m[2]: html.unescape(m[3]) for m in PRE.finditer(text)}
        self.assertEqual(set(shown), set(DEMO_RUNS))
        for tool, output in shown.items():
            self.assertEqual(output, demo_output(tool),
                             f"{tool} output on the hub is stale; see this file's docstring")

    def test_provisioning_recovery_demo_plants_a_leaver(self) -> None:
        page = (SITE / "tools" / "provisioning-recovery" / "index.html").read_text(encoding="utf-8")
        demo = re.search(r'<script type="application/xml" id="demo">(.*?)</script>', page, re.S)
        self.assertIsNotNone(demo)
        root = xmlexport.parse_bytes(demo[1].encode(), "demo")
        inactive = {i.get("name") for i in root.findall("Identity") if i.get("inactive") == "true"}
        failed = {(t.get("identityName"), t.get("status"))
                  for t in root.findall("ProvisioningTransaction")}
        self.assertIn(("blake.ortiz", "Failed"), failed)
        self.assertIn("blake.ortiz", inactive)

    def test_joiner_readiness_demo_plants_a_failed_and_an_unstarted_joiner(self) -> None:
        page = (SITE / "tools" / "joiner-readiness" / "index.html").read_text(encoding="utf-8")
        demo = re.search(r'<script type="application/xml" id="demo">(.*?)</script>', page, re.S)
        self.assertIsNotNone(demo)
        root = xmlexport.parse_bytes(demo[1].encode(), "demo")
        roles = {b.get("name"): b for b in root.findall("Bundle")}
        finance = [r.get("name")
                   for r in roles["Finance Analyst"].findall("Requirements/Reference")]
        self.assertIn("Finance ERP User", finance)
        failed = {(t.get("identityName"), t.get("applicationName"))
                  for t in root.findall("ProvisioningTransaction") if t.get("status") == "Failed"}
        self.assertIn(("avery.kim", "Finance ERP"), failed)
        morgan = next(i for i in root.findall("Identity") if i.get("name") == "morgan.lee")
        self.assertEqual(morgan.findall("Links/Link"), [])
        logged = {t.get("identityName") for t in root.findall("ProvisioningTransaction")}
        self.assertNotIn("morgan.lee", logged)

    def test_sod_exceptions_demo_plants_a_lapsed_and_an_expiring_exception(self) -> None:
        page = (SITE / "tools" / "sod-exceptions" / "index.html").read_text(encoding="utf-8")
        demo = re.search(r'<script type="application/xml" id="demo">(.*?)</script>', page, re.S)
        clock = re.search(r"DEMO_NOW = Date\.parse\('(\d{4}-\d\d-\d\d)", page)
        self.assertIsNotNone(demo)
        self.assertIsNotNone(clock)
        root = xmlexport.parse_bytes(demo[1].encode(), "demo")
        ends = sorted(v.get("allowedUntil") for v in root.findall("PolicyViolation")
                      if v.get("status") == "Mitigated" and v.get("allowedUntil"))
        today = clock[1]
        self.assertTrue(any(e < today for e in ends), "no lapsed exception in the demo")
        self.assertTrue(any(today <= e <= "2026-12-21" for e in ends), "no exception expiring soon")

    def test_workflow_case_xray_demo_plants_a_stalled_case(self) -> None:
        page = (SITE / "tools" / "workflow-case-xray" / "index.html").read_text(encoding="utf-8")
        demo = re.search(r'<script type="application/xml" id="demo">(.*?)</script>', page, re.S)
        self.assertIsNotNone(demo)
        root = xmlexport.parse_bytes(demo[1].encode(), "demo")
        waited_on = {w.find("WorkflowCaseRef/Reference").get("name")
                     for w in root.findall("WorkItem")}
        stalled = [c for c in root.findall("WorkflowCase")
                   if c.get("complete") != "true" and c.get("name") not in waited_on
                   and c.get("modified", "") < "2026-12-07T01:00:00Z"]
        self.assertEqual([c.get("name") for c in stalled], ["Joiner avery.kim"])
        failed = [c.get("name") for c in root.findall("WorkflowCase")
                  if c.get("completionStatus") == "Error"]
        self.assertEqual(failed, ["Leaver blake.ortiz"])

    def test_request_status_demo_plants_a_false_failure_and_a_real_one(self) -> None:
        page = (SITE / "tools" / "request-status" / "index.html").read_text(encoding="utf-8")
        demo = re.search(r'<script type="application/xml" id="demo">(.*?)</script>', page, re.S)
        self.assertIsNotNone(demo)
        root = xmlexport.parse_bytes(demo[1].encode(), "demo")
        held = {}
        for ident in root.findall("Identity"):
            held[ident.get("name")] = {
                v.get("value") or "".join(v.itertext()).strip()
                for e in ident.iter("entry")
                for v in ([e] if e.get("value") else e.iter("String"))}
        terminated = [r for r in root.findall("IdentityRequest")
                      if r.get("completionStatus") == "Completed Pending Verification"
                      and r.get("executionStatus") == "Terminated"]
        landed = [r.get("name") for r in terminated
                  if r.find("IdentityRequestItem").get("value") in held[r.get("targetName")]]
        missing = [r.get("name") for r in terminated if r.get("name") not in landed]
        self.assertEqual(landed, ["0000001163"])
        self.assertEqual(missing, ["0000001171"])

    def test_role_overlap_demo_plants_a_duplicate_and_a_near_miss(self) -> None:
        page = (SITE / "tools" / "role-overlap" / "index.html").read_text(encoding="utf-8")
        demo = re.search(r'<script type="application/xml" id="demo">(.*?)</script>', page, re.S)
        table = re.search(r'<script type="text/csv" id="demoCandidates">(.*?)</script>', page, re.S)
        self.assertIsNotNone(demo)
        self.assertIsNotNone(table)
        root = xmlexport.parse_bytes(demo[1].encode(), "demo")
        roles = {b.get("name"): {s.text for s in b.iter("String")} for b in root.findall("Bundle")}
        groups: dict[str, set[str]] = {}
        for row in csv.DictReader(table[1].strip().splitlines()):
            groups.setdefault(row["candidate"], set()).add(row["value"])
        clerk = roles["AP Clerk"]
        self.assertEqual(groups["Group 1"], clerk)
        self.assertEqual(groups["Group 2"] - clerk, {"AP_PAY_POST"})

    def test_pages_load_nothing_from_other_sites(self) -> None:
        for page in SITE.rglob("*.html"):
            text = page.read_text(encoding="utf-8")
            for tag in re.findall(r"<(?:script|link|img|iframe)\b[^>]*>", text):
                url = re.search(r'(?:src|href)="(https?:)?//', tag)
                self.assertIsNone(url, f"{page.name} loads a remote resource: {tag}")
            hosts = set(re.findall(r'href="https://([^/"]+)', text))
            self.assertLessEqual(hosts, ALLOWED_HOSTS, f"{page.name} links {hosts}")
            self.assertNotRegex(text, r"\bfetch\(|XMLHttpRequest|WebSocket|sendBeacon")


if __name__ == "__main__":
    unittest.main()
