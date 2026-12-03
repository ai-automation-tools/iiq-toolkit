import io
import json
import os
import tempfile
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

from iiq_toolkit.errors import InputError
from iiq_toolkit.sources import rest, xmlexport

FIXTURES = Path(__file__).parent / "fixtures"


class XmlExportTest(unittest.TestCase):
    def test_reads_an_export_with_the_product_doctype(self) -> None:
        root = xmlexport.parse(FIXTURES / "catalog_lint" / "clean.xml")
        self.assertEqual(root.tag, "sailpoint")
        ma = root.find("ManagedAttribute")
        self.assertEqual(xmlexport.ref_name(ma, "Owner"), "avery.lane")
        self.assertEqual(xmlexport.ref_name(ma, "ApplicationRef"), "Directory")
        self.assertTrue(xmlexport.description(ma).startswith("Read and write"))

    def test_refuses_entity_declarations(self) -> None:
        bomb = (b'<?xml version="1.0"?><!DOCTYPE s [<!ENTITY a "aaaa">'
                b'<!ENTITY b "&a;&a;&a;">]><s>&b;</s>')
        with self.assertRaisesRegex(InputError, "declares entities"):
            xmlexport.parse_bytes(bomb)

    def test_refuses_external_entities(self) -> None:
        xxe = b'<!DOCTYPE s [<!ENTITY x SYSTEM "file:///etc/passwd">]><s>&x;</s>'
        with self.assertRaisesRegex(InputError, "declares entities"):
            xmlexport.parse_bytes(xxe)

    def test_bad_xml_and_missing_files_are_input_errors(self) -> None:
        with self.assertRaisesRegex(InputError, "not valid XML"):
            xmlexport.parse_bytes(b"<s>")
        with self.assertRaisesRegex(InputError, "can't read"):
            xmlexport.parse(FIXTURES / "nope.xml")


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class RestClientTest(unittest.TestCase):
    settings = {"IIQ_BASE_URL": "https://iiq.example.com/identityiq/", "IIQ_TOKEN": "t0k"}

    def test_the_client_only_has_get(self) -> None:
        public = {n for n in dir(rest.ReadOnlyClient) if not n.startswith("_")}
        self.assertEqual(public, {"get_json", "scim_resources"})

    def test_every_request_is_a_get_with_auth(self) -> None:
        sent: list[urllib.request.Request] = []

        def opener(req, **_kw):
            sent.append(req)
            return FakeResponse(b"{}")

        rest.ReadOnlyClient(self.settings, opener=opener).get_json("/scim/v2/Users")
        self.assertEqual(sent[0].get_method(), "GET")
        self.assertIsNone(sent[0].data)
        self.assertEqual(sent[0].full_url, "https://iiq.example.com/identityiq/scim/v2/Users")
        self.assertEqual(sent[0].get_header("Authorization"), "Bearer t0k")

    def test_scim_paging_reads_every_page(self) -> None:
        pages = [
            {"totalResults": 3, "Resources": [{"id": "1"}, {"id": "2"}]},
            {"totalResults": 3, "Resources": [{"id": "3"}]},
        ]
        starts: list[str] = []

        def opener(req, **_kw):
            starts.append(req.full_url.split("startIndex=")[1].split("&")[0])
            return FakeResponse(json.dumps(pages[len(starts) - 1]).encode())

        client = rest.ReadOnlyClient(self.settings, opener=opener)
        self.assertEqual([r["id"] for r in client.scim_resources("Users")], ["1", "2", "3"])
        self.assertEqual(starts, ["1", "3"])

    def test_a_path_cannot_leave_the_base_url(self) -> None:
        sent: list[str] = []

        def opener(req, **_kw):
            sent.append(req.full_url)
            return FakeResponse(b"{}")

        rest.ReadOnlyClient(self.settings, opener=opener).get_json("//evil.example.net/x")
        self.assertTrue(sent[0].startswith("https://iiq.example.com/identityiq/"))

    def test_needs_a_url_and_credentials(self) -> None:
        with self.assertRaisesRegex(InputError, "IIQ_BASE_URL"):
            rest.ReadOnlyClient({})
        with self.assertRaisesRegex(InputError, "IIQ_TOKEN"):
            rest.ReadOnlyClient({"IIQ_BASE_URL": "https://iiq.example.com"})

    def test_tls_verification_is_on_unless_turned_off(self) -> None:
        on = rest.ReadOnlyClient(self.settings)
        self.assertTrue(on._context.check_hostname)
        off = rest.ReadOnlyClient({**self.settings, "IIQ_VERIFY_TLS": "false"})
        self.assertFalse(off._context.check_hostname)

    def test_env_file_is_read_and_the_real_environment_wins(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = Path(tmp) / ".env"
            env.write_text("# c\nIIQ_BASE_URL=https://a.example.com\nIIQ_TOKEN='x'\nOTHER=1\n")
            with mock.patch.dict(os.environ, {"IIQ_TOKEN": "real"}, clear=True):
                got = rest.load_settings(env)
        self.assertEqual(got, {"IIQ_BASE_URL": "https://a.example.com", "IIQ_TOKEN": "real"})


if __name__ == "__main__":
    unittest.main()
