"""US10 of plan #73, See what changed and what is next: the home page's "What changed" and "Dates to watch" lists
(#D26, #D51, #D70, #D71).

The acceptance is "both lists built from the data; their items equal the timeline's and the rows'", so the two claims
are tested apart:

- **equal to the data**: each list is compared with what `site.timeline` and `timeline.dates_to_watch` hold, for the
  same build day the page was given; and with a cut-down site, so a list that ignored the data would show through.
- **equal to the other page's**: the home list and the Timeline page's own list are compared against each other, so
  the two cannot drift apart while both still "look right".

The build day is passed in, never read from the clock inside a test: a list of dates still ahead is otherwise a
different list tomorrow.
"""

from __future__ import annotations

import dataclasses
import html
import re
import unittest
from datetime import date, timedelta
from pathlib import Path

from pqsite import sitedata
from pqsite.render import home, timeline
from pqsite.render.home import DATES_TO_WATCH_COUNT, WHAT_CHANGED_COUNT
from pqsite.render.timeline import DATES_TO_WATCH_ID, DATES_TO_WATCH_TITLE, dates_to_watch, event_anchor

ROOT = Path(__file__).resolve().parents[1]
BUILD_DAY = date(2026, 12, 17)  # the day plan #73's P5 was cut; passed in, so the lists are the same every run

WHAT_CHANGED = re.compile(r'<h2>What changed</h2>\s*<ul class="timeline">(.*?)</ul>', re.S)
DATES_SECTION = re.compile(r"<h2>" + re.escape(DATES_TO_WATCH_TITLE) + r"</h2>(.*?)</ul>", re.S)
DATES_LIST = re.compile(r'<ul class="dates-to-watch">(.*?)</ul>', re.S)
ITEM = re.compile(r"<li>(.*?)</li>", re.S)
LINK = re.compile(r'<a href="([^"]*)"[^>]*>(.*?)</a>', re.S)
TIME_TAG = re.compile(r'<time datetime="([^"]*)">')
STRONG = re.compile(r"<strong>(.*?)</strong>", re.S)
TAGS = re.compile(r"<[^>]+>")
ANY_ID = re.compile(r'\bid="([^"]+)"')


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def words_of(fragment: str) -> str:
    return " ".join(html.unescape(TAGS.sub(" ", fragment)).split())


def newest_events(site: sitedata.Site) -> list[dict]:
    return sorted(site.timeline, key=lambda event: str(event.get("date", "")), reverse=True)


class HomeLists(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.home = home.render(cls.site, today=BUILD_DAY)["index.html"]
        cls.timeline_page = timeline.render(cls.site, today=BUILD_DAY)["timeline.html"]

    def what_changed_items(self, page_html: str | None = None) -> list[str]:
        found = WHAT_CHANGED.search(page_html if page_html is not None else self.home)
        return ITEM.findall(found.group(1)) if found else []

    def dates_items(self, page_html: str | None = None) -> list[str]:
        section = DATES_SECTION.search(page_html if page_html is not None else self.home)
        if section is None:
            return []
        listed = DATES_LIST.search(section.group(1) + "</ul>")
        return ITEM.findall(listed.group(1)) if listed else []


class WhatChangedTest(HomeLists):
    """#D26: the 8 newest timeline events, each linked to its group on the Timeline."""

    def test_the_counts_are_the_eight_d26_and_d70_ask_for(self):
        """Written out, not read from the module: every test below compares against these counts, so reading them
        from the code would let a change to 4 pass unnoticed."""
        self.assertEqual(WHAT_CHANGED_COUNT, 8)
        self.assertEqual(DATES_TO_WATCH_COUNT, 8)

    def test_the_list_holds_the_eight_newest_events_and_no_more(self):
        items = self.what_changed_items()
        self.assertEqual(len(items), WHAT_CHANGED_COUNT)
        self.assertLessEqual(len(items), len(self.site.timeline))

    def test_each_item_is_one_of_the_newest_events_of_the_data(self):
        expected = newest_events(self.site)[:WHAT_CHANGED_COUNT]
        shown = []
        for item in self.what_changed_items():
            shown.append((TIME_TAG.search(item).group(1), words_of(STRONG.search(item).group(1))))
        self.assertEqual(shown, [(str(event["date"]), event["who"]) for event in expected])

    def test_the_newest_event_comes_first(self):
        dates = [TIME_TAG.search(item).group(1) for item in self.what_changed_items()]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_each_items_date_links_its_group_on_the_timeline(self):
        for item in self.what_changed_items():
            when = TIME_TAG.search(item).group(1)
            with self.subTest(date=when):
                href = LINK.search(item).group(1)
                self.assertEqual(href, f"timeline.html#{event_anchor(when)}")

    def test_every_group_the_list_links_is_an_anchor_the_timeline_page_has(self):
        """A link that lands nowhere is worse than no link: the anchor is read from the rendered Timeline."""
        anchors = set(ANY_ID.findall(self.timeline_page))
        for item in self.what_changed_items():
            anchor = LINK.search(item).group(1).partition("#")[2]
            with self.subTest(anchor=anchor):
                self.assertIn(anchor, anchors)

    def test_the_date_link_says_where_it_goes(self):
        """The visible words are the date; the accessible name has to add the destination."""
        for item in self.what_changed_items():
            with self.subTest(item=words_of(item)[:40]):
                self.assertRegex(item, r'aria-label="[^"]*on the timeline"')

    def test_the_home_list_and_the_timeline_page_show_the_same_newest_events(self):
        """Every date the home list shows is on the Timeline, and they are its newest: the Timeline groups its
        events by month and splits a busy month by topic, so its lists are gathered rather than read in order."""
        home_shown = [(TIME_TAG.search(item).group(1), words_of(STRONG.search(item).group(1)))
                      for item in self.what_changed_items()]
        on_timeline = []
        for listed in re.findall(r'<ol class="timeline">(.*?)</ol>', self.timeline_page, re.S):
            on_timeline += [(TIME_TAG.search(item).group(1), words_of(STRONG.search(item).group(1)))
                            for item in ITEM.findall(listed)]
        for event in home_shown:
            with self.subTest(event=event):
                self.assertIn(event, on_timeline)
        newest = sorted((when for when, _ in on_timeline), reverse=True)[:WHAT_CHANGED_COUNT]
        self.assertEqual([when for when, _ in home_shown], newest)

    def test_the_list_follows_the_data(self):
        """With three events in the data the list holds those three, in date order: it is built, not written."""
        events = newest_events(self.site)[:3]
        cut_down = dataclasses.replace(self.site, timeline=list(reversed(events)))
        items = self.what_changed_items(home.render(cut_down, today=BUILD_DAY)["index.html"])
        self.assertEqual([TIME_TAG.search(item).group(1) for item in items], [str(event["date"]) for event in events])

    def test_no_what_changed_section_without_events(self):
        empty = dataclasses.replace(self.site, timeline=[])
        self.assertEqual(self.what_changed_items(home.render(empty, today=BUILD_DAY)["index.html"]), [])


class DatesToWatchTest(HomeLists):
    """#D70, #D51: the next 8 dates a source has set, each naming who set it and linking the page that gives it in
    full; the whole list lives on the Timeline."""

    def test_the_home_page_shows_the_first_eight_of_the_whole_list(self):
        whole = dates_to_watch(self.site, BUILD_DAY)
        items = self.dates_items()
        self.assertEqual(len(items), min(DATES_TO_WATCH_COUNT, len(whole)))
        shown = [words_of(LINK.search(item).group(2)) for item in items]
        self.assertEqual(shown, [item.who for item in whole[:DATES_TO_WATCH_COUNT]])

    def test_the_soonest_period_end_comes_first(self):
        whole = dates_to_watch(self.site, BUILD_DAY)
        self.assertEqual([item.period_end for item in whole], sorted(item.period_end for item in whole))

    def test_nothing_whose_period_has_already_ended(self):
        """#D51: a year or a quarter counts until the end of its period, so "2027" stays all through 2027."""
        for item in dates_to_watch(self.site, BUILD_DAY):
            with self.subTest(who=item.who):
                self.assertGreaterEqual(item.period_end, BUILD_DAY.isoformat())

    def test_a_date_drops_out_the_day_after_its_period_ends(self):
        """The cut is the build day, not a fixed list: asked a day later than the soonest period end, that item is
        gone and the rest stay."""
        whole = dates_to_watch(self.site, BUILD_DAY)
        self.assertTrue(whole, "no date to watch; this test has nothing to check")
        first_end = date.fromisoformat(whole[0].period_end)
        after = dates_to_watch(self.site, first_end + timedelta(days=1))
        still_there = [item for item in whole if item.period_end > whole[0].period_end]
        self.assertEqual([item.who for item in after], [item.who for item in still_there])

    def test_each_item_names_who_set_the_date_and_where_it_belongs(self):
        whole = {item.who: item for item in dates_to_watch(self.site, BUILD_DAY)[:DATES_TO_WATCH_COUNT]}
        for item in self.dates_items():
            who = words_of(LINK.search(item).group(2))
            with self.subTest(who=who):
                self.assertIn(who, whole)
                self.assertIn(whole[who].where, words_of(item))

    def test_each_item_links_the_page_and_anchor_that_gives_it_in_full(self):
        whole = {item.who: item for item in dates_to_watch(self.site, BUILD_DAY)[:DATES_TO_WATCH_COUNT]}
        for item in self.dates_items():
            href, label = LINK.search(item).groups()
            with self.subTest(who=words_of(label)):
                expected = whole[words_of(label)]
                self.assertEqual(href, f"{expected.page}#{expected.anchor}")

    def test_the_home_page_links_the_whole_list_when_it_shows_only_part(self):
        whole = dates_to_watch(self.site, BUILD_DAY)
        if len(whole) <= DATES_TO_WATCH_COUNT:
            self.skipTest("the whole list fits on the home page today")
        self.assertRegex(self.home, rf'<a href="timeline\.html#{DATES_TO_WATCH_ID}">All {len(whole)} dates to watch</a>')

    def test_the_timeline_page_holds_every_one_of_them(self):
        whole = dates_to_watch(self.site, BUILD_DAY)
        section = re.search(rf'<section id="{DATES_TO_WATCH_ID}">(.*?)</section>', self.timeline_page, re.S)
        self.assertIsNotNone(section, "the Timeline page has no Dates to watch section for the home page to link")
        listed = [words_of(label) for _, label in LINK.findall(section.group(1))]
        for item in whole:
            with self.subTest(who=item.who):
                self.assertIn(item.who, listed)

    def test_the_home_list_is_the_head_of_the_timelines_list(self):
        """Both pages read `dates_to_watch`; this is what says they do, and not two lists that agree today.

        The timeline's list is its `dates-to-watch` lists, one per year, and not every `<li>` of the section: the
        "Within 30 days" band above them (log D236) highlights some of the same dates in cards of its own, and the
        home page shows no band. Those cards are held to the list by tests/test_watch_band_74.py.
        """
        section = re.search(rf'<section id="{DATES_TO_WATCH_ID}">(.*?)</section>', self.timeline_page, re.S).group(1)
        on_timeline = [words_of(LINK.search(item).group(2))
                       for by_year in DATES_LIST.findall(section) for item in ITEM.findall(by_year)]
        home_list = [words_of(LINK.search(item).group(2)) for item in self.dates_items()]
        self.assertEqual(home_list, on_timeline[:len(home_list)])

    def test_a_company_target_is_not_a_date_to_watch(self):
        """#D70 leaves out a company's or a person's own target; `TARGETS_NOT_NETWORK_DATES` names each exclusion
        with the wording that makes it one, so the exclusion is visible and can be undone."""
        excluded = timeline.TARGETS_NOT_NETWORK_DATES
        self.assertTrue(excluded, "no exclusion is recorded; D70's rule has nothing standing behind it")
        for (category_id, row_id), why in excluded.items():
            with self.subTest(row=f"{category_id}/{row_id}"):
                self.assertIn(category_id, self.site.categories)
                rows = {entry.get("id") for entry in self.site.categories[category_id].get("entries", [])}
                self.assertIn(row_id, rows, "an exclusion names a row that no longer exists")
                self.assertTrue(why.strip(), "an exclusion with no reason")
                watched = {item.anchor for item in dates_to_watch(self.site, BUILD_DAY)}
                self.assertNotIn(f"row-{row_id}", watched)

    def test_the_idea_is_credited_on_the_timeline(self):
        """#D71: the idea came from a post on X; the post could not be read, so it is linked and never quoted."""
        url, words = timeline.IDEA_SOURCE
        self.assertIn(url, self.timeline_page)
        self.assertIn(words, words_of(self.timeline_page))


class HomeTableIsStillCountedFromTheDataTest(HomeLists):
    """#D47 put a `data-label` on every cell of the home table; the counts behind those cells are still the data's."""

    def test_each_rows_total_is_the_number_of_entries_in_its_category(self):
        rows = re.findall(r'<tr><th scope="row">(.*?)</th><td data-label="Entries">(\d+)', self.home, re.S)
        self.assertTrue(rows, "the home table has no counted row")
        for heading, total in rows:
            category_id = LINK.search(heading).group(1).removesuffix(".html")
            with self.subTest(category=category_id):
                self.assertEqual(int(total), len(self.site.categories[category_id].get("entries", [])))


if __name__ == "__main__":
    unittest.main()
