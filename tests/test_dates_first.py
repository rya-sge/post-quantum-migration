"""Milestones start with their date (plan pq-readability-hw-staking#D9, log D153), on every category page.

A milestone with a `date` starts with it, in the text's own words: a time phrase already in the text ("Q1 2027",
"Early 2027", "The week after 11 Dec 2026") moves to the front; otherwise the `date` is written as "2027",
"Apr 2027" or "12 Dec 2026". When the leading phrase has no four-digit year in its first 30 characters, the year of
`date` alone goes in front with a colon ("2026: within two weeks of 5 Dec …"). D9's own test: the first 30
characters of a dated milestone's text hold a four-digit year. The checks below add that this year is the `date`'s,
and that a calendar date written in front agrees with `date` and is never more precise than it.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from pqsite import sitedata

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

# D9: the window in which the year must stand.
FRONT_CHARACTERS = 30
YEAR = re.compile(r"\b(?:19|20)\d{2}\b")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
# A calendar date at the very start: "12 Dec 2026", "Apr 2027" or "April 2027", "2027". A time phrase such as
# "Q1 2027" or "Early 2027" is not a calendar date and is checked by its year only.
CALENDAR_FRONT = re.compile(
    r"^(?:(?P<day>\d{1,2}) )?(?P<month>" + "|".join(MONTHS) + r")[a-z]* (?P<year>\d{4})\b"
    r"|^(?P<year_only>\d{4})\b"
)
# D9's year prefix: "2026: within two weeks of 5 Dec". The year alone, then a colon.
YEAR_PREFIX = re.compile(r"^(?P<year>\d{4}): ")


def dated_milestones(site: sitedata.Site):
    """(category id, entry id, milestone) for every milestone that has a `date`, on every category."""
    for category_id, category in sorted(site.categories.items()):
        for entry in category.get("entries", []):
            milestone = entry.get("milestone") or {}
            if milestone.get("date"):
                yield category_id, entry["id"], milestone


def date_parts(iso_date: str) -> tuple[str, str | None, str | None]:
    """`YYYY`, `YYYY-MM` or `YYYY-MM-DD` as (year, month abbreviation or None, day without a leading zero or None)."""
    year, *rest = iso_date.split("-")
    month = MONTHS[int(rest[0]) - 1] if rest else None
    day = str(int(rest[1])) if len(rest) > 1 else None
    return year, month, day


class DatesFirstTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = sitedata.load(DATA_DIR, ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        cls.milestones = list(dated_milestones(cls.site))

    def test_every_category_file_is_read(self):
        """The rule runs on every category page, so none may be missing from the loaded site."""
        on_disk = {path.stem for path in (DATA_DIR / "categories").glob("*.json")}
        self.assertEqual(set(self.site.categories), on_disk)
        self.assertTrue(self.milestones, "no dated milestone found: the checks below would pass on nothing")

    def test_the_first_30_characters_hold_the_year_of_date(self):
        """D9's test, and the year found is the `date`'s own (the phrase moved to the front, or the year prefix)."""
        for category_id, entry_id, milestone in self.milestones:
            with self.subTest(category=category_id, entry=entry_id, date=milestone["date"]):
                front = milestone["text"][:FRONT_CHARACTERS]
                first_year = YEAR.search(front)
                self.assertIsNotNone(first_year, f"no four-digit year in {front!r}")
                self.assertEqual(first_year.group(0), date_parts(milestone["date"])[0], f"front {front!r}")

    def test_a_calendar_date_in_front_is_the_date_and_never_more_precise(self):
        """"12 Dec 2026" needs a `date` of 2026-12-12, "Apr 2027" one in April 2027, "2027" one in 2027."""
        for category_id, entry_id, milestone in self.milestones:
            front = CALENDAR_FRONT.match(milestone["text"])
            if not front:
                continue
            year, month, day = date_parts(milestone["date"])
            with self.subTest(category=category_id, entry=entry_id, date=milestone["date"], front=front.group(0)):
                self.assertEqual(front.group("year") or front.group("year_only"), year)
                if front.group("month"):
                    self.assertIsNotNone(month, "a month in front, but the date has none")
                    self.assertEqual(front.group("month"), month)
                if front.group("day"):
                    self.assertIsNotNone(day, "a day in front, but the date has none")
                    self.assertEqual(front.group("day"), day)

    def test_a_year_prefix_is_the_year_alone_and_not_repeated(self):
        """"2027: within the next year (from 23 Jul 2026)": no year follows in the next 30 characters, or the
        leading phrase would have carried its own and needed no prefix."""
        for category_id, entry_id, milestone in self.milestones:
            prefix = YEAR_PREFIX.match(milestone["text"])
            if not prefix:
                continue
            with self.subTest(category=category_id, entry=entry_id, date=milestone["date"]):
                self.assertEqual(prefix.group("year"), date_parts(milestone["date"])[0])
                after = milestone["text"][prefix.end():prefix.end() + FRONT_CHARACTERS]
                self.assertIsNone(YEAR.search(after), f"a year right after the prefix: {after!r}")


class DatesFirstHelpersTest(unittest.TestCase):
    """The parsing the rule rests on, on D9's own examples."""

    def test_date_parts(self):
        self.assertEqual(date_parts("2027"), ("2027", None, None))
        self.assertEqual(date_parts("2027-04"), ("2027", "Apr", None))
        self.assertEqual(date_parts("2026-12-05"), ("2026", "Dec", "5"))

    def test_calendar_front_reads_only_calendar_dates(self):
        self.assertEqual(CALENDAR_FRONT.match("12 Dec 2026: mainnet").group("day", "month", "year"), ("12", "Dec", "2026"))
        self.assertEqual(CALENDAR_FRONT.match("April 2027: next upgrades").group("month", "year"), ("Apr", "2027"))
        self.assertEqual(CALENDAR_FRONT.match("2027: rollout").group("year_only"), "2027")
        for phrase in ("Q1 2027: testnet", "Early 2027: roadmap", "The week after 11 Dec 2026"):
            self.assertIsNone(CALENDAR_FRONT.match(phrase), phrase)

    def test_a_late_year_is_outside_the_front(self):
        """D9's example: "within the next year (from 23 Jul 2026)" holds no year in its first 30 characters."""
        self.assertIsNone(YEAR.search("within the next year (from 23 Jul 2026)"[:FRONT_CHARACTERS]))
        self.assertIsNone(YEAR.search("OPTIGA TPM SLB 9678, #5450"))


if __name__ == "__main__":
    unittest.main()
