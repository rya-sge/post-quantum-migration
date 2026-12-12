"""Gaps added in N7 (external review of 12 Dec 2026, section 6): the facts each gap sets side by side must
still hold in the data, so a gap cannot outlive the rows it rests on."""

import json
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def read(relative: str):
    return json.loads((DATA / relative).read_text(encoding="utf-8"))


def gap(gaps: list, needle: str) -> str:
    return next(item["text"] for item in gaps if needle in item["text"])


class GapsN7Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.chains = {entry["id"]: entry for entry in read("categories/chains.json")["entries"]}
        cls.chain_gaps = read("categories/chains.json")["gaps"]
        cls.cross = read("gaps.json")

    def test_consensus_without_a_plan_follows_the_levels(self):
        text = gap(self.chain_gaps, "Consensus without a plan")
        named = {"stellar": "Stellar", "bittensor": "Bittensor", "stacks": "Stacks", "aptos": "Aptos",
                 "xrp-ledger": "XRP Ledger", "avalanche": "Avalanche"}
        for chain_id, name in named.items():
            with self.subTest(chain=chain_id):
                self.assertIn(name, text)
                layers = self.chains[chain_id]["layers"]
                self.assertIn(layers["consensus"]["level"], ("none", "planned"))
                self.assertNotIn(layers["accounts"]["level"], ("none", "na", "not-covered", "research"))
        # Monad's consensus moves to planned on the Monad Foundation's 9 Dec post (seat A of N7).
        self.assertNotIn("Monad", text)

    def test_hash_based_schemes_are_on_no_hsm_row(self):
        text = gap(self.cross, "other hash-based schemes")
        for name in ("SHRINCS", "leanSPHINCS", "Ax", "Bonsai"):
            self.assertIn(name, text)
        for entry in read("categories/hsm-kms.json")["entries"]:
            schemes = set(entry.get("schemes", [])) | {use["scheme"] for use in entry.get("uses", [])}
            with self.subTest(hsm=entry["id"]):
                self.assertFalse({s for s in schemes if any(k in s for k in ("shrincs", "sphincs", "bonsai"))}
                                 | ({"ax"} & schemes))

    def test_key_derivation_drafts_are_called_drafts(self):
        text = gap(self.cross, "Deriving post-quantum keys")
        refs = {ref["id"]: ref for ref in read("references/chains.json")}
        for ref_id in ("CH-230", "CH-231", "CH-232"):
            with self.subTest(ref=ref_id):
                self.assertIn(f"[[{ref_id}]]", text)
                self.assertIn("(Draft", refs[ref_id]["title"])
        self.assertIn("draft", text)

    def test_enclave_attestation_gap_matches_the_rows(self):
        category = read("categories/enclaves.json")
        rows = {entry["id"]: entry for entry in category["entries"]}
        text = gap(category["gaps"], "Attestation")
        for row_id in ("aws-nitro-enclaves", "azure-confidential-computing", "intel", "google-confidential-space"):
            with self.subTest(row=row_id):
                self.assertEqual(rows[row_id]["layers"]["infrastructure"]["level"], "none")
        self.assertEqual(rows["microchip"]["uses"][0]["purpose"], "attestation")
        self.assertIn("(searched 2026-12-11)", text)

    def test_finma_gap_names_chains_with_no_dated_milestone(self):
        text = gap(read("categories/custody.json")["gaps"], "FINMA")
        for chain_id, name in (("polkadot", "Polkadot"), ("cardano", "Cardano"), ("avalanche", "Avalanche"),
                               ("tezos", "Tezos")):
            with self.subTest(chain=chain_id):
                self.assertIn(name, text)
                self.assertNotIn("date", self.chains[chain_id]["milestone"])
        for chain_id in ("litecoin", "dogecoin"):
            self.assertEqual(self.chains[chain_id]["layers"]["accounts"]["level"], "none")

    def test_privacy_hndl_gap_leaves_out_aztec(self):
        text = gap(read("categories/privacy-protocols.json")["gaps"], "Harvest-now-decrypt-later")
        for name in ("Aleo", "Canton", "Midnight"):
            self.assertIn(name, text)
        self.assertNotIn("Aztec", text)


if __name__ == "__main__":
    unittest.main()
