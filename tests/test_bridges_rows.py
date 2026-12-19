"""Bridge rows (plan pq-guidance-bridges D29, D30, D35, D46; log D130): what each row's `today` rests on, what an
empty `today` says instead, the zk-rollup bridges linked to their Rollup proofs rows both ways, the on-chain reads
cited with a chain and a block in the title and the address's explorer or Sourcify page as the link (log D159),
and the ecdsa-p384 page that the Base row links to.

The bridges count (25) is checked in tests/test_data.py (EXPECTED_ENTRY_COUNTS) and not repeated here.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from pqsite import sitedata
from pqsite.render import algorithms, category
from tests.test_today_text import _names

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

# Source-code hosts, and a link pinned to a commit with lines (`/blob/<sha>/…#L12-L34`, GitLab `/-/blob/<sha>/…#L12-34`).
REPO_HOSTS = {"github.com", "gitlab.com"}
PINNED_LINES = re.compile(r"/(?:-/)?blob/[0-9a-f]{7,40}/[^#]+#L\d+(?:-L?\d+)?$")
# D29: when no verifier code is public, an official source and a detail that says so.
NO_PUBLIC_CODE = "no public verifier code"
# D30: an empty `today` says what the verifier checks instead, or that no source names the scheme.
INSTEAD = (
    re.compile(r"checks no signature", re.IGNORECASE),
    re.compile(r"names? no (?:key |signature )?scheme[^.]*, so none is listed", re.IGNORECASE),
)

# A `today` id named only in a detail that cites documentation, while the pinned verifier code sits in another
# detail of the same row. The IBC light client checks whatever key type the counterparty chain uses (BR-0287 is
# key-type agnostic), so the scheme rests on the Cosmos docs and the Cosmos row; citing BR-0287 beside "Ed25519"
# would not show it. Remove the entry only when code that fixes the Hub's key type is cited in that detail.
TODAY_CODE_ELSEWHERE = {
    ("ibc", "eddsa-ed25519"): "Ed25519 is named beside the Cosmos docs (BR-0251) and the Cosmos row (CH-0030); the "
                              "key-type-agnostic light-client check (BR-0287) is cited in the detail before it",
}

ZK_ROLLUP_BRIDGES = ("linea", "scroll", "zksync", "polygon-zkevm")

# Chains an on-chain read may name (D46). The address read is the one in the explorer link; a title may name the
# contract instead of repeating it.
READ_CHAINS = ("Ethereum", "BNB Chain", "Monad", "HyperEVM", "Tempo", "Robinhood Chain", "Arc", "Plasma",
               "Avalanche C-Chain", "Tron", "Ronin", "Cosmos Hub")
BLOCK = re.compile(r"\b(?:block|height) \d{5,}\b")
EXPLORER_PATH = re.compile(r"/(?:#/)?(?:address|contract)/(?:0x[0-9a-fA-F]{40}|T[1-9A-HJ-NP-Za-km-z]{33})\b")
# Log D159: a contract's verified source may be linked on Sourcify instead, by chain id and address; the title
# names the same chain id, as "(56)".
SOURCIFY_PAGE = re.compile(r"^https://repo\.sourcify\.dev/(?P<chain_id>\d+)/0x[0-9a-fA-F]{40}$")
# Reads that are not of a contract: their own reason. Remove an entry when the reference changes.
READ_NOT_A_CONTRACT = {
    "BR-0288": "Cosmos Hub IBC client state, read from the public REST endpoint: a client id, no contract address",
}


def read(relative: str):
    return json.loads((DATA / relative).read_text(encoding="utf-8"))


def cited_ids(detail: dict) -> set[str]:
    return set(detail.get("refs", [])) | set(sitedata.REF_MARKER.findall(detail.get("text", "")))


def is_pinned_code(ref: dict) -> bool:
    url = ref.get("url", "")
    return ref.get("kind") == "code" and urlsplit(url).netloc in REPO_HOSTS and bool(PINNED_LINES.search(url))


def today_backing(entry: dict, scheme: str, refs: dict, algos: dict) -> bool:
    """D29: a detail names `scheme` and cites pinned code with lines, or an official source and says no verifier
    code is public."""
    names = _names(scheme, algos)
    for detail in entry.get("details", []):
        text = detail.get("text", "").lower()
        if not any(name in text for name in names):
            continue
        cited = [refs[ref_id] for ref_id in cited_ids(detail) if ref_id in refs]
        if any(is_pinned_code(ref) for ref in cited):
            return True
        if NO_PUBLIC_CODE in text and any(ref.get("kind") == "official" for ref in cited):
            return True
    return False


def chain_reads(refs: dict) -> dict[str, dict]:
    """The on-chain reads (D46): code references whose link is not a source-code host."""
    return {ref_id: ref for ref_id, ref in refs.items()
            if ref.get("kind") == "code" and urlsplit(ref.get("url", "")).netloc not in REPO_HOSTS}


class BridgeRowsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = {entry["id"]: entry for entry in read("categories/bridges.json")["entries"]}
        cls.refs = {ref["id"]: ref for ref in read("references/bridges.json")}
        cls.algos = {algo["id"]: algo for algo in read("algorithms.json")}

    def test_each_today_id_is_named_beside_its_verifier_code(self):
        missing = set()
        for row_id, entry in self.rows.items():
            for scheme in entry.get("today", []):
                if not today_backing(entry, scheme, self.refs, self.algos):
                    missing.add((row_id, scheme))
        self.assertEqual(sorted(missing - set(TODAY_CODE_ELSEWHERE)), [],
                         "a today id is not named in a detail citing pinned code (#Lx-Ly) or an official source "
                         "with 'no public verifier code' (D29)")
        self.assertEqual(sorted(set(TODAY_CODE_ELSEWHERE) - missing), [],
                         "now backed by its own detail: remove it from TODAY_CODE_ELSEWHERE")

    def test_an_empty_today_says_what_is_checked_instead(self):
        empty = [row_id for row_id, entry in self.rows.items() if not entry.get("today")]
        self.assertTrue(empty, "no row with an empty today: the rule checks nothing")
        for row_id in empty:
            with self.subTest(row=row_id):
                saying = [detail for detail in self.rows[row_id].get("details", [])
                          if any(pattern.search(detail.get("text", "")) for pattern in INSTEAD)]
                self.assertTrue(saying, "no detail says what the verifier checks instead (D30)")
                self.assertTrue(any(cited_ids(detail) for detail in saying), "the detail cites nothing")

    def test_zk_rollup_bridges_and_their_rollup_rows_link_both_ways(self):
        rollups = {entry["id"]: entry for entry in read("categories/rollup-proofs.json")["entries"]}
        site = sitedata.load(DATA, ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        pages = category.render(site)
        for row_id in ZK_ROLLUP_BRIDGES:
            with self.subTest(row=row_id):
                self.assertEqual(self.rows[row_id].get("today"), [], "a zk-rollup bridge keeps today empty (D30)")
                self.assertIn({"category": "rollup-proofs", "id": row_id}, self.rows[row_id].get("see_also", []))
                self.assertIn({"category": "bridges", "id": row_id}, rollups[row_id].get("see_also", []))
                self.assertTrue(any("Rollup proofs" in detail.get("text", "")
                                    for detail in self.rows[row_id].get("details", [])),
                                "no detail points to the Rollup proofs row (D30)")
                bridge_row = re.search(rf'<tr id="row-{row_id}".*?</tr>', pages["bridges.html"], re.DOTALL)
                rollup_row = re.search(rf'<tr id="row-{row_id}".*?</tr>', pages["rollup-proofs.html"], re.DOTALL)
                self.assertIn(f'href="rollup-proofs.html#row-{row_id}"', bridge_row.group(0))
                self.assertIn(f'href="bridges.html#row-{row_id}"', rollup_row.group(0))

    def test_chain_reads_name_a_chain_an_address_and_a_block(self):
        reads = chain_reads(self.refs)
        self.assertGreaterEqual(len(reads), 20, "fewer on-chain reads than the rows cite: the filter broke")
        for ref_id, ref in reads.items():
            with self.subTest(ref=ref_id):
                title, url = ref["title"], ref["url"]
                self.assertTrue(any(chain in title for chain in READ_CHAINS), "no chain named in the title")
                self.assertRegex(title, BLOCK, "no block number in the title")
                self.assertTrue(url.startswith("https://"), "not an https link")
                self.assertRegex(ref.get("accessed", ""), r"^\d{4}-\d{2}-\d{2}$", "a read without its access date")
                if ref_id in READ_NOT_A_CONTRACT:
                    continue
                sourcify = SOURCIFY_PAGE.match(url)
                if sourcify:
                    self.assertIn(f"({sourcify['chain_id']})", title, "the Sourcify chain id is not the title's chain")
                    continue
                self.assertRegex(url, EXPLORER_PATH, "not an explorer or Sourcify page of an address")
        self.assertEqual(sorted(set(READ_NOT_A_CONTRACT) - set(reads)), [],
                         "no longer a read: remove it from READ_NOT_A_CONTRACT")

    def test_the_base_row_links_the_ecdsa_p384_page(self):
        self.assertIn("ecdsa-p384", self.rows["base"]["today"])
        self.assertIn("ecdsa-p384", self.algos)
        site = sitedata.load(DATA, ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        algorithm_pages = algorithms.render(site)
        page = algorithm_pages.get("algorithms/ecdsa-p384.html", "")
        self.assertIn("<h1>", page)
        self.assertIn("P-384", page)
        self.assertIn('href="../algorithms/ecdsa-p384.html"', algorithm_pages["algorithms/index.html"])
        base_row = re.search(r'<tr id="row-base".*?</tr>', category.render(site)["bridges.html"], re.DOTALL)
        self.assertIn('href="algorithms/ecdsa-p384.html"', base_row.group(0))


if __name__ == "__main__":
    unittest.main()
