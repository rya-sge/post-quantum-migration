"""A source with no publication date of its own says so, rather than showing nothing (D259).

The project's source rule is that a reference carries two dates, the day the source was published and the day it
was read, and that a source publishing no date of its own carries the access date **and is said to be undated**,
rather than guessing or leaving both out. The renderer used to drop an empty `date` silently, so a documentation
page, a repository or an undated FAQ rendered with its access date and nothing where its own date would be, and a
reader could not tell "this source carries no date" from "nobody wrote one down".

Three things are tested, and the third is the one that would catch a regression:

- `date_or_undated` on made-up references, including the pinned-commit case;
- both reference renderers, since the word has to appear in a page's own reference list *and* on the References
  page, which are two separate functions over the same fields;
- the real site, where the number of "undated" words on the References page has to equal the number of
  references the data says are undated. A count asserted against the data cannot go stale as references are
  added, which a hardcoded number would.

A URL pinned at a full commit is deliberately **not** undated: the commit fixes which version was read, which
the source rule ranks above an access date, and several such titles already name the commit themselves.
"""

from __future__ import annotations

import json
import pathlib
import re
import unittest

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import PINNED_AT_A_COMMIT, date_or_undated

ROOT = pathlib.Path(__file__).resolve().parents[1]
REFERENCES_DIR = ROOT / "data" / "references"
UNDATED = re.compile(r'<span class="undated">undated</span>')

DATED = {"id": "CH-0001", "title": "A post", "url": "https://example.org/post", "date": "2026-05-04",
         "kind": "official", "accessed": "2026-12-19"}
UNDATED_REF = {"id": "CH-0002", "title": "The docs", "url": "https://docs.example.org/api",
               "kind": "official", "accessed": "2026-12-19"}
PINNED = {"id": "CH-0003", "title": "openvm.toml at a commit",
          "url": "https://github.com/o/r/blob/" + "a" * 40 + "/crates/openvm.toml",
          "kind": "code", "accessed": "2026-12-19"}


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def undated_ids() -> list[str]:
    """Every reference the data says has no date of its own and is not pinned at a commit."""
    found = []
    for path in sorted(REFERENCES_DIR.glob("*.json")):
        for ref in json.loads(path.read_text(encoding="utf-8")):
            if not ref.get("date") and not PINNED_AT_A_COMMIT.search(ref.get("url") or ""):
                found.append(ref["id"])
    return found


class DateOrUndatedTest(unittest.TestCase):
    """The one helper both renderers call."""

    def test_a_dated_source_shows_its_date(self):
        self.assertIn('<time datetime="2026-05-04">', date_or_undated(DATED))
        self.assertNotIn("undated", date_or_undated(DATED))

    def test_an_undated_source_says_undated(self):
        self.assertRegex(date_or_undated(UNDATED_REF), UNDATED)

    def test_a_source_pinned_at_a_commit_is_not_undated(self):
        """The commit fixes the version read, so the word would understate it."""
        self.assertEqual(date_or_undated(PINNED), "")

    def test_a_pinned_source_that_also_has_a_date_shows_the_date(self):
        self.assertIn('<time datetime="2026-05-04">', date_or_undated({**PINNED, "date": "2026-05-04"}))

    def test_a_short_hash_is_not_a_pin(self):
        """Only a full commit fixes a version; an abbreviated one in a URL is not matched."""
        self.assertRegex(date_or_undated({**PINNED, "url": "https://github.com/o/r/blob/abc1234/f.toml"}), UNDATED)

    def test_a_branch_url_is_not_a_pin(self):
        self.assertRegex(date_or_undated({**PINNED, "url": "https://github.com/o/r/blob/main/f.toml"}), UNDATED)


class BothRenderersTest(unittest.TestCase):
    """The word has to reach a page's own reference list and the References page alike."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.site = load_site()
        cls.references_page = PAGES["references"](cls.site)["references.html"]

    def test_the_references_page_marks_an_undated_source(self):
        self.assertRegex(self.references_page, UNDATED)

    def test_a_category_page_marks_an_undated_source(self):
        """Rendered from the real data, so this fails if only one of the two renderers was changed."""
        pages = PAGES["category"](self.site)
        marked = [path for path, page_html in pages.items() if UNDATED.search(page_html)]
        self.assertTrue(marked, "no category page shows an undated source")

    def test_the_count_on_the_references_page_matches_the_data(self):
        """Every undated reference, and no dated one: the References page lists them all."""
        self.assertEqual(len(UNDATED.findall(self.references_page)), len(undated_ids()))

    def test_a_pinned_reference_is_not_marked_on_the_page(self):
        """Taken from the real data, so the exclusion is tested against a reference that exists."""
        pinned = [ref for ref in self.site.refs.values()
                  if not ref.get("date") and PINNED_AT_A_COMMIT.search(ref.get("url") or "")]
        self.assertTrue(pinned, "the data holds no undated pinned reference to test the exclusion with")
        for ref in pinned[:20]:
            item = re.search(rf'<li id="ref-{re.escape(ref["id"])}">.*?</li>', self.references_page, re.S)
            with self.subTest(ref=ref["id"]):
                self.assertIsNotNone(item)
                self.assertNotIn("undated", item.group(0))


if __name__ == "__main__":
    unittest.main()
