"""Upgrade paths on chain rows (plan pq-provider-split-paths #71, D15, D16, US5): the eight chains whose project
published two or more ordered steps carry a `path`, rendered as a numbered "Upgrade path" block at `#e-<id>-path` and
linked from the milestone cell; every rule of `_check_path` rejects a bad copied block with its message; and the
facts the P3 review fixed on those rows stay as fixed.

Bad fixtures are built here from a deep copy of a real row; nothing is written into `data/`.
"""

from __future__ import annotations

import copy
import dataclasses
import html
import json
import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import category as category_page
from pqsite.sitedata import LEGEND, OLD_KEYS_NOT_STATED, PATH_OTHER_LAYER

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
# pq-provider-split-paths#D16: Flare (P1) and the seven candidates admitted in P2.
PATH_CHAINS = {"flare", "ethereum", "bitcoin", "solana", "sui", "algorand", "near", "canton",
               "arc"}  # Arc added in run 72 (D172): its docs give an ordered roadmap
CHAIN_LAYERS = ["accounts", "consensus"]
FLARE_WHERE = "categories/chains.json#flare"
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


def chain_rows() -> dict[str, dict]:
    return {entry["id"]: entry for entry in read_json("categories/chains.json")["entries"]}


def date_as_read(date: str) -> str:
    """A step date as a reader sees it (D15): "" -> "No date", "2027-Q2" -> "Q2 2027", "2027-03" -> "March 2027"."""
    if not date:
        return "No date"
    year, _, part = date.partition("-")
    if part.startswith("Q"):
        return f"{part} {year}"
    return f"{MONTHS[int(part) - 1]} {year}" if part else year


def messages(problems: list) -> list[str]:
    return [problem.message for problem in problems]


class PathDataTest(unittest.TestCase):
    """The path data as the plan fixes it, and the P3 facts on the path rows."""

    @classmethod
    def setUpClass(cls):
        cls.rows = chain_rows()

    def test_the_eight_admitted_chains_carry_a_path(self):
        # plan #71 D16: Flare and the seven P2 candidates, plus Arc (D172), and no other chain row.
        with_path = {row_id for row_id, entry in self.rows.items() if "path" in entry}
        self.assertEqual(with_path, PATH_CHAINS)
        for row_id in PATH_CHAINS:
            with self.subTest(row=row_id):
                self.assertGreaterEqual(len(self.rows[row_id]["path"]), 2)
                self.assertIn("old_keys", self.rows[row_id])

    def test_no_other_category_carries_a_path(self):
        """`path` and `old_keys` sit on rows of the categories the gate admits, and nowhere else.

        plan #71 D15 admitted chains alone (Canton included, not permissioned-ledgers). D293, 2026-12-22, added
        software wallets, where the steps a holder must take are the page's practical point. This test reads the
        gate rather than naming chains, so it keeps refusing every category the gate does not admit.
        """
        for file in sorted((DATA_DIR / "categories").glob("*.json")):
            if file.stem in sitedata.PATH_CATEGORIES:
                continue
            for entry in json.loads(file.read_text(encoding="utf-8")).get("entries", []):
                with self.subTest(category=file.stem, row=entry.get("id")):
                    self.assertNotIn("path", entry)
                    self.assertNotIn("old_keys", entry)

    def test_real_paths_pass_the_check(self):
        # plan #71 D15: every path in the data passes `_check_path` with no problem.
        for row_id in PATH_CHAINS:
            with self.subTest(row=row_id):
                self.assertEqual(sitedata._check_path(self.rows[row_id], CHAIN_LAYERS, f"categories/chains.json#{row_id}"), [])

    def test_algorand_hybrid_consensus_step_has_no_date(self):
        # plan #71 P3 (C1): the step signing consensus messages with both Ed25519 and Falcon has date "".
        step = next(step for step in self.rows["algorand"]["path"] if "both Ed25519 and Falcon" in step["text"])
        self.assertEqual(step["layer"], "consensus")
        self.assertEqual(step["date"], "")

    def test_near_milestone_and_consensus_cite_its_own_post(self):
        # plan #71 P3 (C29): NEAR's milestone and consensus cell cite CH-0115; the milestone date is 2027-02.
        near = self.rows["near"]
        self.assertIn("CH-0115", near["milestone"]["refs"])
        self.assertIn("[[CH-0115]]", near["milestone"]["text"])
        self.assertEqual(near["milestone"]["date"], "2027-02")
        self.assertIn("CH-0115", near["layers"]["consensus"]["refs"])
        self.assertIn("[[CH-0115]]", near["layers"]["consensus"]["text"])

    def test_bitcoin_old_keys_name_p2pk(self):
        # plan #71 P3 (R6, S3): Bitcoin's keys that never move name the P2PK outputs left to a separate proposal.
        # Read through `plain_join` since #D428: the cell is a prose field and Bitcoin's is split into blocks, so
        # the phrase is in one of them rather than in a single string. What is asserted is unchanged.
        self.assertIn("P2PK", sitedata.plain_join(self.rows["bitcoin"]["old_keys"]["text"]))

    def test_canton_old_keys_name_the_namespace_root_key(self):
        # plan #71 P3 (C25, S2): Canton's namespace root key cannot be rotated, from CH-0821.
        old_keys = self.rows["canton"]["old_keys"]
        self.assertIn("namespace root key", sitedata.plain_join(old_keys["text"]))
        self.assertIn("CH-0821", old_keys["refs"])

    def test_ethereum_frames_step_names_eip_8151(self):
        # plan #71 P3 (S23): the frames step says ecRecover stays open without EIP-8151; both EIPs are in
        # standards.json. Either marker form satisfies this: the step cites the standard whether or not it asks
        # for its title (D237). Found by its EIP-8141 marker, not by position: it was step 1 until the Glamsterdam
        # step went in ahead of it (D431), and the claim is about that step, not about whichever comes first.
        frames = [step for step in self.rows["ethereum"]["path"] if "[[std:eip-8141]]" in step["text"]]
        self.assertEqual(len(frames), 1)
        self.assertRegex(frames[0]["text"], r"\[\[std:eip-8151(\|title)?\]\]")
        standards = {standard["id"] for standard in read_json("standards.json")}
        self.assertLessEqual({"eip-8151", "eip-7851"}, standards)


class PathRenderTest(unittest.TestCase):
    """The rendered block on chains.html (plan #71 US5)."""

    @classmethod
    def setUpClass(cls):
        # A fixture rank file for every chain with a cmc_id, as tests/test_two_columns.py builds it (#D5).
        cls.tmp = tempfile.TemporaryDirectory()
        ranks = {str(entry["cmc_id"]): rank for rank, entry in enumerate(
            (e for e in chain_rows().values() if isinstance(e.get("cmc_id"), int)), start=1)}
        rank_file = Path(cls.tmp.name) / "market-rank.json"
        rank_file.write_text(json.dumps({"source": "CoinMarketCap", "as_of": "2026-01-01", "ranks": ranks}), encoding="utf-8")
        cls.site = sitedata.load(DATA_DIR, ROOT / "content", rank_file=rank_file)
        cls.page = category_page.render(cls.site)["chains.html"]
        cls.rows = {entry["id"]: entry for entry in cls.site.categories["chains"]["entries"]}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def block(self, row_id: str) -> str:
        """The row's `<li class="upgrade-path">` block, up to the end of its "Keys that never move" answer.

        The answer is a prose field (#D428), so it closes either with its single paragraph or with the bulleted list
        a split cell ends on. Taking the first of the two is what keeps this helper honest: ending only on `</p></li>`
        would run a split row's block into the next row's."""
        start = self.page.index(f'<li class="upgrade-path" id="e-{row_id}-path">')
        answer = self.page.index("<p>Keys that never move:", start)
        ends = [self.page.find(closer, answer) for closer in ("</p></li>", "</ul></li>")]
        return self.page[start:min(position for position in ends if position != -1)]

    def steps(self, row_id: str) -> list[str]:
        block = self.block(row_id)
        ordered = block[block.index("<ol>") + len("<ol>"):block.index("</ol>")]
        return [item.removesuffix("</li>") for item in ordered.split("<li>")[1:]]

    def test_each_path_has_one_anchor_inside_its_row_details(self):
        # plan #71 US5: one `id="e-<id>-path"` per row, inside the row's own details section.
        for row_id in PATH_CHAINS:
            with self.subTest(row=row_id):
                self.assertEqual(self.page.count(f'id="e-{row_id}-path"'), 1)
                section = self.page.index(f'<section class="entry" id="e-{row_id}">')
                self.assertLess(section, self.page.index(f'id="e-{row_id}-path"'))
                self.assertLess(self.page.index(f'id="e-{row_id}-path"'), self.page.index("</section>", section))

    def test_milestone_cell_links_the_path(self):
        # plan #71 D15: the milestone cell of the row's table line links "Upgrade path" to `#e-<id>-path`.
        for row_id in PATH_CHAINS:
            with self.subTest(row=row_id):
                row_start = self.page.index(f'<tr id="row-{row_id}"')
                row = self.page[row_start:self.page.index("</tr>", row_start)]
                milestone = row[row.index('<td data-label="Next milestone"'):]
                self.assertIn(f'<a class="path-link" href="#e-{row_id}-path">Upgrade path', milestone)

    def test_path_by_overrides_the_heading_where_no_single_body_published_the_order(self):
        """D443, the maintainer, 2026-12-27: Bitcoin's steps are separate draft proposals and no Bitcoin body ordered
        them, so "as published by Bitcoin" credited an order to nobody. Ethereum's path is compiled from Foundation
        pages, draft EIPs and the consensus specifications, the same rule applied by an assistant."""
        expected = {
            "bitcoin": "as proposed in separate drafts",
            "ethereum": "as compiled from the Ethereum Foundation's plan, draft EIPs and the consensus specifications",
        }
        self.assertEqual({row_id: row["path_by"] for row_id, row in self.rows.items() if "path_by" in row}, expected)
        for row_id, by in expected.items():
            with self.subTest(row=row_id):
                self.assertIn(f"<strong>Upgrade path</strong> ({html.escape(by)}", self.block(row_id))

    def test_rows_without_a_path_have_no_link_and_no_block(self):
        # plan #71 D16: a chain without a published multi-step plan shows neither the link nor the block.
        for row_id in set(self.rows) - PATH_CHAINS:
            with self.subTest(row=row_id):
                self.assertNotIn(f'href="#e-{row_id}-path"', self.page)
                self.assertNotIn(f'id="e-{row_id}-path"', self.page)

    def test_block_is_a_numbered_list_with_one_item_per_step(self):
        # plan #71 US5: a numbered list, the steps in the order the project published them.
        for row_id in PATH_CHAINS:
            with self.subTest(row=row_id):
                block = self.block(row_id)
                self.assertIn("<strong>Upgrade path</strong>", block)
                # D443: a row whose steps no single body published names who ordered them; every other row keeps
                # "as published by <row name>".
                by = self.rows[row_id].get("path_by") or f"as published by {self.rows[row_id]['name']}"
                self.assertIn(f"({html.escape(by)}", block)
                self.assertEqual(block.count("(as published by"), 0 if "path_by" in self.rows[row_id] else 1)
                self.assertEqual(block.count("<ol>"), 1)
                self.assertEqual(len(self.steps(row_id)), len(self.rows[row_id]["path"]))

    def test_each_step_shows_its_badge_its_date_and_refs(self):
        # plan #71 US5: each step has a level badge, a date or "No date", and at least one resolved reference.
        for row_id in PATH_CHAINS:
            for number, (step, shown) in enumerate(zip(self.rows[row_id]["path"], self.steps(row_id)), start=1):
                with self.subTest(row=row_id, step=number):
                    self.assertIn(f'<span class="status status-{step["level"]}"', shown)
                    self.assertIn(LEGEND[step["level"]].word, shown)
                    self.assertIn(f'<span class="when">{date_as_read(step["date"])}</span>', shown)
                    self.assertIn('<sup class="ref">', shown)
                    self.assertNotIn("ref-missing", shown)

    def test_no_date_is_said_for_an_undated_step(self):
        # plan #71 D15: a step with date "" shows "No date" (Bitcoin's three steps, Algorand's hybrid consensus).
        self.assertEqual(sum('<span class="when">No date</span>' in shown for shown in self.steps("bitcoin")), 3)
        algorand = self.rows["algorand"]["path"]
        undated = next(number for number, step in enumerate(algorand) if step["date"] == "")
        self.assertIn('<span class="when">No date</span>', self.steps("algorand")[undated])

    def test_layer_name_in_brackets_except_for_other(self):
        # plan #71 D15: a step names its layer in brackets; a step on layer "other" renders without one.
        for row_id in PATH_CHAINS:
            for number, (step, shown) in enumerate(zip(self.rows[row_id]["path"], self.steps(row_id)), start=1):
                with self.subTest(row=row_id, step=number):
                    if step["layer"] == PATH_OTHER_LAYER:
                        self.assertNotIn('class="path-layer"', shown)
                    else:
                        self.assertIn('<span class="path-layer">(', shown)
        self.assertNotIn('class="path-layer"', self.steps("flare")[0])  # Flare's step 1: data providers and FCC nodes

    def test_keys_that_never_move_are_stated_or_not_stated(self):
        # plan #71 US5: "Keys that never move" closes every block, with the row's text or "Not stated".
        for row_id in PATH_CHAINS:
            with self.subTest(row=row_id):
                closing = self.block(row_id).split("<p>Keys that never move: ", 1)[1]
                # D15 amended 2026-12-21: "Not stated" cites too, so it no longer renders as the bare
                # phrase but as the phrase plus its marker. Every closing now carries a reference; what
                # separates the two cases is the text in front of it. A stated text cannot be compared to
                # its source here, because glossary and reference markers are already expanded to markup.
                self.assertIn('<sup class="ref">', closing)
                if self.rows[row_id]["old_keys"]["text"] == OLD_KEYS_NOT_STATED:
                    self.assertTrue(closing.startswith(OLD_KEYS_NOT_STATED + '<sup class="ref">'), closing[:120])
                else:
                    self.assertFalse(closing.startswith(OLD_KEYS_NOT_STATED), closing[:120])
        self.assertIn("P2PK", self.block("bitcoin").split("<p>Keys that never move: ", 1)[1])
        self.assertIn("namespace root key", self.block("canton").split("<p>Keys that never move: ", 1)[1])

    def test_a_split_answer_is_a_lead_sentence_and_bullets(self):
        """#D428: an `old_keys` carrying parallel ideas is a prose field, so it renders as D60 asks.

        The label still opens the lead sentence, so a split row and a one-paragraph row begin identically; what
        follows the lead is a `prose-list`, one item per idea. Before this the whole answer was one `<p>`, and
        three of the ten cells sat within a word or two of the 80-word ceiling with no way to divide them."""
        for row_id in ("ethereum", "bitcoin", "solana", "arc", "sui", "canton"):
            with self.subTest(row=row_id):
                blocks = self.rows[row_id]["old_keys"]["text"]
                self.assertIsInstance(blocks, list, "this row's answer is split")
                self.assertIsInstance(blocks[0], str, "the lead is a paragraph, so the label opens a sentence")
                shown = self.block(row_id)
                lead, _, bullets = shown.partition("</p>")
                self.assertIn("<p>Keys that never move: ", lead)
                self.assertIn('<ul class="prose-list">', bullets)
                self.assertEqual(bullets.count("<li>"), sum(len(block) for block in blocks if isinstance(block, list)))

    def test_an_unsplit_answer_is_still_one_paragraph(self):
        # #D428 changes nothing for a row that needs no split: a string `text` renders as the single paragraph it
        # always did, with no list after it. NEAR, Algorand and Flare answer "Not stated"; Meteor answers in prose.
        for row_id in ("near", "algorand", "flare"):
            with self.subTest(row=row_id):
                self.assertIsInstance(self.rows[row_id]["old_keys"]["text"], str)
                self.assertNotIn('<ul class="prose-list">', self.block(row_id))


class PathCheckTest(unittest.TestCase):
    """Each rule of `_check_path` (plan #71 D15, §4) rejects a bad copy of Flare's block with its message."""

    @classmethod
    def setUpClass(cls):
        cls.flare = chain_rows()["flare"]

    def bad(self, change) -> dict:
        entry = copy.deepcopy(self.flare)
        change(entry)
        return entry

    def assertRejected(self, entry: dict, message: str, where: str = FLARE_WHERE):
        problems = sitedata._check_path(entry, CHAIN_LAYERS, where)
        self.assertIn(message, messages(problems))
        self.assertTrue(all(problem.severity == "error" for problem in problems), [str(p) for p in problems])

    def test_the_good_copy_passes(self):
        # plan #71 D15: the unchanged copy is the baseline every fixture below departs from.
        self.assertEqual(sitedata._check_path(copy.deepcopy(self.flare), CHAIN_LAYERS, FLARE_WHERE), [])

    def test_path_outside_the_admitted_categories_is_refused(self):
        """A category the gate does not admit still gets an error, not a warning (plan #71 D15; D293 widened it).

        The message now lists every admitted category, so it changes when the gate does; building the expected
        text from `PATH_CATEGORIES` keeps this test honest instead of pinning one wording.
        """
        admitted = ", ".join(sorted(sitedata.PATH_CATEGORIES))
        self.assertRejected(copy.deepcopy(self.flare),
                            f"path on category 'permissioned-ledgers': only {admitted} rows carry one",
                            where="categories/permissioned-ledgers.json#flare")

    def test_software_wallets_is_admitted_and_chains_still_is(self):
        """D293: the gate admits exactly chains and software wallets, so a later widening is a deliberate edit."""
        self.assertEqual(sitedata.PATH_CATEGORIES, frozenset({"chains", "software-wallets"}))

    def test_old_keys_without_a_path_is_refused(self):
        # plan #71 D15: old_keys belongs to a path.
        self.assertRejected(self.bad(lambda entry: entry.pop("path")), "old_keys without a path")

    def test_path_by_without_a_path_is_refused(self):
        # D443: the heading override belongs to a path, as old_keys does.
        entry = self.bad(lambda entry: entry.update(path_by="as proposed in separate drafts"))
        entry.pop("path")
        self.assertRejected(entry, "path_by without a path")

    def test_a_plain_path_by_passes(self):
        # D443: a label in words is accepted.
        self.assertEqual(sitedata._check_path(self.bad(lambda entry: entry.update(path_by="as proposed in separate drafts")),
                                              CHAIN_LAYERS, FLARE_WHERE), [])

    def test_path_by_with_a_digit_a_marker_or_no_words_is_refused(self):
        # D443: a label, not a claim. The steps carry the dates and the sources, so the label carries neither.
        for value in ("as proposed in 2026", "as published by [[CH-0001]]", "as in {{bip}}", "as <b>drafted</b>"):
            with self.subTest(value=value):
                problems = messages(sitedata._check_path(self.bad(lambda entry: entry.update(path_by=value)),
                                                         CHAIN_LAYERS, FLARE_WHERE))
                self.assertTrue(any("carries a digit, a marker or a tag" in message for message in problems), problems)
        for value in ("", "  ", " as drafted", 7, None):
            with self.subTest(value=value):
                self.assertRejected(self.bad(lambda entry: entry.update(path_by=value)),
                                    "path_by must be a non-empty string with no leading or trailing space")

    def test_fewer_than_two_steps_is_refused(self):
        # plan #71 D16: a path is two or more ordered steps.
        self.assertRejected(self.bad(lambda entry: entry.update(path=entry["path"][:1])), "path needs a list of at least 2 steps")
        self.assertRejected(self.bad(lambda entry: entry.update(path=[])), "path needs a list of at least 2 steps")

    def test_path_that_is_not_a_list_is_refused(self):
        # plan #71 D15: path is a list of steps.
        self.assertRejected(self.bad(lambda entry: entry.update(path={"1": entry["path"][0], "2": entry["path"][1]})),
                            "path needs a list of at least 2 steps")

    def test_step_that_is_not_an_object_is_refused(self):
        # plan #71 D15: each step is {text, layer, level, date, refs}.
        entry = self.bad(lambda entry: entry["path"].__setitem__(1, "a step as a bare string"))
        problems = sitedata._check_path(entry, CHAIN_LAYERS, FLARE_WHERE)
        self.assertIn("step is not an object", messages(problems))
        self.assertIn(f"{FLARE_WHERE} path step 2", [problem.where for problem in problems])

    def test_step_without_text_is_refused(self):
        # plan #71 D15: a step says what it changes.
        self.assertRejected(self.bad(lambda entry: entry["path"][0].pop("text")), "step without a text")
        self.assertRejected(self.bad(lambda entry: entry["path"][0].update(text="   ")), "step without a text")

    def test_step_with_a_bad_layer_is_refused(self):
        # plan #71 D15: layer is one of the category's layers or "other".
        self.assertRejected(self.bad(lambda entry: entry["path"][0].update(layer="transport")),
                            "layer 'transport' is not one of accounts, consensus, other")
        self.assertRejected(self.bad(lambda entry: entry["path"][0].pop("layer")),
                            "layer None is not one of accounts, consensus, other")

    def test_step_with_a_bad_level_is_refused(self):
        # plan #71 D15: level is a legend level.
        self.assertRejected(self.bad(lambda entry: entry["path"][1].update(level="soon")),
                            f"level 'soon' is not one of {', '.join(LEGEND)}")

    def test_step_with_a_bad_date_is_refused(self):
        # plan #71 D15: date is "", YYYY, YYYY-Qn or YYYY-MM.
        for bad_date in ("Q2 2027", "2027-Q5", "2027-13", "2027-06-30", "27", None):
            with self.subTest(date=bad_date):
                self.assertRejected(self.bad(lambda entry: entry["path"][0].update(date=bad_date)),
                                    f"date {bad_date!r} is not \"\", YYYY, YYYY-Qn or YYYY-MM")
        for good_date in ("", "2027", "2027-Q1", "2027-12"):
            with self.subTest(date=good_date):
                entry = self.bad(lambda entry: entry["path"][0].update(date=good_date))
                self.assertEqual(sitedata._check_path(entry, CHAIN_LAYERS, FLARE_WHERE), [])

    def test_step_without_refs_is_refused(self):
        # plan #71 D15: every step cites at least one reference.
        self.assertRejected(self.bad(lambda entry: entry["path"][2].update(refs=[])), "step must cite at least one reference")
        self.assertRejected(self.bad(lambda entry: entry["path"][2].pop("refs")), "step must cite at least one reference")

    def test_path_without_old_keys_is_refused(self):
        # plan #71 D15: a path says what happens to keys that never move, or "Not stated".
        expected = f"path without old_keys {{text, refs}}: say what happens to keys that never move, or {OLD_KEYS_NOT_STATED!r}"
        self.assertRejected(self.bad(lambda entry: entry.pop("old_keys")), expected)
        self.assertRejected(self.bad(lambda entry: entry.update(old_keys={"text": "", "refs": []})), expected)

    def test_not_stated_must_cite_the_source_that_was_read(self):
        """D15 amended 2026-12-21: "Not stated" cites, it does not go bare.

        The original rule refused a reference here. The `legacy_keys` field added the same day requires
        one, so the identical phrase was governed two opposite ways a few items apart on one row. A
        source read and found silent is evidence; an uncited "Not stated" cannot be told from a row
        nobody checked.
        """
        self.assertRejected(self.bad(lambda entry: entry.update(old_keys={"text": OLD_KEYS_NOT_STATED, "refs": []})),
                            "old_keys text must cite at least one reference")

    def test_stated_old_keys_must_cite(self):
        # plan #71 D15: a statement about keys that never move cites its source.
        self.assertRejected(self.bad(lambda entry: entry.update(old_keys={"text": "Old keys stay valid.", "refs": []})),
                            "old_keys text must cite at least one reference")

    def test_unknown_reference_in_a_step_is_refused_by_the_build(self):
        # plan #71 D15, US5: an unknown ref id in a step fails the build's citation check, an error at the row.
        site = sitedata.load(DATA_DIR, ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        chains = copy.deepcopy(site.categories["chains"])
        flare = next(entry for entry in chains["entries"] if entry["id"] == "flare")
        flare["path"][0]["refs"] = ["CH-99999"]
        bad_site = dataclasses.replace(site, categories={**site.categories, "chains": chains})
        problems = [problem for problem in sitedata._check_citations(bad_site) if problem.where == FLARE_WHERE]
        self.assertIn("unknown reference id 'CH-99999'", messages(problems))
        self.assertTrue(all(problem.severity == "error" for problem in problems if "CH-99999" in problem.message))


if __name__ == "__main__":
    unittest.main()
