"""Every scheme a row lists in `today` is named in the row's own text, with a citation.

Same matching rule as tests/test_scheme_text.py (N4, on main) uses for `schemes`: the
row's own text is its layer cells and its details, and a scheme counts as named when its
id appears as a term marker ({{ecdsa}}, {{ecdsa|ECDSA}}), when its id or display name
appears, or when one of its family words appears (e.g. "secp256k1", "Ed25519").

The cell or detail that names the scheme must cite a reference: at least one of them has
non-empty `refs`.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Ids and the words that name them in prose.
FAMILY_WORDS = {
    "hash-based-other": ["hash-based", "xmss-like", "sphincs", "wots", "lamport", "bonsai",
                         "quantumroot", "leansphincs", "leanxmss", "shrincs"],
    # D388: the catch-all for a chain's own lattice signatures, as hash-based-other is for hash-based ones.
    "lattice-other": ["lattice", "pqringct", "pqringctx"],
    "ecdsa-secp256k1": ["ecdsa", "secp256k1"],
    "ecdsa-p256": ["p-256", "p256", "secp256r1"],
    "ecdsa-stark-curve": ["stark curve", "stark-curve"],
    "eddsa-ed25519": ["ed25519", "eddsa"],
    "schnorr-secp256k1": ["schnorr"],
    # As in tests/test_scheme_text.py: a deployed Falcon is written by its own name, never
    # linked to the FN-DSA entry (plan #73 D79, M6), so the prose names it "Falcon".
    "fn-dsa": ["falcon"],
    "sr25519": ["sr25519"],
    "bls12-381": ["bls12-381", "bls"],
}


# Rows whose scheme is named but no primary source naming it was found: Plume's own
# documentation (checked 2026-12-11) never names its signature scheme. Remove a row
# from this set once a cited sentence names the scheme.
UNCITED_GAPS = {("chains", "plume", "ecdsa-secp256k1")}


def _names(scheme: str, algorithms: dict) -> set[str]:
    names = {scheme, "{{" + scheme, algorithms.get(scheme, {}).get("name", "")}
    names |= set(FAMILY_WORDS.get(scheme, []))
    return {n.lower() for n in names if n}


def _pieces(entry: dict) -> list[dict]:
    return list(entry["layers"].values()) + list(entry.get("details", []))


class TodayTextTest(unittest.TestCase):
    def setUp(self):
        self.algorithms = {a["id"]: a for a in
                           json.loads((ROOT / "data/algorithms.json").read_text())}
        self.rows = []
        for path in sorted((ROOT / "data/categories").glob("*.json")):
            category = json.loads(path.read_text())
            for entry in category["entries"]:
                self.rows.append((category["id"], entry))

    def test_every_today_scheme_is_named_in_its_row(self):
        missing = []
        for cat, entry in self.rows:
            text = " ".join(p.get("text", "") for p in _pieces(entry)).lower()
            for scheme in entry.get("today", []):
                if not any(name in text for name in _names(scheme, self.algorithms)):
                    missing.append(f"{cat}/{entry['id']}: {scheme}")
        self.assertEqual(missing, [], "today schemes not named in the row's text")

    def test_the_text_naming_a_today_scheme_cites_a_reference(self):
        uncited = []
        for cat, entry in self.rows:
            for scheme in entry.get("today", []):
                names = _names(scheme, self.algorithms)
                naming = [p for p in _pieces(entry)
                          if any(n in p.get("text", "").lower() for n in names)]
                if naming and not any(p.get("refs") for p in naming):
                    uncited.append((cat, entry["id"], scheme))
        self.assertEqual(sorted(set(uncited) - UNCITED_GAPS), [],
                         "today schemes named only in uncited text")
        self.assertEqual(sorted(UNCITED_GAPS - set(uncited)), [],
                         "a gap is now cited: remove it from UNCITED_GAPS")


if __name__ == "__main__":
    unittest.main()
