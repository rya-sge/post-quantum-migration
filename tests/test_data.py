"""Data-validity tests on the real `data/` and `content/` folders (plan pq-roadmap-site §3.6, T15).

Each rule is a function returning (number of things checked, violations), so a failure names every
offending file and id at once. The tests read the repository's own data; they never write to it.
"""

from __future__ import annotations

import json
import re
import unittest
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from pqsite import sitedata
from tests.ci_fixtures import load_market_kwargs

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
CONTENT_DIR = REPO_ROOT / "content"

EXPECTED_ENTRY_COUNTS = {
    "chains": 102,  # Canton back on Blockchains (the person, 12 Dec); N7: Celestia, Injective, Linea, Ink; D117: Lightning, Liquid, Rootstock; seat2: eleven L1 rows; plan pq-tracker-coverage seat3: 10 rows; D234: twelve priority chains; the eleven of the missing-chains research (23 Dec); D436: X Layer
    "permissioned-ledgers": 3,  # Hyperledger Fabric, from the permissioned-ledgers review (the maintainer, 22 Dec)
    "oracles": 11,  # API3 in; LayerZero and Wormhole out as messaging, not data providers (22 Dec); DIA, UMA, Tellor, SEDA, Stork and Flare FTSO from the oracles post-quantum review (23 Dec)
    "bridges": 23,  # D56: WBTC and cbBTC moved to wrapped-assets
    "hardware-wallets": 16,
    "stablecoins": 7,
    "wrapped-assets": 6,  # D56; Lombard (LBTC and BTC.b), from the wrapped-assets review (22 Dec)
    "software-wallets": 18,  # + Zodl, Meteor, NEAR Mobile, Gram Wallet, My Wallet: the wallets that ship a post-quantum feature today
    "custody": 20,  # second review (2026-12-13): vendor rows from their own sources; coverage plan: 4 vendors (D3)
    "mpc-wallets": 10,  # coverage plan: Utila, Cordial Systems (D3); Turnkey (pq-provider-split-paths#D11)
    "hsm-kms": 17,  # second review (2026-12-13), less HashiCorp Vault (not an HSM, the person, 2026-12-13); the six candidates of the HSM/KMS review researched (22 Dec): Huawei Cloud KMS and Tencent Cloud KMS at live, Yubico YubiHSM 2 at none
    "software-kms": 4,  # D113: HashiCorp Vault, OpenBao, EJBCA and smallstep
    "exchanges": 19,
    "rollup-proofs": 12,  # Base, from the rollup-proofs review (22 Dec)
    "smart-wallets": 10,
    "privacy-protocols": 9,  # coverage plan: Seal, Starknet Privacy (D33)
    "enclaves": 14,  # Android Keystore / KeyMint, from the enclaves review (22 Dec)
    "staking": 17,  # N7 (review §7); P1: seat3 ssv, obol, rocket-pool, ether-fi; seat4 six rows; the large LST/LRT set completed with Liquid Collective, Puffer, Kelp and Renzo (22 Dec)
    "staking-providers": 5,  # Kiln, Figment, Everstake, Chorus One; Blockdaemon, the maintainer reversing the DFNS arrangement (22 Dec)
    "passkey-authenticators": 18,  # D442: twelve rows of the design, six from the vendor searches of 27 Dec
    "bitcoin-layers": 6,  # D117; RGB added, which has no Blockchains row of its own; Babylon's Trustless Bitcoin Vaults (22 Dec)
    # CDN & edge: the five researched providers, plus the candidates with a published position
    # (bunny.net, Netlify, Vercel) and two dated absences (Gcore, Imperva). Edgio makes no row:
    # its own domain does not resolve, so there is no provider to search (see the page's gaps).
    "cdn": 10,
}
# The starter term ids fixed by plan §3.6.
STARTER_TERM_IDS = (
    "quantum-computer", "crqc", "shor-algorithm", "grover-algorithm", "hndl", "public-key-exposure",
    "digital-signature", "kem", "lattice", "hash-based-signature", "stateful-signature", "hybrid-signature",
    "crypto-agility", "ml-kem", "ml-dsa", "slh-dsa", "fn-dsa", "xmss", "ecdsa", "eddsa", "schnorr", "bls",
    "bn254", "eoa", "utxo", "taproot", "smart-account", "account-abstraction", "precompile", "hard-fork",
    "validator", "consensus", "oracle", "bridge", "dvn", "guardian", "mpc", "tss", "hsm", "secure-element",
    "zk-proof", "snark", "stark", "nist", "fips",
)
CITED_LEVELS = ("production", "live", "partly-live", "testing", "planned", "research")
PRIMARY_KINDS = ("official", "code", "x")  # media and third-party pages are leads, not status sources
ALGORITHM_REQUIRED_FIELDS = ("standard", "sizes", "summary", "refs")
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MARKER_SPAN = re.compile(r"\[\[.*?\]\]|\{\{.*?\}\}", re.S)

Violations = list[str]


# --- reading -----------------------------------------------------------------------------------


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


def category_files() -> dict[str, dict]:
    return {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in sorted((DATA_DIR / "categories").glob("*.json"))}


def reference_files() -> dict[str, list[dict]]:
    return {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in sorted((DATA_DIR / "references").glob("*.json"))}


def all_references() -> dict[str, dict]:
    return {ref["id"]: ref for refs in reference_files().values() for ref in refs}


def strings_in(value: object):
    """Every string under a JSON value, with its key path."""
    if isinstance(value, str):
        yield "", value
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from ((f"[{index}]{path}", s) for path, s in strings_in(item))
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from ((f".{key}{path}", s) for path, s in strings_in(item))


def text_sources():
    """(where, string) for every string of every data file, and every lesson's HTML."""
    for path in sorted(DATA_DIR.rglob("*.json")):
        where = path.relative_to(DATA_DIR).as_posix()
        for key_path, s in strings_in(json.loads(path.read_text(encoding="utf-8"))):
            yield f"{where}{key_path}", s
    for path in sorted((CONTENT_DIR / "learn").glob("*.html")):
        yield path.relative_to(REPO_ROOT).as_posix(), path.read_text(encoding="utf-8")


def is_iso_date(value: object) -> bool:
    if not isinstance(value, str) or not ISO_DATE.match(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


# --- the rules ---------------------------------------------------------------------------------


def entry_dates() -> tuple[int, Violations]:
    entries = [(category_id, entry) for category_id, category in category_files().items() for entry in category["entries"]]
    bad = [f"{category_id}#{entry.get('id')}: as_of {entry.get('as_of')!r}" for category_id, entry in entries if not is_iso_date(entry.get("as_of"))]
    return len(entries), bad


def primary_sources_on_cited_cells() -> tuple[int, Violations]:
    references = all_references()
    checked, bad = 0, []
    for category_id, category in category_files().items():
        for entry in category["entries"]:
            for layer, cell in (entry.get("layers") or {}).items():
                if cell.get("level") not in CITED_LEVELS:
                    continue
                checked += 1
                cited = set(cell.get("refs", [])) | set(sitedata.REF_MARKER.findall(cell.get("text", "")))
                kinds = sorted({references[ref_id]["kind"] for ref_id in cited if ref_id in references})
                if not any(kind in PRIMARY_KINDS for kind in kinds):
                    bad.append(f"{category_id}#{entry['id']}.{layer} ({cell['level']}): cites only {kinds or 'nothing'} {sorted(cited)}")
    return checked, bad


def reference_fields() -> tuple[int, Violations]:
    references = [ref for refs in reference_files().values() for ref in refs]
    bad = []
    for ref in references:
        where = ref.get("id", "?")
        if urlsplit(str(ref.get("url", ""))).scheme != "https":
            bad.append(f"{where}: url not https: {ref.get('url')!r}")
        if ref.get("kind") not in sitedata.REFERENCE_KINDS:
            bad.append(f"{where}: kind {ref.get('kind')!r}")
        if not is_iso_date(ref.get("accessed")):
            bad.append(f"{where}: accessed {ref.get('accessed')!r}")
    return len(references), bad


def duplicate_reference_ids() -> tuple[int, Violations]:
    seen: dict[str, str] = {}
    bad = []
    for file_name, refs in reference_files().items():
        for ref in refs:
            ref_id = ref.get("id")
            if ref_id in seen:
                bad.append(f"{ref_id}: in {seen[ref_id]}.json and {file_name}.json")
            seen.setdefault(ref_id, file_name)
    return sum(len(refs) for refs in reference_files().values()), bad


def term_markers_resolve() -> tuple[int, Violations]:
    term_ids = {term["id"] for term in read_json("terms.json")}
    checked, bad = 0, []
    for where, s in text_sources():
        for term_id, _label in sitedata.TERM_MARKER.findall(s):
            checked += 1
            if term_id not in term_ids:
                bad.append(f"{where}: unknown term {term_id!r}")
    return checked, bad


def starter_terms_written() -> tuple[int, Violations]:
    terms = {term["id"]: term for term in read_json("terms.json")}
    bad = []
    for term_id in STARTER_TERM_IDS:
        term = terms.get(term_id)
        if term is None:
            bad.append(f"{term_id}: missing")
        elif not str(term.get("short", "")).strip() or not str(term.get("long", "")).strip():
            bad.append(f"{term_id}: empty short or long")
    return len(STARTER_TERM_IDS), bad


def algorithms_complete() -> tuple[int, Violations]:
    algorithms = {algorithm["id"]: algorithm for algorithm in read_json("algorithms.json")}
    bad = []
    for algo_id in sitedata.ALGORITHM_IDS:
        algorithm = algorithms.get(algo_id)
        if algorithm is None:
            bad.append(f"{algo_id}: missing")
            continue
        bad += [f"{algo_id}: empty {field}" for field in ALGORITHM_REQUIRED_FIELDS if not algorithm.get(field)]
    return len(sitedata.ALGORITHM_IDS), bad


def markers_well_formed() -> tuple[int, Violations]:
    checked, bad = 0, []
    for where, s in text_sources():
        checked += 1
        if s.count("[[") != s.count("]]") or s.count("{{") != s.count("}}"):
            bad.append(f"{where}: unbalanced [[ ]] or {{{{ }}}}")
        bad += [f"{where}: newline inside {span[:40]!r}" for span in MARKER_SPAN.findall(s) if "\n" in span]
    return checked, bad


def gaps_cite_a_reference() -> tuple[int, Violations]:
    """Plan D8: every gap cites its evidence, with a [[REF]] marker in its text and the id in its refs list."""
    gaps = [(f"{category_id}.json gaps[{i}]", gap) for category_id, category in category_files().items()
            for i, gap in enumerate(category.get("gaps", []))]
    gaps += [(f"gaps.json [{i}]", gap) for i, gap in enumerate(read_json("gaps.json"))]
    bad = []
    for where, gap in gaps:
        markers = sitedata.REF_MARKER.findall(sitedata.plain_join(gap.get("text", "")))  # a string or a prose list (D57)
        if not markers:
            bad.append(f"{where}: no [[REF]] marker in its text")
        if not gap.get("refs"):
            bad.append(f"{where}: empty refs list")
    return len(gaps), bad


# --- the tests ---------------------------------------------------------------------------------


class RealDataTest(unittest.TestCase):
    def assertRuleHolds(self, rule) -> None:
        checked, violations = rule()
        self.assertGreater(checked, 0, f"{rule.__name__} checked nothing")
        self.assertEqual(violations, [], f"{rule.__name__}: {len(violations)} of {checked} break it:\n" + "\n".join(violations))

    def test_validate_reports_no_error(self):
        problems = sitedata.load(DATA_DIR, CONTENT_DIR, **load_market_kwargs()).validate()
        errors = [str(problem) for problem in problems if problem.severity == "error"]
        self.assertEqual(errors, [])

    def test_entry_counts_per_category(self):
        counts = {category_id: len(category["entries"]) for category_id, category in category_files().items()}
        self.assertEqual(counts, EXPECTED_ENTRY_COUNTS)

    def test_every_entry_has_a_dated_as_of(self):
        self.assertRuleHolds(entry_dates)

    def test_cited_cells_cite_a_primary_source(self):
        self.assertRuleHolds(primary_sources_on_cited_cells)

    def test_no_algorithm_name_carries_a_padded_bit_length(self):
        """SHA-256 is not SHA-0256, and a reference-id padding pass is how it became one.

        Sixteen names across six chains read SHA-0256, AES-0256, SHA-0384, SHA-0512 and AES-0128 on
        2026-12-21, while the same names were spelled correctly in four other category files. The shape
        is a zero-pad meant for four-digit reference ids that also matched a bit length, so this guards
        the data rather than the pass that did it.
        """
        padded = re.compile(r"\b(?:SHA|AES|SHA2|SHA3)-0\d{3}\b")
        violations = []
        for path in sorted(DATA_DIR.glob("**/*.json")):
            for hit in sorted(set(padded.findall(path.read_text(encoding="utf-8")))):
                violations.append(f"{path.relative_to(DATA_DIR)}: {hit}")
        self.assertEqual(violations, [], f"{len(violations)} padded algorithm name(s): " + ", ".join(violations))

    def test_references_have_https_url_kind_and_accessed_date(self):
        self.assertRuleHolds(reference_fields)

    def test_no_reference_id_defined_twice(self):
        self.assertRuleHolds(duplicate_reference_ids)

    def test_term_markers_name_existing_terms(self):
        self.assertRuleHolds(term_markers_resolve)

    def test_starter_terms_have_short_and_long(self):
        self.assertRuleHolds(starter_terms_written)

    def test_algorithms_have_standard_sizes_summary_refs(self):
        self.assertRuleHolds(algorithms_complete)


    def test_markers_are_balanced_and_on_one_line(self):
        self.assertRuleHolds(markers_well_formed)

    def test_every_gap_cites_a_reference(self):
        self.assertRuleHolds(gaps_cite_a_reference)


if __name__ == "__main__":
    unittest.main()
