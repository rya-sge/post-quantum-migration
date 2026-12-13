"""Partial split into partly live and testing (the person's choice, 2026-12-13): the shipped data holds no partial
level, every testing cell on Blockchains carries its where tag, and the page shows the tag next to the badge."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from pqsite.sitedata import TESTING_WHERE
from tests.test_checks_v2 import built_site

REPO_DIR = Path(__file__).resolve().parent.parent
CATEGORIES = REPO_DIR / "data" / "categories"


def _cells():
    for path in sorted(CATEGORIES.glob("*.json")):
        for entry in json.loads(path.read_text(encoding="utf-8"))["entries"]:
            for layer, cell in (entry.get("layers") or {}).items():
                yield path.stem, entry, layer, cell


class SplitDataTest(unittest.TestCase):
    def test_no_partial_level_or_use_status_is_left(self):
        for path in sorted(CATEGORIES.glob("*.json")):
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=path.name):
                self.assertNotIn('"level": "partial"', text)
                self.assertNotIn('"status": "partial"', text)

    def test_every_testing_chain_cell_has_a_where_tag(self):
        testing = [(entry["id"], layer, cell.get("where")) for category, entry, layer, cell in _cells()
                   if category == "chains" and cell["level"] == "testing"]
        self.assertTrue(testing)
        for entry_id, layer, where in testing:
            with self.subTest(row=entry_id, layer=layer):
                self.assertIn(where, TESTING_WHERE)

    def test_sui_consensus_is_planned(self):
        """Pull requests opened on 8 Dec are a plan, not something usable (the person, 2026-12-13)."""
        level = next(cell["level"] for category, entry, layer, cell in _cells()
                     if category == "chains" and entry["id"] == "sui" and layer == "consensus")
        self.assertEqual(level, "planned")


class SplitPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        out_dir = Path(cls._tmp.name) / "site"
        built_site(out_dir)
        cls.chains = (out_dir / "chains.html").read_text(encoding="utf-8")
        cls.about = (out_dir / "about.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_badges_and_tags_are_shown(self):
        self.assertIn('class="status status-partly-live"', self.chains)
        self.assertIn('class="status status-testing"', self.chains)
        for tag in TESTING_WHERE.values():
            with self.subTest(tag=tag):
                self.assertIn(f'<span class="where">({tag})</span>', self.chains)
        self.assertNotIn("status-partial", self.chains)

    def test_about_defines_both_levels(self):
        self.assertIn("<strong>Partly live</strong>", self.about)
        self.assertIn("<strong>Testing</strong>", self.about)
