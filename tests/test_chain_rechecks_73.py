"""US6 Current chain facts (plan #73: §0 B1-B4, C4; D5, D8, D10, D35).

The story: the rows the plan sent back for a re-check carry re-checked text with dated, primary references, and
Ethereum's row carries Vitalik Buterin's 160-bit proposal as a proposed direction rather than as parameters
Ethereum has adopted.

What these tests hold the data to, rather than to today's wording:

- **a re-checked row cites something read on or after the re-check day.** A row whose `as_of` moved while every
  source it cites was read before the re-check is a row that was re-dated, not re-checked. That is the half of
  US6's acceptance a build can see; whether the source says what the row says is the cryptography expert's reading
  (O25, O35, O45) and the validator's, not a test's.
- **the 160-bit figure is a proposal wherever it appears** (D8). Not "the detail is on the row", which the next
  revision of the sentence would break, but: every place on the site that names 160 bits as Ethereum's long-term
  security level also says it is proposed and not adopted. That is the claim D8 asks the site to make, and the one
  that would be wrong to lose quietly.
- **the scope the plan closed stays closed** (D10, D35): no row arrived for the projects whose findings plan #74
  carries. Delete that test when plan #74 adds them; it is a scope assertion with a date on it.

Not tested here, because it is not mechanical: that a date-gated re-check (Canton after 19 Dec, Hegotá after 17 Dec,
Babylon after 31 Dec) has run. What a build *can* see is that an activation still ahead has not been written up as
done, and `tests/test_node_upgrades_73.StatusAndDayTest` holds that for every chain at once.

Left to T17, which owns the glossary (US2): the `leanxmss-leansphincs` entry itself, asserted in
`tests/test_glossary_73.ProposedNotAdoptedTest`. The wording rule below still reads `data/terms.json`, because it
asks a different question — whether *any* text on the site states the figure flatly, wherever it is written.
"""

from __future__ import annotations

import html
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES

ROOT = Path(__file__).resolve().parents[1]

# The day plan #73 fixed for the re-checks (§0 B3, D5): a change made for this plan cites a source read from here on.
RECHECK_DAY = "2026-12-15"

# The rows the plan sent back for a re-check, by the plan item that sent them (§0 B1, B2, B3, B4, C4). Each is
# (category, row id); a plan item whose project has no row is in DEFERRED_PROJECTS below instead.
RECHECKED_ROWS = {
    "B1 Quantus: dilithium65/87, FIPS 204 or round-3 Dilithium": ("chains", "quantus"),
    "B2 Bittensor's four post-quantum accounts": ("chains", "bittensor"),
    "B2 Mochimo's proof-of-stake block signing": ("chains", "mochimo"),
    "B2 Cellframe MODE_0": ("chains", "cellframe"),
    "B2 the MEXC ABEL text and Abelian's Blanc fork": ("chains", "abelian"),
    "B3 Canton after the MainNet activation": ("chains", "canton"),
    "B3 Silence Laboratories' older claims": ("mpc-wallets", "silence-laboratories"),
    "B4 Ethereum's 160-bit proposal": ("chains", "ethereum"),
    "C4 the XDC re-check": ("chains", "xdc"),
}

# Plan #73 closed its scope at D1, D7, D8 and the Alchemy line (D10), and sent these findings to plan #74 (D35):
# their rows were deliberately not created. Babylon is not among them: it has a `staking` row already, and it is
# its *re-check* that waits, gated on 31 Dec 2026 (D5, D45), so its row is simply dated before the re-check day.
DEFERRED_PROJECTS = ("x-layer",)  # D234 gave Nervos and QANplatform rows; X Layer is still missing

# The 160-bit figure of D8, and the words that mark it as a direction and not as parameters Ethereum has taken.
CLAIM_160_BITS = re.compile(r"160[\s-]bits?\b")
PROPOSAL_WORDS = ("propose", "proposed", "proposal")
NOT_ADOPTED_WORDS = ("not adopted", "proposed direction", "proposal for discussion")
ETHEREUM_LEAN_SCHEMES = ("leanSPHINCS", "leanXMSS")
PROPOSAL_EVENT = {"date": "2026-12-14", "topic": "research"}  # US6's acceptance for the timeline

REF_MARKER = re.compile(r"\[\[([A-Z]{2,3}-\d{3,4})\]\]")
# US6 asks for "dated, primary references": the project's own material. Media, an X post and a third-party reading
# may sit beside one (a block explorer's height is third-party and is still the best witness of a height), but a
# re-checked row must rest on at least one of these (D27, M5: never another tracker).
PROJECTS_OWN_KINDS = ("official", "code", "paper")

_live_site: sitedata.Site | None = None
_live_pages: dict[str, str] | None = None


def site() -> sitedata.Site:
    """The repository's own data, loaded once for the whole module."""
    global _live_site
    if _live_site is None:
        _live_site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
    return _live_site


def pages() -> dict[str, str]:
    """Every page of that data, rendered once for the whole module."""
    global _live_pages
    if _live_pages is None:
        _live_pages = {}
        for render_group in PAGES.values():
            _live_pages.update(render_group(site()))
    return _live_pages


def row(category_id: str, row_id: str) -> dict:
    entries = site().categories[category_id]["entries"]
    return next(entry for entry in entries if entry["id"] == row_id)


def strings_under(value: object):
    """Every string anywhere under a JSON value: a row's cells, details, path steps, milestone and old-keys note."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings_under(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings_under(item)


def cited_by(value: object) -> set[str]:
    """Every reference id a row cites: its `refs` lists and the `[[…]]` markers in its text."""
    found: set[str] = set()
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "refs" and isinstance(item, list):
                found |= {ref for ref in item if isinstance(ref, str)}
            else:
                found |= cited_by(item)
    elif isinstance(value, list):
        for item in value:
            found |= cited_by(item)
    elif isinstance(value, str):
        found |= set(REF_MARKER.findall(value))
    return found


def readable(page_html: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", page_html))


class RecheckedRowsTest(unittest.TestCase):
    """Every row the plan re-checked, against the re-check day (US6, D5)."""

    def test_every_rechecked_row_exists(self):
        missing = [item for item, (category, row_id) in RECHECKED_ROWS.items()
                   if not any(entry["id"] == row_id for entry in site().categories[category]["entries"])]
        self.assertEqual(missing, [], "the plan sent these rows back for a re-check and they are not there")

    def test_every_rechecked_row_is_dated_on_or_after_the_recheck_day(self):
        stale = {item: row(*where).get("as_of") for item, where in RECHECKED_ROWS.items()
                 if (row(*where).get("as_of") or "") < RECHECK_DAY}
        self.assertEqual(stale, {}, f"re-checked rows still dated before {RECHECK_DAY}")

    def test_every_rechecked_row_cites_a_source_read_on_or_after_the_recheck_day(self):
        """The row was re-checked, not just re-dated: at least one source it cites was read for this plan."""
        refs = site().refs
        unsupported = {}
        for item, where in RECHECKED_ROWS.items():
            read_days = [refs[ref].get("accessed", "") for ref in cited_by(row(*where)) if ref in refs]
            if not any(day >= RECHECK_DAY for day in read_days):
                unsupported[item] = max(read_days, default="no reference")
        self.assertEqual(unsupported, {}, f"newest source read, where none was read on or after {RECHECK_DAY}")

    def test_every_rechecked_row_rests_on_the_projects_own_material(self):
        """US6 asks for primary references; D27 and M5 forbid another tracker. Media and a third-party reading may
        sit beside the project's own page, code or paper, never instead of it."""
        refs = site().refs
        without = {}
        for item, where in RECHECKED_ROWS.items():
            kinds = {refs[ref].get("kind") for ref in cited_by(row(*where)) if ref in refs}
            if not kinds & set(PROJECTS_OWN_KINDS):
                without[item] = sorted(kind for kind in kinds if kind)
        self.assertEqual(without, {}, f"re-checked rows citing none of {PROJECTS_OWN_KINDS}")

    def test_every_reference_a_rechecked_row_cites_is_defined(self):
        undefined = {}
        for item, where in RECHECKED_ROWS.items():
            unknown = sorted(ref for ref in cited_by(row(*where)) if ref not in site().refs)
            if unknown:
                undefined[item] = unknown
        self.assertEqual(undefined, {}, "re-checked rows citing reference ids that do not exist")


class ScopeTest(unittest.TestCase):
    """D10 and D35: plan #73 closed its scope, and these projects wait for plan #74.

    Delete this class when plan #74 gives them rows; until then it is what stops a re-check from growing a row.
    """

    def test_no_row_arrived_for_a_project_plan_74_carries(self):
        arrived = [entry["id"] for category in site().categories.values()
                   for entry in category.get("entries", []) if entry["id"] in DEFERRED_PROJECTS]
        self.assertEqual(arrived, [], "a project D35 sent to plan #74 has a row")


class ProposalWordingTest(unittest.TestCase):
    """D8: the 160-bit figure is a direction under discussion, never Ethereum's adopted security level."""

    @classmethod
    def setUpClass(cls):
        cls.places = cls.every_place_naming_160_bits()

    @staticmethod
    def every_place_naming_160_bits() -> dict[str, str]:
        """Where on the site the figure appears: a row's own strings, a timeline event, a glossary entry."""
        found = {}
        for category_id, category in site().categories.items():
            for entry in category.get("entries", []):
                for index, line in enumerate(strings_under(entry)):
                    if CLAIM_160_BITS.search(line):
                        found[f"{category_id}/{entry['id']}#{index}"] = line
        for index, event in enumerate(site().timeline):
            for line in strings_under(event):
                if CLAIM_160_BITS.search(line):
                    found[f"timeline#{index}"] = line
        for term_id, term in site().terms.items():
            for index, line in enumerate(strings_under(term)):
                if CLAIM_160_BITS.search(line):
                    found[f"terms/{term_id}#{index}"] = line
        return found

    def test_the_figure_is_on_the_site(self):
        self.assertTrue(self.places, "no text names 160 bits; D8's detail is gone")

    def test_every_place_naming_the_figure_calls_it_a_proposal(self):
        flat = {where: line for where, line in self.places.items()
                if not any(word in line.lower() for word in PROPOSAL_WORDS)}
        self.assertEqual(flat, {}, "160 bits stated without saying who proposed it")

    def test_every_place_naming_the_figure_says_it_is_not_adopted(self):
        """The difference D8 turns on: a reader must not take the figure for Ethereum's parameters."""
        adopted = {where: line for where, line in self.places.items()
                   if not any(word in line.lower() for word in NOT_ADOPTED_WORDS)}
        self.assertEqual(adopted, {}, "160 bits named without saying it is a proposed direction, not adopted")

    def test_the_figure_is_never_part_of_ethereums_params(self):
        """`params` is what the row claims a chain signs with today or has fixed; a proposal belongs in a detail."""
        self.assertNotRegex(row("chains", "ethereum").get("params", ""), CLAIM_160_BITS)

    def test_ethereums_row_names_both_schemes_with_the_figure(self):
        """US6's acceptance: leanSPHINCS, leanXMSS and 160 bits, in the row's own text."""
        details = [detail["text"] for detail in row("chains", "ethereum").get("details", [])
                   if CLAIM_160_BITS.search(detail["text"])]
        self.assertEqual(len(details), 1, "expected exactly one Ethereum detail about the 160-bit proposal")
        for scheme in ETHEREUM_LEAN_SCHEMES:
            self.assertIn(scheme, details[0], f"the detail does not name {scheme}")

    def test_the_detail_cites_a_source_and_it_resolves(self):
        detail = next(detail for detail in row("chains", "ethereum")["details"]
                      if CLAIM_160_BITS.search(detail["text"]))
        cited = cited_by(detail)
        self.assertTrue(cited, "the 160-bit detail cites nothing")
        for ref in cited:
            self.assertIn(ref, site().refs, f"{ref} is cited and not defined")

    def test_the_proposal_reaches_the_reader_on_the_blockchains_page(self):
        self.assertRegex(readable(pages()["chains.html"]), CLAIM_160_BITS)


class ProposalTimelineTest(unittest.TestCase):
    """US6's acceptance: a timeline event of topic `research` dated 2026-12-14."""

    @classmethod
    def setUpClass(cls):
        cls.events = [event for event in site().timeline
                      if event.get("date") == PROPOSAL_EVENT["date"]
                      and event.get("topic") == PROPOSAL_EVENT["topic"]
                      and CLAIM_160_BITS.search(" ".join(strings_under(event)))]

    def test_the_event_is_there_once(self):
        self.assertEqual(len(self.events), 1, "expected one research event of 2026-12-14 naming the figure")

    def test_the_event_is_filed_under_the_blockchains_category(self):
        self.assertIn("chains", self.events[0].get("categories", []))

    def test_the_event_cites_a_source_that_resolves(self):
        cited = cited_by(self.events[0])
        self.assertTrue(cited, "the event cites nothing")
        for ref in cited:
            self.assertIn(ref, site().refs, f"{ref} is cited and not defined")

    def test_the_events_topic_is_one_the_build_accepts(self):
        self.assertIn(PROPOSAL_EVENT["topic"], sitedata.TIMELINE_TOPICS)

    def test_the_event_reaches_the_reader_on_the_timeline_page(self):
        self.assertRegex(readable(pages()["timeline.html"]), CLAIM_160_BITS)


if __name__ == "__main__":
    unittest.main()
