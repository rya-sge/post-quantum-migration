"""A busy month grouped by day, and the two things about it that the data cannot exercise (log D321).

`tests/test_timeline_72.py` covers the ordinary case: sixteen events on sixteen days, the day index, the by-topic
fold and the month anchor. This file covers what the real timeline has no example of, and would therefore ship
untested:

- **a month-only entry inside a busy month.** All sixteen month-only entries of `data/timeline.json` fall in quiet
  months — none in December 2026 — so the "no day given" group and its line in the index are drawn here or nowhere.
  A row vanished from a section on 22 December 2026 because a date format was refused without a warning, which is
  why this fixture exists rather than a comment saying the path is unreachable.
- **the raise.** `day_group_key` refuses any precision that is neither a day nor a month, so an entry the build
  cannot place fails the build instead of leaving the month's lists and its own counts disagreeing by one.

It also pins the third state the index has to carry: a month still running empties out towards its end for a reason
that is not "nothing happened", so the count line of the month the page was built in says the month was not over
(log D222), and no other month's does.
"""

from __future__ import annotations

import copy
import re
import tempfile
import unittest
from collections import Counter
from datetime import date
from pathlib import Path

from pqsite import sitedata
from pqsite.render import timeline
from pqsite.render.timeline import NO_DAY_KEY, SPLIT_ABOVE, day_group_key, day_groups, event_anchor
from tests.test_sitedata import minimal_data_files, write_minimal_site

ROOT = Path(__file__).resolve().parents[1]
ID_ATTR = re.compile(r'\sid="([^"]+)"')
H4 = re.compile(r'<h4 id="([^"]+)">([^<]*)</h4>')
INDEX_ITEM = re.compile(r'<li><a href="#([^"]+)">([^<]*)</a> \((\d+)\)</li>')
COUNT_LINE = re.compile(r'<p class="timeline-day-count">(.*?)</p>')
EVENT_DATE = re.compile(r'<li><time datetime="([^"]+)">')

MONTH = "2026-03"
NEXT_MONTH = "2026-04"
DAYS = 14  # one event each, on the 1st to the 14th
NO_DAY = 3  # three more carrying only "2026-03"


def fixture_event(when: str, index: int) -> dict:
    return {"date": when, "who": f"Publisher {index}", "what": f"Event {index}", "refs": ["TL-0001"],
            "categories": [], "topic": "chains"}


def built_site(events: list[dict]) -> sitedata.Site:
    files = copy.deepcopy(minimal_data_files())
    files["timeline.json"] = events
    with tempfile.TemporaryDirectory() as tmp:
        return sitedata.load(*write_minimal_site(Path(tmp), files))


def month_events() -> list[dict]:
    """A busy March 2026: fourteen events on fourteen days, and three that carry only the month."""
    dated = [fixture_event(f"{MONTH}-{day:02d}", day) for day in range(1, DAYS + 1)]
    return dated + [fixture_event(MONTH, 100 + index) for index in range(NO_DAY)]


class NoDayGroupTest(unittest.TestCase):
    """A month-only entry in a busy month heads its month in a group of its own, counted and linked."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.site = built_site(month_events())
        cls.page = timeline.render(cls.site, today=date(2026, 3, 20))["timeline.html"]
        cls.body = cls.page[cls.page.index(f'<h3 id="m-{MONTH}">'):]
        cls.ids = set(ID_ATTR.findall(cls.page))

    def test_the_fixture_is_over_the_threshold_and_valid(self):
        self.assertGreater(DAYS + NO_DAY, SPLIT_ABOVE)
        self.assertEqual([str(problem) for problem in self.site.validate() if problem.severity == "error"], [])

    def test_the_no_day_group_heads_the_month_with_its_own_heading(self):
        headings = H4.findall(self.body)
        self.assertEqual(headings[0], (f"m-{MONTH}-{NO_DAY_KEY}", "March 2026, no day given"))
        self.assertEqual([anchor for anchor, _ in headings[1:]],
                         [f"m-{MONTH}-d{day:02d}" for day in range(DAYS, 0, -1)])

    def test_the_no_day_group_holds_exactly_the_month_only_entries(self):
        first = self.body.index(f'<h4 id="m-{MONTH}-{NO_DAY_KEY}">')
        block = self.body[first:self.body.index("<h4 ", first + 1)]
        self.assertEqual(EVENT_DATE.findall(block), [MONTH] * NO_DAY)

    def test_the_day_index_carries_the_no_day_line_first_and_its_count(self):
        items = INDEX_ITEM.findall(re.search(r'<ul class="timeline-day-index">(.*?)</ul>', self.body, re.S).group(1))
        self.assertEqual(items[0], (f"m-{MONTH}-{NO_DAY_KEY}", "No day given", str(NO_DAY)))
        self.assertIn(f"m-{MONTH}-{NO_DAY_KEY}", self.ids)
        self.assertEqual(sum(int(count) for _, _, count in items), DAYS + NO_DAY)

    def test_every_index_link_resolves_on_the_page(self):
        linked = re.findall(rf'<a href="#(m-{MONTH}-[^"]+)">', self.body)
        self.assertTrue(linked)
        for anchor in linked:
            with self.subTest(anchor=anchor):
                self.assertIn(anchor, self.ids)

    def test_the_topic_fold_lists_the_no_day_group_among_its_days(self):
        fold = re.search(r'<details class="timeline-topics">(.*?)</details>', self.body, re.S).group(1)
        self.assertIn(f"Blockchains ({DAYS + NO_DAY})", fold)
        anchors = re.findall(r'<a href="#([^"]+)">', fold)
        self.assertEqual(anchors[0], f"m-{MONTH}-{NO_DAY_KEY}")
        self.assertEqual(len(anchors), DAYS + 1)

    def test_the_count_line_says_how_many_have_no_day(self):
        said = COUNT_LINE.search(self.body).group(1)
        self.assertTrue(said.startswith(f"{DAYS + NO_DAY} entries on {DAYS} days of March 2026, newest first, "
                                        f"and {NO_DAY} with no day given."), said)

    def test_every_entry_of_the_month_is_on_the_page_exactly_once(self):
        """The counts the index gives and the entries the lists hold come from one grouping, and are checked to
        agree with the data rather than with each other."""
        shown = Counter(EVENT_DATE.findall(self.body))
        self.assertEqual(shown, Counter(str(event["date"]) for event in self.site.timeline))


class BuildMonthWordingTest(unittest.TestCase):
    """The third state: the month the page was built in says it was not over; a month in the past does not."""

    def said_at(self, today: date) -> str:
        page = timeline.render(built_site(month_events()), today=today)["timeline.html"]
        return COUNT_LINE.search(page[page.index(f'<h3 id="m-{MONTH}">'):]).group(1)

    def test_the_month_of_the_build_day_says_it_was_not_over(self):
        self.assertIn("The month was not over on 20 March 2026, when the page was built.", self.said_at(date(2026, 3, 20)))

    def test_a_month_already_finished_says_nothing_of_the_kind(self):
        for today in (date(2026, 4, 1), date(2026, 12, 22)):
            with self.subTest(today=today.isoformat()):
                self.assertNotIn("was not over", self.said_at(today))

    def test_the_wording_never_speaks_of_the_readers_today(self):
        """log D222, D236: a static build cannot say "this month" or "today" about the day it is read."""
        said = self.said_at(date(2026, 3, 20))
        for word in (" today", "this month", "tomorrow"):
            with self.subTest(word=word):
                self.assertNotIn(word, said.lower())


class DayGroupKeyTest(unittest.TestCase):
    """`day_group_key` places a day and a month, and raises on anything else (the non-negotiable guard)."""

    def test_a_day_and_a_month_get_their_keys(self):
        self.assertEqual(day_group_key("2026-12-03"), "d03")
        self.assertEqual(day_group_key("2026-12-21"), "d21")
        self.assertEqual(day_group_key("2026-12"), NO_DAY_KEY)

    def test_any_other_precision_raises_rather_than_dropping_the_entry(self):
        for bad in ("2026", "", "2026-12-03T09:00", "December 2026", "2026-12-0"):
            with self.subTest(date=bad):
                with self.assertRaises(ValueError) as raised:
                    day_group_key(bad)
                self.assertIn("neither a day nor a month", str(raised.exception))

    def test_a_month_grouped_by_day_fails_the_build_rather_than_losing_an_entry(self):
        events = month_events()
        events[0] = dict(events[0], date="2026")
        with self.assertRaises(ValueError):
            day_groups(events)

    def test_the_groups_hold_every_event_handed_to_them(self):
        events = month_events()
        grouped = day_groups(events)
        self.assertEqual(sum(len(part) for _, part in grouped), len(events))
        self.assertEqual([key for key, _ in grouped],
                         [NO_DAY_KEY] + [f"d{day:02d}" for day in range(DAYS, 0, -1)])


class AnchorsUnchangedTest(unittest.TestCase):
    """The day groups are additional: `event_anchor` and the month and period anchors are what they were, so the
    Search page's links, which are built from `event_anchor`, are untouched by D321."""

    @classmethod
    def setUpClass(cls) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cls.site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=Path(tmp) / "absent.json")
        cls.ids = set(ID_ATTR.findall(timeline.render(cls.site, today=date(2026, 12, 22))["timeline.html"]))

    def test_event_anchor_still_gives_the_month_or_year_group(self):
        self.assertEqual(event_anchor("2026-12-03"), "m-2026-12")
        self.assertEqual(event_anchor("2026-12"), "m-2026-12")
        self.assertEqual(event_anchor("2024-12-18"), "y-2024")

    def test_every_events_group_anchor_is_on_the_page(self):
        for event in self.site.timeline:
            with self.subTest(date=event.get("date")):
                self.assertIn(event_anchor(str(event.get("date", ""))), self.ids)

    def test_the_day_anchors_sit_under_their_month_and_do_not_replace_it(self):
        days = [anchor for anchor in self.ids if re.fullmatch(r"m-2026-12-d\d\d", anchor)]
        self.assertEqual(len(days), 17, "December 2026's seventeen days with entries")
        self.assertIn("m-2026-12", self.ids)


if __name__ == "__main__":
    unittest.main()
