"""The chart module and the category overviews (plan pq-readability-nav #72, T10; US4; D6, D9, D11 to D13, D27).

`charts` is tested as a unit on rows built here. The overviews are read from the rendered category pages. The
Blockchains list reads the fixture rank file `tests/fixtures/market-rank-72.json` (D27), whose ranks are made up so
that the ten best-ranked chains are not the seven the "Top 10" button keeps; it never reads the live rank file.
"""

from __future__ import annotations

import html
import json
import re
import unittest
from datetime import date
from functools import lru_cache
from pathlib import Path

from pqsite import sitedata
from pqsite.render import category as category_page
from pqsite.render import charts
from pqsite.render.base import PageContext
from pqsite.render.charts import Bar, Segment
from pqsite.sitedata import CATEGORY_TITLES, LEGEND

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_RANK_FILE = ROOT / "tests" / "fixtures" / "market-rank-72.json"
NO_RANK_FILE = ROOT / "no-rank-file.json"
CATEGORY_PAGES = 22  # the category pages of CATEGORY_TITLES (D6), CDN & edge, Staking providers and Passkey authenticators among them
TOP_CHAINS_SHOWN = 10  # D11: the ten chain rows with the best rank
LEVEL_BY_SORT = {str(position): level for position, level in enumerate(LEGEND, start=1)}  # the table's data-sort

CHART_ITEM = re.compile(
    r'<li class="chart-item"><span class="chart-item-label">(?P<label>.*?)</span>'
    r'(?P<svg><svg class="chart-track".*?</svg>)'
    r'<span class="chart-numbers">(?P<numbers>.*?)(?: <span class="chart-note">\((?P<note>[^<]*)\)</span>)?</span></li>'
)
SVG_SEGMENT = re.compile(r'<rect class="chart-seg lvl-(?P<level>[\w-]+)" x="(?P<x>[\d.]+)%" width="(?P<width>[\d.]+)%"')
COUNTED_PART = re.compile(r"(\d+) ([^,]+)")


@lru_cache(maxsize=None)
def category_pages(rank_file: Path) -> tuple[sitedata.Site, dict[str, str]]:
    site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=rank_file)
    return site, category_page.render(site)


def chart_items(figure_html: str) -> list[dict]:
    """Each bar of a chart: its label, its SVG segments as (level, x%, width%), its text and its note."""
    items = []
    for match in CHART_ITEM.finditer(figure_html):
        segments = [(seg["level"], float(seg["x"]), float(seg["width"])) for seg in SVG_SEGMENT.finditer(match["svg"])]
        items.append({"label": html.unescape(re.sub(r"<[^>]+>", "", match["label"])), "segments": segments,
                      "numbers": html.unescape(re.sub(r"<[^>]+>", "", match["numbers"])), "note": match["note"]})
    return items


def stacked_parts(numbers: str) -> tuple[int, list[tuple[int, str]]]:
    """"20 rows: 1 Testing, 4 Planned" -> (20, [(1, "Testing"), (4, "Planned")])."""
    total, _, rest = numbers.partition(": ")
    parts = [(int(value), word.strip()) for value, word in COUNTED_PART.findall(rest)] if rest else []
    return int(total.split()[0]), parts


def overview_html(page_html: str) -> str:
    start = page_html.index('<figure class="overview"')
    end = page_html.index("</ul></figure>", start)  # the stacked chart's end
    return page_html[start:end + len("</ul></figure>")]


def word_to_level() -> dict[str, str]:
    words = {level.word: key for key, level in LEGEND.items()}
    words["not recorded"] = "not-recorded"
    return words


class SegmentLevelsTest(unittest.TestCase):
    """US4 (D9, D12): the chart levels follow the legend, and each level has its own pattern."""

    def test_the_first_nine_segment_levels_are_the_legend_in_order(self):
        self.assertEqual(list(charts.SEGMENT_MARKS)[:9], list(LEGEND))
        self.assertEqual(list(charts.SEGMENT_MARKS)[9:], ["not-recorded", "count"])

    def test_every_level_has_its_own_marks_so_colour_is_never_the_only_cue(self):
        levels = [*LEGEND, "not-recorded"]
        marks = [charts.SEGMENT_MARKS[level] for level in levels]
        self.assertEqual(len(set(marks)), len(levels), "two levels share the same marks and rotation")
        plain = [level for level in levels if not charts.SEGMENT_MARKS[level][0]]
        self.assertEqual(plain, ["production"], "only one level may be a plain fill")

    def test_a_patterned_segment_is_drawn_with_its_own_pattern(self):
        for level in [*LEGEND, "not-recorded"]:
            with self.subTest(level=level):
                figure = charts.stacked_chart("One level", [Bar("Row", [Segment(level, 2, "word")])], "rows")
                if charts.SEGMENT_MARKS[level][0]:
                    pattern_id = re.search(rf'<pattern id="([\w-]+-{re.escape(level)})"', figure)
                    self.assertIsNotNone(pattern_id, figure)
                    self.assertIn(f'fill="url(#{pattern_id[1]})"', figure)
                    self.assertIn(f'class="chart-mark lvl-{level}"', figure)
                else:
                    self.assertNotIn("<pattern", figure)
                self.assertIn(f'class="chart-seg lvl-{level}"', figure)
                self.assertNotIn("style=", figure)


class BarChartTest(unittest.TestCase):
    """US4 (D9): `bar_chart` writes every number as text, the SVG bars proportional to the largest row."""

    def setUp(self):
        self.rows = [Bar("Alpha", [Segment("count", 4, "events")], href="alpha.html"),
                     Bar("Beta", [Segment("count", 0, "events")]),
                     Bar("Gamma", [Segment("count", 10, "events")])]
        self.figure = charts.bar_chart("Events per month", self.rows, "events")

    def test_each_number_is_in_the_text_and_matches_the_svg_width(self):
        items = chart_items(self.figure)
        self.assertEqual([item["label"] for item in items], ["Alpha", "Beta", "Gamma"])
        self.assertEqual([item["numbers"] for item in items], ["4 events", "0 events", "10 events"])
        self.assertEqual(items[0]["segments"], [("count", 0.0, 40.0)])
        self.assertEqual(items[2]["segments"], [("count", 0.0, 100.0)])
        self.assertIn('<a href="alpha.html">Alpha</a>', self.figure)
        self.assertIn("<figcaption>Events per month</figcaption>", self.figure)

    def test_a_zero_bar_draws_nothing_and_still_says_zero(self):
        beta = chart_items(self.figure)[1]
        self.assertEqual(beta["segments"], [])
        self.assertEqual(beta["numbers"], "0 events")

    def test_one_bar_alone_fills_the_track(self):
        items = chart_items(charts.bar_chart("Alone", [Bar("Only", [Segment("count", 3, "x")])], "rows"))
        self.assertEqual(items[0]["segments"], [("count", 0.0, 100.0)])
        self.assertEqual(items[0]["numbers"], "3 rows")

    def test_an_all_zero_chart_draws_no_bar(self):
        items = chart_items(charts.bar_chart("Zeros", [Bar("None yet", [Segment("count", 0, "x")])], "rows"))
        self.assertEqual(items[0]["segments"], [])
        self.assertEqual(items[0]["numbers"], "0 rows")

    def test_an_empty_list_gives_no_figure(self):
        self.assertEqual(charts.bar_chart("Nothing", [], "rows"), "")
        self.assertEqual(charts.stacked_chart("Nothing", [], "rows"), "")
        self.assertEqual(charts.dated_strip("Nothing", []), "")


class StackedChartTest(unittest.TestCase):
    """US4 (D9, D12): `stacked_chart` gives the total and each non-zero segment as text, in legend order."""

    def setUp(self):
        self.rows = [
            Bar("Keys", [Segment("none", 5, "None"), Segment("production", 3, "In production"),
                         Segment("testing", 0, "Testing"), Segment("not-recorded", 2, "not recorded")]),
            Bar("Transport", [Segment("planned", 4, "Planned")], note="not counted in the level"),
            Bar("Empty", [Segment("live", 0, "Live")]),
        ]
        self.items = chart_items(charts.stacked_chart("Rows per level", self.rows, "rows"))

    def test_the_text_gives_the_total_then_each_non_zero_segment_in_legend_order(self):
        self.assertEqual(self.items[0]["numbers"], "10 rows: 3 In production, 5 None, 2 not recorded")
        self.assertEqual(self.items[1]["numbers"], "4 rows: 4 Planned")
        self.assertEqual(self.items[2]["numbers"], "0 rows")

    def test_every_svg_segment_is_a_number_of_the_text(self):
        """The SVG segments are the text's segments, in the same order, each as wide as its share of the largest row."""
        largest = max(stacked_parts(item["numbers"])[0] for item in self.items)
        words = word_to_level()
        for item in self.items:
            with self.subTest(bar=item["label"]):
                total, parts = stacked_parts(item["numbers"])
                self.assertEqual(sum(value for value, _ in parts), total)
                self.assertEqual([level for level, _, _ in item["segments"]], [words[word] for _, word in parts])
                running = 0
                for (level, x, width), (value, _) in zip(item["segments"], parts):
                    self.assertAlmostEqual(x, running * 100 / largest, delta=0.1)
                    self.assertAlmostEqual(width, value * 100 / largest, delta=0.2)
                    running += value

    def test_a_note_follows_the_numbers(self):
        self.assertEqual(self.items[1]["note"], "not counted in the level")
        self.assertIsNone(self.items[0]["note"])

    def test_the_output_is_the_same_on_every_call(self):
        self.assertEqual(charts.stacked_chart("Rows per level", self.rows, "rows"),
                         charts.stacked_chart("Rows per level", self.rows, "rows"))


class DatedStripTest(unittest.TestCase):
    """US6 (D9, D21): `dated_strip` orders by date, takes partial dates, and says "planned" in text."""

    def setUp(self):
        self.items = [("2025", "Year only", "done"), ("2027-06", "Later, planned", "planned"),
                      ("2024-08-13", "Full date", "done"), ("2025-03", "Month only", "done")]
        self.figure = charts.dated_strip("Standards", self.items, today=date(2026, 5, 4))
        self.listed = re.findall(
            r'<li class="strip-(\w+)"><span class="strip-number">\d+</span> '
            r'<time datetime="([^"]+)">([^<]+)</time> (.*?)</li>',
            self.figure,
        )

    def test_items_are_listed_oldest_first_with_partial_dates_shown_as_written(self):
        self.assertEqual([(state, when, shown) for state, when, shown, _ in self.listed], [
            ("done", "2024-08-13", "13 Aug 2024"),
            ("done", "2025", "2025"),
            ("done", "2025-03", "Mar 2025"),
            ("planned", "2027-06", "Jun 2027"),
        ])

    def test_a_planned_item_says_planned_in_text_and_a_done_item_does_not(self):
        texts = {when: text for _, when, _, text in self.listed}
        self.assertEqual(texts["2027-06"], 'Later, planned <span class="strip-state">(planned)</span>')
        self.assertNotIn("strip-state", texts["2025"])

    def test_the_strip_has_one_mark_per_item_left_to_right_by_date(self):
        marks = re.findall(r'<rect class="chart-strip-mark strip-(\w+)" x="([\d.]+)%"', self.figure)
        self.assertEqual([state for state, _ in marks], ["done", "done", "done", "planned"])
        positions = [float(x) for _, x in marks]
        self.assertEqual(positions, sorted(positions))
        self.assertLess(positions[0], positions[-1])
        self.assertIn('aria-hidden="true"', self.figure.split("<ol", 1)[0])

    def test_each_mark_carries_the_number_its_item_has_in_the_list(self):
        """The strip is a picture of the list, and a reader matches the two by the number (log D223)."""
        drawn = re.findall(r'<text class="chart-strip-number"[^>]*>(\d+)</text>', self.figure)
        listed = re.findall(r'<span class="strip-number">(\d+)</span>', self.figure)
        self.assertEqual(drawn, ["1", "2", "3", "4"])
        self.assertEqual(listed, drawn)

    def test_a_single_item_is_listed(self):
        figure = charts.dated_strip("One", [("2024", "Alone", "done")])
        self.assertIn('<time datetime="2024">2024</time> Alone</li>', figure)


class ChartInputRefusedTest(unittest.TestCase):
    """US4 negative (D9): a level or a state the module does not know is refused, never drawn."""

    def test_a_segment_level_not_in_the_legend_is_refused(self):
        bad = [Bar("Row", [Segment("production", 1, "In production"), Segment("quantum-safe", 2, "Safe")])]
        with self.assertRaisesRegex(ValueError, "quantum-safe"):
            charts.stacked_chart("Bad", bad, "rows")
        with self.assertRaisesRegex(ValueError, "quantum-safe"):
            charts.bar_chart("Bad", bad, "rows")

    def test_a_level_written_as_its_word_is_refused(self):
        with self.assertRaises(ValueError):
            charts.stacked_chart("Bad", [Bar("Row", [Segment("In production", 1, "In production")])], "rows")

    def test_a_strip_state_other_than_done_or_planned_is_refused(self):
        with self.assertRaisesRegex(ValueError, "expected"):
            charts.dated_strip("Bad", [("2025", "Item", "expected")])


class CategoryOverviewTest(unittest.TestCase):
    """US4 (D12, D13): one overview per category page, after the level summary and before the filter bar, whose
    counts per layer equal the table's levels; a SECONDARY_LAYERS layer is labelled "not counted in the level" (M4)."""

    @classmethod
    def setUpClass(cls):
        cls.site, cls.pages = category_pages(FIXTURE_RANK_FILE)

    def test_every_category_page_has_one_overview(self):
        self.assertEqual(len(CATEGORY_TITLES), CATEGORY_PAGES)
        for category_id in CATEGORY_TITLES:
            with self.subTest(category=category_id):
                self.assertEqual(self.pages[f"{category_id}.html"].count('<figure class="overview"'), 1)

    def test_the_overview_sits_after_the_table_and_after_the_level_summary(self):
        """A reader who opens a category page came for the rows, so the table is first and the three figures
        follow it under "Reading this table" (log D397). Inside that block the order is unchanged: the legend,
        then the summary, then the overview."""
        for category_id in CATEGORY_TITLES:
            with self.subTest(category=category_id):
                page_html = self.pages[f"{category_id}.html"]
                overview_at = page_html.index('<figure class="overview"')
                before = [page_html.index(marker) for marker in
                          ('<div class="row-filter"', '<table class="status-table"',
                           '<h2 id="reading-this-table">', '<div class="level-summary">')
                          if marker in page_html]
                self.assertEqual(len(before), 4)
                self.assertTrue(all(at < overview_at for at in before))

    def test_each_layer_bar_counts_what_the_table_shows(self):
        words = word_to_level()
        for category_id in CATEGORY_TITLES:
            category = self.site.categories[category_id]
            page_html = self.pages[f"{category_id}.html"]
            table = page_html[page_html.index('<table class="status-table"'):]
            table = table[:table.index("</table>")]
            items = chart_items(overview_html(page_html))
            self.assertEqual([item["label"] for item in items],
                             [category_page._layer_label(layer) for layer in category["layers"]])
            optional = category.get("optional_layers") or []
            for layer, item in zip(category["layers"], items):
                with self.subTest(category=category_id, layer=layer):
                    label = html.escape(category_page._layer_label(layer), quote=True)
                    cells = re.findall(rf'<td data-label="{re.escape(label)}" data-sort="(\d*)">', table)
                    self.assertEqual(len(cells), len(category["entries"]))
                    in_table: dict[str, int] = {}
                    for sort in cells:
                        level = LEVEL_BY_SORT.get(sort, "not-recorded")
                        in_table[level] = in_table.get(level, 0) + 1
                    # An optional layer's bar leaves the rows with no cell out, because for that layer they are the
                    # ordinary case and not a gap (D334). Every other row it still accounts for, one for one.
                    if layer in optional:
                        in_table.pop("not-recorded", None)
                    else:
                        self.assertEqual(sum(in_table.values()), len(cells))
                    total, parts = stacked_parts(item["numbers"])
                    self.assertEqual(total, sum(in_table.values()))
                    self.assertEqual({words[word]: value for value, word in parts}, in_table)

    def test_an_empty_cell_is_counted_as_not_recorded(self):
        rows = [{"id": "a", "layers": {"keys": {"level": "live"}}}, {"id": "b", "layers": {}},
                {"id": "c", "layers": {"keys": {"level": "live"}}}, {"id": "d"}]
        figure = category_page.overview({"id": "custody", "title": "T", "layers": ["keys"]}, rows, self.site,
                                        PageContext("custody.html"))
        self.assertEqual(chart_items(figure)[0]["numbers"], "4 rows: 2 Live (announced), 2 not recorded")
        self.assertIn('class="chart-seg lvl-not-recorded"', figure)

    def test_a_secondary_layer_is_labelled_not_counted_in_the_level(self):
        """An optional layer adds a second clause, that the bar counts only the rows with a cell (D334)."""
        seen, seen_optional = 0, 0
        for category_id in CATEGORY_TITLES:
            category = self.site.categories[category_id]
            optional = category.get("optional_layers") or []
            for layer, item in zip(category["layers"],
                                   chart_items(overview_html(self.pages[f"{category_id}.html"]))):
                with self.subTest(category=category_id, layer=layer):
                    clauses = (item["note"] or "").split("; ") if item["note"] else []
                    wanted = (["not counted in the level"] if layer in category_page.SECONDARY_LAYERS else []) + (
                        ["only the rows with a cell"] if layer in optional else [])
                    self.assertEqual(clauses, wanted)
                    seen += layer in category_page.SECONDARY_LAYERS
                    seen_optional += layer in optional
        self.assertGreater(seen, 0, "no category has a SECONDARY_LAYERS layer to test")
        self.assertGreater(seen_optional, 0, "no category has an optional layer to test")

    def test_an_optional_layer_s_bar_has_no_not_recorded_segment(self):
        """The rows with no cell are left out, not shown as a grey remainder (D334): for an optional layer they are
        the ordinary case, and the page's legend keys the nine levels alone."""
        rows = [{"id": "a", "layers": {"keys": {"level": "live"}}}, {"id": "b", "layers": {}},
                {"id": "c", "layers": {}}, {"id": "d", "layers": {}}]
        category = {"id": "custody", "title": "T", "layers": ["keys"], "optional_layers": ["keys"]}
        figure = category_page.overview(category, rows, self.site, PageContext("custody.html"))
        self.assertEqual(chart_items(figure)[0]["numbers"], "1 row: 1 Live (announced)")
        self.assertNotIn("not-recorded", figure)
        self.assertIn("only the rows with a cell", figure)


class BlockchainsTopChainsTest(unittest.TestCase):
    """US4 (D11, D27, M3): on Blockchains, the ten best-ranked chains with their accounts and consensus badges; the
    caption's N is the Top 10 button's count, and it says market rank says nothing about post-quantum readiness."""

    @classmethod
    def setUpClass(cls):
        cls.site, pages = category_pages(FIXTURE_RANK_FILE)
        cls.page = pages["chains.html"]
        cls.rows = {row["id"]: row for row in cls.site.categories["chains"]["entries"]}
        fixture = json.loads(FIXTURE_RANK_FILE.read_text(encoding="utf-8"))["ranks"]
        cls.ranks = {row_id: fixture[str(row["cmc_id"])] for row_id, row in cls.rows.items() if row.get("cmc_id") is not None}
        start = cls.page.index('<figure class="top-chains-figure">')
        cls.figure = cls.page[start:cls.page.index("</ol></figure>", start)]
        cls.listed = re.findall(r'<li><span class="top-chains-rank">#(\d+)</span> <a href="#row-([\w-]+)">.*?</li>', cls.figure)

    def test_the_fixture_ranks_every_chain_with_a_cmc_id(self):
        self.assertEqual(self.site.market_rank.by_entry, self.ranks)
        self.assertFalse([problem for problem in self.site.load_problems if "rank" in problem.message])

    def test_the_list_holds_the_ten_best_ranked_rows_by_rank(self):
        best = sorted(self.ranks.items(), key=lambda pair: pair[1])[:TOP_CHAINS_SHOWN]
        self.assertEqual([(int(rank), row_id) for rank, row_id in self.listed], [(rank, row_id) for row_id, rank in best])
        self.assertEqual(self.page.count('<ol class="top-chains">'), 1)
        # Below the table, in a closed fold (pq-improvement-report#D13, which supersedes log D397's scope note of
        # 2026-12-25 that kept it above): above the rows it pushed the first chain row a screen down on a phone.
        self.assertTrue(self.page.index('<figure class="top-chains-figure">') > self.page.index('</table>'))
        fold = self.page.index('<details class="top-chains-fold">')
        self.assertLess(fold, self.page.index('<figure class="top-chains-figure">'))
        self.assertNotIn('<details class="top-chains-fold" open', self.page)

    def test_each_listed_chain_shows_its_accounts_and_consensus_badges(self):
        items = re.findall(r"<li><span class=\"top-chains-rank\">.*?</li>", self.figure)
        self.assertEqual(len(items), TOP_CHAINS_SHOWN)
        for (_, row_id), item in zip(self.listed, items):
            with self.subTest(chain=row_id):
                for layer, label in (("accounts", "Accounts"), ("consensus", "Consensus")):
                    level = ((self.rows[row_id].get("layers") or {}).get(layer) or {}).get("level")
                    expected = f'{label} <span class="status status-{level}"' if level else f'{label} <span class="muted">not recorded</span>'
                    self.assertIn(expected, item)
                self.assertNotIn("<svg", item)

    def test_the_caption_n_is_the_top10_button_count(self):
        in_top10 = sum(category_page._in_market_top10(rank) for rank in self.ranks.values())
        self.assertEqual(in_top10, 7, "the fixture should keep fewer chains in the Top 10 than the list shows")
        self.assertIn(f"The Top 10 button shows rank 10 or better ({in_top10} chains today); "
                      "this list shows the ten best-ranked chains.", self.figure)
        self.assertIn(f"In the market-cap top 10 ({in_top10})</button>", self.page)
        table = self.page[self.page.index('<table class="status-table"'):]
        self.assertEqual(len(re.findall(r'<tr id="row-[\w-]+" data-groups="[^"]*\btop10\b', table)), in_top10)

    def test_the_caption_has_the_attribution_and_the_m3_line(self):
        caption = self.figure[:self.figure.index("</figcaption>")]
        self.assertIn('href="https://coinmarketcap.com/"', caption)
        self.assertIn("Data provided by CoinMarketCap.com", caption)
        self.assertIn("Market rank says nothing about post-quantum readiness.", caption)


class BlockchainsWithoutRanksTest(unittest.TestCase):
    """US4 (D11, plan §6): with no rank file the top-chains list is left out, and every page still renders."""

    @classmethod
    def setUpClass(cls):
        cls.site, cls.pages = category_pages(NO_RANK_FILE)

    def test_no_list_and_no_attribution_but_the_overview_stays(self):
        self.assertIsNone(self.site.market_rank)
        page_html = self.pages["chains.html"]
        self.assertNotIn("top-chains", page_html)
        self.assertNotIn("CoinMarketCap", page_html)
        self.assertEqual(page_html.count('<figure class="overview"'), 1)

    def test_every_category_page_renders(self):
        self.assertEqual(set(self.pages), {f"{category_id}.html" for category_id in CATEGORY_TITLES})

    def test_a_milestone_date_that_is_not_a_date_is_an_error_not_a_crash(self):
        """A quarter written as a quarter used to reach the timeline strip and raise there.

        `_shown_date` indexes a month table with characters 5 to 7 of the date, so "2027-Q1" raised a
        ValueError naming no row, and the build died instead of reporting. Validation now names the row.
        """
        from pqsite.sitedata import _check_milestone_words

        for bad in ("2027-Q1", "2027-13", "2027-00", "27-03", "2027-3"):
            with self.subTest(date=bad):
                problems = _check_milestone_words({"text": "x", "date": bad}, "chains/test")
                self.assertTrue(problems, f"{bad!r} was accepted")
                self.assertIn("not a year", problems[0].message)
        for good in ("2027", "2027-03", "2027-03-09", ""):
            with self.subTest(date=good):
                self.assertEqual(_check_milestone_words({"text": "x", "date": good}, "chains/test"), [])


if __name__ == "__main__":
    unittest.main()
