"""Read an `iiq console` export safely, and the few helpers every tool needs to walk it.

An export is a ``<sailpoint>`` element holding the exported objects. Exports carry a
DOCTYPE naming the product's DTD; that's fine, because nothing here fetches it. What we
refuse is any document that *declares* an entity, the hook for entity-expansion attacks.
A genuine export never declares one.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from xml.etree.ElementTree import Element, TreeBuilder
from xml.parsers import expat

from iiq_toolkit.errors import InputError


def parse(path: Path) -> Element:
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        raise InputError(f"{path}: can't read it ({exc.strerror or exc})") from exc
    return parse_bytes(data, str(path))


def parse_bytes(data: bytes, label: str = "input") -> Element:
    builder = TreeBuilder()

    def refuse_entity(*_args: object) -> None:
        raise InputError(f"{label}: refusing an XML document that declares entities")

    parser = expat.ParserCreate()
    parser.buffer_text = True
    parser.EntityDeclHandler = refuse_entity
    parser.StartElementHandler = builder.start
    parser.EndElementHandler = builder.end
    parser.CharacterDataHandler = builder.data
    try:
        parser.Parse(data, True)
    except expat.ExpatError as exc:
        raise InputError(f"{label}: not valid XML ({exc})") from exc
    return builder.close()


def objects(root: Element, tag: str) -> list[Element]:
    """Top-level objects of one class; an export of a single object has it as the root."""
    return [root] if root.tag == tag else root.findall(tag)


def ref_name(el: Element, tag: str) -> str | None:
    """The name in ``<tag><Reference name="..."/></tag>``, e.g. Owner or ApplicationRef."""
    ref = el.find(f"{tag}/Reference")
    name = ref.get("name") if ref is not None else None
    return name or None


def attribute_entries(el: Element) -> dict[str, Element]:
    """The top-level ``<Attributes><Map><entry key=...>`` entries of an object."""
    return {e.get("key", ""): e for e in el.findall("Attributes/Map/entry")}


def description(el: Element) -> str | None:
    """First non-empty localized description (the ``sysDescriptions`` map)."""
    entry = attribute_entries(el).get("sysDescriptions")
    if entry is None:
        return None
    for loc in entry.iter("entry"):
        text = (loc.get("value") or "").strip()
        if text:
            return text
    return None


def classifications(el: Element) -> list[str]:
    """Names of the Classifications attached to an object."""
    return [
        ref.get("name", "")
        for ref in el.findall("Classifications/ObjectClassification/ClassificationRef/Reference")
        if ref.get("name")
    ]


def is_true(value: str | None) -> bool:
    return (value or "").strip().lower() == "true"


def parse_time(value: str | None) -> datetime | None:
    """An export date, as epoch milliseconds or ISO 8601; naive times are UTC."""
    text = (value or "").strip()
    if not text:
        return None
    if text.isdigit():
        return datetime.fromtimestamp(int(text) / 1000, tz=timezone.utc)
    try:
        moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)
