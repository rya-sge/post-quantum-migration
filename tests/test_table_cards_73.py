"""US9 of plan #73, Read every table on any screen: below 40rem every table whose cells take their meaning from a
column heading reads as labelled cards (#D47, R7), and from 80rem a page carrying a wide data table widens (#D32, R8).

The acceptance, "no table wider than its container at 390 px on those pages", cannot be measured without a browser.
What delivers it is tested instead, and the two parts are tested apart:

- **the data**: a cell that needs its column's name carries it, in `data-label`, equal to the heading's own words.
  This is checked over *every* rendered table, not over a list of page names, so a table added later is covered.
- **the stylesheet**: one rule turns any table with `data-label` cells into cards under 40rem, and every table sits
  in the `table-scroll` region, so even one the rule misses scrolls inside its own box instead of widening the page.

A table whose row header already names the value needs no `data-label`: the `facts` table of an algorithm page is
two columns, "Standard" and its value, and is named here so the exemption is visible rather than assumed.
"""

from __future__ import annotations

import html
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES

ROOT = Path(__file__).resolve().parents[1]
STYLESHEET = ROOT / "static" / "style.css"
PHONE_BREAKPOINT = "40rem"
WIDE_SCREEN_FROM = "80rem"
WIDE_READING_WIDTH = "90rem"
# A table whose first column is the row's name, so every row reads "<name>: <value>" without a column heading.
TABLES_NAMED_BY_THEIR_ROW_HEADER = ("facts",)

TABLE = re.compile(r"<table\b(?P<attributes>[^>]*)>(?P<body>.*?)</table>", re.S)
CLASS = re.compile(r'class="([^"]*)"')
THEAD = re.compile(r"<thead>(.*?)</thead>", re.S)
COLUMN_HEADING = re.compile(r'<th\b[^>]*scope="col"[^>]*>(.*?)</th>', re.S)
# The `<tr>`'s own attributes are captured, not skipped over: `labelled_cells` reads the class off the row to
# leave a grouping band out, and could not while this pattern threw it away.
ROW = re.compile(r"<tr\b(?P<attributes>[^>]*)>(?P<cells>.*?)</tr>", re.S)
CELL_OPEN = re.compile(r"<t(?P<kind>[dh])\b(?P<attributes>[^>]*)>")
DATA_LABEL = re.compile(r'data-label="([^"]*)"')
COLSPAN = re.compile(r'colspan="(\d+)"')
ARIA_HIDDEN = re.compile(r'<(?P<tag>\w+)\b[^>]*aria-hidden="true"[^>]*>.*?</(?P=tag)>', re.S)
TAGS = re.compile(r"<[^>]+>")
SCROLL_BEFORE = re.compile(r'<div class="table-scroll" tabindex="0" role="region" aria-label="[^"]*">\s*\Z')


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def render_all(site: sitedata.Site) -> dict[str, str]:
    pages: dict[str, str] = {}
    for render_group in PAGES.values():
        pages.update(render_group(site))
    return pages


def heading_words(fragment: str) -> str:
    """A heading as a reader hears it: the shapes and arrows marked `aria-hidden` dropped, then the markup."""
    return " ".join(html.unescape(TAGS.sub("", ARIA_HIDDEN.sub("", fragment))).split())


def table_class(attributes: str) -> str:
    found = CLASS.search(attributes)
    return found.group(1) if found else ""


def labelled_cells(body: str, columns: list[str]) -> list[tuple[int, str | None]]:
    """Every body `<td>` of a table as (its column index, its `data-label`), the row header and any `colspan`
    counted, so a cell is matched with the heading that stands above it."""
    after_head = body[THEAD.search(body).end():] if THEAD.search(body) else body
    cells = []
    for row in ROW.finditer(after_head):
        if "section-row" in row.group("attributes"):  # a band spanning the table, with no value under a heading
            continue
        index = 0
        for cell in CELL_OPEN.finditer(row.group("cells")):
            if cell.group("kind") == "d":
                label = DATA_LABEL.search(cell.group("attributes"))
                cells.append((index, html.unescape(label.group(1)) if label else None))
            span = COLSPAN.search(cell.group("attributes"))
            index += int(span.group(1)) if span else 1
    return cells


class RenderedSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = render_all(cls.site)
        cls.tables = [
            (page_path, table_class(found.group("attributes")), found.group("body"))
            for page_path, page_html in sorted(cls.pages.items())
            for found in TABLE.finditer(page_html)
        ]


class EveryCellCarriesItsColumnsNameTest(RenderedSite):
    """#D47, R7: a cell whose meaning comes from a column heading carries that heading, so the card it becomes
    under 40rem still says what the value is."""

    def column_headed_tables(self):
        for page_path, css, body in self.tables:
            if css in TABLES_NAMED_BY_THEIR_ROW_HEADER or not THEAD.search(body):
                continue
            columns = [heading_words(cell) for cell in COLUMN_HEADING.findall(THEAD.search(body).group(1))]
            if columns:
                yield page_path, css, body, columns

    def test_the_site_really_has_column_headed_tables_to_check(self):
        found = {(css, page_path) for page_path, css, _, _ in self.column_headed_tables()}
        self.assertGreater(len(found), 20, "no column-headed table was found; the tests below would be empty")

    def test_every_value_cell_carries_a_data_label(self):
        for page_path, css, body, _ in self.column_headed_tables():
            with self.subTest(page=page_path, table=css):
                missing = [index for index, label in labelled_cells(body, []) if label is None]
                self.assertEqual(missing, [], f"{len(missing)} cells of {css} carry no data-label")

    def test_each_data_label_is_the_words_of_the_heading_above_the_cell(self):
        """Not "a label", but *that* column's label: a cell under "Next milestone" must not read "Status"."""
        for page_path, css, body, columns in self.column_headed_tables():
            with self.subTest(page=page_path, table=css):
                for index, label in labelled_cells(body, columns):
                    self.assertLess(index, len(columns), f"{css} has a cell in column {index} of {len(columns)}")
                    self.assertEqual(label, columns[index], f"{css} column {index}")

    def test_a_heading_shape_is_not_read_into_the_label(self):
        """The level headings carry a shape marked `aria-hidden`; the card's label must be the word alone, as a
        screen reader hears the heading."""
        home = dict((css, body) for path, css, body in self.tables if path == "index.html")["overview-table"]
        columns = [heading_words(cell) for cell in COLUMN_HEADING.findall(THEAD.search(home).group(1))]
        self.assertIn("In production", columns)
        for word in columns:
            with self.subTest(column=word):
                self.assertNotRegex(word, r"[■●◕◐◇△✕○–]", "a shape is read into the column's name")

    def test_the_facts_table_is_named_by_its_rows_and_needs_no_label(self):
        """Named rather than silently skipped: each of its rows is "<name>: <value>", so a column name would repeat
        the row header. If it ever grows a column heading, the test above starts covering it."""
        facts = [(page_path, body) for page_path, css, body in self.tables if css == "facts"]
        self.assertTrue(facts, "no facts table was rendered")
        for page_path, body in facts:
            with self.subTest(page=page_path):
                self.assertIsNone(THEAD.search(body))
                self.assertIn('<th scope="row">', body)


class CardsOnAPhoneTest(RenderedSite):
    """#D47, log D149: under 40rem the stylesheet turns a `data-label` table into cards, each value under its own
    name. One rule covers every such table, so no page module carries a flag for it."""

    def phone_rules(self) -> str:
        sheet = STYLESHEET.read_text(encoding="utf-8")
        blocks = re.findall(r"@media \(max-width: " + re.escape(PHONE_BREAKPOINT) + r"\) \{(.*?)\n\}", sheet, re.S)
        self.assertTrue(blocks, f"no @media (max-width: {PHONE_BREAKPOINT}) block")
        return "\n".join(blocks)

    def test_a_data_label_table_becomes_cards_under_40rem(self):
        rules = self.phone_rules()
        self.assertIn("table:has(td[data-label]):not(.status-table)", rules)
        self.assertIn("table.status-table", rules, "the category tables have their own card rule")
        self.assertRegex(rules, r"td\[data-label\]::before \{ content: attr\(data-label\)")

    def test_the_card_rule_finds_its_tables_by_their_own_cells(self):
        """`:has(td[data-label])` means the rule follows the data: a table that gains labels gains cards, and one
        that loses them is not left as a wide table pretending to be a card."""
        rules = self.phone_rules()
        selectors = re.findall(r"table:has\(td\[data-label\]\)[^,{]*", rules)
        self.assertTrue(selectors, "the card rule no longer selects by data-label")

    def test_a_row_a_filter_hides_stays_hidden_as_a_card(self):
        """`display: block` on every row would otherwise override the `hidden` attribute the filter sets, and a
        filtered-out row would come back on a phone."""
        rules = self.phone_rules()
        self.assertEqual(len(re.findall(r"tr\[hidden\] \{ display: none", rules)), 2,
                         "both card rules must keep a hidden row hidden")

    def test_an_empty_cell_keeps_its_line_so_a_card_drops_nothing(self):
        sheet = STYLESHEET.read_text(encoding="utf-8")
        self.assertIn("A cell with no value keeps its line", sheet,
                      "the rule that keeps an empty cell's line is gone or no longer explained")

    def test_every_table_sits_in_a_region_a_keyboard_can_scroll(self):
        """The last resort behind the cards: a table the rule misses scrolls inside its own named region instead of
        widening the page, and that region is focusable, so a keyboard can scroll it."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                for found in TABLE.finditer(page_html):
                    self.assertRegex(page_html[: found.start()], SCROLL_BEFORE,
                                     f"a {table_class(found.group('attributes'))} table is not in a scroll region")


class WideScreenLayoutTest(RenderedSite):
    """#D32, R8: from 80rem (1280 px) a page carrying a wide data table widens to 90rem, so its columns wrap less.
    A page of prose, or one whose only table is narrow, keeps the 72rem reading width."""

    def wide_rule(self) -> str:
        sheet = STYLESHEET.read_text(encoding="utf-8")
        block = re.search(r"@media \(min-width: " + re.escape(WIDE_SCREEN_FROM) + r"\) \{(.*?)\n\}", sheet, re.S)
        self.assertIsNotNone(block, f"no @media (min-width: {WIDE_SCREEN_FROM}) block")
        return block.group(1)

    def test_a_page_with_a_wide_table_widens_and_only_then(self):
        rule = self.wide_rule()
        self.assertIn(f"max-width: {WIDE_READING_WIDTH}", rule)
        selectors = re.findall(r"main:has\(table\.([a-z0-9-]+)\)", rule)
        self.assertTrue(selectors, "the rule no longer selects a page by the table it carries")
        self.assertEqual(sorted(selectors), sorted(set(selectors)), "a table class is listed twice")

    def test_every_table_the_rule_names_is_a_table_the_site_renders(self):
        """A class that no page writes any more would be a rule that widens nothing."""
        rendered = {css for _, css, _ in self.tables}
        for css in re.findall(r"main:has\(table\.([a-z0-9-]+)\)", self.wide_rule()):
            with self.subTest(table=css):
                self.assertIn(css, rendered)

    def test_a_page_of_prose_keeps_the_reading_width(self):
        """The narrow `facts` and the About legend are not in the rule, so an algorithm page or the About page is
        not stretched to 90rem for a two-column table."""
        named = set(re.findall(r"main:has\(table\.([a-z0-9-]+)\)", self.wide_rule()))
        for css in ("facts", "legend-table", "sizes"):
            with self.subTest(table=css):
                self.assertNotIn(css, named)

    def test_the_default_reading_width_is_still_the_narrow_one(self):
        sheet = STYLESHEET.read_text(encoding="utf-8")
        main = re.search(r"(?m)^main \{([^}]*)\}", sheet)
        self.assertIsNotNone(main, "main has no rule")
        self.assertIn("max-width: 72rem", main.group(1))


if __name__ == "__main__":
    unittest.main()
