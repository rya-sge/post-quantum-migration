"""Every scheme a row lists in `schemes` is named in the row's own text (N4).

The row's own text is its layer cells and its details. A scheme counts as named when
its id appears as a term marker ({{ml-dsa}}, {{ml-dsa|ML-DSA-65}}), when its id or
display name appears, or, for the family ids that have no single name, when one of
the family's words appears (e.g. "hash-based", "STARK", "FHE").
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Family ids and the words that name a member of the family in prose.
FAMILY_WORDS = {
    "hash-based-other": ["hash-based", "xmss-like", "sphincs", "wots", "lamport", "bonsai",
                         "quantumroot", "leansphincs", "leanxmss", "shrincs"],
    "hash-based-proofs": ["stark", "hash-based", "binius", "jolt", "fri"],
    # D388: the catch-all for a chain's own lattice signatures, as hash-based-other is for hash-based ones.
    "lattice-other": ["lattice", "pqringct", "pqringctx"],
    "lattice-fhe": ["fhe", "bfv", "tfhe"],
    "fn-dsa": ["falcon"],
    "ml-dsa": ["dilithium"],
    "ml-kem": ["kyber"],
    "slh-dsa": ["sphincs"],
}


def _names(scheme: str, algorithms: dict) -> set[str]:
    names = {scheme, "{{" + scheme, algorithms.get(scheme, {}).get("name", "")}
    names |= set(FAMILY_WORDS.get(scheme, []))
    return {n.lower() for n in names if n}


class SchemeTextTest(unittest.TestCase):
    def test_every_scheme_is_named_in_its_row(self):
        algorithms = {a["id"]: a for a in json.loads((ROOT / "data/algorithms.json").read_text())}
        missing = []
        for path in sorted((ROOT / "data/categories").glob("*.json")):
            category = json.loads(path.read_text())
            for entry in category["entries"]:
                text = " ".join(cell.get("text", "") for cell in entry["layers"].values())
                text += " " + " ".join(d["text"] for d in entry.get("details", []))
                text = text.lower()
                for scheme in entry.get("schemes", []):
                    if not any(name in text for name in _names(scheme, algorithms)):
                        missing.append(f"{category['id']}/{entry['id']}: {scheme}")
        self.assertEqual(missing, [], "schemes not named in the row's text")


if __name__ == "__main__":
    unittest.main()
