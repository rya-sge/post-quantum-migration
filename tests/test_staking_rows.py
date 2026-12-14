"""Staking rows of plan pq-readability-hw-staking: the D18 changes to EigenLayer, Lido and Babylon, the ten D19 rows,
and the first gap's counts (D46).

The no-`na` rule for every staking cell and the D20 markers are checked in tests/test_staking.py; the staking row
count is checked in tests/test_data.py (EXPECTED_ENTRY_COUNTS). Neither is repeated here.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from pqsite import sitedata

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

# pq-readability-hw-staking#D19: the ten protocols added to the staking page.
NEW_ROWS = ("ssv", "obol", "rocket-pool", "ether-fi", "cbeth", "wbeth", "jito", "marinade", "symbiotic", "lombard")
PRIMARY_KINDS = {"official", "code", "x"}
# Levels that would mean a protocol already uses post-quantum keys; the first gap says none does.
IN_USE_LEVELS = {"production", "live", "partly-live"}
# A link pinned to a full commit (`/blob/<sha>/…`), and a source file pinned with lines (`…#L12-L34`), as
# tests/test_bridges_rows.py reads them; a document such as EigenPod.md is pinned to its commit without lines.
PINNED_COMMIT = re.compile(r"^https://github\.com/[^/]+/[^/]+/blob/[0-9a-f]{40}/")
PINNED_LINES = re.compile(r"/blob/[0-9a-f]{7,40}/[^#]+#L\d+(?:-L?\d+)?$")
SOURCE_FILE = re.compile(r"\.(?:sol|go|rs)(?:#|$)")
# The milestone gives the sunset proposal's state on its read date (D18), e.g. "(read 14 Dec 2026)".
READ_DATE = re.compile(r"\(read \d{1,2} [A-Z][a-z]{2} \d{4}\)")
FIRST_GAP_TOTAL = re.compile(r"None of the (\d+) staking and restaking protocols")
FIRST_GAP_REST = re.compile(r"no plan was found for the other (\d+)")


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


def cited_ids(value: object) -> set[str]:
    """Every reference id a JSON value cites, through a `refs` list or a `[[id]]` marker in its text."""
    if isinstance(value, str):
        return set(sitedata.REF_MARKER.findall(value))
    if isinstance(value, list):
        return set().union(*(cited_ids(item) for item in value)) if value else set()
    if isinstance(value, dict):
        found = set()
        for key, item in value.items():
            found |= set(item) if key == "refs" and isinstance(item, list) else cited_ids(item)
        return found
    return set()


class StakingData:
    category = read_json("categories/staking.json")
    entries = {entry["id"]: entry for entry in category["entries"]}
    refs = {ref["id"]: ref for ref in read_json("references/staking.json")}
    all_refs = sitedata.load(DATA_DIR, ROOT / "content", rank_file=ROOT / "no-rank-file.json").refs


class NewRowsTest(unittest.TestCase, StakingData):
    """D19 rows, each layer cited or "none (searched <date>)" with a source cited all the same (D35, D36)."""

    def test_every_new_row_is_there(self):
        self.assertLessEqual(set(NEW_ROWS), set(self.entries))

    def test_each_layer_is_cited_or_a_dated_none_never_na(self):
        for entry_id in NEW_ROWS:
            entry = self.entries[entry_id]
            self.assertEqual(set(entry["layers"]), set(self.category["layers"]), entry_id)
            for layer, cell in entry["layers"].items():
                with self.subTest(entry=entry_id, layer=layer):
                    self.assertNotEqual(cell["level"], "na")
                    self.assertTrue(cell["refs"], "a layer cites its source, even at none (D35)")
                    kinds = {self.all_refs[ref_id]["kind"] for ref_id in cell["refs"]}
                    if cell["level"] == "none":
                        self.assertRegex(cell["text"], sitedata.SEARCHED_SUFFIX)
                    else:
                        self.assertTrue(kinds & PRIMARY_KINDS, f"{cell['level']} rests on {kinds}")

    def test_today_rests_on_code_or_the_projects_own_docs(self):
        """D19: a row that names today's schemes cites code or an official source somewhere in the row."""
        for entry_id in NEW_ROWS:
            entry = self.entries[entry_id]
            if entry.get("today"):
                with self.subTest(entry=entry_id):
                    kinds = {self.all_refs[ref_id]["kind"] for ref_id in cited_ids(entry)}
                    self.assertTrue(kinds & {"code", "official"})

    def test_lombard_never_names_babylon(self):
        """Second pick: Lombard stays in Staking and never names Babylon, in its row or the sources it cites."""
        lombard = self.entries["lombard"]
        self.assertNotIn("babylon", json.dumps(lombard).lower())
        for ref_id in cited_ids(lombard):
            with self.subTest(ref=ref_id):
                self.assertNotIn("babylon", json.dumps(self.all_refs[ref_id]).lower())

    def test_obol_staked_layer_is_research(self):
        """Second pick: Obol's threshold-XMSS work is research, cited to Obol's own post and code."""
        staked = self.entries["obol"]["layers"]["staked"]
        self.assertEqual(staked["level"], "research")
        self.assertIn("xmss", self.entries["obol"]["schemes"])
        self.assertLessEqual({"official", "code"}, {self.refs[ref_id]["kind"] for ref_id in staked["refs"]})


class ExistingRowsD18Test(unittest.TestCase, StakingData):
    """D18: EigenLayer, Lido and Babylon as the triage confirmed them."""

    def code_url(self, ref_id: str) -> str:
        ref = self.refs[ref_id]
        self.assertEqual(ref["kind"], "code", ref_id)
        self.assertRegex(ref["url"], PINNED_COMMIT, f"{ref_id} is pinned to a commit")
        if SOURCE_FILE.search(ref["url"]):
            self.assertRegex(ref["url"], PINNED_LINES, f"{ref_id} is source code pinned with its lines")
        return ref["url"]

    def test_eigenlayer_today_has_both_certificate_paths(self):
        eigenlayer = self.entries["eigenlayer"]
        self.assertLessEqual({"bn254", "ecdsa-secp256k1"}, set(eigenlayer["today"]))
        cited_files = {self.code_url(ref_id).split("#")[0].rsplit("/", 1)[1]
                       for ref_id in cited_ids(eigenlayer) if self.refs.get(ref_id, {}).get("kind") == "code"}
        self.assertLessEqual({"ECDSACertificateVerifier.sol", "BN254CertificateVerifier.sol"}, cited_files)

    def test_eigenlayer_signature_checker_detail_is_pinned(self):
        details = [d for d in self.entries["eigenlayer"]["details"] if "OpenZeppelin's SignatureChecker" in d["text"]]
        self.assertEqual(len(details), 1)
        self.assertIn("[[std:erc-1271]]", details[0]["text"])
        for ref_id in details[0]["refs"]:
            self.code_url(ref_id)

    def test_every_eigenlayer_code_reference_is_pinned(self):
        for ref_id in cited_ids(self.entries["eigenlayer"]):
            if self.refs.get(ref_id, {}).get("kind") == "code":
                with self.subTest(ref=ref_id):
                    self.code_url(ref_id)

    def test_lido_dvt_threshold_bls_is_sourced(self):
        """Lido's Simple DVT module is cited from Lido's code; the threshold BLS itself sits on the SSV and Obol rows,
        each cited from the DVT project's own docs or code."""
        lido = self.entries["lido"]
        simple_dvt = [d for d in lido["details"] if "Simple DVT" in d["text"]]
        self.assertEqual(len(simple_dvt), 1)
        lido_code = [self.code_url(r) for r in simple_dvt[0]["refs"] if self.refs[r]["kind"] == "code"]
        self.assertTrue(any(url.startswith("https://github.com/lidofinance/") for url in lido_code))
        self.assertLessEqual({("staking", "ssv"), ("staking", "obol")},
                             {(link["category"], link["id"]) for link in lido["see_also"]})
        for entry_id in ("ssv", "obol"):
            staked = self.entries[entry_id]["layers"]["staked"]
            with self.subTest(entry=entry_id):
                self.assertIn("threshold", staked["text"])
                self.assertIn("BLS12-381", staked["text"])
                self.assertTrue({self.refs[r]["kind"] for r in staked["refs"]} & {"code", "official"})

    def test_babylon_stays_none_with_the_sunset_proposal_dated(self):
        babylon = self.entries["babylon"]
        self.assertEqual({cell["level"] for cell in babylon["layers"].values()}, {"none"})
        milestone = babylon["milestone"]
        forum = [r for r in milestone["refs"] if self.refs[r]["url"].startswith("https://forum.babylon.foundation/")]
        self.assertEqual(len(forum), 1, "the sunset proposal is cited from Babylon's forum")
        self.assertIn("sunset", milestone["text"])
        self.assertRegex(milestone["text"], READ_DATE)

    def test_babylon_figures_cite_the_api_and_media(self):
        """Second picks: the staked BTC figure from Babylon's own API (official), the fall from two media articles."""
        figures = [d for d in self.entries["babylon"]["details"] if re.search(r"\d[\d,]* BTC", d["text"])]
        self.assertEqual(len(figures), 1)
        kinds = [self.refs[r]["kind"] for r in figures[0]["refs"]]
        self.assertEqual(kinds.count("media"), 2)
        self.assertIn("official", kinds)
        for ref_id in figures[0]["refs"]:
            if self.refs[ref_id]["kind"] == "official":
                self.assertIn("babylonlabs.io", self.refs[ref_id]["url"])


class FirstGapCountsTest(unittest.TestCase, StakingData):
    """D46: the first gap counts the rows from the merged data."""

    def setUp(self):
        self.text = self.category["gaps"][0]["text"]

    def test_total_is_the_row_count(self):
        self.assertEqual(int(FIRST_GAP_TOTAL.search(self.text).group(1)), len(self.entries))

    def test_rest_is_the_rows_with_no_plan(self):
        with_plan = [entry for entry in self.entries.values()
                     if any(cell["level"] != "none" for cell in entry["layers"].values())]
        self.assertEqual(int(FIRST_GAP_REST.search(self.text).group(1)), len(self.entries) - len(with_plan))
        for entry in with_plan:
            with self.subTest(entry=entry["id"]):
                self.assertIn(entry["name"].split()[0], self.text, "a row with a plan is named in the gap")

    def test_no_row_uses_post_quantum_keys_yet(self):
        levels = {cell["level"] for entry in self.entries.values() for cell in entry["layers"].values()}
        self.assertFalse(levels & IN_USE_LEVELS)


if __name__ == "__main__":
    unittest.main()
