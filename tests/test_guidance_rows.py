"""The five Guidance rows of plan pq-guidance-bridges-review (D1, D2, D3, D39-D41): `csa`, `mas`, `cn-sca`,
`us-federal` and `international`, each anchored on guidance.html, each deadline cell saying the authority's own
force (required, proposed, encouraged) or that none is published, each row citing a reference that exists; and the
Timeline events P1 added beside them (CSA AD-2026-020, NGCC round 1, the EO 14412 sentence). Built in memory from the
repository's data, as the other render tests do."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import guidance
from pqsite.sitedata import REF_MARKER

ROOT = Path(__file__).resolve().parents[1]
PAGE = "guidance.html"

# Each new row and the force word its deadline cell must carry, in the authority's own word (D2, D41).
# A row with several audiences names one word for each (CSA: required for CII owners, encouraged for the others).
DEADLINE_FORCE = {
    "csa": ("required", "encouraged"),
    "mas": ("proposed",),
    "us-federal": ("required",),
    "international": ("encouraged",),
}
NO_DEADLINE_ROW = "cn-sca"  # D3: no migration deadline published, with the date searched
NEW_ROW_IDS = (*DEADLINE_FORCE, NO_DEADLINE_ROW)
FORCE_WORDS = re.compile(r"\b(required|proposed|encouraged)\b", re.IGNORECASE)
NONE_PUBLISHED = re.compile(r"none published \(searched \d{4}-\d{2}-\d{2}\)")
GUIDANCE_OR_TIMELINE_REF = re.compile(r"^(GU|TL)-\d{4,}$")
TEXT_FIELDS = ("algorithms", "hybrid", "deadlines")


def row_html(page_html: str, row_id: str) -> str:
    """The HTML of one Guidance table row, from its `<tr>` (headed by the `g-<id>` cell) to its `</tr>`."""
    match = re.search(rf'<tr><th scope="row" id="g-{re.escape(row_id)}"[^>]*>.*?</tr>', page_html, re.DOTALL)
    return match.group(0) if match else ""


def deadlines_cell(row: str) -> str:
    """The rendered Deadlines cell of a row: its fourth `<td>` (Latest, Algorithms, Hybrid, Deadlines, Documents)."""
    cells = re.findall(r"<td[^>]*>(.*?)</td>(?=<td|</tr>)", row, re.DOTALL)
    return cells[3] if len(cells) > 3 else ""


def cited_ids(item: dict) -> set[str]:
    """Every reference id a Guidance row cites: its `refs` lists and the `[[id]]` markers of its text cells."""
    latest = item.get("latest") or {}
    ids = set(latest.get("refs", [])) | set(REF_MARKER.findall(latest.get("text", "")))
    for link in item.get("links", []):
        ids |= set(link.get("refs", [])) | set(REF_MARKER.findall(link.get("text", "")))
    for field in TEXT_FIELDS:
        ids |= set(REF_MARKER.findall(item.get(field, "")))
    return ids


class GuidanceRowsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        cls.rows = {item["id"]: item for item in cls.site.guidance}
        cls.page = guidance.render(cls.site)[PAGE]

    # Guards: a row dropped or its id renamed (other pages and the search list link `guidance.html#g-<id>`),
    # or the renderer losing the row's anchor.
    def test_the_five_rows_exist_each_with_its_anchor(self):
        for row_id in NEW_ROW_IDS:
            with self.subTest(row=row_id):
                self.assertIn(row_id, self.rows, "row missing from data/guidance.json")
                self.assertEqual(self.page.count(f'id="g-{row_id}"'), 1, "anchor missing or repeated on the page")
                self.assertTrue(row_html(self.page, row_id), "the anchor does not head a table row")

    # Guards: a deadline cell rewritten as a bare list of dates, dropping whether the authority requires,
    # proposes or encourages them (D2), on the data or on the rendered page (a column swapped in the renderer).
    def test_each_deadline_cell_says_its_force_in_the_authoritys_word(self):
        for row_id, words in DEADLINE_FORCE.items():
            deadlines = self.rows[row_id]["deadlines"]
            rendered = deadlines_cell(row_html(self.page, row_id))
            for word in words:
                with self.subTest(row=row_id, word=word):
                    self.assertRegex(deadlines, rf"\b{word}\b")
                    self.assertRegex(rendered, rf"\b{word}\b")

    # Guards: a date or force invented for China, where no official source publishes a migration deadline (D3).
    def test_china_says_none_published_with_the_date_searched_and_no_force_word(self):
        deadlines = self.rows[NO_DEADLINE_ROW]["deadlines"]
        self.assertRegex(deadlines, NONE_PUBLISHED)
        self.assertIsNone(FORCE_WORDS.search(deadlines), "a force word implies a deadline exists")
        self.assertRegex(deadlines_cell(row_html(self.page, NO_DEADLINE_ROW)), NONE_PUBLISHED)

    # Guards: MAS's consultation dates shown as binding, when P019-2026 says the Circular is not (D2).
    def test_mas_dates_are_proposed_and_not_legally_binding(self):
        deadlines = self.rows["mas"]["deadlines"]
        self.assertIn("proposed", deadlines)
        self.assertIn("not legally binding", deadlines)

    # Guards: the G7's 2035 shown as a target without the Cyber Expert Group's own caveat, quoted (D41).
    def test_international_quotes_non_authoritative_beside_encouraged(self):
        deadlines = self.rows["international"]["deadlines"]
        self.assertIn('"non-authoritative"', deadlines)
        self.assertIn("encouraged", deadlines)

    # Guards: a row left without a source, or citing an id that no reference file holds (a typo, a reference
    # removed); and a deadline cell edited without its citation.
    def test_each_row_cites_an_existing_guidance_or_timeline_reference(self):
        for row_id in NEW_ROW_IDS:
            item = self.rows[row_id]
            ids = cited_ids(item)
            with self.subTest(row=row_id):
                self.assertTrue(any(GUIDANCE_OR_TIMELINE_REF.match(ref_id) for ref_id in ids), "no GU or TL reference")
                self.assertEqual(ids - set(self.site.refs), set(), "cites a reference that does not exist")
                if row_id != NO_DEADLINE_ROW:
                    self.assertRegex(item["deadlines"], REF_MARKER, "the deadline cell cites no reference")


class GuidanceTimelineEventsTest(unittest.TestCase):
    """The Timeline side of plan D40: the CSA advisory and NGCC round 1 as events (citing their GU references, the
    TL-0214 and TL-0215 ids of the plan were not created), and the EO 14412 sentence that had carried M-26-15's words."""

    @classmethod
    def setUpClass(cls):
        cls.site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")

    def event_citing(self, ref_id: str) -> list[dict]:
        return [event for event in self.site.timeline if ref_id in event.get("refs", [])]

    def assert_one_event(self, date: str, refs: set[str], words: tuple[str, ...]) -> None:
        matches = [event for event in self.site.timeline
                   if event["date"] == date and refs <= set(event.get("refs", []))]
        self.assertEqual(len(matches), 1, f"no single {date} event citing {sorted(refs)}")
        for word in words:
            self.assertIn(word, matches[0]["what"])
        for ref_id in refs:
            self.assertIn(ref_id, self.site.refs)
            self.assertIn(f"[[{ref_id}]]", matches[0]["what"])

    # Guards: the CSA advisory event dropped, redated or cut loose from its reference.
    def test_csa_advisory_event(self):
        self.assert_one_event("2026-12-04", {"GU-0045"}, ("AD-2026-020", "end-2031", "2035"))

    # Guards: the NGCC round-1 event dropped, redated, or citing only one of the two candidate lists.
    def test_ngcc_round_one_event(self):
        self.assert_one_event("2026-09-20", {"GU-0051", "GU-0052"}, ("NGCC", "84 public-key", "35 hash"))

    # Guards: M-26-15's "as much quantum risk as feasible by 31 Dec 2030" put back on the EO 14412 event (D40),
    # or the EO's own 2030 and 2031 dates lost.
    def test_eo_14412_event_gives_its_own_dates_not_the_memorandum_sentence(self):
        events = self.event_citing("TL-0212")
        self.assertEqual(len(events), 1)
        what = events[0]["what"]
        self.assertNotIn("as much quantum risk as feasible", what)
        self.assertIn("31 Dec 2030", what)
        self.assertIn("31 Dec 2031", what)

    # Guards: the memorandum's own event losing its name, the one place on the Timeline that names it.
    def test_the_memorandum_event_names_m_26_15(self):
        events = self.event_citing("TL-0213")
        self.assertEqual(len(events), 1)
        self.assertIn("M-26-15", events[0]["what"])


if __name__ == "__main__":
    unittest.main()
