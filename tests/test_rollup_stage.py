"""The "Rollup stage (ETHBEAT)" column of the rollup-proofs page (the person's decision "Levels + rollup stage
column"): a decentralisation stage beside the post-quantum levels, on that page only."""

import html
import json
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES

ROOT = Path(__file__).resolve().parents[1]
HEADING = "Rollup stage (ETHBEAT)"
PLAIN = "Decentralisation stage, not post-quantum readiness."
CAVEAT = "Please mind, stages do not reflect project security."


def load_site():
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


class RollupStageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = PAGES["category"](cls.site)
        cls.rollup = html.unescape(cls.pages["rollup-proofs.html"])

    def test_every_row_has_a_stage_or_not_listed(self):
        entries = json.loads((ROOT / "data/categories/rollup-proofs.json").read_text(encoding="utf-8"))["entries"]
        self.assertTrue(entries)
        for entry in entries:
            with self.subTest(row=entry["id"]):
                stage = entry["rollup_stage"]
                if "not_listed" in stage:
                    self.assertRegex(stage["not_listed"], r"^\d{4}-\d{2}-\d{2}$")
                else:
                    self.assertEqual(stage["label"], sitedata.ROLLUP_STAGE_LABELS[stage["stage"]])
                    self.assertTrue(stage["refs"])
        cells = self.rollup.count("not listed (checked ") + len(re.findall(r">Stage [012]: ", self.rollup))
        self.assertEqual(cells, len(entries))

    def test_plain_note_is_on_the_page(self):
        # The list view folds this column into the panel, so its heading also carries `in-panel` (log D398).
        heading = re.search(rf'<th scope="col"([^>]*)>{re.escape(HEADING)}</th>', self.rollup)
        self.assertIsNotNone(heading, f"no {HEADING} heading")
        self.assertIn("data-sortable", heading.group(1))
        self.assertIn(PLAIN, self.rollup)

    def test_caveat_is_present(self):
        self.assertIn(CAVEAT, self.rollup)

    def test_other_categories_have_no_stage_column(self):
        for path, page in self.pages.items():
            if path == "rollup-proofs.html":
                continue
            with self.subTest(path=path):
                self.assertNotIn(HEADING, page)
                self.assertNotIn("stage-note", page)

    def test_validator_wants_a_stage_on_every_row(self):
        category = json.loads((ROOT / "data/categories/rollup-proofs.json").read_text(encoding="utf-8"))
        del category["entries"][0]["rollup_stage"]
        category["entries"][1]["rollup_stage"] = {"stage": 1, "label": "Full training wheels", "project": "x", "as_of": "2026-12-11", "refs": ["RP-0031"]}
        problems = sitedata._check_rollup_stages(category, "categories/rollup-proofs.json")
        self.assertEqual(len(problems), 2)


if __name__ == "__main__":
    unittest.main()
