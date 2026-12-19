"""The Quantum computers page and its data (pq-roadmap-site-v3 US15, D34) and the v3 terms (D35)."""

import json
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import quantum as quantum_page
from tests.test_sitedata import SiteDataCase

REPO_ROOT = Path(__file__).resolve().parents[1]
QC_REFERENCE = {"id": "QC-0001", "title": "A paper", "publisher": "arXiv", "date": "2026-03-30",
                "url": "https://qc.example/", "kind": "paper", "accessed": "2026-12-11"}


def minimal_quantum() -> dict:
    return {
        "checked": "2026-12-11",
        "hardware": [{"date": "2026-10", "who": "Lab", "modality": "ions", "kind": "vendor paper",
                      "finding": "Below threshold {{ml-dsa}}.", "refs": ["QC-0001"]}],
        "targets": [{"who": "Vendor", "year": "2029", "kind": "target", "target": "A big machine.", "refs": ["QC-0001"]}],
        "estimates": [{"target": "RSA-2048", "date": "2025-05-21", "paper": "Someone", "logical_qubits": "1,399",
                       "toffoli": None, "physical_qubits": "897,864", "runtime": "a week", "physical_model": "yes",
                       "error_model": "0.1%", "refs": ["QC-0001"]}],
        "survey": {"name": "A survey", "published": "2026-03-09", "experts": 26, "question": "When?",
                   "findings": [{"text": "28% to 49%.", "refs": ["QC-0001"]}], "framing": "Opinions.", "refs": ["QC-0001"]},
        "deadlines": [{"who": "NIST", "text": "2035.", "refs": ["QC-0001"]}],
    }


class QuantumDataTest(SiteDataCase):
    def setUp(self) -> None:
        super().setUp()
        self.files["references/quantum.json"] = [QC_REFERENCE]
        self.files["quantum.json"] = minimal_quantum()

    def test_minimal_quantum_data_passes(self):
        self.assertNoErrors()
        self.assertEqual(self.load().ref_files["QC-0001"], "quantum")

    def test_an_unknown_kind_is_an_error(self):
        self.files["quantum.json"]["hardware"][0]["kind"] = "blog"
        self.assertError("kind 'blog' is not one of")

    def test_a_date_that_is_not_iso_is_an_error(self):
        self.files["quantum.json"]["estimates"][0]["date"] = "May 2025"
        self.assertError("date is not an ISO date")

    def test_checked_must_be_a_full_date(self):
        self.files["quantum.json"]["checked"] = "2026-12"
        self.assertError("checked is not a YYYY-MM-DD date")

    def test_a_row_without_refs_is_an_error(self):
        self.files["quantum.json"]["targets"][0]["refs"] = []
        self.assertError("cites no reference")

    def test_an_unknown_reference_is_an_error(self):
        self.files["quantum.json"]["deadlines"][0]["refs"] = ["QC-999"]
        self.assertError("unknown reference id 'QC-999'")

    def test_an_unknown_estimate_target_is_an_error(self):
        self.files["quantum.json"]["estimates"][0]["target"] = "RSA-4096"
        self.assertError("target 'RSA-4096' is not one of")

    def test_the_page_labels_sources_targets_and_the_survey(self):
        html = quantum_page.render(self.load())["quantum.html"]
        self.assertIn('class="kind kind-vendor-paper"', html)
        self.assertIn("promises, not results", html)
        self.assertIn("Breaking RSA-2048", html)
        self.assertIn("survey of opinions", html)
        self.assertIn('Page last checked: <time datetime="2026-12-11">', html)
        self.assertIn('title="not given in the source"', html)
        self.assertIn('id="ref-QC-0001"', html)
        self.assertNotIn("[[", html)

    def test_the_nav_links_the_page_after_learn(self):
        html = quantum_page.render(self.load())["quantum.html"]
        nav = html[html.find("<nav"):html.find("</nav>")]
        self.assertLess(nav.find('href="learn/index.html"'), nav.find('href="quantum.html"'))

    def test_without_quantum_data_the_page_says_it_is_coming(self):
        del self.files["quantum.json"]
        html = quantum_page.render(self.load())["quantum.html"]
        self.assertIn("is coming", html)


class RealQuantumDataTest(unittest.TestCase):
    def test_the_estimate_tables_cover_both_targets(self):
        quantum = json.loads((REPO_ROOT / "data" / "quantum.json").read_text(encoding="utf-8"))
        self.assertEqual({row["target"] for row in quantum["estimates"]}, set(sitedata.QUANTUM_TARGETS))
        self.assertTrue(all(row["kind"] == "target" for row in quantum["targets"]))

    def test_v3_terms_are_written_and_cited(self):
        """D35: the quantum and assumptions terms exist, each with a definition and at least one reference."""
        terms = {term["id"]: term for term in json.loads((REPO_ROOT / "data" / "terms.json").read_text(encoding="utf-8"))}
        v3_terms = (
            "qubit", "physical-qubit", "logical-qubit", "quantum-error-correction", "error-threshold", "code-distance",
            "surface-code", "color-code", "qldpc-code", "two-qubit-gate-error", "magic-state", "toffoli-gate",
            "resource-estimate", "cat-qubit", "neutral-atom-qubit", "trapped-ion-qubit", "topological-qubit", "ecdlp",
            "mosca-inequality", "hardness-assumption", "security-level", "pairing", "number-field-sieve",
            "trusted-setup", "on-spend-attack", "at-rest-attack", "on-setup-attack", "nonce", "random-oracle-model",
            "generic-group-model", "q-type-assumption", "kzg-commitment", "groth16", "rogue-key-attack", "soundness",
            "zero-knowledge",
        )
        for term_id in v3_terms:
            with self.subTest(term=term_id):
                self.assertIn(term_id, terms)
                self.assertTrue(terms[term_id]["short"].strip() and sitedata.is_prose(terms[term_id]["long"]))  # a string or paragraphs (D60)
                self.assertTrue(terms[term_id]["refs"])


if __name__ == "__main__":
    unittest.main()
