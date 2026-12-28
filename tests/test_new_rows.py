"""Rows added in plan pq-readability-hw-staking by seat4, and the chain rows of P2.

- Hardware wallets GridPlus Lattice1, NGRAVE, SafePal and ELLIPAL (log D154): each layer "none (searched <date>)".
- Those four and the staking rows cbETH, wBETH, Jito, Marinade, Symbiotic and Lombard (log D155): every reference
  they cite is code pinned to a commit with lines, a verified source on Sourcify (log D159), or the project's own
  pages. The staking layer rules themselves are checked in tests/test_staking.py.
- Software wallets Q-Proof (log D158): at research, its code pinned to commit a87198d with lines, linked from Bitcoin.
- Blockchains (log D157, D158): Dash, Robinhood Chain and Aster at the levels the log states, Dogecoin's accounts at
  research, and Bitcoin's consensus n/a because Nakamoto consensus uses no signatures.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from pqsite import sitedata
from pqsite.render import category as category_page

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

# ELLIPAL left this set on 2026-12-17 (pq-plan74#D215): it published a dated roadmap, so its coin-keys
# layer is no longer "none". Its two remaining "none" layers are checked by the category's own rules.
HARDWARE_ROWS = ("gridplus", "ngrave", "safepal")
STAKING_ROWS = ("cbeth", "wbeth", "jito", "marinade", "symbiotic", "lombard")
# A GitHub link pinned to a full commit, with a line or a line range.
PINNED_GITHUB = re.compile(r"^https://github\.com/[^/]+/[^/]+/blob/[0-9a-f]{40}/[^#]+#L\d+(?:-L\d+)?$")
# Log D159: a contract's verified source on Sourcify, by chain id and address.
SOURCIFY_CONTRACT = re.compile(r"^https://repo\.sourcify\.dev/\d+/0x[0-9a-fA-F]{40}$")
Q_PROOF_COMMIT = "a87198d"
Q_PROOF_CODE = re.compile(
    r"^https://github\.com/timechainimmortality/q-proof/blob/" + Q_PROOF_COMMIT + r"[0-9a-f]{33}/[^#]+#L\d+(?:-L\d+)?$"
)
REF_ID = re.compile(r"\b[A-Z]{2}-\d{4,}\b")


def load_site() -> sitedata.Site:
    return sitedata.load(DATA_DIR, ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def rows_of(site: sitedata.Site, category_id: str) -> dict[str, dict]:
    return {entry["id"]: entry for entry in site.categories[category_id]["entries"]}


def cited_refs(entry: dict) -> set[str]:
    """Every reference id a row cites anywhere: its cells, uses, milestone and details, as `refs` or `[[…]]`."""
    found: set[str] = set()

    def walk(value):
        if isinstance(value, dict):
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, str):
            found.update(REF_ID.findall(value))

    walk({key: value for key, value in entry.items() if key not in ("id", "url", "name")})
    return found


def site_domain(url: str) -> str:
    host = urlsplit(url).hostname or ""
    return host.removeprefix("www.")


class SeatFourRowsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.hardware = rows_of(cls.site, "hardware-wallets")
        cls.staking = rows_of(cls.site, "staking")

    def test_the_rows_exist(self):
        self.assertLessEqual(set(HARDWARE_ROWS), set(self.hardware))
        self.assertLessEqual(set(STAKING_ROWS), set(self.staking))

    def test_hardware_rows_say_none_searched_on_each_layer(self):
        """D154: a device with no post-quantum statement still gets its row, each layer "none (searched <date>)"."""
        layers = self.site.categories["hardware-wallets"]["layers"]
        for row_id in HARDWARE_ROWS:
            for layer in layers:
                cell = self.hardware[row_id]["layers"][layer]
                with self.subTest(row=row_id, layer=layer):
                    self.assertEqual(cell["level"], "none")
                    self.assertRegex(cell["text"], sitedata.SEARCHED_SUFFIX)

    def assert_primary_and_pinned(self, entry: dict):
        refs = cited_refs(entry)
        self.assertTrue(refs, "the row cites nothing")
        own_domain = site_domain(entry["url"])
        for ref_id in sorted(refs):
            ref = self.site.refs[ref_id]
            with self.subTest(row=entry["id"], ref=ref_id, url=ref["url"]):
                if ref["kind"] == "code":
                    self.assertTrue(
                        PINNED_GITHUB.match(ref["url"]) or SOURCIFY_CONTRACT.match(ref["url"]),
                        "code must be pinned to a commit with lines, or a verified source on Sourcify",
                    )
                else:
                    self.assertEqual(ref["kind"], "official")
                    domain = site_domain(ref["url"])
                    self.assertTrue(domain == own_domain or domain.endswith("." + own_domain), f"not on {own_domain}")

    def test_hardware_references_are_pinned_code_or_the_makers_pages(self):
        for row_id in HARDWARE_ROWS:
            self.assert_primary_and_pinned(self.hardware[row_id])

    def test_staking_references_are_pinned_code_sourcify_or_the_projects_pages(self):
        for row_id in STAKING_ROWS:
            self.assert_primary_and_pinned(self.staking[row_id])


class QProofRowTest(unittest.TestCase):
    """Log D158 (plan #69 D57): a research row, from the q-proof repository at commit a87198d."""

    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.row = rows_of(cls.site, "software-wallets")["q-proof"]

    def test_at_research(self):
        for layer, cell in self.row["layers"].items():
            with self.subTest(layer=layer):
                self.assertEqual(cell["level"], "research")
        for use in self.row.get("uses", []):
            self.assertEqual(use["status"], "research")

    def test_code_references_are_pinned_to_a87198d_with_lines(self):
        code_refs = [self.site.refs[ref_id] for ref_id in sorted(cited_refs(self.row)) if self.site.refs[ref_id]["kind"] == "code"]
        self.assertTrue(code_refs)
        for ref in code_refs:
            with self.subTest(ref=ref["id"]):
                self.assertRegex(ref["url"], Q_PROOF_CODE)

    def test_the_row_says_what_it_does_not_do(self):
        """D158: a spend without the shadow signature still confirms; standing is a convention; a check reveals the key."""
        status = self.row["layers"]["status"]["text"]
        self.assertIn("still confirms", status)
        details = " ".join(detail["text"] for detail in self.row["details"])
        self.assertIn("social convention, not a Bitcoin rule", details)
        self.assertIn("learns the coin's public key", details)

    def test_bitcoin_links_the_row(self):
        bitcoin = rows_of(self.site, "chains")["bitcoin"]
        self.assertIn({"category": "software-wallets", "id": "q-proof"}, bitcoin.get("see_also", []))
        self.assertIn("software-wallets.html#row-q-proof", category_page.render(self.site)["chains.html"])


class ChainRowsTest(unittest.TestCase):
    """Log D157 (new rows and Dogecoin) and D158 (Bitcoin's consensus wording)."""

    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.chains = rows_of(cls.site, "chains")

    def levels(self, row_id: str) -> dict[str, str]:
        return {layer: cell["level"] for layer, cell in self.chains[row_id]["layers"].items()}

    def test_new_rows_at_the_logged_levels(self):
        # Log D238: Dash's consensus was `none` for want of a source until Dash Core Group published its
        # two-release plan on 5 Dec 2026 and opened the masternode-keys DIP, so it is now `planned`.
        # D448: Robinhood Chain was `none` on both layers until Robinhood adopted Arbitrum's roadmap in its own
        # words on 22 Dec 2026, so it now takes that roadmap's `planned`.
        expected = {
            "dash": {"accounts": "planned", "consensus": "planned"},
            "robinhood-chain": {"accounts": "planned", "consensus": "planned"},
            "aster": {"accounts": "planned", "consensus": "none"},
        }
        for row_id, levels in expected.items():
            with self.subTest(row=row_id):
                self.assertIn(row_id, self.chains)
                self.assertEqual(self.levels(row_id), levels)

    def test_dash_plans_a_two_release_upgrade_beyond_platform_identity_keys(self):
        """Log D238: this asserted that the accounts cell began "Dash Platform identity keys only" until
        18 Dec 2026, when that became untrue: Dash Core Group's plan covers Dash Core addresses as well.
        What the row must keep is the pair of releases and the fact that migration is voluntary, which is
        what holds the level at Planned rather than higher."""
        dash = self.chains["dash"]
        accounts = dash["layers"]["accounts"]["text"]
        consensus = dash["layers"]["consensus"]["text"]
        self.assertIn("25.1", accounts)
        self.assertIn("voluntary", accounts)
        self.assertIn("25.0", consensus)
        self.assertIn("BLS24-509", consensus)
        # Platform's identity keys are still in the row, demoted to a detail rather than dropped.
        self.assertTrue(any("Platform identity keys" in detail["text"] for detail in dash["details"]))

    def test_robinhood_chain_links_arbitrum(self):
        self.assertIn({"category": "chains", "id": "arbitrum"}, self.chains["robinhood-chain"].get("see_also", []))

    def test_aster_plan_rests_on_its_own_post_on_x(self):
        cell = self.chains["aster"]["layers"]["accounts"]
        kinds = {self.site.refs[ref_id]["kind"] for ref_id in cell["refs"]}
        self.assertEqual(kinds, {"x"})
        for ref_id in cell["refs"]:
            self.assertTrue(self.site.refs[ref_id]["url"].startswith("https://x.com/Aster_DEX/"))

    def test_dogecoin_accounts_at_research(self):
        self.assertEqual(self.levels("dogecoin")["accounts"], "research")

    def test_bitcoin_consensus_is_na_and_uses_no_signatures(self):
        cell = self.chains["bitcoin"]["layers"]["consensus"]
        self.assertEqual(cell["level"], "na")
        self.assertIn("uses no signatures", cell["text"])


if __name__ == "__main__":
    unittest.main()
