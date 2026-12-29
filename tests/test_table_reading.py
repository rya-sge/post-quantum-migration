"""Reading a 90-row category table: row separation, sticky headings and the filter boxes' reserved space.

Four things are held here, three of them read from `static/style.css` rather than restated:

- rows of a status table are separated by a 2 px rule at table widths, the separation the card layout already
  uses on a phone (log D242);
- the heading row sticks only from the stylesheet's wide breakpoint, and the clip that lets it stick appears
  nowhere else, because a clipped table wider than its box loses a column with no scrollbar to show it (log D244);
- the filter boxes keep their own height while hidden on a page the script has marked, and nothing is reserved on
  a page with no script, which is what removes D204's shift without drawing a dead control (log D245);
- a milestone cell carries the same visible-word budget as a layer cell, and the budget is the same constant
  rather than a second number (log D243).

The browser behaviour behind the second and third points is checked in `tests/pw/tables.spec.mjs`, which needs a
browser; what can be read from the sources is read here, so a rule cannot be deleted without a failure.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from pqsite import sitedata

ROOT = Path(__file__).resolve().parents[1]
STYLE = ROOT / "static" / "style.css"
SPEC = ROOT / "tests" / "pw" / "tables.spec.mjs"

# The wide breakpoint the sticky heading rides on, as the stylesheet writes it.
WIDE_BLOCK = re.compile(r"@media \(min-width: 80rem\) \{(.*?)\n\}", re.S)


class StylesheetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.css = STYLE.read_text(encoding="utf-8")

    def test_status_rows_are_separated_by_two_pixels(self):
        self.assertIn("table.status-table tbody tr > th, table.status-table tbody tr > td { border-top-width: 2px; }",
                      self.css)

    def test_the_card_layout_keeps_its_own_two_pixel_rule(self):
        # The phone layout had this separation first; the rule above brings table widths in line with it, and
        # must not have replaced it.
        self.assertIn("table.status-table tbody tr { border-top: 2px solid var(--border);", self.css)

    def in_a_min_width_block(self, rule: str) -> bool:
        """True when this rule sits inside an `@media ... (min-width: ...)` block of the stylesheet."""
        before = self.css[:self.css.index(rule)]
        opened = [m for m in re.finditer(r"@media[^{]*\{", before)]
        if not opened:
            return False
        depth = before.count("{", opened[-1].end()) - before.count("}", opened[-1].end())
        return depth >= 0 and "min-width" in opened[-1].group(0)

    def test_the_heading_sticks_only_inside_the_wide_block(self):
        block = WIDE_BLOCK.search(self.css)
        self.assertIsNotNone(block, "the 80rem block is gone")
        inside = block.group(1)
        self.assertIn("table.status-table thead th { position: sticky; top: 0; z-index: 2; }", inside)
        self.assertIn(".table-scroll:has(> table.status-table) { overflow-x: clip; }", inside)
        # Outside the block the wrapper still scrolls sideways, which is what a phone needs. The table heading
        # must not stick anywhere else; another element may, as the row panel does beside the list (log D398),
        # but only where there is a wide screen to spare, so every sticky sits in a `min-width` block.
        outside = self.css.replace(inside, "")
        self.assertNotIn("table.status-table thead th { position: sticky", outside)
        for rule in re.findall(r"[^\n{]*\{[^}]*position: sticky[^}]*\}", outside):
            with self.subTest(rule=rule.strip()[:60]):
                self.assertTrue(self.in_a_min_width_block(rule), rule.strip()[:120])

    def test_nothing_else_in_the_stylesheet_clips_a_table(self):
        # A clip at a narrower width would hide a column of a squeezed table with no scrollbar to reveal it.
        # Comments are stripped first, so the count is of declarations and not of the prose that explains them.
        declarations = re.sub(r"/\*.*?\*/", "", self.css, flags=re.S)
        self.assertEqual(declarations.count("overflow-x: clip"), 1)

    def test_the_wide_block_points_at_the_browser_check(self):
        block = WIDE_BLOCK.search(self.css).group(1)
        self.assertIn("tests/pw/tables.spec.mjs", block)
        self.assertTrue(SPEC.exists(), "the comment names a spec that is not there")

    def test_the_boxes_reserve_their_own_height_only_on_a_marked_page(self):
        # The "Sort by" box (pq-improvement-report#D31) is revealed the same way, so it reserves its space too.
        rule = ".js .table-filter[hidden], .js .row-filter[hidden], .js .sort-by[hidden] { display: block; visibility: hidden; }"
        self.assertIn(rule, self.css)
        # No height is written: the space reserved is the element itself, so nothing is guessed and the box
        # cannot drift from its reservation (D204 refused a guessed height).
        self.assertNotRegex(rule, r"height: \d")

    def test_the_reservation_is_gated_by_the_mark(self):
        # Without the `.js` prefix the reservation would become an empty gap on a page with no script. A rule inside a
        # media query is indented, and is held to the same prefix (log D463 adds one for phones).
        for line in self.css.splitlines():
            if "[hidden] {" in line and ("table-filter" in line or "row-filter" in line or "sort-by" in line):
                self.assertTrue(line.lstrip().startswith(".js "), line)


class MilestoneWordsTest(unittest.TestCase):
    """The milestone cell's budget (log D243)."""

    def words(self, count: int) -> dict:
        return {"text": " ".join(["word"] * count)}

    def check(self, milestone: object) -> list:
        return sitedata._check_milestone_words(milestone, "chains.json/aptos")

    def test_the_budget_is_the_layer_cells_budget(self):
        # One idea of "too long for a cell", not two numbers that can drift apart.
        self.assertEqual(sitedata.SHORT_NEEDED_OVER_WORDS, 25)

    def test_a_milestone_at_the_budget_passes(self):
        self.assertEqual(self.check(self.words(sitedata.SHORT_NEEDED_OVER_WORDS)), [])

    def test_a_milestone_over_the_budget_warns(self):
        problems = self.check(self.words(sitedata.SHORT_NEEDED_OVER_WORDS + 1))
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0].severity, "warning")
        self.assertIn("26 visible words", problems[0].message)
        self.assertIn("no short line to fold into", problems[0].message)

    def test_a_row_without_a_milestone_is_not_a_problem(self):
        for absent in (None, "", [], "2027"):
            with self.subTest(milestone=absent):
                self.assertEqual(self.check(absent), [])

    def test_the_warning_counts_visible_words_not_markers(self):
        # A reference marker is one marker and no visible word, so a cell full of them is not long.
        markers = {"text": " ".join(f"[[CH-{number}]]" for number in range(40))}
        self.assertEqual(self.check(markers), [])

    def test_the_rule_runs_on_every_entry(self):
        # The negative control: with the call removed from _check_entry, this passes vacuously, so it checks the
        # wiring rather than the function.
        entry = {"id": "x", "name": "X", "as_of": "2026-12-18", "milestone": self.words(99), "layers": {}}
        site = sitedata.Site(categories={}, refs={}, terms={}, algorithms={}, timeline=[], guidance=[], gaps=[],
                             lessons=[], snapshot="")
        found = sitedata._check_entry(entry, [], "chains.json/x", site)
        self.assertTrue(any("milestone has 99 visible words" in problem.message for problem in found), found)


if __name__ == "__main__":
    unittest.main()
