"""A read-only client for IdentityIQ's SCIM 2.0 API.

It can only send ``GET``: there is no other method on the class, and every request is
built with the method fixed to GET. Settings come from the environment, or from a ``.env``
file in the working directory (the real environment wins):

- ``IIQ_BASE_URL``: e.g. ``https://iiq.example.com/identityiq``
- ``IIQ_TOKEN``, or ``IIQ_USERNAME`` and ``IIQ_PASSWORD``: a read-only service account
- ``IIQ_VERIFY_TLS``: ``false`` turns off certificate checks, for a lab instance only
"""

from __future__ import annotations

import base64
import json
import os
import ssl
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

from iiq_toolkit.errors import InputError

SCIM_PAGE_SIZE = 100


def load_settings(env_file: Path | None = None) -> dict[str, str]:
    """``.env`` values overlaid by the real environment. Only ``IIQ_*`` keys are kept."""
    settings: dict[str, str] = {}
    path = env_file or Path.cwd() / ".env"
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key, value = key.strip(), value.strip().strip("'\"")
            if key.startswith("IIQ_") and value:
                settings[key] = value
    settings.update({k: v for k, v in os.environ.items() if k.startswith("IIQ_") and v})
    return settings


class ReadOnlyClient:
    """GET-only access to one IdentityIQ instance."""

    def __init__(
        self,
        settings: Mapping[str, str],
        opener: Callable[..., Any] | None = None,
    ) -> None:
        base = settings.get("IIQ_BASE_URL", "").rstrip("/")
        parts = urllib.parse.urlsplit(base)
        if parts.scheme not in ("https", "http") or not parts.netloc:
            raise InputError("set IIQ_BASE_URL to your IdentityIQ URL, e.g. https://iiq.example.com/identityiq")
        self.base = base
        self._auth = _auth_header(settings)
        self._context = ssl.create_default_context()
        if settings.get("IIQ_VERIFY_TLS", "true").strip().lower() == "false":
            self._context.check_hostname = False
            self._context.verify_mode = ssl.CERT_NONE
        self._open = opener or urllib.request.urlopen

    def get_json(self, path: str, params: Mapping[str, Any] | None = None) -> Any:
        url = self._url(path, params)
        request = urllib.request.Request(url, method="GET")  # noqa: S310 - scheme checked in __init__
        request.add_header("Accept", "application/scim+json, application/json")
        request.add_header("Authorization", self._auth)
        try:
            with self._open(request, context=self._context, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            raise InputError(f"GET {path}: HTTP {exc.code} {exc.reason}") from exc
        except urllib.error.URLError as exc:
            raise InputError(f"GET {path}: {exc.reason}") from exc
        except json.JSONDecodeError as exc:
            raise InputError(f"GET {path}: the response wasn't JSON") from exc

    def scim_resources(self, resource: str) -> Iterator[dict[str, Any]]:
        """Every resource of a SCIM list endpoint (``Users``, ``Accounts``...), page by page."""
        start = 1
        while True:
            page = self.get_json(
                f"/scim/v2/{resource}", {"startIndex": start, "count": SCIM_PAGE_SIZE}
            )
            items = page.get("Resources") or []
            yield from items
            total = int(page.get("totalResults") or 0)
            start += len(items)
            if not items or start > total:
                return

    def _url(self, path: str, params: Mapping[str, Any] | None) -> str:
        # Always under the base URL, so a path can't send the credentials to another host.
        url = self.base + "/" + path.lstrip("/")
        if params:
            url += "?" + urllib.parse.urlencode(params)
        return url


def _auth_header(settings: Mapping[str, str]) -> str:
    if settings.get("IIQ_TOKEN"):
        return "Bearer " + settings["IIQ_TOKEN"]
    user, password = settings.get("IIQ_USERNAME"), settings.get("IIQ_PASSWORD")
    if user and password:
        return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()
    raise InputError("set IIQ_TOKEN, or IIQ_USERNAME and IIQ_PASSWORD, for --source rest")
