"""The plan #69 leftovers that plan pq-provider-split-paths (#71) cleared (D17), and the row counts shown on the
home page: Cronos's consensus cell, the hardware page's links to the chain rows named in its gap (H20), the
Rocket Pool, OneKey and SeedSigner wordings, CH-0116's release page, the empty `today` of NGRAVE, SafePal and
ELLIPAL, the Dash and Aster ranks, and the word counter's `DROPPED_MARKER`.

The per-category totals are pinned in tests/test_data.py (EXPECTED_ENTRY_COUNTS); here the home page and the
README are checked against the data files themselves, never against a typed total."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.sitedata import CATEGORY_TITLES

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CHAIN_REF = re.compile(r"\[\[(CH-\d+)\]\]")
# A count of rows typed in prose, e.g. "78 chains" or "19 exchanges": what the README must not hold (counts are
# derived from the data on the home page).
TYPED_ROW_COUNT = re.compile(
    r"\b\d+ (?:rows|entries|blockchains|chains|providers|exchanges|wallets|bridges|oracles|protocols|categories)\b"
)


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


def references(file_stem: str) -> dict[str, dict]:
    return {ref["id"]: ref for ref in read_json(f"references/{file_stem}.json")}


def entry(category: dict, entry_id: str) -> dict:
    return next(row for row in category["entries"] if row["id"] == entry_id)


def table_row(page_html: str, entry_id: str) -> str:
    match = re.search(rf'<tr id="row-{re.escape(entry_id)}"[ >].*?</tr>', page_html, re.S)
    if match is None:
        raise AssertionError(f"no table row row-{entry_id}")
    return match.group(0)


class LeftoverData:
    chains = read_json("categories/chains.json")
    hardware = read_json("categories/hardware-wallets.json")
    staking = read_json("categories/staking.json")
    chain_refs = references("chains")
    hardware_refs = references("hardware-wallets")
    staking_refs = references("staking")


class CronosConsensusTest(unittest.TestCase, LeftoverData):
    """Cronos's consensus cell had no test after plan #69 moved it to planned (D157 batch; note #70 §2)."""

    def setUp(self):
        self.cronos = entry(self.chains, "cronos")

    def test_consensus_is_planned_from_the_v1_9_code_and_the_cosmos_migration_doc(self):
        # plan #71 D17: Cronos consensus gets a test
        consensus = self.cronos["layers"]["consensus"]
        self.assertEqual(consensus["level"], "planned")
        self.assertEqual(consensus["refs"], ["CH-0830", "CH-0831", "CH-0031"])
        for ref_id in ("CH-0830", "CH-0831", "CH-0031"):
            self.assertIn(f"[[{ref_id}]]", consensus["text"])

    def test_consensus_says_the_upgrade_is_unreleased_and_ml_dsa_needs_governance(self):
        # plan #71 D17: the words that keep the cell at planned, in the full text and the short line
        consensus = self.cronos["layers"]["consensus"]
        for text in (consensus["text"], consensus["short"]):
            self.assertIn("not yet released", text)
            self.assertIn("ML-DSA-65", text)
            self.assertIn("governance proposal", text)
        self.assertIn("IBC", consensus["text"])

    def test_migration_doc_and_pr_are_cronos_code_pinned_where_a_file(self):
        # plan #71 D17, log D120: the migration doc is pinned to a commit with lines; the PR is the merge record
        self.assertRegex(self.chain_refs["CH-0831"]["url"],
                         r"^https://github\.com/crypto-org-chain/cronos/blob/[0-9a-f]{40}/docs/migrations/v1\.8-to-v1\.9\.md#L\d+-L\d+$")
        self.assertEqual(self.chain_refs["CH-0830"]["url"], "https://github.com/crypto-org-chain/cronos/pull/2263")
        for ref_id in ("CH-0830", "CH-0831"):
            self.assertEqual(self.chain_refs[ref_id]["kind"], "code", ref_id)

    def test_accounts_are_planned_on_cronos_own_deferral_and_schemes_name_ml_dsa(self):
        # plan #71 D17: the consensus plan does not move the accounts layer, and it still does not. D349/D351:
        # the accounts layer moved on its own evidence instead -- Cronos's newsletter of 25 Nov 2026 commits to
        # adopting EIP-8141, a named upstream mechanism, which is what separates it from Litecoin's deferral to
        # an undecided Bitcoin. The cell must stay free of ML-DSA, which is the consensus track only.
        self.assertEqual(self.cronos["layers"]["accounts"]["level"], "planned")
        self.assertIn("CH-1101", self.cronos["layers"]["accounts"]["refs"])
        self.assertNotIn("ML-DSA", self.cronos["layers"]["accounts"]["text"])
        self.assertEqual(self.cronos["schemes"], ["ml-dsa"])
        self.assertEqual(self.cronos["today"], ["ecdsa-secp256k1"])


class HardwareGapLinksChainRowsTest(unittest.TestCase, LeftoverData):
    """H20: the hardware page's chains-with-post-quantum-accounts sentence links the chain rows it names."""

    CHAINS_NAMED = ("algorand", "near", "sui", "bittensor", "stellar", "cosmos")

    @classmethod
    def setUpClass(cls):
        site = sitedata.load(DATA_DIR, ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        cls.pages = PAGES["category"](site)
        cls.gap = next(item["text"] for item in cls.hardware["gaps"] if "already offer post-quantum accounts" in item["text"])

    def linked_chains(self) -> list[str]:
        return [link["entry"] for link in self.hardware["see_also"]["links"] if link["category"] == "chains"]

    def test_see_also_links_each_chain_the_gap_names(self):
        # plan #71 D17 (H20)
        self.assertEqual(self.linked_chains(), list(self.CHAINS_NAMED))
        chain_ids = {row["id"] for row in self.chains["entries"]}
        for chain_id in self.linked_chains():
            with self.subTest(chain=chain_id):
                self.assertIn(chain_id, chain_ids)
                self.assertIn(entry(self.chains, chain_id)["name"].split()[0], self.gap)

    def test_every_chain_source_in_the_gap_is_cited_by_a_linked_row(self):
        # plan #71 D17 (H20): the gap's CH- sources lead to the rows the links open
        linked_refs = set()
        for chain_id in self.linked_chains():
            row = entry(self.chains, chain_id)
            linked_refs |= set(CHAIN_REF.findall(json.dumps(row)))  # `[[CH-…]]` markers anywhere in the row
            linked_refs |= set(re.findall(r'"(CH-\d+)"', json.dumps(row)))  # and its `refs` lists
        gap_refs = set(CHAIN_REF.findall(self.gap))
        self.assertTrue(gap_refs)
        self.assertLessEqual(gap_refs, linked_refs)

    def test_rendered_links_open_existing_chain_rows(self):
        # plan #71 D17 (H20)
        hardware_page, chains_page = self.pages["hardware-wallets.html"], self.pages["chains.html"]
        see_also = re.search(r'<h2 id="see-also">.*?</ul>', hardware_page, re.S)
        self.assertIsNotNone(see_also)
        for chain_id in self.CHAINS_NAMED:
            with self.subTest(chain=chain_id):
                self.assertIn(f'href="chains.html#row-{chain_id}"', see_also.group(0))
                self.assertTrue(re.search(rf'<tr id="row-{chain_id}"[ >]', chains_page), f"no row-{chain_id} on chains.html")

    def test_empty_today_on_ngrave_safepal_ellipal_renders_not_stated(self):
        # plan #71 D17: `today` left empty (their only sources are the vendors' home pages); it reads "not stated"
        for entry_id in ("ngrave", "safepal", "ellipal"):
            with self.subTest(entry=entry_id):
                self.assertEqual(entry(self.hardware, entry_id).get("today", []), [])
                self.assertIn('<span class="muted">not stated</span>', table_row(self.pages["hardware-wallets.html"], entry_id))


class LeftoverWordingTest(unittest.TestCase, LeftoverData):
    """The #69 wording leftovers: Rocket Pool cites its docs, OneKey's date is the blog page's update date,
    SeedSigner's roadmap file is dated."""

    def test_rocket_pool_site_and_documentation_each_cited(self):
        # plan #71 D17: "site and docs" cited only the homepage
        protocol = entry(self.staking, "rocket-pool")["layers"]["protocol"]
        self.assertEqual(protocol["level"], "none")
        self.assertEqual(protocol["refs"], ["SK-0033", "SK-0098"])
        self.assertIn("site [[SK-0033]]", protocol["text"])
        self.assertIn("documentation [[SK-0098]]", protocol["text"])
        self.assertRegex(protocol["text"], r"\(searched \d{4}-\d{2}-\d{2}\)$")
        self.assertEqual(self.staking_refs["SK-0098"]["url"], "https://docs.rocketpool.net/")
        self.assertEqual(self.staking_refs["SK-0098"]["publisher"], "Rocket Pool")

    def test_onekey_date_is_labelled_as_the_blog_page_update(self):
        # plan #71 D17: a bare "(Nov 2025)" read as a product date
        onekey = entry(self.hardware, "onekey")
        texts = [cell["text"] for cell in onekey["layers"].values()] + [cell.get("short", "") for cell in onekey["layers"].values()]
        for text in texts:
            self.assertNotIn("(Nov 2025)", text)
        for layer in ("coin-keys", "channel"):
            with self.subTest(layer=layer):
                self.assertIn("(blog page, updated Nov 2025) [[HW-0034]]", onekey["layers"][layer]["text"])
        self.assertEqual(self.hardware_refs["HW-0034"]["publisher"], "OneKey")

    def test_seedsigner_roadmap_file_is_dated_wherever_cited(self):
        # plan #71 D17: HW-0031 is a roadmap file last changed in April 2025, said where it is cited
        coin_keys = entry(self.hardware, "seedsigner")["layers"]["coin-keys"]
        self.assertIn("roadmap file, last changed in April 2025 [[HW-0031]]", coin_keys["text"])
        gap = next(item["text"] for item in self.hardware["gaps"] if "[[HW-0031]]" in item["text"])
        self.assertIn("roadmap file, last changed in April 2025", gap)
        self.assertRegex(self.hardware_refs["HW-0031"]["url"], r"/blob/[0-9a-f]{40}/docs/feature_roadmap\.md#L\d+-L\d+$")


class ChainReferenceAndRankTest(unittest.TestCase, LeftoverData):
    def test_ch_116_is_the_v488_release_page(self):
        # plan #71 D17: checked under log D120; a release-notes page, not a code file, so it keeps its tag
        ref = self.chain_refs["CH-0116"]
        self.assertEqual(ref["url"], "https://github.com/RaoFoundation/subtensor/releases/tag/v488")
        self.assertEqual(ref["date"], "2026-11-05")

    def test_dash_and_aster_carry_their_coinmarketcap_ids(self):
        # plan #71 D17: Dash and Aster had no rank; the rank is derived from `cmc_id` (log D5), never typed
        self.assertEqual(entry(self.chains, "dash")["cmc_id"], 131)
        self.assertEqual(entry(self.chains, "aster")["cmc_id"], 36341)
        cmc_ids = [row["cmc_id"] for row in self.chains["entries"] if "cmc_id" in row]
        self.assertEqual(len(cmc_ids), len(set(cmc_ids)))

    def test_dash_and_aster_get_a_rank_from_a_rank_file(self):
        # plan #71 D17: with a rank file that lists their ids, both rows are ranked
        ranks = {str(row["cmc_id"]): position for position, row in
                 enumerate((row for row in self.chains["entries"] if "cmc_id" in row), start=1)}
        with tempfile.TemporaryDirectory() as tmp:
            rank_file = Path(tmp) / "market-rank.json"
            rank_file.write_text(json.dumps({"source": "test", "as_of": "2026-12-13", "ranks": ranks}), encoding="utf-8")
            site = sitedata.load(DATA_DIR, ROOT / "content", rank_file=rank_file)
        for entry_id, cmc_id in (("dash", 131), ("aster", 36341)):
            with self.subTest(entry=entry_id):
                self.assertEqual(site.market_cap_rank(entry(self.chains, entry_id)), ranks[str(cmc_id)])


class DroppedMarkerTest(unittest.TestCase):
    def test_dropped_marker_is_u_e000_written_as_an_escape(self):
        # plan #71 D17: the private-use character is spelled `` in the source, never as the raw character
        self.assertEqual(sitedata.DROPPED_MARKER, "")
        source = (ROOT / "pqsite" / "sitedata.py").read_text(encoding="utf-8")
        self.assertIn('DROPPED_MARKER = "\\ue000"', source)
        self.assertNotIn("", source)

    def test_a_dropped_reference_is_no_word(self):
        # plan #71 D17: the marker keeps a reference out of the word count
        self.assertEqual(sitedata.visible_words("Accounts [[CH-0001]] [[CH-0002]]."), 1)


class RowCountsTest(unittest.TestCase):
    """The home page's Entries column and the README follow the data files (plan #71 P4, seat4)."""

    @classmethod
    def setUpClass(cls):
        cls.data_counts = {
            path.stem: len(json.loads(path.read_text(encoding="utf-8"))["entries"])
            for path in sorted((DATA_DIR / "categories").glob("*.json"))
        }
        site = sitedata.load(DATA_DIR, ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        cls.home = PAGES["home"](site)["index.html"]

    def test_every_category_file_has_a_home_row(self):
        # plan #71 P4 seat4: no data file left off the home table
        self.assertEqual(set(self.data_counts), set(CATEGORY_TITLES))

    def test_home_entries_column_matches_each_data_file(self):
        # plan #71 P4 seat4: counted from data/categories/*.json, not typed
        for category_id, count in self.data_counts.items():
            with self.subTest(category=category_id):
                cells = re.findall(
                    # the entries cell carries the data-label its phone card needs (pq-plan73#D47)
                    rf'<tr><th scope="row"><a href="{re.escape(category_id)}\.html">[^<]+</a>(?:: [a-z ]+)?</th><td[^>]*>(\d+)',
                    self.home,
                )
                self.assertTrue(cells, category_id)
                self.assertEqual({int(cell) for cell in cells}, {count})

    def test_readme_types_no_row_count(self):
        # plan #71 P4 seat4: a row total typed in the README would go stale; the home page derives them
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(TYPED_ROW_COUNT.findall(readme), [])


if __name__ == "__main__":
    unittest.main()
