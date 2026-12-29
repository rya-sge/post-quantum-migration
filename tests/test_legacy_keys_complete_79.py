"""Every Blockchains row answers Old keys (pq-improvement-report#D40, log D462): the check refuses a row without
`legacy_keys` unless its Accounts cell is n/a, and the published data meets it (US10)."""

from __future__ import annotations

import json
from pathlib import Path
import unittest

from pqsite import sitedata

ROOT = Path(__file__).resolve().parent.parent
CHAINS_FILE = ROOT / "data" / "categories" / "chains.json"


def _site() -> sitedata.Site:
    return sitedata.Site(categories={}, refs={}, terms={}, algorithms={}, timeline=[], guidance=[], gaps=[],
                         lessons=[], snapshot="")


def _row(accounts_level: str) -> dict:
    return {"id": "x", "name": "X", "as_of": "2026-12-29",
            "layers": {"accounts": {"level": accounts_level, "text": "t", "short": "s", "refs": ["CH-0001"]}}}


def _missing_problems(entry: dict, where: str) -> list[str]:
    found = sitedata._check_entry(entry, ["accounts", "consensus"], where, _site())
    return [problem.message for problem in found
            if problem.severity == "error" and problem.message.startswith("no legacy_keys")]


class LegacyKeysRequiredTest(unittest.TestCase):

    def test_a_blockchains_row_without_an_answer_is_refused(self):
        for level in ("none", "planned", "testing", "live"):
            with self.subTest(level=level):
                self.assertEqual(len(_missing_problems(_row(level), "categories/chains.json#x")), 1)

    def test_the_na_row_needs_no_answer(self):
        self.assertEqual(_missing_problems(_row("na"), "categories/chains.json#x"), [])

    def test_other_categories_are_not_asked(self):
        self.assertEqual(_missing_problems(_row("none"), "categories/custody.json#x"), [])


class PublishedDataTest(unittest.TestCase):
    """The D40 proof of US10, on the real file: 101 rows answer, and the one that does not is the n/a row."""

    @classmethod
    def setUpClass(cls):
        cls.entries = json.loads(CHAINS_FILE.read_text(encoding="utf-8"))["entries"]

    def test_only_the_na_row_has_no_answer(self):
        missing = [entry["id"] for entry in self.entries if "legacy_keys" not in entry]
        self.assertEqual(missing, ["zama"])
        self.assertEqual(self.entries[[e["id"] for e in self.entries].index("zama")]["layers"]["accounts"]["level"],
                         "na")

    def test_every_other_row_answers_with_a_known_label(self):
        answered = [entry for entry in self.entries if "legacy_keys" in entry]
        self.assertEqual(len(answered), 101)
        for entry in answered:
            with self.subTest(row=entry["id"]):
                self.assertIn(entry["legacy_keys"]["label"], sitedata.LEGACY_KEYS_LABELS)


if __name__ == "__main__":
    unittest.main()
