"""Timeline periods (pq-roadmap-site-v3 D36, US16): four periods newest first, month and year groups, anchors."""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import timeline
from pqsite.render.timeline import PERIODS, event_anchor, period_of
from tests.test_pages_v2 import RealSiteCase, resolve
from tests.test_sitedata import SiteDataCase, write_minimal_site

H2_ID = re.compile(r'<h2 id="([^"]+)">')
H3_ID = re.compile(r'<h3 id="([^"]+)">([^<]*)</h3>')


def event(date: str) -> dict:
    return {"date": date, "who": "NSA", "what": f"Event of {date}", "refs": ["TL-0001"], "categories": [], "topic": "government"}


class TimelineFixtureCase(SiteDataCase):
    def render(self, dates: list[str]) -> str:
        self.files["timeline.json"] = [event(date) for date in dates]
        with tempfile.TemporaryDirectory() as tmp:
            site = sitedata.load(*write_minimal_site(Path(tmp), self.files, self.lessons))
        return timeline.render(site)["timeline.html"]


class PeriodTest(TimelineFixtureCase):
    def test_periods_appear_newest_first_with_a_navigation(self):
        html = self.render(["1994-11", "2025-03-11", "2026-04-07", "2026-12-02"])
        self.assertEqual(H2_ID.findall(html)[:4], ["p-2026-h2", "p-2026-h1", "p-2025", "p-before-2025"])
        start = html.index('<nav class="timeline-periods"')
        nav = html[start:html.index("</nav>", start)]
        self.assertEqual(re.findall(r'href="#([^"]+)"', nav), ["p-2026-h2", "p-2026-h1", "p-2025", "p-before-2025"])

    def test_boundaries(self):
        self.assertEqual(period_of("2026-06-30"), "p-2026-h1")
        self.assertEqual(period_of("2026-07-01"), "p-2026-h2")
        self.assertEqual(period_of("2024-12-31"), "p-before-2025")
        self.assertEqual(period_of("2025-01-01"), "p-2025")
        self.assertEqual(period_of("2025-12"), "p-2025")
        self.assertEqual(period_of("1994-11"), "p-before-2025")
        self.assertEqual(period_of("2018"), "p-before-2025")

    def test_anchor_is_a_month_from_2025_and_a_year_before(self):
        self.assertEqual(event_anchor("2026-12-02"), "m-2026-12")
        self.assertEqual(event_anchor("2025-01"), "m-2025-01")
        self.assertEqual(event_anchor("2024-12-18"), "y-2024")
        self.assertEqual(event_anchor("1994-11"), "y-1994")
        self.assertEqual(event_anchor("2018"), "y-2018")

    def test_partial_dates_group_and_read_as_words(self):
        html = self.render(["2018-06-26", "2018", "1994-11", "2025-12", "2025-12-19"])
        groups = H3_ID.findall(html)
        self.assertEqual(groups, [("m-2025-12", "December 2025"), ("y-2018", "2018"), ("y-1994", "1994")])
        self.assertIn('<time datetime="1994-11">November 1994</time>', html)
        self.assertIn('<time datetime="2018">2018</time>', html)
        # within a group, full dates come before the partial date of the same month or year
        self.assertLess(html.index('datetime="2025-12-19"'), html.index('datetime="2025-12"'))
        self.assertLess(html.index('datetime="2018-06-26"'), html.index('datetime="2018"'))

    def test_an_empty_period_has_no_heading(self):
        html = self.render(["2026-12-02", "2024-08-13"])
        self.assertEqual(H2_ID.findall(html)[:2], ["p-2026-h2", "p-before-2025"])
        self.assertNotIn('id="p-2025"', html)
        self.assertNotIn('href="#p-2025"', html)

    def test_every_period_is_disjoint_and_ordered(self):
        for (_, _, start, _), (_, _, _, older_end) in zip(PERIODS, PERIODS[1:]):
            self.assertEqual(start, older_end)


class TimelineDateValidationTest(SiteDataCase):
    def test_a_bad_date_is_an_error(self):
        for bad in ("2026-13", "12/02/2026", "2026-02-30", ""):
            with self.subTest(date=bad):
                self.files["timeline.json"][0]["date"] = bad
                self.assertError("timeline.json#0")

    def test_a_year_only_date_from_2025_is_an_error(self):
        self.files["timeline.json"][0]["date"] = "2026"
        self.assertError("needs at least a month")

    def test_partial_dates_before_2025_are_accepted(self):
        for good in ("1994-11", "2018", "2026-12-02", "2025-05"):
            with self.subTest(date=good):
                self.files["timeline.json"][0]["date"] = good
                self.assertNoErrors()


class RealTimelineTest(RealSiteCase):
    def test_every_event_falls_in_a_period_and_its_anchor_exists(self):
        ids = self.ids_on("timeline.html")
        for item in self.site.timeline:
            date = str(item.get("date", ""))
            with self.subTest(date=date):
                period_of(date)
                self.assertIn(event_anchor(date), ids)

    def test_search_links_to_events_resolve(self):
        page = self.pages["search.html"]
        ids = self.ids_on("timeline.html")
        links = re.findall(r'<a href="([^"]*timeline\.html#[^"]+)">', page)
        self.assertEqual(len(links), len(self.site.timeline))
        for href in links:
            path, fragment = resolve("search.html", href)
            self.assertEqual(path, "timeline.html")
            self.assertIn(fragment, ids)

    def test_existing_month_anchors_still_resolve(self):
        ids = self.ids_on("timeline.html")
        for month in ("m-2026-12", "m-2026-11", "m-2026-10", "m-2026-07"):
            self.assertIn(month, ids)


if __name__ == "__main__":
    unittest.main()
