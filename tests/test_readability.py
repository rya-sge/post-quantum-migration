"""Readability of the category pages and the size charts (plan pq-readability-hw-staking, P1 and P2; log D147-D151,
D159): short lines and where their full text goes (#D2), the short-line rules (#D4, #D30, #D42), the summary line
(#D5, #D43), the four colour bands (#D6), "Back to the table" (#D10), the "Rank" heading (#D8), the phone cards
(#D7, #D41), the three size charts (#D51-#D54) and the About page's contract sources (log D159)."""

import copy
import functools
import html
import json
import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.sitedata import ANY_MARKER, NUMBER, REF_MARKER, visible_words
from tests.test_pages_v2 import REPO_DIR, chains_table, render_all
from tests.test_sitedata import minimal_data_files, write_minimal_site

SHORT_MAX_WORDS = 20  # #D4
SHORT_NEEDED_OVER_WORDS = 25  # #D3, a test failure from P3 (#D30)
MONTH_OR_QUARTER = re.compile(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b|\bQ[1-4]\b")
# The four bands of #D6, each with its levels in legend order.
BANDS = (
    ("in-use", "In use", ("production", "live", "partly-live")),
    ("testing", "Testing", ("testing",)),
    ("planned", "Planned or research", ("planned", "research")),
    ("no-plan", "No plan", ("none", "not-covered", "na")),
)
TAG = re.compile(r"<[^>]+>")
LABELLED_CELL = re.compile(r'<td data-label="([^"]+)"[^>]*>(.*?)</td>', re.S)
HEADING = re.compile(r'<th scope="col"[^>]*>(.*?)</th>', re.S)
STATUS_CLASS = re.compile(r'class="status status-([a-z-]+)"')


@functools.lru_cache(maxsize=1)
def real_site() -> tuple[sitedata.Site, dict[str, str]]:
    """The site built from the repository's data, unranked, rendered once for the whole module."""
    with tempfile.TemporaryDirectory() as tmp:
        site = sitedata.load(REPO_DIR / "data", REPO_DIR / "content", rank_file=Path(tmp) / "absent.json")
    return site, render_all(site)


def layer_cells(site: sitedata.Site):
    """Every layer cell of every category: (category id, entry, layer, cell)."""
    for category_id, category in site.categories.items():
        for entry in category.get("entries", []):
            for layer, cell in (entry.get("layers") or {}).items():
                if cell:
                    yield category_id, entry, layer, cell


def table_row(page: str, entry_id: str) -> str:
    table = chains_table(page)
    start = table.index(f'<tr id="row-{entry_id}"')
    return table[start:table.index("</tr>", start)]


def entry_section(page: str, entry_id: str) -> str:
    start = page.index(f'<section class="entry" id="e-{entry_id}">')
    return page[start:page.index("</section>", start)]


def has_entry_section(page: str, entry_id: str) -> bool:
    """A row with nothing to detail renders no section at all (D286), so a check that reads one skips it. Every such
    row is checked by `tests/test_details_not_empty.py`, which is what says the section is rightly absent."""
    return f'<section class="entry" id="e-{entry_id}">' in page


def plain(fragment: str) -> str:
    return " ".join(html.unescape(TAG.sub(" ", fragment)).split())


def headings(table: str) -> list[str]:
    head = table[table.index("<thead>"):table.index("</thead>")]
    return [plain(heading) for heading in HEADING.findall(head)]


class RealSiteTestCase(unittest.TestCase):
    site: sitedata.Site
    pages: dict[str, str]

    @classmethod
    def setUpClass(cls) -> None:
        cls.site, cls.pages = real_site()

    def short_cells(self):
        return [(c, e, layer, cell) for c, e, layer, cell in layer_cells(self.site) if "short" in cell]


# --- short lines: rendering (#D2) -----------------------------------------------------------------------------


class ShortLineRenderingTest(RealSiteTestCase):
    def test_there_are_short_lines_to_check(self):
        self.assertGreater(len(self.short_cells()), 100)

    def test_a_short_cell_shows_its_badge_then_the_short_line_then_more(self):
        for category_id, entry, layer, cell in self.short_cells():
            more_href = f'href="#e-{entry["id"]}-{layer}"'
            with self.subTest(cell=f'{category_id}/{entry["id"]}/{layer}'):
                cells = [body for _, body in LABELLED_CELL.findall(table_row(self.pages[f"{category_id}.html"], entry["id"]))]
                shown = [body for body in cells if more_href in body]
                self.assertEqual(len(shown), 1)
                body = shown[0]
                badge = body.index(f'class="status status-{cell["level"]}"')
                short = body.index('<span class="short">')
                more = body.index(f'<a class="more" {more_href}>more')
                self.assertLess(badge, short)
                self.assertLess(short, more)
                self.assertNotIn('class="ref"', body)  # the references stay with the full text
                self.assertTrue(plain(body[short:more]))

    def test_the_details_open_with_the_full_text_and_its_references(self):
        for category_id, entry, layer, cell in self.short_cells():
            with self.subTest(cell=f'{category_id}/{entry["id"]}/{layer}'):
                section = entry_section(self.pages[f"{category_id}.html"], entry["id"])
                start = section.index(f'<li id="e-{entry["id"]}-{layer}">')
                item = section[start:section.index("</li>", start)]
                self.assertRegex(item, r'^<li id="[^"]+"><strong>[^<]+:</strong> ')
                for ref_id in set(REF_MARKER.findall(cell["text"])) | set(cell.get("refs", [])):
                    self.assertIn(f'href="#ref-{ref_id}"', item)
                lead = re.split(r"\[\[|\{\{", cell["text"])[0].strip()
                if lead:
                    self.assertIn(lead, plain(item))

    def test_the_full_texts_come_first_in_the_page_layer_order(self):
        for category_id, category in self.site.categories.items():
            page = self.pages[f"{category_id}.html"]
            for entry in category.get("entries", []):
                cells = entry.get("layers") or {}
                expected = [f'e-{entry["id"]}-{layer}' for layer in category.get("layers", []) if (cells.get(layer) or {}).get("short")]
                with self.subTest(entry=f'{category_id}/{entry["id"]}'):
                    if not has_entry_section(page, entry["id"]):
                        # D286: no section. `expected` is empty for such a row, so there was never an order to check.
                        self.assertEqual(expected, [])
                        continue
                    items = re.findall(r'<li(?: id="([^"]*)")?>', entry_section(page, entry["id"]))
                    self.assertEqual(items[:len(expected)], expected)
                    self.assertNotIn(f'e-{entry["id"]}-', " ".join(items[len(expected):]))

    def test_each_more_link_reaches_one_anchor_and_no_cell_without_short_has_one(self):
        expected: dict[str, set[str]] = {}
        for category_id, entry, layer, _ in self.short_cells():
            expected.setdefault(category_id, set()).add(f'e-{entry["id"]}-{layer}')
        for category_id in self.site.categories:
            page = self.pages[f"{category_id}.html"]
            with self.subTest(category=category_id):
                links = re.findall(r'<a class="more" href="#([^"]+)">', page)
                self.assertEqual(sorted(links), sorted(expected.get(category_id, set())))
                for anchor in links:
                    self.assertEqual(page.count(f' id="{anchor}"'), 1)

    def test_a_cell_without_a_short_line_shows_its_full_text_and_references(self):
        for category_id, entry, layer, cell in layer_cells(self.site):
            if "short" in cell or not (cell.get("refs") or REF_MARKER.search(cell.get("text", ""))):
                continue
            with self.subTest(cell=f'{category_id}/{entry["id"]}/{layer}'):
                row = table_row(self.pages[f"{category_id}.html"], entry["id"])
                bodies = [body for _, body in LABELLED_CELL.findall(row) if f'class="status status-{cell["level"]}"' in body]
                self.assertTrue(any('class="ref"' in body and 'class="more"' not in body for body in bodies))


# --- short lines: the rules on the data (#D4, #D30, #D42) ---------------------------------------------------------


class ShortLineRulesTest(RealSiteTestCase):
    def test_no_short_line_is_over_20_visible_words(self):
        for category_id, entry, layer, cell in self.short_cells():
            with self.subTest(cell=f'{category_id}/{entry["id"]}/{layer}'):
                self.assertLessEqual(visible_words(cell["short"]), SHORT_MAX_WORDS)

    def test_no_short_line_holds_a_marker(self):
        for category_id, entry, layer, cell in self.short_cells():
            with self.subTest(cell=f'{category_id}/{entry["id"]}/{layer}'):
                self.assertIsNone(ANY_MARKER.search(cell["short"]))
                self.assertNotIn("[[", cell["short"])

    def test_every_number_and_date_of_a_short_line_is_in_its_cell(self):
        for category_id, entry, layer, cell in self.short_cells():
            with self.subTest(cell=f'{category_id}/{entry["id"]}/{layer}'):
                for number in NUMBER.findall(cell["short"]):
                    self.assertIn(number, NUMBER.findall(cell["text"]))
                for month_or_quarter in MONTH_OR_QUARTER.findall(cell["short"]):
                    self.assertIn(month_or_quarter, MONTH_OR_QUARTER.findall(cell["text"]))

    def test_every_cell_over_25_visible_words_has_a_short_line_on_every_category(self):
        checked = set()
        for category_id, entry, layer, cell in layer_cells(self.site):
            checked.add(category_id)
            if visible_words(cell.get("text", "")) > SHORT_NEEDED_OVER_WORDS:
                with self.subTest(cell=f'{category_id}/{entry["id"]}/{layer}'):
                    self.assertIn("short", cell)
        self.assertEqual(checked, {category_id for category_id, c in self.site.categories.items() if c.get("layers")})


class VisibleWordsTest(unittest.TestCase):
    """#D42, and punctuation stuck to a marker joining its word (P3 seat1 fix)."""

    def test_markers_count_as_d42_says(self):
        self.assertEqual(visible_words("ML-DSA accounts [[CH-0001]] on mainnet"), 4)
        self.assertEqual(visible_words("see [[fig:sizes]] the [[std:fips-204]] text"), 4)
        self.assertEqual(visible_words("uses {{ml-dsa}} keys"), 3)
        self.assertEqual(visible_words("uses {{ml-dsa|lattice signatures}} now"), 4)
        self.assertEqual(visible_words(""), 0)

    def test_punctuation_stuck_to_a_term_joins_it(self):
        self.assertEqual(visible_words("({{ml-dsa}}"), 1)
        self.assertEqual(visible_words("schemes ({{ml-dsa}}, {{slh-dsa}})."), 3)
        self.assertEqual(visible_words("{{ml-dsa}}-based keys"), 2)
        self.assertEqual(visible_words('"{{ml-dsa|lattice signatures}}".'), 2)

    def test_punctuation_after_a_dropped_reference_joins_the_word_before(self):
        self.assertEqual(visible_words("on mainnet [[CH-0001]]."), 2)
        self.assertEqual(visible_words("on mainnet [[CH-0001]] [[CH-0002]]; then"), 3)
        self.assertEqual(visible_words("the [[std:fips-204]], then"), 3)

    def test_two_words_never_merge(self):
        self.assertEqual(visible_words("{{ml-dsa}}{{slh-dsa}}"), 2)
        self.assertEqual(visible_words("keys{{ml-dsa}}"), 2)
        self.assertEqual(visible_words("one[[CH-0001]]two"), 2)
        self.assertEqual(visible_words("a — b"), 3)  # punctuation not stuck to a marker still counts, as before


# --- the summary line, the bands, the way back, the Rank heading -------------------------------------------------


class LevelSummaryTest(RealSiteTestCase):
    """#D5, #D43: one line per layer, the count of rows at each level present, in legend order, from the rows."""

    def test_each_layer_line_counts_the_rows_at_each_level(self):
        for category_id, category in self.site.categories.items():
            if not category.get("layers"):
                continue
            page = self.pages[f"{category_id}.html"]
            start = page.index('<div class="level-summary">')
            summary = page[start:page.index("</div>", start)]
            lines = re.findall(r"<li><strong>([^<]+):</strong>(.*?)</li>", summary)
            with self.subTest(category=category_id):
                self.assertEqual(len(lines), len(category["layers"]))
            for layer, (label, line) in zip(category["layers"], lines):
                levels = [((entry.get("layers") or {}).get(layer) or {}).get("level") for entry in category["entries"]]
                expected = [(level, levels.count(level)) for level in sitedata.LEGEND if level in levels]
                shown = [(level, int(count)) for level, count in re.findall(
                    r'class="status status-([a-z-]+)"[^>]*><span class="shape" aria-hidden="true">[^<]+</span> (\d+) ', line)]
                with self.subTest(category=category_id, layer=layer):
                    self.assertEqual(shown, expected)
                    self.assertEqual(sum(count for _, count in shown), sum(level is not None for level in levels))
                    for level, count in expected:
                        self.assertIn(f"{count} {html.escape(sitedata.LEGEND[level].word)}</span>", line)

    def test_the_summary_sits_under_the_table_with_the_legend(self):
        """The rows come first and the figures follow, under "Reading this table" (log D397). The summary keeps
        its place after the legend, because a reader meets the levels before the count of them; both are now
        below the table rather than between the reader and it."""
        for category_id, category in self.site.categories.items():
            if not category.get("layers"):
                continue
            page = self.pages[f"{category_id}.html"]
            with self.subTest(category=category_id):
                summary = page.index('<div class="level-summary">')
                self.assertLess(page.index('<table class="status-table"'), summary)
                self.assertLess(page.index('<h2 id="reading-this-table">'), summary)
                self.assertLess(page.index('<div class="legend">'), summary)

    def test_the_home_page_has_no_summary_line(self):
        self.assertNotIn("level-summary", self.pages["index.html"])  # #D39


class LegendBandsTest(RealSiteTestCase):
    """#D6: the legend groups the nine levels under four band names, each level keeping its shape and word."""

    def test_the_legend_shows_the_four_bands_in_order_with_their_levels(self):
        for category_id, category in self.site.categories.items():
            if not category.get("layers"):
                continue
            page = self.pages[f"{category_id}.html"]
            start = page.index('<ul class="legend-bands">')
            legend = page[start:page.index("</ul>", start)]
            bands = re.findall(r'<li class="band band-([a-z-]+)"><span class="band-name">([^<]+):</span>(.*?)</li>', legend)
            with self.subTest(category=category_id):
                self.assertEqual([(band_id, name) for band_id, name, _ in bands], [(band_id, name) for band_id, name, _ in BANDS])
                for (_, _, levels), (_, _, body) in zip(BANDS, bands):
                    self.assertEqual(tuple(STATUS_CLASS.findall(body)), levels)
                    for level in levels:
                        self.assertIn(f'{sitedata.LEGEND[level].shape}</span> {html.escape(sitedata.LEGEND[level].word)}', body)


class BackToTableTest(RealSiteTestCase):
    """#D10: each details section ends with "Back to the table", to its own row."""

    def test_each_details_section_ends_with_a_link_to_its_row(self):
        for category_id, category in self.site.categories.items():
            page = self.pages[f"{category_id}.html"]
            for entry in category.get("entries", []):
                with self.subTest(entry=f'{category_id}/{entry["id"]}'):
                    # Every row has a table row to go back to, section or no section.
                    self.assertIn(f'<tr id="row-{entry["id"]}"', page)
                    if not has_entry_section(page, entry["id"]):
                        continue  # D286: no section, so no back-link to check
                    section = entry_section(page, entry["id"])
                    self.assertRegex(section, rf'<p class="back-to-table"><a href="#row-{re.escape(entry["id"])}">Back to the table'
                                              r'<span class="visually-hidden">: [^<]+</span></a></p>$')


class RankHeadingTest(unittest.TestCase):
    """#D8: with ranks, the column heading reads "Rank"; the source and date are in a line above the table."""

    def test_the_rank_heading_reads_rank(self):
        files = copy.deepcopy(minimal_data_files())
        entries = {entry["id"]: entry for entry in files["categories/chains.json"]["entries"]}
        entries["alpha"]["cmc_id"] = 1001
        with tempfile.TemporaryDirectory() as tmp:
            rank_file = Path(tmp) / "market-rank.json"  # never the real ~/.cache file
            rank_file.write_text(json.dumps({"source": "CoinMarketCap", "as_of": "2026-12-10", "ranks": {"1001": 4}}), encoding="utf-8")
            site = sitedata.load(*write_minimal_site(Path(tmp) / "site", files), rank_file=rank_file)
        page = render_all(site)["chains.html"]
        table = chains_table(page)
        self.assertEqual(headings(table)[:2], ["Rank", "Name"])
        self.assertNotIn("rank", " ".join(headings(table)[1:]).lower())
        self.assertIn('<p class="rank-source">Rank: by market cap, CoinMarketCap, <time datetime="2026-12-10">', page)


# --- phone cards (#D7, #D41) -------------------------------------------------------------------------------------


def media_blocks(css: str, query: str) -> list[str]:
    """The bodies of every `@media <query>` block of a stylesheet, braces matched."""
    blocks = []
    for match in re.finditer(re.escape(f"@media {query}") + r"\s*\{", css):
        depth, position = 1, match.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(css[position], 0)
            position += 1
        blocks.append(css[match.end():position - 1])
    return blocks


def css_rules(block: str) -> list[tuple[list[str], str]]:
    """(selectors, declarations) of each plain rule in a block, comments dropped."""
    block = re.sub(r"/\*.*?\*/", "", block, flags=re.S)
    return [([selector.strip() for selector in selectors.split(",")], body)
            for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", block)]


class PhoneCardsTest(RealSiteTestCase):
    def test_under_40rem_status_table_rows_and_cells_become_blocks(self):
        css = (REPO_DIR / "static" / "style.css").read_text(encoding="utf-8")
        rules = [rule for block in media_blocks(css, "(max-width: 40rem)") for rule in css_rules(block)]
        displayed_as_block = {selector for selectors, body in rules if re.search(r"\bdisplay:\s*block\b", body) for selector in selectors}
        for selector in ("table.status-table", "table.status-table tbody", "table.status-table tr", "table.status-table td",
                         "table.status-table tbody th"):
            with self.subTest(selector=selector):
                self.assertIn(selector, displayed_as_block)
        labels = [body for selectors, body in rules if "table.status-table td[data-label]::before" in selectors]
        self.assertTrue(labels and "content: attr(data-label)" in labels[0])

    def test_every_status_table_cell_carries_its_column_heading(self):
        tables = 0
        for path, page in self.pages.items():
            for start in [match.start() for match in re.finditer('<table class="status-table"', page)]:
                tables += 1
                table = page[start:page.index("</table>", start)]
                column_headings = [heading for heading in headings(table) if heading != "Name"]
                for row in re.findall(r"<tr id=.*?</tr>", table, re.S):
                    with self.subTest(page=path, row=row[:40]):
                        cells = re.findall(r"<td\b[^>]*>", row)
                        labels = [html.unescape(label) for label, _ in LABELLED_CELL.findall(row)]
                        self.assertEqual(len(labels), len(cells))
                        self.assertEqual(labels, column_headings)
        self.assertGreaterEqual(tables, len(self.site.categories))


# --- the size charts (#D51-#D54) ---------------------------------------------------------------------------------

# Chart id -> (which size table, the size column's heading, the ratio column's heading or None).
CHARTS = {
    "chart-sig": (0, "Signature (bytes)", "Signature vs ECDSA (64 B)"),
    "chart-sig-pk": (0, "Public key (bytes)", None),
    "chart-kem": (1, "Encapsulation (public) key (bytes)", "Key vs X25519 (32 B)"),
}
KIND_BY_QUANTUM_SAFE = {"No": "classical", "Yes": "post-quantum", "Hybrid": "hybrid"}
CHART_WIDTH = 100  # the largest value fills the row, as a percentage (log D224)
CHART_MIN_BAR = round(2 * CHART_WIDTH / 600, 4)
CHART_ROW = re.compile(
    r'<li class="chart-row"><span class="chart-label">(.*?) <span class="chart-kind">\(([a-z-]+)\)</span></span>'
    r'<svg class="chart-bar"[^>]*><rect width="([\d.]+)%" height="(100%)"[^>]*data-bytes="(\d+)"/></svg>'
    r'<span class="chart-value">(.*?)</span></li>'
)


def size_tables(page: str) -> list[list[dict[str, str]]]:
    """Each "sizes compared" table as rows of {heading: plain cell text}; a cell's note and references dropped."""
    tables = []
    for match in re.finditer('<table class="sizes-compared">', page):
        table = page[match.start():page.index("</table>", match.start())]
        column_headings = headings(table)
        rows = []
        for row in re.findall(r"<tbody>.*", table, re.S)[0].split("<tr>")[1:]:
            cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)
            cells = [plain(re.sub(r'<sup class="ref">.*?</sup>', "", cell.split("<br>")[0])) for cell in cells]
            rows.append(dict(zip(column_headings, cells)))
        tables.append(rows)
    return tables


class SizeChartsTest(RealSiteTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.page = cls.pages["algorithms/index.html"]
        cls.tables = size_tables(cls.page)

    def chart(self, chart_id: str) -> str:
        start = self.page.index(f'<figure class="size-chart" id="{chart_id}">')
        return self.page[start:self.page.index("</figure>", start)]

    def table_rows(self, chart_id: str) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
        """The matching table's rows whose size is a number, and those whose size is not."""
        table, size_heading, _ = CHARTS[chart_id]
        rows = self.tables[table]
        numeric = [row for row in rows if re.fullmatch(r"[\d,]+", row[size_heading])]
        return numeric, [row for row in rows if row not in numeric]

    def test_the_three_charts_are_found_by_id_once(self):
        self.assertEqual(len(self.tables), 2)
        for chart_id in CHARTS:
            with self.subTest(chart=chart_id):
                self.assertEqual(self.page.count(f'id="{chart_id}"'), 1)

    def test_one_bar_per_numeric_row_in_the_table_order_with_its_number(self):
        for chart_id, (_, size_heading, ratio_heading) in CHARTS.items():
            numeric, _ = self.table_rows(chart_id)
            bars = CHART_ROW.findall(self.chart(chart_id))
            with self.subTest(chart=chart_id):
                self.assertEqual(len(bars), len(numeric))
                self.assertEqual(len(bars), self.chart(chart_id).count('<li class="chart-row">'))
            for row, (label, kind, _, _, data_bytes, value) in zip(numeric, bars):
                with self.subTest(chart=chart_id, row=label):
                    first_column = next(iter(row.values()))
                    self.assertEqual(html.unescape(label), f'{first_column}, {row["Parameter set"]}')
                    self.assertEqual(kind, KIND_BY_QUANTUM_SAFE[row["Quantum-safe"]])
                    self.assertEqual(int(data_bytes), int(row[size_heading].replace(",", "")))
                    expected_value = f"{row[size_heading]} bytes" + (f" {row[ratio_heading]}" if ratio_heading else "")
                    self.assertEqual(html.unescape(value), expected_value)

    def test_bar_widths_are_in_proportion_to_the_values(self):
        for chart_id in CHARTS:
            bars = CHART_ROW.findall(self.chart(chart_id))
            largest = max(int(data_bytes) for *_, data_bytes, _ in bars)
            for label, _, width, height, data_bytes, _ in bars:
                with self.subTest(chart=chart_id, row=label):
                    self.assertEqual(height, "100%")
                    to_scale = int(data_bytes) * CHART_WIDTH / largest
                    if to_scale < CHART_MIN_BAR:
                        self.assertEqual(float(width), CHART_MIN_BAR)
                    else:
                        self.assertLessEqual(abs(float(width) - to_scale), CHART_WIDTH / 600)
            with self.subTest(chart=chart_id, row="the largest"):
                self.assertIn(float(CHART_WIDTH), [float(width) for _, _, width, *_ in bars])

    def test_the_rows_with_no_number_are_listed_as_not_charted(self):
        for chart_id in CHARTS:
            _, left_out = self.table_rows(chart_id)
            chart = self.chart(chart_id)
            with self.subTest(chart=chart_id):
                if not left_out:
                    self.assertNotIn("chart-not-charted", chart)
                    continue
                start = chart.index('<p class="chart-not-charted">Not charted')
                listed = html.unescape(chart[start:chart.index("</p>", start)])
                for row in left_out:
                    self.assertIn(f'{next(iter(row.values()))}, {row["Parameter set"]}', listed)
                self.assertEqual(listed.count(";") + 1, len(left_out))
        self.assertTrue(self.table_rows("chart-sig-pk")[1])  # XMSS and LMS print no public-key size

    def test_no_style_attribute_and_no_style_element(self):
        for chart_id in CHARTS:
            with self.subTest(chart=chart_id):
                self.assertIsNone(re.search(r"\sstyle\s*=", self.chart(chart_id)))
        self.assertNotIn("<style", self.page)
        self.assertIsNone(re.search(r"\sstyle\s*=", self.page))


# --- the About page (log D159) -----------------------------------------------------------------------------------


class ContractSourcesTest(RealSiteTestCase):
    def test_the_contract_sources_paragraph_names_the_three_sources(self):
        page = self.pages["about.html"]
        start = page.index('<p id="contract-sources">')
        paragraph = page[start:page.index("</p>", start)]
        for source in ("Sourcify", "Blockscout", "Etherscan"):
            with self.subTest(source=source):
                self.assertIn(source, paragraph)


if __name__ == "__main__":
    unittest.main()
