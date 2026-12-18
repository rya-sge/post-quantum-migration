"""The two figures of the Algorithms page are readable at every screen width (log D223, log D224).

The dated strip: an axis to read a mark against, one visible mark per item, and no mark hidden under another.
The size charts: a fill pattern that keeps its size, so the stripe telling one kind from another is not left to
the width of the browser.

The maintainer's report: ten standards milestones drew nine marks, because two dates eight days apart landed on the
same pixel and one was drawn over the other. Nothing said so. These tests measure the markup the way a browser
lays it out -- percentages turned into pixels at the narrowest width the site is checked at -- and carry their own
numbers rather than the renderer's constants, so lowering a constant in `charts.py` fails them instead of moving
them along with it.
"""

from __future__ import annotations

import re
import unittest
from datetime import date
from functools import lru_cache
from pathlib import Path

from pqsite import sitedata
from pqsite.render import algorithms, charts
from pqsite.render.base import PageContext

SIZE_BAR = re.compile(r'<svg class="chart-bar"([^>]*)><rect width="([\d.]+)%" height="(100%)"[^>]*'
                      r'fill="url\(#fill-pattern-([a-z-]+)\)"')
PATTERN = re.compile(r'<pattern id="fill-pattern-([a-z-]+)" width="(\d+)" height="(\d+)" '
                     r'patternUnits="(\w+)"')

# The strip's width in CSS pixels on a 390 px screen, and the least space two marks of one row may leave between
# their centres there. A two-digit number under a mark is about 12 px wide, so marks closer than this read as one.
ROOT = Path(__file__).resolve().parent.parent
NARROWEST = 360
LEAST_GAP = 12

MARK = re.compile(r'<rect class="chart-strip-mark strip-(\w+)" x="([\d.]+)%" y="(\d+)"')
MARK_NUMBER = re.compile(r'<text class="chart-strip-number" x="([\d.]+)%" y="(\d+)"[^>]*>(\d+)</text>')
LIST_NUMBER = re.compile(r'<span class="strip-number">(\d+)</span>')
YEAR = re.compile(r'<text class="chart-strip-year" x="([\d.]+)%"[^>]*>(\d+)</text>')
TICK = re.compile(r'<rect class="chart-strip-tick" x="([\d.]+)%"')
TODAY = re.compile(r'<rect class="chart-strip-today" x="([\d.]+)%" y="\d+" width="\d+" height="(\d+)"')
SVG_HEIGHT = re.compile(r'<svg class="chart-strip-axis" height="(\d+)"')

# A strip scales to its own dates, so ten dates in one month spread right across the track and crowd nothing. What
# crowds a strip is a cluster inside a wide span, which is what the Algorithms page has.
A_YEAR_APART = [(f"20{year}", f"Item {year}", "done") for year in range(10, 20)]
ONE_MONTH = [(f"2026-03-{day:02d}", f"Item {day}", "done") for day in range(1, 11)]
CLUSTERED = ([("2018-01", "First", "done")]
             + [(f"2026-03-{day:02d}", f"Item {day}", "done") for day in range(1, 9)]
             + [("2035", "Last", "planned")])


def marks_at(figure: str) -> list[tuple[str, float, int]]:
    """Every mark as (state, pixels from the left edge at the narrowest width, top in pixels)."""
    return [(state, float(across) * NARROWEST / 100, int(top)) for state, across, top in MARK.findall(figure)]


class EveryItemKeepsItsOwnMarkTest(unittest.TestCase):
    """The report's bug: ten items, nine marks. One mark per item, and no two drawn over each other."""

    def test_a_cluster_of_dates_draws_a_mark_each_none_on_top_of_another(self):
        figure = charts.dated_strip("Crowded", CLUSTERED, today=date(2026, 3, 20))
        marks = marks_at(figure)
        self.assertEqual(len(marks), len(CLUSTERED))
        self.assertEqual(len(marks), len({(across, top) for _, across, top in marks}))

    def test_marks_of_one_row_keep_a_readable_gap_at_the_narrowest_width(self):
        for name, items in (("a year apart", A_YEAR_APART), ("one month", ONE_MONTH),
                            ("a cluster in a wide span", CLUSTERED),
                            ("the site's own milestones", list(site_items()))):
            with self.subTest(name):
                marks = marks_at(charts.dated_strip("Any", items, today=date(2026, 12, 18)))
                rows: dict[int, list[float]] = {}
                for _, across, top in marks:
                    rows.setdefault(top, []).append(across)
                for top, places in rows.items():
                    places.sort()
                    gaps = [round(b - a, 2) for a, b in zip(places, places[1:])]
                    self.assertTrue(all(gap >= LEAST_GAP for gap in gaps), f"row at y={top}: gaps {gaps}")

    def test_a_crowded_strip_grows_rows_and_a_roomy_one_does_not(self):
        crowded = charts.dated_strip("Crowded", CLUSTERED, today=date(2026, 3, 20))
        roomy = charts.dated_strip("Roomy", A_YEAR_APART, today=date(2015, 6, 1))
        self.assertEqual(len({top for _, _, top in marks_at(roomy)}), 1)
        self.assertGreater(len({top for _, _, top in marks_at(crowded)}), 1)

    def test_the_strip_is_tall_enough_for_its_lowest_mark_and_its_number(self):
        for name, items in (("a cluster in a wide span", CLUSTERED),
                            ("the site's own milestones", list(site_items()))):
            with self.subTest(name):
                figure = charts.dated_strip("Any", items, today=date(2026, 12, 18))
                height = int(SVG_HEIGHT.search(figure).group(1))
                lowest = max(int(top) for _, top, _ in MARK_NUMBER.findall(figure))
                self.assertLessEqual(lowest, height, "a mark's number is drawn below the strip's own height")


class MarksAreTiedToTheListTest(unittest.TestCase):
    """A mark says nothing on its own: the number under it is the number of its item in the list."""

    def setUp(self):
        self.figure = charts.dated_strip("Standards", list(site_items()), today=date(2026, 12, 18))

    def test_the_numbers_drawn_are_the_numbers_listed_in_the_same_order(self):
        drawn = [number for _, _, number in MARK_NUMBER.findall(self.figure)]
        self.assertEqual(drawn, [str(n) for n in range(1, len(site_items()) + 1)])
        self.assertEqual(LIST_NUMBER.findall(self.figure), drawn)

    def test_every_number_is_drawn_at_its_own_mark(self):
        marks = [(across, top) for _, across, top in MARK.findall(self.figure)]
        numbers = [(across, top) for across, top, _ in MARK_NUMBER.findall(self.figure)]
        self.assertEqual([across for across, _ in numbers], [across for across, _ in marks])
        self.assertEqual([int(top) for _, top in numbers], [int(top) + 10 + 9 for _, top in marks])


class ThereIsAnAxisToReadAgainstTest(unittest.TestCase):
    """A mark at some position along a bare line says nothing. Years say where it falls."""

    def test_a_span_of_years_is_labelled_with_a_tick_under_each_label(self):
        figure = charts.dated_strip("Standards", list(site_items()), today=date(2026, 12, 18))
        years = YEAR.findall(figure)
        self.assertGreaterEqual(len(years), 2)
        self.assertEqual([year for _, year in years], sorted(year for _, year in years))
        self.assertLessEqual(len(years), len(TICK.findall(figure)))

    def test_a_year_label_sits_where_that_year_falls_on_the_track(self):
        figure = charts.dated_strip("Standards", list(site_items()), today=date(2026, 12, 18))
        placed = {year: float(across) for across, year in YEAR.findall(figure)}
        marks = dict(zip([when for when, _, _ in sorted(site_items())], [across for _, across, _ in MARK.findall(figure)]))
        self.assertIn("2030", placed)
        self.assertAlmostEqual(placed["2030"], float(marks["2030"]), places=3)

    def test_a_span_of_any_length_keeps_its_labels_few_enough_to_read(self):
        """Today is put outside each span, so a label dropped for the "today" label cannot flatter the count."""
        for span in (("1900", "2100"), ("2018-05", "2035"), ("2024", "2026"), ("2020", "2060")):
            with self.subTest(span):
                figure = charts.dated_strip("Any", [(span[0], "Old", "done"), (span[1], "New", "planned")],
                                            today=date(1800, 1, 1))
                years = [year for _, year in YEAR.findall(figure)]
                self.assertLessEqual(len(years), 8, years)
                self.assertGreaterEqual(len(years), 2, years)


class TodayIsOnTheStripTest(unittest.TestCase):
    """Which marks are behind us is not in the dates alone: a reader would have to know the date."""

    def test_today_is_drawn_and_labelled_when_it_falls_inside_the_dates_shown(self):
        figure = charts.dated_strip("Standards", list(site_items()), today=date(2026, 12, 18))
        self.assertEqual(len(TODAY.findall(figure)), 1)
        self.assertIn(">today</text>", figure)

    def test_today_sits_between_the_marks_it_separates(self):
        figure = charts.dated_strip("Standards", list(site_items()), today=date(2026, 12, 18))
        now = float(TODAY.search(figure).group(1))
        ordered = sorted(site_items())
        past = [across for (when, _, _), (_, across, _) in zip(ordered, MARK.findall(figure)) if when < "2026-12-18"]
        ahead = [across for (when, _, _), (_, across, _) in zip(ordered, MARK.findall(figure)) if when > "2026-12-18"]
        self.assertTrue(all(float(across) < now for across in past))
        self.assertTrue(all(float(across) > now for across in ahead))

    def test_nothing_is_drawn_when_today_falls_outside_the_dates_shown(self):
        for when in (date(2000, 1, 1), date(2099, 1, 1)):
            with self.subTest(when):
                figure = charts.dated_strip("Standards", list(site_items()), today=when)
                self.assertEqual(TODAY.findall(figure), [])
                self.assertNotIn(">today</text>", figure)

    def test_a_year_label_gives_way_to_the_today_label_rather_than_sharing_its_place(self):
        """Two words written in one place read as neither."""
        figure = charts.dated_strip("Standards", list(site_items()), today=date(2030, 1, 15))
        now = float(TODAY.search(figure).group(1))
        for across, year in YEAR.findall(figure):
            gap = abs(float(across) - now) * NARROWEST / 100
            self.assertGreaterEqual(gap, 28, f"the label {year} is written where today is written")


class TheCaptionSaysOnlyWhatWasDrawnTest(unittest.TestCase):
    """The key to the drawing lives in the figure's words (log D210). Words for a line that is not there would be
    the same quiet overstatement in the other direction."""

    CAPTION = "Standards milestones, oldest first"

    def caption_of(self, items, today):
        figure = charts.dated_strip(self.CAPTION, items, today=today)
        return re.search(r"<figcaption>(.*?)</figcaption>", figure).group(1)

    def test_the_caller_s_words_about_the_data_are_kept(self):
        self.assertTrue(self.caption_of(list(site_items()), date(2026, 12, 18)).startswith(self.CAPTION))

    def test_the_outline_and_the_today_line_are_named_when_they_are_drawn(self):
        said = self.caption_of(list(site_items()), date(2026, 12, 18))
        for word in ("number", "outline", "today"):
            self.assertIn(word, said)

    def test_no_today_line_is_claimed_when_none_is_drawn(self):
        said = self.caption_of(list(site_items()), date(2099, 1, 1))
        self.assertNotIn("today", said)
        self.assertIn("outline", said)

    def test_no_outline_is_claimed_when_nothing_is_planned(self):
        done_only = [(when, text, "done") for when, text, _ in site_items()]
        said = self.caption_of(done_only, date(2026, 12, 18))
        self.assertNotIn("outline", said)
        self.assertIn("number", said)


class TheStripIsNotStretchedTest(unittest.TestCase):
    """A viewBox with preserveAspectRatio="none" squeezed the marks and would squeeze the year labels (log D223)."""

    def test_the_strip_carries_no_view_box_and_is_never_told_to_ignore_the_aspect_ratio(self):
        figure = charts.dated_strip("Standards", list(site_items()), today=date(2026, 12, 18))
        axis = figure.split("<ol", 1)[0]
        self.assertNotIn("viewBox", axis)
        self.assertNotIn("preserveAspectRatio", axis)

    def test_a_mark_keeps_its_pixels_whatever_the_strip_is_given(self):
        figure = charts.dated_strip("Standards", list(site_items()), today=date(2026, 12, 18))
        self.assertIn('width="8" height="10"', figure)

    def test_the_ends_are_padded_so_the_first_and_last_marks_never_clip(self):
        for name, items in (("a cluster in a wide span", CLUSTERED),
                            ("the site's own milestones", list(site_items()))):
            with self.subTest(name):
                marks = marks_at(charts.dated_strip("Any", items, today=date(2026, 12, 18)))
                self.assertGreaterEqual(min(across for _, across, _ in marks), 8)
                self.assertLessEqual(max(across for _, across, _ in marks) + 8, NARROWEST)


class TheRealPageTest(unittest.TestCase):
    """The Algorithms page itself, rendered: the strip the report was about."""

    def setUp(self):
        self.site = sitedata.load("data", "content", rank_file="no-rank-file.json")
        self.section = algorithms._standards_strip(self.site, PageContext("algorithms/index.html"))

    def test_every_standards_milestone_has_a_mark_and_a_number_of_its_own(self):
        self.assertEqual(len(MARK.findall(self.section)), len(self.site.standards_timeline))
        self.assertEqual(len(LIST_NUMBER.findall(self.section)), len(self.site.standards_timeline))
        self.assertEqual(len(marks_at(self.section)),
                         len({(across, top) for _, across, top in marks_at(self.section)}))

    def test_the_caption_says_what_the_drawing_means_rather_than_a_second_legend_beside_it(self):
        """The key belongs to the words that already describe the figure (log D210, log D223)."""
        caption = self.section.split("</figcaption>", 1)[0]
        for word in ("number", "outline", "today"):
            self.assertIn(word, caption)
        self.assertNotIn('class="legend"', self.section)

    def test_the_drawing_stays_out_of_the_accessible_page(self):
        self.assertIn('aria-hidden="true"', self.section.split("<ol", 1)[0])


@lru_cache(maxsize=1)
def site_items() -> tuple[tuple[str, str, str], ...]:
    """The real milestones, dates and states, with their text left as plain words."""
    site = sitedata.load("data", "content", rank_file="no-rank-file.json")
    return tuple((str(item.get("date", "")), "Item", item.get("state", "")) for item in site.standards_timeline)


if __name__ == "__main__":
    unittest.main()


class SizeChartBarsAreNotStretchedTest(unittest.TestCase):
    """A bar drawn in a viewBox scaled its fill pattern with the row: the hybrid bar's stripe measured 1.5 px at a
    768 px window and 4.9 px at 1440 px, so what told a hybrid bar from a post-quantum one was the browser's width
    (log D224). The bars are percentages of the row now, in pixels that nothing scales."""

    def setUp(self):
        self.site = sitedata.load("data", "content", rank_file="no-rank-file.json")
        self.page = "\n".join(algorithms.render(self.site).values())
        self.bars = SIZE_BAR.findall(self.page)

    def test_the_page_draws_its_size_bars(self):
        self.assertGreaterEqual(len(self.bars), 20)

    def test_no_bar_carries_a_view_box_or_is_told_to_ignore_the_aspect_ratio(self):
        for attributes, width, _, kind in self.bars:
            with self.subTest(kind=kind, width=width):
                self.assertNotIn("viewBox", attributes)
                self.assertNotIn("preserveAspectRatio", attributes)

    def test_a_bar_is_a_share_of_its_row_and_fills_its_height(self):
        for _, width, height, kind in self.bars:
            with self.subTest(kind=kind):
                self.assertEqual(height, "100%")
                self.assertGreater(float(width), 0)
                self.assertLessEqual(float(width), 100)
        self.assertIn("100", [width for _, width, _, _ in self.bars])

    def test_a_pattern_tile_is_measured_in_the_pixels_the_bar_is_drawn_in(self):
        patterns = PATTERN.findall(self.page)
        self.assertEqual({kind for _, _, _, kind in self.bars}, {kind for kind, _, _, _ in patterns})
        for kind, width, height, units in patterns:
            with self.subTest(kind=kind):
                self.assertEqual(units, "userSpaceOnUse")
                self.assertEqual((int(width), int(height)), (8, algorithms.CHART_BAR_HEIGHT))

    def test_the_style_sheet_gives_a_bar_the_height_of_one_tile(self):
        """A bar taller than its tile repeats a band of it; the two are kept in step on purpose."""
        css = (ROOT / "static/style.css").read_text(encoding="utf-8")
        rule = re.search(r"\.chart-bar \{([^}]*)\}", css).group(1)
        self.assertIn(f"height: {algorithms.CHART_BAR_HEIGHT}px", rule)
