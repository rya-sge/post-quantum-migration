"""v3 seat1: the assumptions page (pq-roadmap-site-v3#D29, #D30, US12) and the signature sizes (#D37, US17).

The validator rules are tested on the minimal data (passes, then one change breaks it); the real data is checked
for the ten rows of US12 and for the sizes the standards publish. Fuller tests come in P7.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import algorithms as algorithms_page
from pqsite.render import assumptions as assumptions_page
from tests.test_sitedata import SiteDataCase

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
US12_ROWS = {"bn254", "rsa", "ecdsa-secp256k1", "ecdsa-p256", "eddsa-ed25519", "schnorr-secp256k1", "sr25519",
             "bls12-381", "bls12-377", "ecdsa-stark-curve", "redjubjub", "redpallas", "ecdsa-p384"}
# (public key, signature) in bytes as the standards print them: FIPS 204 Table 2, FIPS 205 Table 2,
# Falcon specification v1.2 Table 3.3 (padded length), RFC 8391 Table 3 (signatures only).
STANDARD_SIZES = {
    "ML-DSA-44": (1312, 2420), "ML-DSA-65": (1952, 3309), "ML-DSA-87": (2592, 4627),
    "SLH-DSA-SHA2-128s / SHAKE-128s": (32, 7856), "SLH-DSA-SHA2-128f / SHAKE-128f": (32, 17088),
    "SLH-DSA-SHA2-192s / SHAKE-192s": (48, 16224), "SLH-DSA-SHA2-192f / SHAKE-192f": (48, 35664),
    "SLH-DSA-SHA2-256s / SHAKE-256s": (64, 29792), "SLH-DSA-SHA2-256f / SHAKE-256f": (64, 49856),
    "Falcon-512": (897, 666), "Falcon-1024": (1793, 1280),
}
XMSS_SIGNATURES = {"XMSS-SHA2_10_256": 2500, "XMSS-SHA2_20_256": 2820}

ASSUMPTIONS = {
    "as_of": "2026-12-11",
    "intro": ["An intro [[AL-0001]]."],
    "note": ["A note [[AL-0001]]."],
    "rows": [{
        "algorithm": "ecdsa-secp256k1",
        "rests_on": {"text": "ECDLP [[AL-0001]].", "refs": ["AL-0001"]},
        "designed": {"text": "128 bits [[AL-0001]].", "refs": ["AL-0001"]},
        "classical": {"none_searched": "2026-12-11"},
        "pitfall": {"none_searched": "2026-12-11"},
        "quantum": {"none_searched": "2026-12-11"},
        "exposes": {"none_searched": "2026-12-11"},
    }],
}
SIZE_ROW = {"set": "ML-DSA-44", "category": 2, "public_key": 1312, "signature": 2420, "refs": ["AL-0001"]}


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


class AssumptionsRulesTest(SiteDataCase):
    def setUp(self) -> None:
        super().setUp()
        self.files["assumptions.json"] = json.loads(json.dumps(ASSUMPTIONS))

    def row(self) -> dict:
        return self.files["assumptions.json"]["rows"][0]

    def test_minimal_assumptions_pass(self):
        self.assertNoErrors()

    def test_unknown_algorithm_is_refused(self):
        self.row()["algorithm"] = "curve448"
        self.assertError("algorithm 'curve448' is not an id of algorithms.json")

    def test_post_quantum_algorithm_is_refused(self):
        self.row()["algorithm"] = "ml-dsa"
        self.assertError("is not a classical scheme")

    def test_missing_cell_is_refused(self):
        del self.row()["quantum"]
        self.assertError("quantum: missing cell")

    def test_empty_text_is_refused(self):
        self.row()["rests_on"] = {"text": " ", "refs": ["AL-0001"]}
        self.assertError("rests_on: empty cell")

    def test_figure_without_reference_is_refused(self):
        self.row()["designed"] = {"text": "128 bits.", "refs": []}
        self.assertError("designed: a figure cell must cite at least one reference")

    def test_none_cell_needs_a_full_date(self):
        self.row()["classical"] = {"none_searched": "December 2026"}
        self.assertError("classical: a none cell is exactly")

    def test_unknown_reference_is_refused(self):
        self.row()["pitfall"] = {"text": "A pitfall [[AL-999]].", "refs": ["AL-999"]}
        self.assertError("assumptions.json: unknown reference id 'AL-999'")


class SignatureSizesRulesTest(SiteDataCase):
    def setUp(self) -> None:
        super().setUp()
        self.files["algorithms.json"][0]["signature_sizes"] = [dict(SIZE_ROW)]

    def size_row(self) -> dict:
        return self.files["algorithms.json"][0]["signature_sizes"][0]

    def test_minimal_sizes_pass(self):
        self.assertNoErrors()

    def test_category_four_is_refused(self):
        self.size_row()["category"] = 4
        self.assertError("category 4 is neither")

    def test_classical_level_text_passes(self):
        self.size_row()["category"] = "about 126 bits"
        self.assertNoErrors()

    def test_null_category_needs_a_search_date(self):
        self.size_row()["category"] = None
        self.assertError("category is null without a level_searched")

    def test_sizes_must_be_positive_integers(self):
        self.size_row()["signature"] = "2,420"
        self.size_row()["public_key"] = 0
        self.assertError("signature is not an integer number of bytes")
        self.assertError("public_key is not an integer number of bytes")

    def test_per_key_must_be_an_integer(self):
        self.size_row()["per_key"] = 1024.0
        self.assertError("per_key is not an integer")

    def test_row_must_cite(self):
        self.size_row()["refs"] = []
        self.assertError("cites no reference")


class RealDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.assumptions = read_json("assumptions.json")
        cls.algorithms = {algorithm["id"]: algorithm for algorithm in read_json("algorithms.json")}

    def test_one_row_for_each_us12_algorithm(self):
        rows = [row["algorithm"] for row in self.assumptions["rows"]]
        self.assertEqual(sorted(rows), sorted(US12_ROWS))

    def test_every_classical_algorithm_has_a_row(self):
        classical = {algo_id for algo_id, algorithm in self.algorithms.items() if algorithm.get("classical")}
        self.assertEqual(classical, US12_ROWS)

    def test_stark_curve_classical_level_is_a_dated_none(self):
        # D30: the computed ~125 is not on the site.
        row = next(row for row in self.assumptions["rows"] if row["algorithm"] == "ecdsa-stark-curve")
        self.assertIn("none_searched", row["classical"])

    def test_no_own_reading_in_the_data(self):
        text = json.dumps(self.assumptions).casefold()
        for word in ("our reading", "my reading", "inference", "computed", "between the two", "most pointed at"):
            self.assertIsNone(re.search(rf"\b{word}\b", text), word)

    def test_post_quantum_sizes_equal_the_standards(self):
        rows = {row["set"]: row for algorithm in self.algorithms.values() for row in algorithm.get("signature_sizes", [])}
        for set_name, (public_key, signature) in STANDARD_SIZES.items():
            self.assertEqual((rows[set_name]["public_key"], rows[set_name]["signature"]), (public_key, signature), set_name)
        for set_name, signature in XMSS_SIGNATURES.items():
            self.assertEqual(rows[set_name]["signature"], signature, set_name)

    def test_d37_schemes_have_sizes(self):
        for algo_id in ("ecdsa-secp256k1", "ecdsa-p256", "eddsa-ed25519", "schnorr-secp256k1", "sr25519", "bls12-381",
                        "rsa", "ml-dsa", "fn-dsa", "slh-dsa", "xmss", "lms", "shrincs"):
            self.assertTrue(self.algorithms[algo_id].get("signature_sizes"), algo_id)


class RenderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.site = sitedata.load(DATA_DIR, REPO_ROOT / "content", rank_file=REPO_ROOT / "no-rank-file.json")
        cls.pages = algorithms_page.render(cls.site)

    def test_ratio_to_ecdsa(self):
        self.assertEqual(algorithms_page.signature_ratio(64), "×1")
        self.assertEqual(algorithms_page.signature_ratio(48), "×0.75")
        self.assertEqual(algorithms_page.signature_ratio(2420), "×37.8")
        self.assertEqual(algorithms_page.signature_ratio(49856), "×779")

    def test_assumptions_page_has_every_row_and_no_missing_marker(self):
        page = self.pages[assumptions_page.PATH]
        for algo_id in US12_ROWS:
            self.assertIn(f'id="a-{algo_id}"', page)
        self.assertNotIn("ref-missing", page)
        self.assertIn("None published (searched", page)

    def test_index_and_each_classical_page_link_to_it(self):
        self.assertIn('href="../algorithms/assumptions.html"', self.pages["algorithms/index.html"])
        for algo_id in US12_ROWS:
            self.assertIn(f'href="../algorithms/assumptions.html#a-{algo_id}"', self.pages[f"algorithms/{algo_id}.html"])

    def test_index_has_the_sizes_table(self):
        index = self.pages["algorithms/index.html"]
        self.assertIn('id="signature-sizes"', index)
        rows = sum(len(algorithm.get("signature_sizes", [])) for algorithm in self.site.algorithms.values())
        table = index[index.index('<table class="sizes-compared">'):]
        table = table[:table.index("</table>")]
        self.assertEqual(len(re.findall(r"<tr>", table)) - 1, rows)
        self.assertNotIn("ref-missing", index)


if __name__ == "__main__":
    unittest.main()
