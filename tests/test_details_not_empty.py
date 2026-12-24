"""No "details" link is a dead end (D286).

A row's details section exists to carry what the table cannot: the full text of a cell the table shows as a short
line (#D2), an "Old keys" answer, an upgrade path, a "Ready for users" checklist, extra details, a node-upgrades
link, a figure, or the row's channels. A row with none of those used to render the section anyway, so a reader who
clicked "details" arrived at a heading, an as-of line and a link back to where they came from.

Six rows were in that state when this was written: three exchanges (HTX, Bitstamp, Poloniex), OCI Vault, Privacy
Cash and RISC Zero. Fifteen more had channels and nothing else, which is thin but is still something a reader came
for and is published nowhere else on the site, so those keep their section.

Four things are tested:

- **no section is content-free**, on every rendered page, so a row that loses its last cell text fails here rather
  than shipping another dead end;
- **the link and the section agree**: every `to-details` link has a section to land on, and every section has a link
  leading to it. Either one alone is a defect, the first a dead end and the second an anchor a reader cannot reach;
- **`has_details` itself**, on single-purpose fixtures, one per kind of content, so the predicate is pinned rather
  than inferred from whichever rows happen to exist;
- **the algorithm pages' "Who uses it" links resolve.** They pointed at `#e-<id>`, which a row with nothing to
  detail no longer has; they point at the table row now, which every row has.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render import category as category_page
from pqsite.render.base import PageContext

ROOT = Path(__file__).resolve().parents[1]

ENTRY_SECTION = re.compile(r'<section class="entry" id="e-([^"]+)">(.*?)</section>', re.S)
TO_DETAILS = re.compile(r'<a class="to-details" href="#e-([^"]+)">')
# Anything a reader could have come to the section for. The heading, the as-of line and the back-link are not here
# on purpose: they say nothing a reader did not already know when they clicked.
CONTENT = ('<ul>', '<figure', 'class="channels"')


def load_site():
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def all_pages(site) -> dict[str, str]:
    pages = {}
    for render_group in PAGES.values():
        pages.update(render_group(site))
    return pages


class NoEmptyDetailsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = all_pages(cls.site)

    def test_no_details_section_is_content_free(self):
        """A reader who clicks "details" always finds something the table did not already tell them."""
        for path, page_html in self.pages.items():
            for match in ENTRY_SECTION.finditer(page_html):
                row_id, body = match.group(1), match.group(2)
                with self.subTest(page=path, row=row_id):
                    self.assertTrue(
                        any(marker in body for marker in CONTENT),
                        f"{path}#e-{row_id} renders a details section with no content: only a heading, an as-of "
                        f"line and a back-link. Give the row something to show, or it should get no section.",
                    )

    def test_every_details_link_has_a_section(self):
        for path, page_html in self.pages.items():
            sections = {match.group(1) for match in ENTRY_SECTION.finditer(page_html)}
            for match in TO_DETAILS.finditer(page_html):
                with self.subTest(page=path, row=match.group(1)):
                    self.assertIn(match.group(1), sections, f'{path}: "details" link to a section the page lacks')

    def test_every_section_has_a_details_link(self):
        for path, page_html in self.pages.items():
            links = {match.group(1) for match in TO_DETAILS.finditer(page_html)}
            for match in ENTRY_SECTION.finditer(page_html):
                with self.subTest(page=path, row=match.group(1)):
                    self.assertIn(match.group(1), links, f"{path}: details section no row links to")

    def test_the_rows_that_had_lost_their_section_carry_their_website(self):
        """The six rows D286 left without a section have all gained content, and the last five gained it the same
        way: the project's own website moved into the details when the row's name became the details link (D378).

        `rollup-proofs/risc-zero` left this list on 22 December, by gaining a per-component table of its own.
        These five leave it carrying one link each, which is thin — and is the same thin that D286 judged worth a
        click for the fifteen rows whose section holds only an X account: the link is published nowhere else, and
        a reader who clicks the name is told where the project is. What would be a defect is a section with
        nothing in it, and `test_no_details_section_is_content_free` is what still forbids that.
        """
        for page, row_id in (
            ("exchanges.html", "htx"), ("exchanges.html", "bitstamp"), ("exchanges.html", "poloniex"),
            ("hsm-kms.html", "oci-vault"), ("privacy-protocols.html", "privacy-cash"),
        ):
            with self.subTest(page=page, row=row_id):
                self.assertIn(f'<tr id="row-{row_id}"', self.pages[page])
                section = self.pages[page].split(f'<section class="entry" id="e-{row_id}">', 1)[1]
                self.assertIn('class="channels">Channels: <a href="http', section.split("</section>", 1)[0])

    def test_a_rows_name_is_the_link_to_its_details(self):
        """D378: the name opens the details; it no longer leaves the site for the project's own website."""
        named = 0
        for path, page_html in self.pages.items():
            for row_id in {match.group(1) for match in ENTRY_SECTION.finditer(page_html)}:
                with self.subTest(page=path, row=row_id):
                    self.assertRegex(
                        page_html,
                        rf'<tr id="row-{re.escape(row_id)}"[^>]*><(?:td[^>]*>.*?</td><)?'
                        rf'th scope="row"[^>]*><a class="to-details" href="#e-{re.escape(row_id)}">',
                        f"{path}: row {row_id} does not open its details from its name",
                    )
                named += 1
        self.assertGreater(named, 300, "the rows were not found: the check would pass vacuously")

    def test_no_table_row_links_off_the_site_from_its_name(self):
        """The one click a reader makes most keeps them on the tracker (D378)."""
        for path, page_html in self.pages.items():
            for row in re.findall(r'<tr id="row-[^"]*"[^>]*><th scope="row"[^>]*>(.*?)</th>', page_html):
                with self.subTest(page=path, row=row[:40]):
                    self.assertNotIn('target="_blank"', row)


class HasDetailsTest(unittest.TestCase):
    """The predicate itself, one fixture per kind of content."""

    CTX = PageContext("chains.html")

    def has(self, extra: dict, upgrade_count: int = 0) -> bool:
        entry = {"id": "t", "name": "T", "as_of": "2026-12-21", **extra}
        return category_page.has_details(entry, None, self.CTX, upgrade_count=upgrade_count)

    def test_a_bare_row_has_no_details(self):
        self.assertFalse(self.has({}))

    def test_a_cell_with_no_short_is_not_details(self):
        """The table already shows that text in full, so repeating it under a "details" link tells a reader nothing."""
        self.assertFalse(self.has({"layers": {"accounts": {"level": "none", "text": "No public plan."}}}))

    def test_a_cell_with_a_short_is_details(self):
        self.assertTrue(self.has({"layers": {"accounts": {"level": "none", "short": "No plan", "text": "No plan yet."}}}))

    def test_channels_alone_are_details(self):
        self.assertTrue(self.has({"channels": {"x": "@zcash"}}))
        self.assertTrue(self.has({"channels": {"blog": "https://example.org/blog"}}))

    def test_a_website_alone_is_details(self):
        """D378: `url` is a channel now, and it is the one channel almost every row has."""
        self.assertTrue(self.has({"url": "https://example.org/"}))

    def test_a_channels_field_that_renders_nothing_is_not_details(self):
        """`x_none` records that the row was looked for and has no account; it puts no link on the page."""
        self.assertFalse(self.has({"channels": {"x_none": "2026-12-18"}}))

    def test_a_detail_is_details(self):
        self.assertTrue(self.has({"details": [{"text": "Something worth a line."}]}))

    def test_a_node_upgrades_line_is_details(self):
        self.assertTrue(self.has({}, upgrade_count=2))
        self.assertFalse(self.has({}, upgrade_count=0))

    def test_the_predicate_renders_nothing(self):
        """It must not call `ctx.cite`: a reference numbered here would renumber the markers on the page (#D286)."""
        ctx = PageContext("chains.html")
        entry = {"id": "t", "name": "T", "as_of": "2026-12-21",
                 "layers": {"accounts": {"level": "none", "short": "s", "text": "t [[CH-0001]]", "refs": ["CH-0001"]}},
                 "details": [{"text": "d [[CH-0002]]"}], "channels": {"x": "@zcash"}}
        self.assertTrue(category_page.has_details(entry, None, ctx))
        self.assertEqual(ctx.cited, [], "has_details numbered a reference: the page's markers would shift")
        self.assertEqual(ctx._popover_count, 0, "has_details took a popover id: the page's ids would shift")

    def test_an_empty_section_is_not_rendered(self):
        self.assertEqual(category_page._entry_details({"id": "t", "name": "T", "as_of": "2026-12-21"}, None, self.CTX), "")


class AlgorithmUserLinksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = all_pages(cls.site)

    def test_who_uses_it_links_the_table_row(self):
        """Pointing at `#e-<id>` broke for a row with no details section; `#row-<id>` every row has."""
        targets = 0
        for path, page_html in self.pages.items():
            if not path.startswith("algorithms/"):
                continue
            for href in re.findall(r'href="\.\./([a-z0-9-]+\.html)#(row|e)-([a-z0-9-]+)"', page_html):
                page, kind, row_id = href
                with self.subTest(page=path, target=f"{page}#{kind}-{row_id}"):
                    self.assertEqual(kind, "row", f"{path} links a details section rather than the table row")
                    self.assertIn(f'<tr id="row-{row_id}"', self.pages[page])
                targets += 1
        self.assertGreater(targets, 0, "no algorithm page links a row: the check would pass vacuously")


if __name__ == "__main__":
    unittest.main()
