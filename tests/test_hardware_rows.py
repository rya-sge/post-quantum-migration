"""The hardware wallets page (plan pq-readability-hw-staking D14, D16, D31, D35, D38, D46; log D120, D159).

Coin keys come first, in the layers and in the intro; the eight new rows are each cited or a dated "none"; their
`today` lists what the coin keys sign with; the page's code references are pinned to a commit with lines; the
no-roadmap gap names exactly the rows with no roadmap; and no reference on the site links Etherscan.

The hardware-wallets row count is checked in tests/test_data.py (EXPECTED_ENTRY_COUNTS) and not repeated here.
"""

from __future__ import annotations

import re
import unittest
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from pqsite import sitedata
from pqsite.render import category
from tests.test_today_text import _names

ROOT = Path(__file__).resolve().parents[1]
PAGE = "hardware-wallets"
REF_PREFIX = "HW-"

# D14: the column that tells whether the funds are protected comes first.
LAYER_ORDER = ["coin-keys", "integrity", "channel"]
COIN_KEYS_ITEM = "Coin keys (signing transactions)"
COIN_KEYS_ITEM_SAYS = "whether the funds themselves are protected"

# D16: the rows added in P1.
D16_ROWS = ("passport", "seedsigner", "onekey", "bitkey", "gridplus", "ngrave", "safepal", "ellipal")
SEARCHED_DATE = re.compile(r"\(searched (\d{4}-\d{2}-\d{2})\)")

# D38: `today` comes from the device's code or docs. These rows cite only the vendor's home page, which names no
# scheme, so `today` stays empty (agreed in P3 of plan pq-readability-hw-staking). Remove a row once a cited
# source names its scheme.
TODAY_NOT_NAMED = {
    "ngrave": "the cited source (NGRAVE's site, HW-0054) names no signature scheme",
    "safepal": "the cited source (SafePal's site, HW-0055) names no signature scheme",
    "ellipal": "the cited source (ELLIPAL's site, HW-0056) names no signature scheme",
}

# D31 (log D120): a code reference links a file at the commit read, with lines; never a branch.
REPO_HOSTS = {"github.com", "gitlab.com"}
PINNED_FILE_WITH_LINES = re.compile(r"^/[^/]+/[^/]+/(?:-/)?blob/[0-9a-f]{40}/[^#]+$")
LINES = re.compile(r"^L\d+(?:-L?\d+)?$")
PINNED_FOLDER = re.compile(r"^/[^/]+/[^/]+/(?:-/)?tree/[0-9a-f]{40}/[^#?]+$")
# Log D120 asks for lines only where lines support the claim, and a folder has none (agreed in P3 of plan
# pq-readability-hw-staking). Remove an entry when its reference links a file.
FOLDER_AT_COMMIT = {
    "HW-0017": "PQ1's deployment records: the claim is the folder of records, one file per deployment, not lines",
}

# D46: the gap that lists the rows with no roadmap, and a row's milestone when it has none at all. "No dated …"
# (a stated intention) and "No post-quantum roadmap for coin keys …" (a live layer elsewhere) are not this.
NO_ROADMAP_GAP = re.compile(r"^(?P<names>.+?) have no official post-quantum roadmap\b")
NO_ROADMAP_MILESTONE = re.compile(r"^No (?:official |post-quantum )?roadmap found\b")

# Log D159: on-chain values are read on a node, contract code linked on Sourcify or Blockscout.
ETHERSCAN = "etherscan.io"


def load_site():
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def cited_ids(piece: dict) -> set[str]:
    return set(piece.get("refs", [])) | set(sitedata.REF_MARKER.findall(sitedata.plain_join(piece.get("text", ""))))


def gap_names(lead: str) -> list[str]:
    """'A, B, C and D' -> ['A', 'B', 'C', 'D']."""
    head, _, last = lead.rpartition(" and ")
    return [name.strip() for name in head.split(",")] + [last.strip()] if head else [lead.strip()]


def row_named(name: str, rows: dict) -> list[str]:
    return [row_id for row_id, entry in rows.items()
            if entry["name"] == name or entry["name"].startswith(name + " ")]


def is_on_etherscan(url: str) -> bool:
    host = urlsplit(url).netloc.lower()
    return host == ETHERSCAN or host.endswith("." + ETHERSCAN)


class HardwareRowsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.site = load_site()
        cls.category = cls.site.categories[PAGE]
        cls.rows = {entry["id"]: entry for entry in cls.category["entries"]}
        cls.page = category.render(cls.site)[f"{PAGE}.html"]

    # D14 ---------------------------------------------------------------------------------------------------------

    def test_coin_keys_is_the_first_layer_of_the_data_and_the_table(self):
        self.assertEqual(self.category["layers"], LAYER_ORDER)
        for row_id, entry in self.rows.items():
            with self.subTest(row=row_id):
                self.assertEqual(set(entry["layers"]), set(LAYER_ORDER), "a row's layers differ from the page's")
        header = re.search(r"<thead>.*?</thead>", self.page, re.DOTALL).group(0)
        columns = [header.index(f">{category.LAYER_LABELS[layer]}<") for layer in LAYER_ORDER]
        self.assertEqual(columns, sorted(columns), "the table does not show coin keys, integrity, channel in order")

    def test_the_intro_opens_on_the_coin_keys_item(self):
        intro = self.category["intro"]
        self.assertTrue(intro[0].startswith(COIN_KEYS_ITEM), "the coin-keys item is not first (D14)")
        self.assertIn(COIN_KEYS_ITEM_SAYS, intro[0], "the item no longer says what the column tells")
        self.assertEqual(sum(item.startswith(COIN_KEYS_ITEM) for item in intro), 1, "the item was copied, not moved")
        self.assertIn(f'<p class="lead">{COIN_KEYS_ITEM}', self.page)

    # D16, D35, D38 -----------------------------------------------------------------------------------------------

    def test_the_d16_rows_exist(self):
        self.assertEqual(sorted(set(D16_ROWS) - set(self.rows)), [], "a D16 row is missing")

    def test_each_d16_layer_is_cited_or_a_dated_none(self):
        for row_id in D16_ROWS:
            entry = self.rows[row_id]
            for layer in LAYER_ORDER:
                cell = entry["layers"][layer]
                with self.subTest(row=row_id, layer=layer):
                    cited = cited_ids(cell)
                    self.assertEqual(sorted(cited - set(self.site.refs)), [], "a cited reference does not exist")
                    if not cited:
                        self.assertEqual(cell["level"], "none", "an uncited cell above 'none' (D35)")
                        self.assertRegex(cell["text"], sitedata.SEARCHED_SUFFIX)
                    for searched in SEARCHED_DATE.findall(cell["text"]):
                        self.assertLessEqual(date.fromisoformat(searched), date.fromisoformat(entry["as_of"]),
                                             "searched after the row's as_of")

    def test_d16_today_lists_what_the_coin_keys_sign_with(self):
        for row_id in D16_ROWS:
            entry = self.rows[row_id]
            coin_keys = entry["layers"]["coin-keys"]
            text = coin_keys["text"].lower()
            with self.subTest(row=row_id):
                if row_id in TODAY_NOT_NAMED:
                    self.assertEqual(entry["today"], [], "now filled: remove it from TODAY_NOT_NAMED")
                    continue
                self.assertTrue(entry["today"], "an empty today with no reason (D38)")
                self.assertTrue(cited_ids(coin_keys), "the coin-keys cell naming the schemes cites nothing")
                for scheme in entry["today"]:
                    self.assertTrue(self.site.algorithms[scheme]["family"].startswith("classical"),
                                    f"{scheme} in today: post-quantum code that is not coin signing goes in "
                                    "its own layer (D38)")
                    self.assertTrue(any(name in text for name in _names(scheme, self.site.algorithms)),
                                    f"{scheme} is not named in the coin-keys cell")
        self.assertEqual(sorted(set(TODAY_NOT_NAMED) - set(D16_ROWS)), [], "not a D16 row")

    # D31 ---------------------------------------------------------------------------------------------------------

    def test_code_references_link_a_file_at_a_commit_with_lines(self):
        cited_here = set(re.findall(r'id="ref-([^"]+)"', self.page))
        code = {ref_id: self.site.refs[ref_id] for ref_id in cited_here
                if ref_id.startswith(REF_PREFIX) and self.site.refs[ref_id].get("kind") == "code"}
        self.assertGreaterEqual(len(code), 30, "fewer code references than the page cites: the filter broke")
        for ref_id, ref in sorted(code.items()):
            url = urlsplit(ref["url"])
            with self.subTest(ref=ref_id):
                self.assertEqual(url.scheme, "https")
                self.assertIn(url.netloc, REPO_HOSTS, "a code reference off a source-code host")
                if ref_id in FOLDER_AT_COMMIT:
                    self.assertRegex(url.path, PINNED_FOLDER, "not a folder at a commit")
                    continue
                self.assertRegex(url.path, PINNED_FILE_WITH_LINES, "not a file at a full commit (D31)")
                self.assertRegex(url.fragment, LINES, "no #L lines (D31)")
        self.assertEqual(sorted(set(FOLDER_AT_COMMIT) - set(code)), [], "not cited: remove it from FOLDER_AT_COMMIT")

    # D46 ---------------------------------------------------------------------------------------------------------

    def test_the_no_roadmap_gap_lists_exactly_the_rows_with_no_roadmap(self):
        matches = [NO_ROADMAP_GAP.match(sitedata.plain_join(gap["text"])) for gap in self.category["gaps"]]
        leads = [match for match in matches if match]
        self.assertEqual(len(leads), 1, "not exactly one no-roadmap gap")
        listed = gap_names(leads[0]["names"])
        listed_rows = []
        for name in listed:
            with self.subTest(name=name):
                found = row_named(name, self.rows)
                self.assertEqual(len(found), 1, "the name matches no row, or several")
                listed_rows += found
        no_roadmap = sorted(row_id for row_id, entry in self.rows.items()
                            if NO_ROADMAP_MILESTONE.match(entry.get("milestone", {}).get("text", "")))
        self.assertGreaterEqual(len(no_roadmap), 2, "the milestone filter found almost nothing: it broke")
        self.assertEqual(sorted(listed_rows), no_roadmap, "the gap and the rows' milestones disagree (D46)")
        self.assertEqual(len(listed), len(set(listed)), "a row is named twice")

    # Log D159 ----------------------------------------------------------------------------------------------------

    def test_no_reference_links_etherscan(self):
        self.assertGreater(len(self.site.refs), 1000, "the references did not load")
        on_etherscan = sorted(f"{self.site.ref_files.get(ref_id, '?')}: {ref_id}"
                              for ref_id, ref in self.site.refs.items() if is_on_etherscan(ref.get("url", "")))
        self.assertEqual(on_etherscan, [], "a reference links Etherscan: link Sourcify or Blockscout (log D159)")
        self.assertTrue(is_on_etherscan("https://etherscan.io/address/0x0"))
        self.assertTrue(is_on_etherscan("https://sepolia.etherscan.io/tx/0x0"))
        self.assertFalse(is_on_etherscan("https://notetherscan.io/"))


if __name__ == "__main__":
    unittest.main()
