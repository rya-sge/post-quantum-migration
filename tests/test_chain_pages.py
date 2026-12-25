"""The dedicated chain pages (D381) and the rule that keeps them true (D382).

A deep page repeats what a row says, and the deep page is the one nobody re-checks. This repository has already paid
for that: a reference pinned to a commit hid a retirement, and the published site named a deleted proof system for
nine days. So the design is that the page **derives** and never restates, and these tests are what holds it:

- **every figure on the page comes from the data.** The levels it shows are the row's levels, the layer texts are the
  row's texts, the details are the row's details, the signature sizes are the algorithm's sizes and the exposure
  figures are the exposed-keys dataset's. A number typed into the renderer would fail here.
- **the prose file cannot carry a claim.** It may hold no reference and no digit outside a `[[std:…]]` marker, and
  the two checks are exercised on spoilt copies so they cannot quietly stop running.
- **one page shape fits a chain that has shipped and one that has not.** A section whose data the chain has not got
  is absent, lead and heading included; a lead for such a section is an error rather than prose nobody reads.
- **the link and the page agree**: the row links the page and the page leads back to the row.
"""

from __future__ import annotations

import html
import json
import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render import category as category_page
from pqsite.render import chain_pages
from pqsite.render.base import PageContext

ROOT = Path(__file__).resolve().parents[1]
CHAIN = "bitcoin"
PAGE = sitedata.CHAIN_PAGES[CHAIN]


def load_site():
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def snippet(data_text: str, words: int = 6) -> str:
    """The opening words of a data string as the page carries them: cut before the first marker, then escaped the
    way `base.text` escapes every data string, so an apostrophe matches `&#x27;` and not itself."""
    opening = " ".join(data_text.split()[:words]).split("[[")[0].split("{{")[0].strip()
    return html.escape(opening, quote=True)


class ChainPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = {}
        for render_group in PAGES.values():
            cls.pages.update(render_group(cls.site))
        cls.page = cls.pages[PAGE]
        cls.row = sitedata.chain_row(cls.site, CHAIN)

    # --- it exists, and the row leads to it --------------------------------------------------

    def test_the_page_is_built_for_every_chain_of_the_map(self):
        for chain_id, path in sitedata.CHAIN_PAGES.items():
            with self.subTest(chain=chain_id):
                self.assertIn(path, self.pages)
                self.assertIn(f"<h1>{sitedata.chain_row(self.site, chain_id).get('name', '')}", self.pages[path])

    def test_the_row_links_the_page_and_the_page_leads_back(self):
        self.assertIn(f'<a href="{PAGE}">', self.pages["chains.html"])
        self.assertIn(f'href="../chains.html#row-{CHAIN}"', self.page)

    def test_the_page_has_a_prose_file_with_no_key_the_renderer_ignores(self):
        content = json.loads((ROOT / f"data/chain-pages/{CHAIN}.json").read_text(encoding="utf-8"))
        self.assertEqual(set(content) - {"id", "title", "lead", "sections"}, set())
        self.assertEqual(content["id"], CHAIN)

    # --- derive, do not restate ---------------------------------------------------------------

    def test_every_level_shown_is_the_rows_own_level(self):
        """The badges on the page are the row's levels and nothing else: a level typed here would show up as a badge
        the row does not carry."""
        shown = set(re.findall(r'<span class="status status-([\w-]+)"', self.page))
        in_the_row = {cell.get("level") for cell in (self.row.get("layers") or {}).values()}
        in_the_row |= {step.get("level") for step in self.row.get("path") or []}
        self.assertTrue(shown)
        self.assertEqual(shown - in_the_row, set(), "the page shows a level the row does not carry")

    def test_every_layer_cell_is_shown_in_full(self):
        """The table shows a long cell's short line; this page shows the text itself, so a cell that drifted from the
        row would be visible here. The first words of each cell are enough to pin that."""
        for layer, cell in (self.row.get("layers") or {}).items():
            with self.subTest(layer=layer):
                self.assertIn(snippet(cell["text"]), self.page)

    def test_every_detail_of_the_row_is_on_the_page(self):
        details = self.row.get("details") or []
        self.assertGreater(len(details), 5, "the Bitcoin row lost its details: this check would pass vacuously")
        items = self.page.count('<li>') + self.page.count('<li class=')
        self.assertGreater(items, len(details))
        for detail in details:
            with self.subTest(detail=detail["text"][:40]):
                self.assertIn(snippet(detail["text"], 5), self.page)

    def test_the_signature_sizes_are_the_algorithms_own(self):
        for algo_id in self.row.get("schemes") or []:
            for size in self.site.algorithms[algo_id].get("signature_sizes") or []:
                with self.subTest(scheme=algo_id, bytes=size.get("signature")):
                    self.assertIn(f"{size['signature']:,}", self.page)
                    self.assertIn(f"{size['public_key']:,}", self.page)

    def test_the_exposure_figures_are_the_datasets_own(self):
        top = self.site.bitcoin_exposure["top100"]
        self.assertIn(f"{top['exposed_btc']:,.0f} BTC", self.page)
        self.assertIn(f">{top['exposed_addresses']}<", self.page)
        self.assertIn(self.site.bitcoin_exposure["as_of"], self.page)

    def test_the_standards_listed_are_the_ones_the_row_names(self):
        named = sitedata.chain_page_standards(self.site, self.row)
        self.assertTrue(named, "the Bitcoin row names no standard: this check would pass vacuously")
        for std_id in named:
            with self.subTest(standard=std_id):
                self.assertIn(self.site.standards[std_id]["name"], self.page)

    def test_the_page_states_no_date_of_its_own(self):
        """Its one date is the row's `as_of`, because it holds no fact of its own and so has nothing to date."""
        self.assertIn(f'<time datetime="{self.row["as_of"]}">', self.page)

    # --- the prose file cannot carry a claim ---------------------------------------------------

    def test_the_prose_file_cites_nothing(self):
        text = (ROOT / f"data/chain-pages/{CHAIN}.json").read_text(encoding="utf-8")
        self.assertEqual(sitedata.REF_MARKER.findall(text), [])
        self.assertNotIn('"refs"', text)

    def test_a_reference_in_the_prose_is_an_error(self):
        ref_id = next(iter(self.site.refs))
        problems = sitedata._check_chain_page_prose(f"A claim [[{ref_id}]].", "where")
        self.assertTrue(any("cites" in problem.message for problem in problems))
        self.assertTrue(all(problem.severity == "error" for problem in problems))

    def test_a_digit_in_the_prose_is_an_error(self):
        problems = sitedata._check_chain_page_prose("Signatures of 548 bytes.", "where")
        self.assertTrue(any("digit" in problem.message for problem in problems))

    def test_a_standard_marker_may_carry_its_own_number(self):
        """The number a reader sees in a standard marker comes from `standards.json`, not from the author."""
        self.assertEqual(sitedata._check_chain_page_prose("As [[std:bip-360]] defines it.", "where"), [])

    def test_the_real_prose_file_passes_both_checks(self):
        content = json.loads((ROOT / f"data/chain-pages/{CHAIN}.json").read_text(encoding="utf-8"))
        blocks = [("lead", content["lead"])] + sorted(content["sections"].items())
        for name, block in blocks:
            with self.subTest(block=name):
                self.assertEqual(sitedata._check_chain_page_prose(block, name), [])

    def test_every_lead_reaches_the_page(self):
        content = json.loads((ROOT / f"data/chain-pages/{CHAIN}.json").read_text(encoding="utf-8"))
        drawn = dict(sitedata.chain_page_sections(self.site, CHAIN))
        for section_id, block in content["sections"].items():
            with self.subTest(section=section_id):
                self.assertIn(section_id, drawn, "a lead for a section the page does not draw")
                self.assertIn(snippet(sitedata.plain_join(block), 8), self.page)

    # --- one shape for a chain that has shipped and one that has not ---------------------------

    def test_a_section_the_chain_cannot_fill_is_absent(self):
        """Bitcoin's accounts are `planned`, so it carries no "Ready for users" checklist; the page shows neither the
        heading nor an empty section, which is what makes the same template fit a chain that has shipped."""
        self.assertNotIn("ready", self.row)
        self.assertNotIn('<section id="ready">', self.page)
        self.assertNotIn("Ready for users", self.page)

    def test_the_sections_drawn_follow_the_data_not_a_fixed_list(self):
        site = load_site()
        shipped = {"id": "shipped", "name": "Shipped", "as_of": "2026-12-24",
                   "layers": {"accounts": {"level": "production", "text": "In use."}},
                   "ready": {"as_of": "2026-12-24"}, "details": [{"text": "One."}]}
        site.categories["chains"]["entries"] = [shipped]
        site.chain_pages = {"shipped": {}}
        try:
            sitedata.CHAIN_PAGES["shipped"] = "chains/shipped.html"
            drawn = [section_id for section_id, _ in sitedata.chain_page_sections(site, "shipped")]
        finally:
            sitedata.CHAIN_PAGES.pop("shipped")
        self.assertIn("ready", drawn)
        self.assertIn("standing", drawn)
        self.assertNotIn("path", drawn, "a chain with nothing to migrate must not get an upgrade-path section")
        self.assertNotIn("oldkeys", drawn)
        self.assertNotIn("exposure", drawn)
        self.assertNotIn("schemes", drawn, "a row naming no scheme gets no schemes section")

    def test_every_section_of_the_constant_has_a_body_function(self):
        self.assertEqual(set(chain_pages.SECTION_BODIES),
                         {section_id for section_id, _ in sitedata.CHAIN_PAGE_SECTIONS})

    def test_the_sections_drawn_are_the_sections_rendered(self):
        for section_id, heading in sitedata.chain_page_sections(self.site, CHAIN):
            with self.subTest(section=section_id):
                self.assertIn(f'<section id="{section_id}">', self.page)
                self.assertIn(heading, self.page)

    # --- the data checks fire ------------------------------------------------------------------

    def test_the_real_data_raises_no_chain_page_problem(self):
        problems = sitedata._check_chain_pages(self.site)
        self.assertEqual([str(problem) for problem in problems], [])

    def test_a_missing_lead_is_an_error(self):
        site = load_site()
        site.chain_pages[CHAIN] = {**site.chain_pages[CHAIN],
                                   "sections": {k: v for k, v in site.chain_pages[CHAIN]["sections"].items()
                                                if k != "standing"}}
        messages = " ".join(problem.message for problem in sitedata._check_chain_pages(site))
        self.assertIn("no lead for the 'standing' section", messages)

    def test_a_lead_for_a_section_the_page_cannot_draw_is_an_error(self):
        site = load_site()
        sections = {**site.chain_pages[CHAIN]["sections"], "ready": "A lead nobody reads."}
        site.chain_pages[CHAIN] = {**site.chain_pages[CHAIN], "sections": sections}
        messages = " ".join(problem.message for problem in sitedata._check_chain_pages(site))
        self.assertIn("does not fill", messages)

    def test_a_prose_file_for_no_page_is_an_error(self):
        """Prose nobody renders is prose nobody reads, so a file named for a chain with no page fails the build.

        The chain it names is read from the data rather than written here: as pages are added, a hardcoded name
        becomes a chain that has a page, and the fixture then describes no real condition, so the test breaks for a
        reason that has nothing to do with the rule it guards."""
        rows = (self.site.categories.get("chains") or {}).get("entries", [])
        no_page = next(row["id"] for row in rows if row.get("id") not in sitedata.CHAIN_PAGES)
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            (data / "chain-pages").mkdir()
            (data / "chain-pages" / f"{no_page}.json").write_text("{}", encoding="utf-8")
            for chain_id in sitedata.CHAIN_PAGES:
                (data / "chain-pages" / f"{chain_id}.json").write_text("{}", encoding="utf-8")
            reader = sitedata._JsonReader(data)
            sitedata._load_chain_pages(reader)
        messages = " ".join(problem.message for problem in reader.problems)
        self.assertIn(f"no dedicated page for the chain {no_page!r}", messages)

    def test_a_missing_prose_file_is_an_error_when_the_chain_has_a_row(self):
        """The page is built and in the sitemap, so a missing file would publish a page with no prose at all.

        The loader itself says nothing, because a fixture data folder holds none of the page datasets and must
        still load clean; the check reports it, and only for a chain whose row means the page is really built."""
        with tempfile.TemporaryDirectory() as folder:
            reader = sitedata._JsonReader(Path(folder))
            self.assertEqual(sitedata._load_chain_pages(reader), {})
            self.assertEqual(reader.problems, [])
        site = load_site()
        site.chain_pages.clear()
        problems = sitedata._check_chain_pages(site)
        self.assertEqual([problem.severity for problem in problems], ["error"] * len(sitedata.CHAIN_PAGES))
        self.assertIn("file missing", problems[0].message)

    def test_a_missing_prose_file_is_silent_for_a_chain_with_no_row(self):
        """A chain in the map but not in the data draws no page worth prose, which is the state of a fixture site."""
        site = load_site()
        site.chain_pages.clear()
        site.categories["chains"] = {**site.categories["chains"], "entries": []}
        self.assertEqual(sitedata._check_chain_pages(site), [])

    def test_a_diagram_may_be_placed_on_a_chain_page(self):
        placed = sitedata.diagram_placements(self.site, PAGE, "intro")
        self.assertTrue(placed, "the Bitcoin page draws no diagram: its design section would be absent")
        for diagram_id in placed:
            with self.subTest(diagram=diagram_id):
                self.assertIn(f'id="fig-{diagram_id}"', self.page)


class RowDetailsLinkTest(unittest.TestCase):
    """The link the maintainer asked for: "a link toward this page in the corresponding details of the blockchain"."""

    CTX = PageContext("chains.html")

    def test_the_link_is_the_first_item_of_the_details(self):
        row = {"id": CHAIN, "name": "Bitcoin"}
        item = category_page._chain_page_line(row, "chains", self.CTX)
        self.assertIn(f'href="{PAGE}"', item)
        self.assertIn("Bitcoin in detail", item)

    def test_a_chain_with_no_page_gets_no_link(self):
        self.assertEqual(category_page._chain_page_line({"id": "solana", "name": "Solana"}, "chains", self.CTX), "")

    def test_another_category_gets_no_link(self):
        """A row id of another category that happened to match a chain's must not inherit that chain's page."""
        self.assertEqual(category_page._chain_page_line({"id": CHAIN, "name": "Bitcoin"}, "exchanges", self.CTX), "")

    def test_the_link_counts_as_details(self):
        entry = {"id": CHAIN, "name": "Bitcoin", "as_of": "2026-12-24"}
        self.assertFalse(category_page.has_details(entry, None, self.CTX))
        self.assertTrue(category_page.has_details(entry, None, self.CTX, chain_page=True))


if __name__ == "__main__":
    unittest.main()
