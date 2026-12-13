"""The cross-category gap "Accounts move before consensus" takes its counts from the data at build time (v3 D39),
so no typed count can go stale."""

import json
import unittest
from pathlib import Path

from pqsite import sitedata

ROOT = Path(__file__).resolve().parents[1]


class GapCountsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")

    def test_counts_are_filled_from_the_chains(self):
        chains = json.loads((ROOT / "data" / "categories" / "chains.json").read_text(encoding="utf-8"))["entries"]
        ahead = [
            entry for entry in chains
            if entry["layers"].get("accounts", {}).get("level") in ("production", "live", "partly-live", "testing")
            and entry["layers"].get("consensus", {}).get("level") in ("planned", "research", "none", "not-covered", "na")
        ]
        gap = next(item["text"] for item in self.site.gaps if item["text"].startswith("Accounts move before"))
        self.assertIn(f"of the {len(chains)} chains tracked, {len(ahead)} have", gap)

    def test_no_placeholder_is_left_in_any_gap(self):
        for item in self.site.gaps:
            with self.subTest(gap=item["text"][:40]):
                self.assertNotIn("{chains}", item["text"])
                self.assertNotIn("{accounts_before_consensus}", item["text"])


if __name__ == "__main__":
    unittest.main()
