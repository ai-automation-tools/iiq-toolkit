"""Guards the vendor-safety rules in AGENTS.md: no vendor files, no vendor doc copies,
no local paths. A failure here means something was committed that must not ship."""

import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", ".ruff_cache", "_site", "build", "dist"}

# Vendor binaries, schemas and documents never ship here (AGENTS.md, "Vendor safety").
FORBIDDEN_SUFFIXES = {".jar", ".war", ".pdf", ".dtd", ".xsd", ".zip"}

# Built by joining so this file doesn't match itself.
FORBIDDEN_TEXT = [
    "IIQ_" + "Documentation",            # the vendor doc library on the author's machine
    "identityiq-" + "doc-",              # vendor PDF names
    "Copyright (c) " + "SailPoint",      # vendor copyright header on copied files
    "SailPoint Technologies, Inc. " + "All rights reserved",
    "D:" + "\\AI_Agents",                # local paths
    "C:" + "\\Users\\",
    "/c/" + "Users/",
]


def repo_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".egg-info")]
        for name in filenames:
            yield Path(dirpath) / name


class RepoHygieneTest(unittest.TestCase):
    def test_no_vendor_binaries_or_documents(self) -> None:
        bad = [
            str(p.relative_to(ROOT)) for p in repo_files() if p.suffix.lower() in FORBIDDEN_SUFFIXES
        ]
        self.assertEqual(bad, [], "vendor or archive files must not be committed")

    def test_no_vendor_doc_copies_or_local_paths(self) -> None:
        hits = []
        for path in repo_files():
            if path == Path(__file__).resolve() or path.name == ".env":
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            rel = path.relative_to(ROOT)
            hits += [f"{rel}: {needle!r}" for needle in FORBIDDEN_TEXT if needle in text]
        self.assertEqual(hits, [], "remove vendor doc references and local paths")


if __name__ == "__main__":
    unittest.main()
