"""US12 of plan #73, Fresh pages: Guidance, Stablecoins and Rollup proofs re-checked, their `as_of` moved, and no
"Signatures today: not stated" left on Bridges without a dated search note.

One thing the story asks for does not line up with the data, and it is reported to the orchestrator rather than
settled here:

- **Guidance has no `as_of`**, and no field standing for one: `data/guidance.json` is a list of authorities, each
  with its publication date (`latest.date`) and no check date. "Each page's `as_of` is on or after 2026-12-15"
  therefore has nothing to read on that page. What is tested instead is what the page does carry. Deferred by D193,
  which names the test below as the reason deferring is safe: it fails the day a check date is added without the rest.

The second one is settled. **`bridges/starknet` showed "not stated"** in Signatures today with no dated search note
anywhere on its row, the one case the acceptance names, and the test for it was committed **skipped** as finding F1
(board post #4289). D194 fixed the row — the curves are named in `today` on the strength of BR-0313's syscall table,
not by dating a search — so the test runs, unskipped, against the real data.

`REFRESHED_ON_OR_AFTER` is the plan's own date, not today's: a page re-checked on 15 December stays fresh for this
story however long after it the suite runs.
"""

from __future__ import annotations

import html
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.sitemap import sitemap_xml
from pqsite.sitedata import SEARCHED_SUFFIX

ROOT = Path(__file__).resolve().parents[1]
REFRESHED_ON_OR_AFTER = "2026-12-15"  # US12's acceptance
REFRESHED_CATEGORIES = ("stablecoins", "rollup-proofs")
GUIDANCE_PAGE = "guidance.html"
# The column an empty `today` fills with "not stated" (`render/category.py`), and the words it fills it with.
TODAY_HEADING = "Signatures today"
NOT_STATED = "not stated"
# US12 names this category; the same shape elsewhere is reported, not asserted, because the story does not ask it.
CATEGORY_US12_NAMES = "bridges"

# A row carries data-groups once a category computes its level groups (log D241), so the tag is not bare.
ROW = re.compile(r'<tr id="row-([^"]+)"[^>]*>(.*?)</tr>', re.S)
TODAY_CELL = re.compile(r'<td data-label="' + TODAY_HEADING + r'">(.*?)</td>', re.S)
DATED_SEARCH = re.compile(r"\(searched \d{4}-\d{2}-\d{2}\)")
TAGS = re.compile(r"<[^>]+>")
# log D188: a row describing a move off BN254 onto another elliptic curve. Narrow on purpose — a row that merely
# names BLS12-381 as a curve in use is not announcing a migration, and 21 rows do that.
CLASSICAL_CURVE_MOVE = re.compile(
    r"(moves?|moving|migrat\w+|upgrad\w+|replac\w+)[^.]{0,80}(from )?\{\{bn254\}\}[^.]{0,80}(to|with|for) "
    r"[^.]{0,40}(BLS12-381|\{\{bls12-381\}\})", re.I)


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def render_all(site: sitedata.Site) -> dict[str, str]:
    pages: dict[str, str] = {}
    for render_group in PAGES.values():
        pages.update(render_group(site))
    return pages


def words_of(fragment: str) -> str:
    return " ".join(html.unescape(TAGS.sub(" ", fragment)).split())


def flat_text(value) -> str:
    """Every string inside a row, however it is nested, as one run of words."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(flat_text(item) for item in value)
    if isinstance(value, dict):
        return " ".join(flat_text(item) for item in value.values())
    return ""


class RefreshedPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = render_all(cls.site)


class AsOfMovedTest(RefreshedPages):
    """US12: a page re-checked in this plan says so, with a date a reader and the sitemap can both read."""

    def test_each_refreshed_category_was_checked_on_or_after_the_plans_date(self):
        for category_id in REFRESHED_CATEGORIES:
            with self.subTest(category=category_id):
                as_of = self.site.categories[category_id].get("as_of")
                self.assertIsInstance(as_of, str)
                self.assertGreaterEqual(as_of, REFRESHED_ON_OR_AFTER)

    def test_every_row_of_a_refreshed_category_carries_its_own_check_date(self):
        """The category's date is the newest of its rows; a row without one would make that date a claim about
        nothing."""
        for category_id in REFRESHED_CATEGORIES:
            for entry in self.site.categories[category_id]["entries"]:
                with self.subTest(category=category_id, row=entry.get("id")):
                    self.assertRegex(str(entry.get("as_of")), r"^\d{4}-\d{2}-\d{2}$")

    def test_a_categorys_date_is_the_newest_of_its_rows(self):
        for category_id in REFRESHED_CATEGORIES:
            with self.subTest(category=category_id):
                rows = [entry["as_of"] for entry in self.site.categories[category_id]["entries"]]
                self.assertEqual(self.site.categories[category_id]["as_of"], max(rows))

    def test_the_sitemap_tells_a_crawler_the_page_moved(self):
        """`<lastmod>` comes from the data, never from the build day (the repository's CLAUDE.md), so a page
        re-checked in this plan is the one the sitemap reports as changed."""
        xml = sitemap_xml(self.site, sorted(self.pages))
        for category_id in REFRESHED_CATEGORIES:
            with self.subTest(category=category_id):
                entry = re.search(r"<url>\s*<loc>[^<]*" + category_id + r"\.html</loc>\s*<lastmod>([^<]+)</lastmod>", xml)
                self.assertIsNotNone(entry, f"{category_id}.html has no lastmod in the sitemap")
                self.assertGreaterEqual(entry.group(1), REFRESHED_ON_OR_AFTER)

    def test_the_guidance_page_has_no_as_of_to_move(self):
        """Named rather than skipped: `data/guidance.json` carries no check date for the page or for an authority,
        so US12's `as_of` acceptance cannot be read on Guidance. D193 defers adding one and names this test as the
        reason deferring is safe: if a check date is ever added, this fails and the one above takes Guidance on."""
        self.assertNotIn("guidance", self.site.categories, "Guidance is a category now; it can carry an as_of")
        for item in self.site.guidance:
            with self.subTest(authority=item.get("id")):
                self.assertNotIn("as_of", item)

    def test_the_guidance_page_still_dates_every_publication_it_names(self):
        """What the page does carry: each authority's latest publication, with its own date, in the one format."""
        page_html = self.pages[GUIDANCE_PAGE]
        for item in self.site.guidance:
            latest = item.get("latest") or {}
            if not latest.get("date"):
                continue
            with self.subTest(authority=item.get("id")):
                self.assertIn(f'<time datetime="{latest["date"]}">', page_html)

    def test_the_sitemap_gives_guidance_no_invented_date(self):
        """Having no date is right; having one the data cannot support would not be."""
        xml = sitemap_xml(self.site, sorted(self.pages))
        entry = re.search(r"<url>\s*<loc>[^<]*guidance\.html</loc>\s*(<lastmod>)?", xml)
        self.assertIsNotNone(entry, "guidance.html is not in the sitemap")
        self.assertIsNone(entry.group(1), "guidance.html claims a lastmod the data does not hold")


class NotStatedNeedsASearchDateTest(RefreshedPages):
    """US12: "Bridges has no 'Signatures today: not stated' left without a dated search note."

    An empty `today` means the source does not say, not that the row needs no signature
    (`render/category.py`), so a reader shown "not stated" has to be told when that was last looked for.
    """

    def rows_saying_not_stated(self, page_path: str) -> list[str]:
        found = []
        for row_id, row_html in ROW.findall(self.pages[page_path]):
            cell = TODAY_CELL.search(row_html)
            if cell and NOT_STATED in words_of(cell.group(1)):
                found.append(row_id)
        return found

    def row_of(self, category_id: str, row_id: str) -> dict:
        return next(entry for entry in self.site.categories[category_id]["entries"] if entry.get("id") == row_id)

    def test_the_column_is_shown_on_bridges_so_this_story_applies(self):
        # `in-panel` rides on the heading of a column the list folds into the panel (log D398).
        self.assertRegex(self.pages[f"{CATEGORY_US12_NAMES}.html"],
                         rf'<th scope="col"[^>]*>{re.escape(TODAY_HEADING)}</th>')

    def test_every_bridges_row_saying_not_stated_gives_a_dated_search_note(self):
        """Ran skipped for one commit as finding F1 (board post #4289): `bridges/starknet` showed "not stated"
        with no dated search note anywhere on its row, the one case US12's acceptance names, and its `planned`
        level puts it out of `SEARCHED_SUFFIX`'s reach. Settled by D194, which names the curves in `today` on
        the strength of BR-0313 rather than dating a search that never happened."""
        unstated = self.rows_saying_not_stated(f"{CATEGORY_US12_NAMES}.html")
        self.assertTrue(unstated, "no row says 'not stated'; this test has nothing to guard")
        for row_id in unstated:
            with self.subTest(row=row_id):
                self.assertRegex(flat_text(self.row_of(CATEGORY_US12_NAMES, row_id)), DATED_SEARCH,
                                 f"{row_id} shows '{TODAY_HEADING}: {NOT_STATED}' with no dated search note")

    def test_a_none_cell_always_ends_on_its_dated_search(self):
        """The rule behind the acceptance, for every category: a `none` level says when the search that found
        nothing was made (`sitedata.SEARCHED_SUFFIX`)."""
        checked = 0
        for category_id, category in self.site.categories.items():
            for entry in category.get("entries", []):
                for layer, cell in (entry.get("layers") or {}).items():
                    if not isinstance(cell, dict) or cell.get("level") != "none":
                        continue
                    checked += 1
                    with self.subTest(category=category_id, row=entry.get("id"), layer=layer):
                        self.assertRegex(flat_text(cell.get("text", "")), SEARCHED_SUFFIX)
        self.assertGreater(checked, 50, "no 'none' cell was found; this test would pass on an empty site")

    def test_nothing_says_not_stated_where_the_data_names_a_scheme_yet(self):
        """"not stated" must mean the source is silent, not that the row's own `today` was left empty while its
        text names what is in use."""
        for row_id in self.rows_saying_not_stated(f"{CATEGORY_US12_NAMES}.html"):
            with self.subTest(row=row_id):
                self.assertEqual(self.row_of(CATEGORY_US12_NAMES, row_id).get("today", []), [])


class RollupProofsAfterTheExpertReviewTest(RefreshedPages):
    """US12, the Rollup proofs half: what the fourth expert review corrected on that page, as the rules it was
    recorded under (log D188, D189, D190). Each is written as the rule, so a row that drifts back is caught and so
    is a new row making the same mistake — not as the sentence that happens to be in the data today.
    """

    def row_of(self, row_id: str) -> dict:
        return next(entry for entry in self.site.categories["rollup-proofs"]["entries"] if entry.get("id") == row_id)

    def status_text(self, row_id: str) -> str:
        """Every status cell of the row, joined.

        The page carried one `status` layer when these assertions were written; on 22 December it was split into
        `proof-generation` and `ethereum-verifier`, so a claim this test looks for now sits in whichever of the two
        it belongs to. Reading every layer keeps each assertion exactly as strict as it was: the sentence must still
        be on the row, and a `.get("status")` that silently returned "" would have passed nothing but an empty
        string to every `assertIn` below.
        """
        layers = self.row_of(row_id).get("layers") or {}
        return flat_text(" ".join((cell or {}).get("text", "") for cell in layers.values()))

    def test_a_move_to_a_stronger_classical_curve_says_it_is_classical(self):
        """log D188: a larger curve is classical hardening, never movement on the post-quantum levels. The rule is
        checked over every row of the site: a project answering the BN254 advisory with BLS12-381 must not have
        that read as progress."""
        found = []
        for category_id, category in self.site.categories.items():
            for entry in category.get("entries", []):
                whole = flat_text(entry)
                if not CLASSICAL_CURVE_MOVE.search(whole):
                    continue
                found.append(f"{category_id}/{entry.get('id')}")
                with self.subTest(row=f"{category_id}/{entry.get('id')}"):
                    self.assertIn("classical", whole, "a curve-to-curve move is not named as classical")
        self.assertIn("rollup-proofs/sp1", found, "the row D188 was taken for no longer describes that move")

    def test_the_sp1_row_describes_both_exposures_its_source_counts(self):
        """log D189: a row may not quote a source's own count and then describe a subset. Succinct counts two
        places where elliptic curves appear; the review found the row describing only the on-chain wrapper."""
        text = self.status_text("sp1")
        self.assertIn("two places where elliptic curves appear", text, "the quoted count is gone; D189's case changed")
        self.assertRegex(text, r"wrapper used for on-chain verification", "the first place is not described")
        self.assertRegex(text, r"second place is inside the proof system", "the second place is not described")
        self.assertIn("memory argument", text, "the second exposure is named without saying where it is")
        self.assertIn("discrete logarithm", text, "the assumption the second exposure rests on is not stated")

    def test_the_sp1_row_does_not_read_as_a_hash_based_core_with_one_curve(self):
        """What the review actually fixed: a reader was concluding that replacing the wrapper would make SP1
        post-quantum. The row has to say the short-term steps are not that."""
        text = self.status_text("sp1")
        self.assertIn("classical, not post-quantum", text)
        self.assertIn("not integrated", text, "VEIL is the hash-based replacement and is still a prototype")

    def test_a_rollup_naming_a_prover_it_does_not_control_names_the_dependency(self):
        """log D190: exposure inherited from another project's component is named, so a reader can see the row may
        change without this project publishing anything. Taiko's only ZK exposure is in its two provers."""
        text = self.status_text("taiko")
        for prover in ("RISC Zero", "SP1"):
            with self.subTest(prover=prover):
                self.assertIn(prover, text)
        self.assertRegex(text, r"[Ww]hichever of the two ZK proofs is used", "the row names one proof path only")

    def test_a_prover_and_its_wrapper_are_told_apart(self):
        """The review's other finding on this page: two rows of one table read as different technologies because
        one described its wrapper and the other its prover. Scroll's row now says which is which."""
        text = self.status_text("scroll")
        self.assertIn("That describes the wrapper, not the prover", text)
        self.assertIn("BabyBear", text, "the prover's field is not named")
        self.assertIn("final aggregation only", text, "the row does not say where the curve is left")

    def test_every_row_of_the_page_was_re_checked_in_this_plan(self):
        """The review ran over the refreshed page; a row it left untouched still has to carry its own check date."""
        for entry in self.site.categories["rollup-proofs"]["entries"]:
            with self.subTest(row=entry.get("id")):
                self.assertRegex(str(entry.get("as_of")), r"^\d{4}-\d{2}-\d{2}$")


if __name__ == "__main__":
    unittest.main()
