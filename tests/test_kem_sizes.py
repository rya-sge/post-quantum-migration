"""Key-exchange (KEM) sizes compared, and the algorithm pages' size notes agreeing with both comparison tables.

The person asked for key sizes "for the different algorithms" (2026-12-12, through main): the signature table (D37)
gains a KEM table on algorithms/index.html. Every number is the one the cited source prints (D27): FIPS 203 Table 3,
HQC specification of 22 Aug 2025 Table 6, RFC 7748 (X25519) and RFC 10024 section 4 (X25519MLKEM768).

The free-text `sizes` notes on each algorithm page must say the same as the structured rows: a size the standard does
not print is "not printed" in both, never a derived total.
"""

from __future__ import annotations

import re
import unittest

from pqsite import sitedata
from pqsite.render import algorithms as algorithms_page
from tests.test_assumptions_sizes import DATA_DIR, REPO_ROOT
from tests.test_sitedata import SiteDataCase

# set name: (encapsulation key, ciphertext, shared secret) in bytes, as the sources print them.
KEM_SIZES = {
    "X25519 (Curve25519)": (32, 32, 32),
    "ML-KEM-512": (800, 768, 32), "ML-KEM-768": (1184, 1088, 32), "ML-KEM-1024": (1568, 1568, 32),
    "HQC-1": (2241, 4433, 32), "HQC-3": (4514, 8978, 32), "HQC-5": (7237, 14421, 32),
    "X25519MLKEM768 (TLS 1.3 hybrid)": (1216, 1120, 64),
}
KEM_ROW = {"set": "ML-KEM-512", "category": 1, "public_key": 800, "ciphertext": 768, "shared_secret": 32,
           "refs": ["AL-0001"]}
# The quantity a note segment names, and the row field it must agree with.
SEGMENT_FIELDS = {"public key": "public_key", "signature": "signature",
                  "encapsulation key": "public_key", "ciphertext": "ciphertext"}


def _tokens(name: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", name.lower())) - {"with"}


def _segments(value: str) -> dict[str, str]:
    """Split a note such as "public key 64 B, signature 2,500 B" into {"public key": "64 B", ...}."""
    found = {}
    for part in re.split(r"[;,] (?=[a-z])", value):
        for name in sorted(SEGMENT_FIELDS, key=len, reverse=True):
            if part.startswith(name):
                found[name] = part[len(name):]
                break
    return found


def _agrees(size: object, rest: str) -> bool:
    if size == algorithms_page.NOT_PRINTED:
        return "not printed" in rest and not re.search(r"\d B\b", rest)
    if isinstance(size, int):
        return f"{size:,} B" in rest
    return True


class KemSizesRulesTest(SiteDataCase):
    def setUp(self) -> None:
        super().setUp()
        self.files["algorithms.json"][0]["kem_sizes"] = [dict(KEM_ROW)]

    def row(self) -> dict:
        return self.files["algorithms.json"][0]["kem_sizes"][0]

    def test_minimal_row_passes(self):
        self.assertNoErrors()

    def test_sizes_must_be_integers(self):
        self.row()["ciphertext"] = "768 B"
        self.assertError("ciphertext is not an integer number of bytes")

    def test_hybrid_must_name_its_scheme(self):
        self.row()["kind"] = "hybrid"
        self.assertError("must name its scheme")

    def test_only_a_hybrid_may_leave_the_level_unstated(self):
        self.row()["category"] = "not stated"
        self.assertError("is not 1, 2, 3, 5")
        self.row().update(kind="hybrid", scheme="X25519MLKEM768")
        self.assertNoErrors()

    def test_row_must_cite(self):
        self.row()["refs"] = []
        self.assertError("cites no reference")


class RealKemSizesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.site = sitedata.load(DATA_DIR, REPO_ROOT / "content", rank_file=REPO_ROOT / "no-rank-file.json")
        cls.pages = algorithms_page.render(cls.site)

    def test_kem_sizes_equal_the_sources(self):
        rows = {row["set"]: row for _, _, row in algorithms_page.kem_rows(self.site)}
        self.assertEqual(set(rows), set(KEM_SIZES))
        for set_name, sizes in KEM_SIZES.items():
            row = rows[set_name]
            self.assertEqual((row["public_key"], row["ciphertext"], row["shared_secret"]), sizes, set_name)

    def test_index_has_the_kem_table_classical_first_hybrid_last(self):
        index = self.pages["algorithms/index.html"]
        self.assertIn('id="kem-sizes"', index)
        table = index[index.index('id="kem-sizes"'):]
        table = table[table.index("<table"):table.index("</table>")]
        self.assertEqual(len(re.findall(r"<tr>", table)) - 1, len(KEM_SIZES))
        self.assertLess(table.index("X25519 (Curve25519)"), table.index("ML-KEM-512"))
        self.assertLess(table.index("HQC-5"), table.index("X25519MLKEM768"))
        self.assertIn("×37", table)  # ML-KEM-768: 1,184 / 32 = 37
        self.assertNotIn("ref-missing", index)

    def test_size_notes_agree_with_the_comparison_tables(self):
        """Every note naming a parameter set shared with a structured row gives the same size, or "not printed"."""
        disagreements = []
        for algo_id, algorithm in self.site.algorithms.items():
            structured = list(algorithm.get("signature_sizes") or []) + list(algorithm.get("kem_sizes") or [])
            for label, value in (algorithm.get("sizes") or {}).items():
                label_tokens = _tokens(label)
                rows = [row for row in structured if label_tokens and label_tokens <= _tokens(row["set"])]
                if not rows:
                    continue
                # A label such as "stateful path" can match several rows: it agrees if it agrees with one of them.
                for name, rest in _segments(value).items():
                    sizes = [row.get(SEGMENT_FIELDS[name]) for row in rows]
                    if not any(_agrees(size, rest) for size in sizes):
                        disagreements.append(f"{algo_id} {label!r} {name}: {rest.strip()!r} vs {sizes!r}")
        self.assertEqual(disagreements, [])

    def test_the_xmss_and_lms_notes_were_matched(self):
        """Guard against the agreement test passing because no note matched a row."""
        for algo_id in ("xmss", "lms"):
            algorithm = self.site.algorithms[algo_id]
            labels = [label for label in algorithm["sizes"]
                      if any(_tokens(label) <= _tokens(row["set"]) for row in algorithm["signature_sizes"])]
            self.assertTrue(labels, algo_id)
            for label in labels:
                self.assertIn("not printed", algorithm["sizes"][label])


if __name__ == "__main__":
    unittest.main()
