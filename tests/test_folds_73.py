"""US11 of plan #73, Find old events and references: the Timeline folds the years before the current one and the
References page folds each reference-file section (#D27); a link to an event or a reference opens its fold, and
without the script the content is still in the page and the site's Search still finds it (plan §6).

"Opens its fold" is `openFoldsAroundTheTarget` in `static/site.js`: it walks up from the target and opens every
closed `<details>` above it. The suite runs no DOM, so that walk is **modelled in Python** over the rendered page —
`folds_around` below does what the script does — and the two are tied together by one test that reads the script.
What is asserted is that for every anchor the site publishes there is a fold chain for the script to open, and that
the content is in the page with every fold closed.

The build day is passed in, never read from the clock: which periods are folded depends on it.
"""

from __future__ import annotations

import html
import re
import unittest
from datetime import date
from functools import cache
from pathlib import Path

from pqsite import sitedata
from pqsite.render import references, search, timeline

from pqsite.render.timeline import PERIODS, event_anchor, period_of

ROOT = Path(__file__).resolve().parents[1]
SITE_SCRIPT = ROOT / "static" / "site.js"
BUILD_DAY = date(2026, 12, 17)
A_LATER_YEAR = date(2028, 1, 1)  # a build day past every period, to show the fold follows the day and not the data

DETAILS_OPEN = re.compile(r"<details\b[^>]*>")
DETAILS_CLOSE = re.compile(r"</details>")
DETAILS_CLASS = re.compile(r'class="([^"]*)"')
PERIOD_FOLD = re.compile(
    r'<details class="timeline-period">\s*<summary><h2 id="([^"]+)">(.*?)</h2>\s*'
    r'<span class="muted">(\d+) events?</span></summary>', re.S)
OPEN_PERIOD = re.compile(r'(?<!<summary>)<h2 id="(p-[^"]+)">')
# The `<h2>` inside the summary carries an id the "On this page" fold writes (#D82), so the pattern allows one.
REF_SECTION = re.compile(
    r'<details class="references ref-section" id="section-([^"]+)">\s*<summary><h2[^>]*>(.*?)</h2></summary>', re.S)
SECTIONS_BAR = re.compile(r'<nav class="sections" aria-label="Sections">(.*?)</nav>', re.S)
LINK = re.compile(r'<a href="([^"]*)"[^>]*>(.*?)</a>', re.S)
ANY_ID = re.compile(r'\bid="([^"]+)"')
TAGS = re.compile(r"<[^>]+>")


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def words_of(fragment: str) -> str:
    return " ".join(html.unescape(TAGS.sub(" ", fragment)).split())


@cache
def fold_spans(page_html: str) -> list[tuple[int, int, str, bool]]:
    """Every `<details>` of a page as (start, end, its class, whether it is open), nesting counted.

    Cached: the References page is asked about once per reference, and parsing it each time took half a minute."""
    spans = []
    stack: list[tuple[int, str, bool]] = []
    for found in re.finditer(r"<details\b[^>]*>|</details>", page_html):
        if found.group(0) == "</details>":
            start, css, is_open = stack.pop()
            spans.append((start, found.end(), css, is_open))
            continue
        tag = found.group(0)
        css = DETAILS_CLASS.search(tag).group(1) if DETAILS_CLASS.search(tag) else ""
        stack.append((found.start(), css, bool(re.search(r"\bopen\b", tag[len("<details"):]))))
    if stack:
        raise AssertionError(f"{len(stack)} <details> left unclosed")
    return spans


@cache
def anchor_positions(page_html: str) -> dict[str, int]:
    """Where each `id` of a page is written, read in one pass: the References page carries hundreds of them."""
    return {found.group(1): found.start() for found in ANY_ID.finditer(page_html)}


def folds_around(page_html: str, anchor: str) -> list[str]:
    """What `openFoldsAroundTheTarget` would open for `#anchor`: the classes of the closed `<details>` holding it,
    innermost first. The script's walk starts at the target itself, so an anchor that *is* a closed `<details>`
    counts as one of them. Empty when the anchor is in no fold; `None` for an anchor the page does not have."""
    at = anchor_positions(page_html).get(anchor)
    if at is None:
        return None
    holding = [(start, css) for start, end, css, is_open in fold_spans(page_html)
               if start < at < end and not is_open]
    return [css for _, css in sorted(holding, reverse=True)]


class FoldedPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.timeline = timeline.render(cls.site, today=BUILD_DAY)["timeline.html"]
        cls.references = references.render(cls.site)["references.html"]
        cls.search = search.render(cls.site)["search.html"]

    def events_of_period(self, anchor: str) -> list[dict]:
        return [event for event in self.site.timeline if period_of(str(event.get("date", ""))) == anchor]


class TimelineFoldsTest(FoldedPages):
    """#D27: a period wholly before the build day's year folds closed, with its event count on the summary; a period
    reaching into the current year stays open, because that is what a reader came for."""

    def folded_periods(self, page_html: str) -> dict[str, int]:
        return {anchor: int(count) for anchor, _, count in PERIOD_FOLD.findall(page_html)}

    def test_a_period_folds_exactly_when_it_holds_no_date_of_the_current_year_or_later(self):
        """Stated from the events, not from the `PERIODS` constant: what a reader sees folded is a period whose
        newest event is older than the year they are reading in."""
        folded = self.folded_periods(self.timeline)
        for anchor, _heading, _start, _after in PERIODS:
            events = self.events_of_period(anchor)
            if not events:
                continue
            newest = max(str(event.get("date", "")) for event in events)
            with self.subTest(period=anchor, newest=newest):
                reaches_this_year = newest[:4] >= f"{BUILD_DAY.year:04d}"
                self.assertEqual(anchor not in folded, reaches_this_year)

    def test_the_folded_periods_are_the_older_ones_and_the_open_ones_the_recent(self):
        folded = self.folded_periods(self.timeline)
        open_periods = OPEN_PERIOD.findall(self.timeline)
        self.assertTrue(folded, "no period is folded; D27's fold is doing nothing")
        self.assertTrue(open_periods, "every period is folded; a reader lands on no events at all")
        self.assertEqual(set(folded) & set(open_periods), set(), "a period is both folded and open")

    def test_the_fold_follows_the_build_day(self):
        """Asked for a later year, the periods that were open fold too: the fold is computed, not written."""
        later = timeline.render(self.site, today=A_LATER_YEAR)["timeline.html"]
        self.assertEqual(OPEN_PERIOD.findall(later), [], "a period still reads as current in 2028")
        self.assertEqual(set(self.folded_periods(later)), {anchor for anchor, _, _, _ in PERIODS
                                                          if self.events_of_period(anchor)})

    def test_each_folded_period_says_how_many_events_it_holds(self):
        """A closed fold has to say what is behind it, or a reader has no reason to open it."""
        for anchor, count in self.folded_periods(self.timeline).items():
            with self.subTest(period=anchor):
                self.assertEqual(count, len(self.events_of_period(anchor)))
                self.assertGreater(count, 0)

    def test_the_period_nav_link_opens_the_period_it_names(self):
        """The period nav links `#p-…`, and that anchor stays on the heading inside the fold's own summary: the
        script opens that fold, so following the link shows the period's events and not a closed summary."""
        folded = self.folded_periods(self.timeline)
        linked = re.findall(r'<nav class="timeline-periods"[^>]*><p>(.*?)</p>', self.timeline, re.S)
        self.assertEqual(len(linked), 1, "the period nav is missing")
        for href, heading in LINK.findall(linked[0]):
            anchor = href.removeprefix("#")
            with self.subTest(period=anchor):
                self.assertTrue(words_of(heading))
                self.assertEqual(folds_around(self.timeline, anchor), ["timeline-period"] if anchor in folded else [])

    def test_a_link_to_an_event_inside_a_folded_period_has_a_fold_to_open(self):
        for anchor in self.folded_periods(self.timeline):
            for event in self.events_of_period(anchor):
                group = event_anchor(str(event.get("date", "")))
                with self.subTest(group=group):
                    self.assertEqual(folds_around(self.timeline, group), ["timeline-period"])

    def test_every_event_of_the_data_is_in_the_page_with_the_folds_closed(self):
        """Plan §6: the content stays in the page. Nothing is `hidden`, so the markup a crawler reads is whole."""
        for event in self.site.timeline:
            group = event_anchor(str(event.get("date", "")))
            with self.subTest(group=group):
                self.assertIsNotNone(folds_around(self.timeline, group), f"{group} is not an anchor on the page")
        for _, _, css, _ in fold_spans(self.timeline):
            self.assertNotIn("hidden", css)

    def test_a_folded_events_words_are_still_on_the_page_and_in_the_search(self):
        """Folding hides nothing from the site's own Search, which is built from the data, not from the page."""
        folded = self.folded_periods(self.timeline)
        self.assertTrue(folded)
        events = [event for anchor in folded for event in self.events_of_period(anchor)]
        self.assertTrue(events)
        listed = set()
        for block in re.findall(r'<ol class="timeline">(.*?)</ol>', self.timeline, re.S):
            listed |= {words_of(found) for found in re.findall(r"<strong>(.*?)</strong>", block, re.S)}
        for event in events:
            who = words_of(str(event.get("who", "")))
            with self.subTest(who=who):
                self.assertIn(who, listed, "a folded event is not written into the page")

    def test_the_search_page_holds_one_item_per_timeline_event_folded_or_not(self):
        """The Search page is built from the data, not from the rendered Timeline, so a fold cannot hide an event
        from it. The count is what says so: every event has its item, whichever period it fell in."""
        items = re.findall(r'<li[^>]*data-search-type="Timeline"[^>]*>', self.search)
        self.assertEqual(len(items), len(self.site.timeline))


class ReferenceSectionFoldsTest(FoldedPages):
    """#D27: each reference file is a fold of its own, titled and counted; the "Sections:" bar still reaches it and
    a link to one source lands on its entry inside."""

    def sections(self) -> list[tuple[str, str]]:
        return REF_SECTION.findall(self.references)

    def test_every_reference_file_is_one_titled_fold(self):
        sections = self.sections()
        self.assertTrue(sections, "the References page has no folded section")
        self.assertEqual(len(sections), len({file_name for file_name, _ in sections}), "a file has two folds")
        for file_name, title in sections:
            with self.subTest(section=file_name):
                self.assertTrue(words_of(title), "a fold with no title says nothing about what is in it")

    def test_the_sections_bar_links_every_fold_and_only_folds_that_exist(self):
        bar = SECTIONS_BAR.search(self.references)
        self.assertIsNotNone(bar, "the References page has no Sections bar")
        linked = [href.removeprefix("#section-") for href, _ in LINK.findall(bar.group(1))]
        self.assertEqual(linked, [file_name for file_name, _ in self.sections()])

    def test_a_section_link_opens_the_section_it_names(self):
        """`section-<file>` is the `<details>` itself. The script's walk starts at the target, so following the link
        opens that fold — which is what the page's intro promises a reader."""
        for file_name, _ in self.sections():
            with self.subTest(section=file_name):
                self.assertEqual(folds_around(self.references, f"section-{file_name}"), ["references ref-section"])

    def test_every_reference_keeps_its_own_anchor_inside_its_fold(self):
        """A URL a reader was given, `references.html#ref-<id>`, has to reach the entry and not only the section."""
        checked = 0
        for ref_id in self.site.refs:
            with self.subTest(ref=ref_id):
                around = folds_around(self.references, f"ref-{ref_id}")
                self.assertIsNotNone(around, f"ref-{ref_id} is not an anchor on the References page")
                self.assertEqual(around, ["references ref-section"])
                checked += 1
        self.assertGreater(checked, 100, "the references were not found; this test would pass on an empty page")

    def test_every_reference_of_the_data_is_listed_with_the_folds_closed(self):
        for ref_id, ref in self.site.refs.items():
            with self.subTest(ref=ref_id):
                self.assertIn(f'id="ref-{ref_id}"', self.references)
                if ref.get("url"):
                    self.assertIn(html.escape(ref["url"], quote=True), self.references)

    def test_the_page_tells_the_reader_the_sections_open_on_demand(self):
        """A reader who lands on a page of closed folds needs to be told that is what it is."""
        self.assertIn("Each section opens on its own.", words_of(self.references))
        self.assertIn("A link to one source opens the section that holds it.", words_of(self.references))


class ScriptOpensTheFoldTest(FoldedPages):
    """#D27, the script half: `openFoldsAroundTheTarget` opens every closed `<details>` above the URL's target and
    scrolls to it. Read from `static/site.js`; `folds_around` in this file models the same walk, and this test is
    what keeps the model and the script in step."""

    def script_body(self) -> str:
        source = SITE_SCRIPT.read_text(encoding="utf-8")
        start = source.index("function openFoldsAroundTheTarget()")
        return source[start: source.index("\n  }\n", start)]

    def test_the_script_walks_up_to_every_closed_fold_and_opens_it(self):
        body = self.script_body()
        self.assertIn("parentElement", body, "the script no longer walks up from the target")
        self.assertIn('node.tagName === "DETAILS"', body)
        self.assertIn("!node.open", body, "an already-open fold must be left alone")
        self.assertIn("fold.open = true", body)
        self.assertIn("scrollIntoView", body, "the fold opens but the reader is not taken to the target")

    def test_the_script_is_called_on_every_page_load(self):
        source = SITE_SCRIPT.read_text(encoding="utf-8")
        self.assertIn("openFoldsAroundTheTarget();", source)

    def test_a_hash_that_is_not_a_target_changes_nothing(self):
        """A hash from elsewhere, or one that is not valid percent-encoding, must not throw and stop the rest of
        the script: the filters and the search are set up in the same file."""
        body = self.script_body()
        self.assertIn("decodeURIComponent", body)
        self.assertIn("catch", body)
        self.assertIn("if (!target) { return; }", body)

    def test_the_page_the_script_is_absent_from_still_shows_every_fold(self):
        """Without the script a reader lands on the fold's summary; the fold is a native `<details>`, so they open
        it themselves. Nothing in either page needs the script to be readable."""
        for name, page_html in (("timeline.html", self.timeline), ("references.html", self.references)):
            with self.subTest(page=name):
                for _, _, css, _ in fold_spans(page_html):
                    self.assertNotIn("hidden", css)
                self.assertNotIn("<summary hidden", page_html)
                self.assertNotIn(' style="display', page_html)


if __name__ == "__main__":
    unittest.main()
