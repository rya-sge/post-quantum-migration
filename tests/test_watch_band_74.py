""""Within 30 days": the few imminent blockchain dates highlighted above the list (log D236).

The maintainer's rule is "within 30 days and top 5 blockchains", so three claims are held apart here:

- **the rule picks the right dates**: on made-up items, where the window, the page and the cap can each be crossed
  on purpose; and on the real data, where the band is compared with the rule applied again to
  `timeline.dates_to_watch`'s own list, so the band can never hold a date the list does not.
- **a period is never dressed up as a day** (the brief's hard point): a source that set only a month, a quarter or a
  year counts to the end of its period, its card says so, and its countdown cannot read like a day's.
- **the countdown stays true after the build day passes** (log D222): no card says "today", "tomorrow" or "this
  month", and the band is drawn after the sentence that names the day it counts from.

The build day is passed in, never read from the clock: a band of imminent dates is otherwise a different band
tomorrow.

Rendered geometry is deliberately not asserted from the CSS here. A declaration is not a measurement; the columns
and the card widths were measured in three browser engines at 390, 768, 1280 and 1440 px. What the stylesheet can
honestly be held to is that no rule singles out one card, which is what keeps urgency out of colour (D92, D227).
"""

from __future__ import annotations

import dataclasses
import html
import re
import unittest
from datetime import date, timedelta
from pathlib import Path

from pqsite import sitedata
from pqsite.render import timeline
from pqsite.render.base import PageContext
from pqsite.render.timeline import (
    BAND_ID,
    BAND_MOST,
    BAND_PAGES,
    BAND_TITLE,
    BAND_WIDER_MONTHS,
    BAND_WIDER_TITLE,
    BAND_WITHIN_DAYS,
    DATES_TO_WATCH_ID,
    DateToWatch,
    band_countdown,
    band_precision,
    dates_to_watch,
    band_window,
    dates_to_watch_band,
    months_ahead,
)

ROOT = Path(__file__).resolve().parents[1]
STYLE = ROOT / "static" / "style.css"
# The day the band was built, passed in rather than read from the clock. No row is named here on purpose: which
# dates fall inside the window is the data's business, and a row added or re-dated must not touch this file.
BUILD_DAY = date(2026, 12, 18)

BAND_LIST = re.compile(r'<ol class="watch-band">(.*?)</ol>', re.S)
# Any `<li`, attributes or not: a card that grew a class of its own must reach the check that forbids one, rather
# than disappearing from the count and failing somewhere else.
CARD = re.compile(r"<li\b[^>]*>(.*?)</li>", re.S)
COUNTDOWN = re.compile(r'<p class="watch-countdown">(.*?)</p>', re.S)
CARD_LINK = re.compile(r'<p class="watch-who"><a href="([^"]*)"[^>]*>(.*?)</a>', re.S)
PRECISION = re.compile(r'<p class="watch-precision">(.*?)</p>', re.S)
SECTION = re.compile(rf'<section id="{DATES_TO_WATCH_ID}">(.*?)</section>', re.S)
SELECTOR = re.compile(r"(?:^|\})\s*([^{}@/]+?)\s*\{", re.S)
TAGS = re.compile(r"<[^>]+>")

# Words that state a distance from the reader's own today rather than from the build day, and so stop being true the
# day after the build (log D222).
STALE_WORDS = ("today", "tomorrow", "this month", "next month", "this week", "next week", "yesterday")


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def words_of(fragment: str) -> str:
    return " ".join(html.unescape(TAGS.sub(" ", fragment)).split())


def made_up(days_ahead: int, *, page: str = "chains.html", to_the_day: bool = True, who: str = "A chain") -> DateToWatch:
    """One date whose period ends `days_ahead` days after the build day, on `page`.

    `to_the_day` says whether the source set the day itself or only the period that ends then, which is what the
    card's countdown and its precision line must tell apart.
    """
    ends = (BUILD_DAY + timedelta(days=days_ahead)).isoformat()
    return DateToWatch(
        period_end=ends,
        who=who,
        where="Blockchains",
        page=page,
        anchor="row-made-up",
        text=f"{ends}: something a source announced",
        date=ends if to_the_day else ends[:7],
    )


class BandRule(unittest.TestCase):
    """The selection, on items built for the purpose: each way of not qualifying is crossed on its own."""

    def test_the_rule_is_the_one_the_maintainer_gave(self):
        """"Within 30 days and top 5 blockchains": the two numbers, pinned, so neither drifts unrecorded."""
        self.assertEqual((BAND_WITHIN_DAYS, BAND_MOST), (30, 5))

    def test_the_window_is_thirty_days_and_its_last_day_is_inside_it(self):
        band = dates_to_watch_band([made_up(0), made_up(BAND_WITHIN_DAYS), made_up(BAND_WITHIN_DAYS + 1)], BUILD_DAY)
        self.assertEqual([item.period_end for item in band],
                         [BUILD_DAY.isoformat(), (BUILD_DAY + timedelta(days=BAND_WITHIN_DAYS)).isoformat()])

    def test_only_a_blockchain_page_enters_the_band(self):
        """A rollup proof system and a standards deadline are imminent dates too, and stay in the list below."""
        self.assertEqual(BAND_PAGES, ("chains.html", "node-upgrades.html"))
        near = [made_up(2, page=page) for page in ("chains.html", "rollup-proofs.html", "node-upgrades.html",
                                                   "bitcoin-layers.html", "algorithms/index.html")]
        self.assertEqual([item.page for item in dates_to_watch_band(near, BUILD_DAY)],
                         ["chains.html", "node-upgrades.html"])

    def test_at_most_five_are_kept_and_they_are_the_soonest(self):
        many = [made_up(day, who=f"Chain {day}") for day in range(1, 8)]
        band = dates_to_watch_band(many, BUILD_DAY)
        self.assertEqual(len(band), BAND_MOST)
        self.assertEqual([item.who for item in band], [f"Chain {day}" for day in range(1, BAND_MOST + 1)])

    def test_nothing_qualifying_gives_an_empty_band(self):
        """Neither a blockchain date past the wider window nor a near date of another kind puts anything in the band.

        400 days, not 90: since the maintainer's 2026-12-22 rule a 90-day blockchain date falls inside the wider
        window and does qualify, which `test_the_window_widens_to_three_months_when_thirty_days_is_empty` covers.
        """
        self.assertEqual(dates_to_watch_band([made_up(400), made_up(1, page="rollup-proofs.html")], BUILD_DAY), [])
        self.assertEqual(dates_to_watch_band([], BUILD_DAY), [])

    def test_the_window_widens_to_three_months_when_thirty_days_is_empty(self):
        """The maintainer's rule of 2026-12-22: "30 days if nothing => add 3 months"."""
        self.assertEqual(BAND_WIDER_MONTHS, 3)
        far = made_up(60)
        self.assertEqual(dates_to_watch_band([far], BUILD_DAY), [far],
                         "a 60-day date is outside 30 days and inside 3 months, so the band must widen to hold it")
        last_day, title, window = band_window([far], BUILD_DAY)
        self.assertEqual((last_day, title, window),
                         (months_ahead(BUILD_DAY, BAND_WIDER_MONTHS).isoformat(), BAND_WIDER_TITLE, "within 3 months"))

    def test_a_date_inside_thirty_days_keeps_the_narrow_window(self):
        """The wider window is the fallback, never the default: one near date holds the band at 30 days."""
        near, far = made_up(2), made_up(60)
        self.assertEqual(dates_to_watch_band([near, far], BUILD_DAY), [near],
                         "the 60-day date must stay out while a 30-day one qualifies")
        self.assertEqual(band_window([near, far], BUILD_DAY)[1], BAND_TITLE)

    def test_months_ahead_clamps_to_the_shorter_month(self):
        """30 November plus three months is 28 February, not an invalid 30 February."""
        self.assertEqual(months_ahead(date(2026, 11, 30), 3), date(2027, 2, 28))
        self.assertEqual(months_ahead(date(2026, 12, 31), 3), date(2027, 3, 31))
        self.assertEqual(months_ahead(date(2026, 12, 22), 3), date(2027, 3, 22))

    def test_the_band_chooses_from_the_list_and_invents_nothing(self):
        """On the real data: every card is one of the list's own items, and the rule holds for each."""
        items = dates_to_watch(load_site(), BUILD_DAY)
        band = dates_to_watch_band(items, BUILD_DAY)
        self.assertTrue(band, "no date qualified on the build day: every check below would pass on nothing")
        last_day = (BUILD_DAY + timedelta(days=BAND_WITHIN_DAYS)).isoformat()
        for item in band:
            with self.subTest(who=item.who):
                self.assertIn(item, items)
                self.assertIn(item.page, BAND_PAGES)
                self.assertLessEqual(item.period_end, last_day)
                self.assertGreaterEqual(item.period_end, BUILD_DAY.isoformat())

    def test_the_band_is_soonest_first(self):
        """Stated on its own, not against the band's own order, which a reversal would carry along with it."""
        band = dates_to_watch_band(dates_to_watch(load_site(), BUILD_DAY), BUILD_DAY)
        self.assertEqual([item.period_end for item in band], sorted(item.period_end for item in band))
        self.assertEqual([item.period_end for item in dates_to_watch_band([made_up(5), made_up(1)], BUILD_DAY)],
                         sorted(item.period_end for item in dates_to_watch_band([made_up(5), made_up(1)], BUILD_DAY)))

    def test_the_band_is_the_rule_applied_to_the_whole_list(self):
        """The rule written out again here, so an implementation that quietly dropped or added one shows up."""
        items = dates_to_watch(load_site(), BUILD_DAY)
        last_day = (BUILD_DAY + timedelta(days=BAND_WITHIN_DAYS)).isoformat()
        expected = [item for item in items if item.page in BAND_PAGES and item.period_end <= last_day][:BAND_MOST]
        self.assertEqual(dates_to_watch_band(items, BUILD_DAY), expected)


class Countdown(unittest.TestCase):
    """How far off a date is: to the day when a day was set, to the end of the period when one was not."""

    def test_a_day_the_source_set_counts_to_that_day(self):
        self.assertEqual(band_countdown(made_up(1), BUILD_DAY), "In 1 day")
        self.assertEqual(band_countdown(made_up(3), BUILD_DAY), "In 3 days")
        self.assertEqual(band_countdown(made_up(30), BUILD_DAY), "In 30 days")
        self.assertEqual(band_countdown(made_up(0), BUILD_DAY), "On the build day")

    def test_a_period_counts_to_its_end_and_never_reads_as_a_day(self):
        """"Within 13 days" says the month ends then; "In 13 days" would claim a day the source never set."""
        self.assertEqual(band_countdown(made_up(13, to_the_day=False), BUILD_DAY), "Within 13 days")
        self.assertEqual(band_countdown(made_up(0, to_the_day=False), BUILD_DAY), "By the end of the build day")
        for days in range(0, BAND_WITHIN_DAYS + 1):
            with self.subTest(days=days):
                self.assertNotRegex(band_countdown(made_up(days, to_the_day=False), BUILD_DAY), r"^In \d")

    def test_no_countdown_leans_on_the_reader_s_own_today(self):
        """Log D222: the page is static, so a word that counts from the reader's today goes stale by itself."""
        made = [made_up(days, to_the_day=precise)
                for days in range(0, BAND_WITHIN_DAYS + 1) for precise in (True, False)]
        real = dates_to_watch_band(dates_to_watch(load_site(), BUILD_DAY), BUILD_DAY)
        for item in made + real:
            phrase = band_countdown(item, BUILD_DAY).lower()
            with self.subTest(phrase=phrase):
                for word in STALE_WORDS:
                    self.assertNotIn(word, phrase)


class Precision(unittest.TestCase):
    """What the source actually set, said on the card itself."""

    def test_a_day_is_named_as_the_day_it_is(self):
        line = band_precision(made_up(1))
        self.assertIn("A day the source has set", line)
        self.assertIn(f'<time datetime="{(BUILD_DAY + timedelta(days=1)).isoformat()}">', line)

    def test_a_period_says_no_day_is_set_and_names_only_its_end(self):
        line = band_precision(made_up(13, to_the_day=False))
        self.assertNotIn("A day the source has set", line)
        self.assertIn("No day is set", line)
        self.assertIn(f'<time datetime="{(BUILD_DAY + timedelta(days=13)).isoformat()}">', line)

    def test_every_card_today_states_what_its_source_set(self):
        for item in dates_to_watch_band(dates_to_watch(load_site(), BUILD_DAY), BUILD_DAY):
            with self.subTest(who=item.who, date=item.date):
                line = band_precision(item)
                if item.to_the_day:
                    self.assertIn("A day the source has set", line)
                else:
                    self.assertIn("No day is set", line)

    def test_a_day_the_source_set_is_its_own_period_end(self):
        """What lets the card's precision line carry the ordering date for every card alike (see OnThePage)."""
        for item in dates_to_watch(load_site(), BUILD_DAY):
            if item.to_the_day:
                with self.subTest(who=item.who):
                    self.assertEqual(item.date, item.period_end)

    def test_the_source_s_own_date_reaches_the_item(self):
        """`date` is what tells a day from a period, so no builder may leave it empty."""
        for item in dates_to_watch(load_site(), BUILD_DAY):
            with self.subTest(who=item.who, where=item.where):
                self.assertRegex(item.date, r"^\d{4}(-\d{2}){0,2}$")
                self.assertEqual(item.period_end[:4], item.date[:4])


class OnThePage(unittest.TestCase):
    """The band as the Timeline page carries it."""

    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.page = timeline.render(cls.site, today=BUILD_DAY)["timeline.html"]
        cls.items = dates_to_watch(cls.site, BUILD_DAY)
        cls.band = dates_to_watch_band(cls.items, BUILD_DAY)
        section = SECTION.search(cls.page)
        assert section, f'the page has no <section id="{DATES_TO_WATCH_ID}">'
        cls.section = section.group(1)
        # Say which of the two happened. Without this a band that stopped being drawn, and a band drawn under
        # another class, both arrive as an AttributeError inside setUpClass, with every test below unrun.
        assert cls.band, (f"no blockchain date fell within {BAND_WITHIN_DAYS} days of {BUILD_DAY}: the data moved "
                          "under this build day, so pick one that has imminent dates rather than loosening a check")
        drawn = BAND_LIST.search(cls.section)
        assert drawn, 'the band has items but no <ol class="watch-band"> was drawn'
        cls.cards = CARD.findall(drawn.group(1))

    def test_the_band_is_drawn_once_inside_the_dates_to_watch_section(self):
        self.assertEqual(self.page.count('<ol class="watch-band">'), 1)
        self.assertIn(f'<h3 id="{BAND_ID}">{BAND_TITLE}</h3>', self.section)
        self.assertEqual(self.page.count(f'id="{BAND_ID}"'), 1)

    def test_the_band_comes_after_the_sentence_that_names_the_build_day(self):
        """Log D222: a countdown is only honest once the page has said which day it counts from."""
        named = self.section.find("when the page was built")
        self.assertNotEqual(named, -1)
        self.assertLess(named, self.section.find(f'id="{BAND_ID}"'))
        self.assertIn("18 December 2026", self.section[:named])

    def test_one_card_per_date_in_the_band_s_own_order(self):
        self.assertEqual(len(self.cards), len(self.band))
        self.assertEqual([words_of(COUNTDOWN.search(card).group(1)) for card in self.cards],
                         [band_countdown(item, BUILD_DAY) for item in self.band])

    def test_the_cards_are_soonest_first_on_the_page_itself(self):
        """Read off the page, not from the band: every card's precision line names the end of its own period, and
        those ascend. An order reversed inside the band would agree with itself and show up only here."""
        ends = [re.search(r'<time datetime="([^"]+)"', PRECISION.search(card).group(1)).group(1)
                for card in self.cards]
        self.assertEqual(len(ends), len(self.band))
        self.assertEqual(ends, sorted(ends))

    def test_each_card_links_the_row_that_gives_its_date_in_full(self):
        found = [CARD_LINK.search(card).groups() for card in self.cards]
        self.assertEqual([(href, words_of(name)) for href, name in found],
                         [(f"{item.page}#{item.anchor}", item.who) for item in self.band])

    def test_each_card_carries_how_soon_who_what_and_what_was_set(self):
        for card, item in zip(self.cards, self.band):
            with self.subTest(who=item.who):
                self.assertRegex(card, r'<p class="watch-what">')
                self.assertIn(words_of(band_precision(item)), words_of(PRECISION.search(card).group(1)))
                self.assertIn(words_of(item.text).split(" [[")[0][:40], words_of(card))

    def test_a_card_names_where_the_date_belongs_only_when_that_adds_something(self):
        """The band's paragraph already says every card is a blockchain date, so no card repeats "Blockchains". A
        node upgrade keeps its own label, which says the link goes to the releases page and not to the row."""
        for card in self.cards:
            self.assertNotIn("· Blockchains", words_of(card))
        upgrade = dataclasses.replace(made_up(2), page="node-upgrades.html", where="Node upgrades")
        drawn = timeline.dates_to_watch_band_block([upgrade], self.site, PageContext("timeline.html"), BUILD_DAY)
        self.assertIn("· Node upgrades", words_of(drawn))

    def test_the_cards_are_told_apart_by_their_words_and_not_by_a_class(self):
        """Nothing distinguishes one card's markup from another's, so urgency cannot be carried by a colour."""
        for card in self.cards:
            self.assertNotRegex(card, r"<p class=\"watch-countdown [^\"]")
        self.assertNotRegex(BAND_LIST.search(self.section).group(1), r"<li[ >]*class=")
        self.assertEqual(BAND_LIST.search(self.section).group(1).count("<li>"), len(self.band))

    def test_every_card_is_also_in_the_list_below_it(self):
        """The band highlights; it does not replace. Each date stays in its year group further down."""
        below = self.section[self.section.find("</ol>"):]
        for item in self.band:
            with self.subTest(who=item.who):
                self.assertIn(f'<a href="{item.page}#{item.anchor}">{item.who}</a>', below)

    def test_no_band_is_drawn_when_no_blockchain_date_qualifies(self):
        """The fallback: nothing is shown rather than a near-empty highlight or dates that are not imminent."""
        without = dataclasses.replace(
            self.site,
            categories={key: ({**value, "entries": []} if key == "chains" else value)
                        for key, value in self.site.categories.items()},
            node_upgrades={},
        )
        page = timeline.render(without, today=BUILD_DAY)["timeline.html"]
        self.assertNotIn('<ol class="watch-band">', page)
        self.assertNotIn(f'id="{BAND_ID}"', page)
        self.assertIn('<ul class="dates-to-watch">', page)


class Stylesheet(unittest.TestCase):
    """What the stylesheet can be held to: the cards are drawn alike, so no colour grades them."""

    @classmethod
    def setUpClass(cls):
        cls.css = STYLE.read_text(encoding="utf-8")

    def test_the_band_is_styled(self):
        self.assertIn(".watch-band {", self.css)
        self.assertIn(".watch-band > li {", self.css)

    def test_no_rule_singles_out_one_card_of_the_band(self):
        singling_out = re.compile(r":nth-child|:nth-of-type|:first-child|:last-child|\[data-")
        for selector in SELECTOR.findall(self.css):
            if ".watch-" not in selector:
                continue
            with self.subTest(selector=selector.strip()):
                self.assertNotRegex(selector, singling_out)


if __name__ == "__main__":
    unittest.main()
