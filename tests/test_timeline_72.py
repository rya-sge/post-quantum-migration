"""Timeline topics, the events-per-month chart, the standards strip and filter folding (plan pq-readability-nav #72:
US5, US6, US7; D14, D15, D16, D20, D21; M5).

The real site is loaded and its timeline, Algorithms and category pages rendered once per class, unranked. A busy
month is built from fixture events, so the split is tested apart from December 2026's real count. Bad standards-timeline
items are checked at a fixed `today` on a copy of the real site; nothing is written into `data/`.

`tests/test_timeline_periods.py` already checks that every event's group anchor exists, the Search links, the period
order and four month anchors; this file adds the period anchors, the split month's anchors and the chart's links.
"""

from __future__ import annotations

import copy
import dataclasses
import html
import re
import tempfile
import unittest
from collections import Counter
from datetime import date
from pathlib import Path

from pqsite import sitedata
from pqsite.render import algorithms, category, timeline
from pqsite.render.category import fold_for_filter
from pqsite.render.timeline import MONTHS_FROM, PERIODS, SPLIT_ABOVE, event_anchor
from pqsite.sitedata import TIMELINE_TOPICS
from tests.test_sitedata import SiteDataCase, minimal_data_files, write_minimal_site

ROOT = Path(__file__).resolve().parents[1]
ID_ATTR = re.compile(r'\sid="([^"]+)"')
H3_ID = re.compile(r'<h3 id="([^"]+)">')
H4 = re.compile(r'<h4 id="([^"]+)">([^<]*)</h4>')
# An event line: its date, then its topic word (pq-readability-nav#D15).
EVENT_TOPIC = re.compile(r'<li><time datetime="([^"]+)">[^<]*</time> <span class="event-topic">([^<]*)</span> ')
EVENT_LINE = re.compile(r'<li><time datetime="')
CHART_ITEM = re.compile(r'<li class="chart-item"><span class="chart-item-label">(.*?)</span>.*?'
                        r'<span class="chart-numbers">([^<]*)</span>')
LINKED_LABEL = re.compile(r'<a href="#([^"]+)">([^<]*)</a>$')
STRIP_ITEM = re.compile(r'<li class="strip-(done|planned)"><span class="strip-number">\d+</span> '
                        r'<time datetime="([^"]+)">[^<]*</time> (.*?)</li>')
ROW_FILTER_TEXT = re.compile(r'<tr id="row-([^"]+)"[^>]*><th scope="row"[^>]*\sdata-filter-text="([^"]*)"')
MONTH_NAMES = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December")
FIXED_TODAY = date(2026, 12, 15)
# The legend of the strip, word for word (US6).
STRIP_LEGEND = "planned dates are those the cited document sets for the future"


def load_real_site() -> sitedata.Site:
    with tempfile.TemporaryDirectory() as tmp:
        return sitedata.load(ROOT / "data", ROOT / "content", rank_file=Path(tmp) / "absent.json")


def section(page: str, start_marker: str, end_marker: str) -> str:
    start = page.index(start_marker)
    return page[start:page.index(end_marker, start)]


def month_label(month: str) -> str:
    return f"{MONTH_NAMES[int(month[5:7]) - 1]} {month[:4]}"


def months_from_2025_to(newest: str) -> list[str]:
    year, number, months = int(MONTHS_FROM), 1, []
    while f"{year:04d}-{number:02d}" <= newest:
        months.append(f"{year:04d}-{number:02d}")
        year, number = (year + 1, 1) if number == 12 else (year, number + 1)
    return months


def found_by(typed: str, folded_row_text: str) -> bool:
    """The match of `site.js` `refresh`, in Python: every folded typed word is a substring of the row's folded words
    with their spaces removed (pq-readability-nav §3 `fold`)."""
    compact = folded_row_text.replace(" ", "")
    words = fold_for_filter(typed).split()
    return all(word in compact for word in words)


# --- US5: the real timeline ----------------------------------------------------------------------------------------


class RealTimelineTopicsTest(unittest.TestCase):
    """US5: every event shows its topic word after its date; the month chart counts the events (D15, D20)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.site = load_real_site()
        cls.page = timeline.render(cls.site)["timeline.html"]
        cls.ids = ID_ATTR.findall(cls.page)

    def test_every_event_has_a_known_topic(self):
        for item in self.site.timeline:
            with self.subTest(date=item.get("date"), who=item.get("who")):
                self.assertIn(item.get("topic"), TIMELINE_TOPICS)

    def test_every_event_line_shows_its_topic_word_after_its_date(self):
        shown = EVENT_TOPIC.findall(self.page)
        self.assertEqual(len(shown), len(EVENT_LINE.findall(self.page)), "an event line without its topic word")
        self.assertEqual(len(shown), len(self.site.timeline))
        expected = Counter((str(item["date"]), html.escape(TIMELINE_TOPICS[item["topic"]])) for item in self.site.timeline)
        self.assertEqual(Counter(shown), expected)

    def test_ids_are_unique(self):
        repeated = [anchor for anchor, count in Counter(self.ids).items() if count > 1]
        self.assertEqual(repeated, [])

    def test_every_period_with_events_keeps_its_anchor(self):
        periods = {timeline.period_of(str(item["date"])) for item in self.site.timeline}
        for anchor, _heading, _start, _end in PERIODS:
            if anchor in periods:
                with self.subTest(period=anchor):
                    self.assertIn(anchor, self.ids)

    def test_a_busy_real_month_keeps_its_month_anchor_above_its_day_headings(self):
        """D321: a busy month is grouped by day, newest first, and the month anchor still sits above the first."""
        per_month = Counter(event_anchor(str(item["date"])) for item in self.site.timeline)
        busy = [anchor for anchor, count in per_month.items() if count > SPLIT_ABOVE and anchor.startswith("m-")]
        self.assertTrue(busy, "no month over the split threshold in the data: the real grouping is not exercised")
        for month in busy:
            with self.subTest(month=month):
                dates = [str(item["date"]) for item in self.site.timeline if event_anchor(str(item["date"])) == month]
                expected = [f"{month}-{key}" for key in
                            [key for key, _ in timeline.day_groups(
                                [item for item in self.site.timeline if event_anchor(str(item["date"])) == month])]]
                found = [anchor for anchor, _ in H4.findall(self.page) if anchor.startswith(f"{month}-")]
                self.assertEqual(found, expected)
                self.assertEqual(len(found), len({when[:10] for when in dates}))
                self.assertLess(self.page.index(f'id="{month}"'), self.page.index(f'id="{expected[0]}"'))
                self.assertNotIn(f'id="{month}-chains"', self.page, "the topic split of #D16 is still being drawn")

    def chart_items(self) -> list[tuple[str, str]]:
        return CHART_ITEM.findall(section(self.page, '<div class="timeline-months">', "</figure>"))

    def test_the_chart_sits_between_the_intro_and_the_period_nav(self):
        chart = self.page.index('<div class="timeline-months">')
        self.assertLess(self.page.index("<p>Announcements, standards and advisories"), chart)
        self.assertLess(chart, self.page.index('<nav class="timeline-periods"'))

    def test_the_chart_runs_from_january_2025_to_the_newest_month(self):
        dated = [str(item["date"])[:7] for item in self.site.timeline if str(item["date"]) >= MONTHS_FROM]
        labels = [html.unescape(re.sub(r"<[^>]+>", "", label)) for label, _ in self.chart_items()]
        self.assertEqual(labels, [month_label(month) for month in months_from_2025_to(max(dated))])
        self.assertEqual(labels[0], "January 2025")

    def test_the_chart_numbers_equal_the_counts(self):
        counts = Counter(str(item["date"])[:7] for item in self.site.timeline if str(item["date"]) >= MONTHS_FROM)
        items = self.chart_items()
        months = months_from_2025_to(max(counts))
        self.assertEqual([number for _, number in items], [str(counts.get(month, 0)) for month in months])
        self.assertEqual(sum(int(number) for _, number in items), sum(counts.values()))

    def test_a_month_with_events_links_to_its_heading_and_a_zero_month_is_plain_text(self):
        items = self.chart_items()
        months = months_from_2025_to(max(str(item["date"])[:7] for item in self.site.timeline))
        self.assertIn("0", [number for _, number in items], "no zero month in the data: the plain case is not exercised")
        for month, (label, number) in zip(months, items):
            with self.subTest(month=month):
                if number == "0":
                    self.assertNotIn("<a ", label)
                    self.assertEqual(label, month_label(month))
                else:
                    link = LINKED_LABEL.match(label)
                    self.assertIsNotNone(link, f"{month} has events but no link: {label!r}")
                    self.assertEqual(link.group(1), f"m-{month}")
                    self.assertIn(link.group(1), self.ids)


# --- US5: a busy month from fixture events --------------------------------------------------------------------------


def fixture_event(when: str, topic: str, index: int) -> dict:
    return {"date": when, "who": f"Publisher {index}", "what": f"Event {index}", "refs": ["TL-0001"], "categories": [],
            "topic": topic}


# March 2026 is busy (16 events, three topics, government absent); February 2026 sits on the threshold (15 events).
BUSY_MONTH = "2026-03"
QUIET_MONTH = "2026-02"
BUSY_TOPICS = ["companies"] * 5 + ["chains"] * 7 + ["research"] * 4
QUIET_TOPICS = ["research", "government", "chains", "companies"] * 3 + ["chains"] * 3


class SplitMonthTest(unittest.TestCase):
    """US5, log D321: a month with more than 15 events gets one `<h4 id="m-YYYY-MM-dDD">` per day with entries,
    newest first, under a day index and a by-topic fold; a month with 15 or fewer is not grouped; the month anchor
    stays. This replaces the topic split of #D16, whose `<h4 id="m-YYYY-MM-<topic>">` headings are asserted gone."""

    @classmethod
    def setUpClass(cls) -> None:
        files = copy.deepcopy(minimal_data_files())
        busy = [fixture_event(f"{BUSY_MONTH}-{index % 28 + 1:02d}", topic, index) for index, topic in enumerate(BUSY_TOPICS)]
        quiet = [fixture_event(f"{QUIET_MONTH}-{index % 28 + 1:02d}", topic, 100 + index)
                 for index, topic in enumerate(QUIET_TOPICS)]
        files["timeline.json"] = busy + quiet
        with tempfile.TemporaryDirectory() as tmp:
            cls.site = sitedata.load(*write_minimal_site(Path(tmp), files))
        cls.page = timeline.render(cls.site)["timeline.html"]
        cls.busy_body = section(cls.page, f'<h3 id="m-{BUSY_MONTH}">', f'<h3 id="m-{QUIET_MONTH}">')
        cls.quiet_body = section(cls.page, f'<h3 id="m-{QUIET_MONTH}">', "</ol>")

    def test_the_fixture_months_straddle_the_threshold(self):
        self.assertEqual(SPLIT_ABOVE, 15)
        self.assertEqual(len(BUSY_TOPICS), SPLIT_ABOVE + 1)
        self.assertEqual(len(QUIET_TOPICS), SPLIT_ABOVE)
        self.assertEqual([str(problem) for problem in self.site.validate() if problem.severity == "error"], [])

    def test_a_busy_month_has_one_h4_per_day_newest_first(self):
        """The fixture puts one event on each of days 1 to 16, so the headings are those sixteen days, reversed."""
        self.assertEqual(H4.findall(self.busy_body), [
            (f"m-{BUSY_MONTH}-d{day:02d}", f"{day} March 2026") for day in range(len(BUSY_TOPICS), 0, -1)
        ])
        for topic in TIMELINE_TOPICS:
            self.assertNotIn(f'id="m-{BUSY_MONTH}-{topic}"', self.page, "#D16's topic headings are still drawn")

    def test_each_day_heading_lists_only_that_days_events(self):
        parts = re.split(r'<h4 id="[^"]+">[^<]*</h4>', self.busy_body)[1:]
        for (anchor, _), part in zip(H4.findall(self.busy_body), parts):
            day = anchor.rsplit("-d", 1)[1]
            with self.subTest(day=day):
                dates = [when for when, _ in EVENT_TOPIC.findall(part)]
                self.assertEqual(dates, [f"{BUSY_MONTH}-{day}"])

    def test_the_day_index_links_each_day_heading_with_its_count(self):
        index = re.search(r'<ul class="timeline-day-index">(.*?)</ul>', self.busy_body, re.S)
        self.assertIsNotNone(index)
        links = re.findall(r'<li><a href="#([^"]+)">([^<]*)</a> \((\d+)\)</li>', index.group(1))
        self.assertEqual(links, [(f"m-{BUSY_MONTH}-d{day:02d}", f"{day} March", "1")
                                 for day in range(len(BUSY_TOPICS), 0, -1)])
        self.assertLess(self.busy_body.index("timeline-day-index"), self.busy_body.index("<h4 "))
        ids = set(ID_ATTR.findall(self.page))
        for anchor, _label, _count in links:
            self.assertIn(anchor, ids)

    def test_the_count_line_says_how_much_the_month_holds(self):
        line = re.search(r'<p class="timeline-day-count">(.*?)</p>', self.busy_body)
        self.assertIsNotNone(line)
        self.assertTrue(line.group(1).startswith(f"{len(BUSY_TOPICS)} entries on {len(BUSY_TOPICS)} days of "
                                                 "March 2026, newest first."), line.group(1))
        self.assertNotIn("no day given", line.group(1))
        self.assertNotIn("was not over", line.group(1), "March 2026 is not the month the fixture was built in")
        self.assertLess(self.busy_body.index("timeline-day-count"), self.busy_body.index("timeline-day-index"))

    def test_the_topic_fold_keeps_both_axes_and_repeats_no_entry_text(self):
        fold = re.search(r'<details class="timeline-topics">\n<summary>(.*?)</summary>(.*?)</details>',
                         self.busy_body, re.S)
        self.assertIsNotNone(fold)
        summary, body = fold.group(1), fold.group(2)
        self.assertEqual(summary, "By topic: " + ", ".join(
            f"{html.escape(TIMELINE_TOPICS[topic])} ({BUSY_TOPICS.count(topic)})"
            for topic in TIMELINE_TOPICS if BUSY_TOPICS.count(topic)))
        ids = set(ID_ATTR.findall(self.page))
        for topic in TIMELINE_TOPICS:
            if not BUSY_TOPICS.count(topic):
                continue
            with self.subTest(topic=topic):
                line = re.search(rf"<li>{re.escape(html.escape(TIMELINE_TOPICS[topic]))} "
                                 rf"\({BUSY_TOPICS.count(topic)}\): (.*?)</li>", body)
                self.assertIsNotNone(line, body)
                days = re.findall(r'<a href="#([^"]+)">([^<]*)</a>', line.group(1))
                expected = sorted((f"m-{BUSY_MONTH}-d{index + 1:02d}"
                                   for index, name in enumerate(BUSY_TOPICS) if name == topic), reverse=True)
                self.assertEqual([anchor for anchor, _ in days], expected)
                for anchor, _label in days:
                    self.assertIn(anchor, ids)
        self.assertNotIn("<ol", body, "the fold repeats entry text instead of linking the days")

    def test_the_busy_month_keeps_its_month_and_period_anchors(self):
        ids = set(ID_ATTR.findall(self.page))
        self.assertIn(f"m-{BUSY_MONTH}", ids)
        self.assertIn("p-2026-h1", ids)
        self.assertEqual(H3_ID.findall(self.page), [f"m-{BUSY_MONTH}", f"m-{QUIET_MONTH}"])

    def test_a_month_of_fifteen_events_is_not_grouped_by_day(self):
        self.assertNotIn("<h4", self.quiet_body)
        self.assertNotIn("timeline-day-index", self.quiet_body)
        self.assertNotIn("timeline-topics", self.quiet_body)
        self.assertEqual(len(EVENT_TOPIC.findall(self.quiet_body)), len(QUIET_TOPICS))


class TimelineTopicCheckTest(SiteDataCase):
    """US5, negative: an event without a topic, or with one outside TIMELINE_TOPICS, is a build error (D15)."""

    def test_an_event_without_a_topic_is_an_error(self):
        del self.files["timeline.json"][0]["topic"]
        self.assertError("timeline.json#0: topic None is not one of research, government, chains, companies")

    def test_an_unknown_topic_is_an_error(self):
        for bad in ("sports", "Research", "", "Blockchains"):
            with self.subTest(topic=bad):
                self.files["timeline.json"][0]["topic"] = bad
                self.assertError(f"timeline.json#0: topic {bad!r} is not one of")

    def test_each_known_topic_is_accepted(self):
        for topic in TIMELINE_TOPICS:
            with self.subTest(topic=topic):
                self.files["timeline.json"][0]["topic"] = topic
                self.assertNoErrors()


# --- US6: the standards strip ---------------------------------------------------------------------------------------


class StandardsStripTest(unittest.TestCase):
    """US6: the Algorithms page shows every item of standards-timeline.json with its date, its text and its standards
    linked; planned items are marked planned; the legend says what a planned date is (D21)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.site = load_real_site()
        page = algorithms.render(cls.site)["algorithms/index.html"]
        cls.strip = section(page, '<h2 id="standards-dates">', "</figure>")
        cls.items = STRIP_ITEM.findall(cls.strip)

    def test_the_data_has_items(self):
        self.assertTrue(self.site.standards_timeline)

    def test_every_item_renders_in_date_order(self):
        expected = sorted(((item["state"], item["date"]) for item in self.site.standards_timeline), key=lambda pair: pair[1])
        self.assertEqual([(state, when) for state, when, _ in self.items], expected)

    def test_every_item_shows_its_text(self):
        by_date = {item["date"]: item for item in self.site.standards_timeline}
        for _state, when, shown in self.items:
            with self.subTest(date=when):
                plain = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", shown)))
                # The text up to its first marker reads word for word on the page.
                lead = re.split(r"\[\[|\{\{", by_date[when]["text"])[0].strip()
                if lead:
                    self.assertIn(lead, plain)
                self.assertTrue(plain.strip())

    def test_every_reference_resolves_to_its_standard_page(self):
        by_date = {item["date"]: item for item in self.site.standards_timeline}
        self.assertNotIn("ref-missing", self.strip)
        for _state, when, shown in self.items:
            for ref in by_date[when]["refs"]:
                with self.subTest(date=when, ref=ref):
                    self.assertTrue(ref.startswith("std:"))
                    standard = self.site.standards.get(ref.removeprefix("std:"))
                    self.assertIsNotNone(standard, f"{ref} is not in standards.json")
                    self.assertRegex(standard["url"], r"^https://")
                    self.assertIn(f'href="{html.escape(standard["url"])}"', shown)

    def test_planned_items_are_marked_planned_and_done_items_are_not(self):
        for state, when, shown in self.items:
            with self.subTest(date=when):
                self.assertEqual(shown.endswith('<span class="strip-state">(planned)</span>'), state == "planned")
        self.assertIn("planned", {state for state, _, _ in self.items})

    def test_the_legend_says_what_a_planned_date_is(self):
        caption = re.search(r"<figcaption>([^<]*)</figcaption>", self.strip).group(1)
        self.assertIn(STRIP_LEGEND, caption)

    def test_the_real_items_pass_the_check_at_a_fixed_day(self):
        self.assertEqual(sitedata._check_standards_timeline(self.site, today=FIXED_TODAY), [])


class StandardsTimelineCheckTest(unittest.TestCase):
    """M5, negative, at a fixed `today` (15 December 2026): a `done` item after today and a `planned` item before it are
    refused; a partial date of today's month is accepted in either state; an unknown `std:` ref is refused."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.site = load_real_site()

    def problems(self, **changes: object) -> list[str]:
        item = {"date": "2024-08-13", "text": "A milestone.", "refs": ["std:fips-203"], "state": "done", **changes}
        site = dataclasses.replace(self.site, standards_timeline=[item])
        return [problem.message for problem in sitedata._check_standards_timeline(site, today=FIXED_TODAY)]

    def test_the_base_item_is_accepted(self):
        self.assertEqual(self.problems(), [])

    def test_a_done_item_after_today_is_refused(self):
        for when in ("2026-12-16", "2027-01", "2027"):
            with self.subTest(date=when):
                self.assertTrue(any("after today" in message and "marked done" in message
                                    for message in self.problems(date=when, state="done")), self.problems(date=when))

    def test_a_planned_item_before_today_is_refused(self):
        for when in ("2026-12-14", "2026-11", "2025"):
            with self.subTest(date=when):
                self.assertTrue(any("before today" in message and "marked planned" in message
                                    for message in self.problems(date=when, state="planned")))

    def test_a_partial_date_of_todays_month_is_accepted_either_way(self):
        for state in ("done", "planned"):
            with self.subTest(state=state):
                self.assertEqual(self.problems(date="2026-12", state=state), [])
        self.assertEqual(self.problems(date="2026-12-15", state="done"), [])
        self.assertEqual(self.problems(date="2026-12-15", state="planned"), [])

    def test_an_unknown_std_ref_is_refused(self):
        for ref in ("std:fips-999", "fips-203", "TL-0001"):
            with self.subTest(ref=ref):
                self.assertTrue(any(repr(ref) in message and "is not std:<id>" in message
                                    for message in self.problems(refs=[ref])))

    def test_no_ref_and_an_unknown_state_are_refused(self):
        self.assertTrue(any("must cite at least one standard" in message for message in self.problems(refs=[])))
        self.assertTrue(any("state 'published'" in message for message in self.problems(state="published")))

    def test_the_build_reports_a_bad_item(self):
        site = dataclasses.replace(self.site, standards_timeline=[
            {"date": "2026-12", "text": "A milestone.", "refs": ["std:fips-999"], "state": "done"}])
        self.assertTrue(any(problem.where == "standards-timeline.json#0" and problem.severity == "error"
                            for problem in site.validate()))


# --- US7: filter folding --------------------------------------------------------------------------------------------


class FoldForFilterTest(unittest.TestCase):
    """US7, D14: the build folds a row's words, accents, case and punctuation forgiven, words kept apart by one space."""

    def test_the_forms_d14_gives(self):
        cases = {
            "ML-DSA": "mldsa",
            "ml dsa": "ml dsa",
            "mldsa": "mldsa",
            "ML DSA": "ml dsa",
            "SLH-DSA-128s": "slhdsa128s",
            "Sécurité": "securite",
            "Ångström Zürich": "angstrom zurich",
            "  ML   DSA  ": "ml dsa",
            "ML-DSA (FIPS 204).": "mldsa fips 204",
            "Straße": "straße",  # .lower(), not casefold, on both sides (§3 fold)
            "- · —": "",
        }
        for typed, folded in cases.items():
            with self.subTest(typed=typed):
                self.assertEqual(fold_for_filter(typed), folded)

    def test_an_accent_is_found_with_or_without_it(self):
        row = fold_for_filter("Sécurité ML-DSA wallet")
        for typed in ("securite", "Sécurité", "SECURITE", "sécu"):
            with self.subTest(typed=typed):
                self.assertTrue(found_by(typed, row))
        self.assertFalse(found_by("falcon", row))


class RowFilterMatchTest(unittest.TestCase):
    """US7: a row naming ML-DSA is found by "mldsa", "ML-DSA" and "ML DSA"; every row "mldsa" finds is also found by
    the other two spellings (inclusion, not equality: a two-word spelling matches each word on its own)."""

    PAGES = ("chains.html", "software-wallets.html")
    SPELLINGS = {"ml-dsa": ("mldsa", "ML-DSA", "ML DSA", "ml-dsa"), "slh-dsa": ("slhdsa", "SLH-DSA", "SLH DSA", "slh-dsa")}

    @classmethod
    def setUpClass(cls) -> None:
        cls.site = load_real_site()
        pages = category.render(cls.site)
        cls.rows = {page: {entry_id: html.unescape(text) for entry_id, text in ROW_FILTER_TEXT.findall(pages[page])}
                    for page in cls.PAGES}

    def rows_found(self, page: str, typed: str) -> set[str]:
        return {entry_id for entry_id, text in self.rows[page].items() if found_by(typed, text)}

    def test_every_row_carries_folded_filter_text(self):
        for page in self.PAGES:
            category_id = page.removesuffix(".html")
            with self.subTest(page=page):
                self.assertEqual(set(self.rows[page]), {entry["id"] for entry in self.site.categories[category_id]["entries"]})
                for text in self.rows[page].values():
                    self.assertEqual(text, fold_for_filter(text))

    def test_a_row_naming_the_scheme_is_found_by_every_spelling(self):
        for page in self.PAGES:
            entries = self.site.categories[page.removesuffix(".html")]["entries"]
            for scheme, spellings in self.SPELLINGS.items():
                naming = {entry["id"] for entry in entries if scheme in entry.get("schemes", [])}
                for typed in spellings:
                    with self.subTest(page=page, typed=typed):
                        self.assertLessEqual(naming, self.rows_found(page, typed))
        chains_naming = [entry for entry in self.site.categories["chains"]["entries"] if "ml-dsa" in entry.get("schemes", [])]
        self.assertTrue(chains_naming, "no chain row names ML-DSA: the match is not exercised")

    def test_rows_found_by_the_compact_spelling_are_found_by_the_others(self):
        for page in self.PAGES:
            for spellings in self.SPELLINGS.values():
                compact = self.rows_found(page, spellings[0])
                for typed in spellings[1:]:
                    with self.subTest(page=page, typed=typed):
                        self.assertLessEqual(compact, self.rows_found(page, typed))
        self.assertTrue(self.rows_found("chains.html", "mldsa"))


class SiteJsFoldTest(unittest.TestCase):
    """US7, D14: static/site.js folds the typed words with the same steps as `fold_for_filter`, in the same order (NFKD,
    combining marks dropped, lower case, non-letters dropped), and matches each word inside the row's compact text. The
    browser behaviour itself is the validator's (Playwright)."""

    @classmethod
    def setUpClass(cls) -> None:
        script = (ROOT / "static" / "site.js").read_text(encoding="utf-8")
        cls.script = script
        cls.fold = section(script, "function foldForFilter(text)", "\n  }")

    def test_the_fold_applies_the_four_steps_in_order(self):
        steps = ['.normalize("NFKD")', '.replace(/\\p{M}/gu, "")', ".toLowerCase()", '.replace(/[^\\p{L}\\p{N}\\s]/gu, "")']
        positions = []
        for step in steps:
            with self.subTest(step=step):
                self.assertIn(step, self.fold)
            positions.append(self.fold.find(step))
        self.assertEqual(positions, sorted(positions))
        self.assertNotIn("toLocaleLowerCase", self.fold)

    def test_typed_words_are_folded_then_split(self):
        self.assertIn("foldForFilter(input.value).split(/\\s+/)", self.script)

    def test_a_row_matches_when_every_word_is_in_its_compact_text(self):
        compact = section(self.script, "function compactFilterText(row)", "\n  }")
        self.assertIn('getAttribute("data-filter-text")', compact)
        self.assertIn('.replace(/\\s+/g, "")', compact)
        self.assertIn("view.words.every(function (word) { return filterText.indexOf(word) !== -1; })", self.script)


if __name__ == "__main__":
    unittest.main()
