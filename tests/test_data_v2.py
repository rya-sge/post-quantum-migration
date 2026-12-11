"""Data rules added by pq-roadmap-site-v2 (P2 seat2): the rank file, market fields, standard markers, security research.

Each rule is a function over plain JSON values returning (number of things checked, violations), run once on the
repository's real `data/` and once on a broken copy, so a rule that stopped catching anything would fail here too.
The tests never write to the repository: the rank file is written to a temporary folder.
"""

from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from tests.test_sitedata import SiteDataCase, minimal_data_files, write_minimal_site

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
CMC_RANK_TOOL = REPO_ROOT / "tools" / "cmc_rank.py"
LISTINGS_FIXTURE = REPO_ROOT / "tests" / "fixtures" / "cmc-listings.json"

RANK_FILE_KEYS = {"source", "as_of", "ranks"}
# Files the ranking may only keep outside the repository (pq-roadmap-site-v2 §3.2, D5).
UNCOMMITTABLE_FILE = re.compile(r"(^|/)(market-rank\.json|listings-\d{4}-\d{2}-\d{2}\.json)$")
# A typed market figure in any key; the rank is derived, never typed (D5). `cmc_id` is allowed.
MARKET_KEY = re.compile(r"price|market|volume|(^|_)rank", re.IGNORECASE)
# The pattern of D7: a standard named in data text outside a marker.
UNMARKED_STANDARD = re.compile(r"\b(FIPS|SP 800-|NIST IR|RFC|EIP|ERC|BIP|SIMD|CIP|CPS|TIP|NEP|CAP)[- ]?\d+")
STD_MARKER = sitedata.STD_MARKER
ANY_MARKER = re.compile(r"\[\[[^\]]*\]\]|\{\{[^}]*\}\}")
# Keys whose strings are not rendered through text() (D7): names, kinds, parameters, ids, URLs, dates, lists of ids.
PLAIN_KEYS = frozenset({
    "id", "name", "aka", "kind", "params", "url", "title", "refs", "schemes", "today", "related", "family", "use",
    "date", "as_of", "checked", "security_searched", "categories", "layers", "level", "group",
})
# Files outside D7's scope: references (titles are excepted), the standards list itself, and the accounts export,
# whose texts the Accounts page escapes without rendering markers.
NOT_TEXT_FILES = ("references/", "standards.json", "accounts.json")

Violations = list[str]


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


def data_files() -> dict[str, object]:
    """Every JSON file of data/, by path relative to it."""
    return {path.relative_to(DATA_DIR).as_posix(): json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(DATA_DIR.rglob("*.json"))}


def text_strings(value: object, where: str, key: str | None = None):
    """Yield (where, string) for every string rendered through text(), skipping PLAIN_KEYS."""
    if key in PLAIN_KEYS:
        return
    if isinstance(value, str):
        yield where, value
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from text_strings(item, f"{where}[{index}]")
    elif isinstance(value, dict):
        for child_key, item in value.items():
            yield from text_strings(item, f"{where}.{child_key}", child_key)


def all_keys(value: object, where: str):
    """Yield (where, key) for every object key at any depth."""
    if isinstance(value, list):
        for index, item in enumerate(value):
            yield from all_keys(item, f"{where}[{index}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            yield where, key
            yield from all_keys(item, f"{where}.{key}")


# --- rules -------------------------------------------------------------------------------------


def rank_file_shape(rank_file: object) -> tuple[int, Violations]:
    """The rank file holds only source, as_of and {cmc_id: rank}: no listing, price or name."""
    if not isinstance(rank_file, dict):
        return 1, ["the rank file is not an object"]
    bad = [f"key {key!r} is not one of {sorted(RANK_FILE_KEYS)}" for key in sorted(set(rank_file) - RANK_FILE_KEYS)]
    bad += [f"key {key!r} is missing" for key in sorted(RANK_FILE_KEYS - set(rank_file))]
    ranks = rank_file.get("ranks")
    if not isinstance(ranks, dict):
        return 1, bad + ["ranks is not an object"]
    bad += [f"ranks[{cmc_id!r}] = {rank!r}: an id must map to an integer rank"
            for cmc_id, rank in ranks.items() if not (cmc_id.isdigit() and isinstance(rank, int) and not isinstance(rank, bool))]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(rank_file.get("as_of"))):
        bad.append(f"as_of is not a YYYY-MM-DD date: {rank_file.get('as_of')!r}")
    return 1 + len(ranks), bad


def uncommittable_files(tracked: list[str]) -> tuple[int, Violations]:
    return len(tracked), [f"{path} is tracked; it must stay outside the repository (D5)"
                          for path in tracked if UNCOMMITTABLE_FILE.search(path)]


def market_fields(files: dict[str, object]) -> tuple[int, Violations]:
    checked, bad = 0, []
    for relative, value in files.items():
        for where, key in all_keys(value, relative):
            checked += 1
            if MARKET_KEY.search(key):
                bad.append(f"{where}: key {key!r} is a market field (only the derived rank is shown, D5)")
    return checked, bad


def standard_markers(files: dict[str, object], standard_ids: set[str]) -> tuple[int, Violations]:
    """Every [[std:id]] resolves, and no standard is named outside a marker in a text() field (D7)."""
    checked, bad = 0, []
    for relative, value in files.items():
        if relative.startswith(NOT_TEXT_FILES):
            continue
        for where, string in text_strings(value, relative):
            checked += 1
            bad += [f"{where}: unknown standard id {std_id!r}" for std_id in STD_MARKER.findall(string)
                    if std_id not in standard_ids]
            unmarked = UNMARKED_STANDARD.search(ANY_MARKER.sub("", string))
            if unmarked:
                bad.append(f"{where}: {unmarked.group(0)!r} is not a [[std:…]] marker")
    return checked, bad


def security_research(algorithms: list[dict], algorithm_ref_ids: set[str]) -> tuple[int, Violations]:
    """Each entry cites an AL- reference; an empty list carries security_searched; §3.2's minimum ids have entries."""
    bad = []
    for algorithm in algorithms:
        algo_id, entries = algorithm.get("id"), algorithm.get("security") or []
        if algo_id in sitedata.SECURITY_RESEARCH_REQUIRED and not entries:
            bad.append(f"{algo_id}: needs at least one security research entry (§3.2)")
        if not entries and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(algorithm.get("security_searched"))):
            bad.append(f"{algo_id}: no security entry and no security_searched date")
        for index, entry in enumerate(entries):
            refs = entry.get("refs") or []
            if not refs:
                bad.append(f"{algo_id} security[{index}]: cites no reference")
            bad += [f"{algo_id} security[{index}]: {ref_id!r} is not in references/algorithms.json"
                    for ref_id in refs if ref_id not in algorithm_ref_ids]
    return len(algorithms), bad


def smart_wallet_refs(category: dict, ref_ids: set[str]) -> tuple[int, Violations]:
    """Every reference the smart-wallets page cites is an SA- id of references/smart-wallets.json."""
    cited = []
    for where, string in text_strings(category, "smart-wallets"):
        cited += [(where, ref_id) for ref_id in sitedata.REF_MARKER.findall(string)]
    for where, value in _refs_lists(category, "smart-wallets"):
        cited += [(where, ref_id) for ref_id in value]
    bad = [f"{where}: {ref_id!r} is not in references/smart-wallets.json" for where, ref_id in cited if ref_id not in ref_ids]
    return len(cited), bad


def _refs_lists(value: object, where: str):
    if isinstance(value, list):
        for index, item in enumerate(value):
            yield from _refs_lists(item, f"{where}[{index}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            if key == "refs" and isinstance(item, list):
                yield f"{where}.refs", item
            else:
                yield from _refs_lists(item, f"{where}.{key}")


# --- tests on the real data ----------------------------------------------------------------------


class RuleCase(unittest.TestCase):
    def assertRuleHolds(self, result: tuple[int, Violations]) -> None:
        checked, bad = result
        self.assertGreater(checked, 0, "the rule checked nothing")
        self.assertEqual(bad, [], "\n".join(bad))

    def assertRuleFails(self, result: tuple[int, Violations], fragment: str) -> None:
        _, bad = result
        self.assertTrue(any(fragment in line for line in bad), f"no violation containing {fragment!r} in {bad}")


class RankFileTest(RuleCase):
    """tools/cmc_rank.py, run on the fixture listings into a temporary folder (§3.2, D5)."""

    def run_tool(self, tmp: Path) -> dict:
        files = minimal_data_files()
        alpha = files["categories/chains.json"]["entries"][0]
        alpha["cmc_id"] = 1  # Bitcoin's id in the fixture listings
        data_dir, _ = write_minimal_site(tmp / "site", files)
        out = tmp / "market-rank.json"
        subprocess.run([sys.executable, "-I", str(CMC_RANK_TOOL), str(LISTINGS_FIXTURE), "--out", str(out),
                        "--data", str(data_dir)], check=True, capture_output=True, text=True)
        return json.loads(out.read_text(encoding="utf-8"))

    def test_rank_file_holds_only_source_date_and_ranks(self):
        with tempfile.TemporaryDirectory() as tmp:
            rank_file = self.run_tool(Path(tmp))
        self.assertRuleHolds(rank_file_shape(rank_file))
        self.assertEqual(rank_file["ranks"], {"1": 1})
        self.assertEqual(rank_file["as_of"], "2026-12-10")

    def test_rank_file_carries_nothing_from_the_listings(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = json.dumps(self.run_tool(Path(tmp)))
        for listing_value in ("Bitcoin", "BTC", "bitcoin", "pro-api", "credit_count", "platform", "fetched_at"):
            self.assertNotIn(listing_value, text)

    def test_shape_rule_catches_a_listing_copied_in(self):
        broken = {"source": "CoinMarketCap", "as_of": "2026-12-10", "ranks": {"1": 1}, "coins": [{"price": 1}]}
        self.assertRuleFails(rank_file_shape(broken), "'coins' is not one of")
        self.assertRuleFails(rank_file_shape({"source": "x", "as_of": "2026-12-10", "ranks": {"1": "1"}}),
                             "integer rank")


class NothingFromTheRankingCommittedTest(RuleCase):
    def test_git_tracks_no_rank_or_listings_file(self):
        listed = subprocess.run(["git", "-C", str(REPO_ROOT), "ls-files"], check=True, capture_output=True, text=True)
        self.assertRuleHolds(uncommittable_files(listed.stdout.splitlines()))

    def test_rule_catches_a_tracked_rank_file(self):
        self.assertRuleFails(uncommittable_files(["data/market-rank.json"]), "market-rank.json is tracked")
        self.assertRuleFails(uncommittable_files(["listings-2026-12-10.json"]), "listings-2026-12-10.json")


class NoMarketFieldTest(RuleCase):
    def test_no_price_market_cap_volume_or_rank_key_in_data(self):
        self.assertRuleHolds(market_fields(data_files()))

    def test_smart_wallets_carry_no_market_field(self):
        self.assertRuleHolds(market_fields({"categories/smart-wallets.json": read_json("categories/smart-wallets.json")}))

    def test_rule_catches_a_typed_figure(self):
        files = {"categories/chains.json": {"entries": [{"id": "a", "cmc_id": 1, "market_cap": 5}, {"price_usd": 2},
                                                        {"volume_24h": 3}, {"market_cap_rank": 4}]}}
        _, bad = market_fields(files)
        self.assertEqual(len(bad), 4, bad)


class StandardMarkerTest(RuleCase):
    def test_every_standard_id_resolves_and_none_is_left_unmarked(self):
        standard_ids = {standard["id"] for standard in read_json("standards.json")}
        self.assertRuleHolds(standard_markers(data_files(), standard_ids))

    def test_rule_catches_an_unknown_id_and_an_unmarked_mention(self):
        files = {"guidance.json": [{"latest": {"text": "[[std:fips-999]] and FIPS 204, then [[std:fips-204]]"},
                                    "name": "FIPS 205 stays plain in a name"}]}
        checked, bad = standard_markers(files, {"fips-204"})
        self.assertEqual(len(bad), 2, bad)
        self.assertRuleFails((checked, bad), "unknown standard id 'fips-999'")
        self.assertRuleFails((checked, bad), "'FIPS 204' is not a [[std:…]] marker")


class StandardIsNotACitationTest(SiteDataCase):
    """A live cell whose only marker is a standard is refused (§3.2, D7)."""

    def setUp(self) -> None:
        super().setUp()
        self.files["standards.json"] = [{"id": "fips-204", "name": "FIPS 204", "url": "https://csrc.nist.gov/", "body": "NIST"}]

    def test_live_cell_citing_only_a_standard_is_refused(self):
        self.cell("alpha", "accounts").update(text="ML-DSA accounts, [[std:fips-204]]", refs=[])
        self.assertError("must cite at least one reference")

    def test_live_cell_citing_a_standard_and_a_reference_passes(self):
        self.cell("alpha", "accounts").update(text="ML-DSA accounts, [[std:fips-204]] [[CH-001]]", refs=[])
        self.assertNoErrors()


class SecurityResearchTest(RuleCase):
    def algorithm_ref_ids(self) -> set[str]:
        return {ref["id"] for ref in read_json("references/algorithms.json")}

    def test_real_algorithms_meet_the_security_rules(self):
        self.assertRuleHolds(security_research(read_json("algorithms.json"), self.algorithm_ref_ids()))

    def test_every_minimum_id_is_an_algorithm(self):
        ids = {algorithm["id"] for algorithm in read_json("algorithms.json")}
        self.assertEqual(set(sitedata.SECURITY_RESEARCH_REQUIRED) - ids, set())

    def test_rule_catches_each_broken_case(self):
        algorithms = copy.deepcopy(read_json("algorithms.json"))
        by_id = {algorithm["id"]: algorithm for algorithm in algorithms}
        by_id["ml-kem"]["security"] = []  # a §3.2 minimum id with no entry
        by_id["ml-dsa"]["security"][0]["refs"] = []  # an entry with no reference
        by_id["slh-dsa"]["security"][0]["refs"] = ["CH-001"]  # a reference from another file
        classical = next(a for a in algorithms if a["id"] not in sitedata.SECURITY_RESEARCH_REQUIRED)
        classical["security"] = []  # empty and undated
        classical.pop("security_searched", None)
        result = security_research(algorithms, self.algorithm_ref_ids())
        self.assertRuleFails(result, "ml-kem: needs at least one")
        self.assertRuleFails(result, "ml-dsa security[0]: cites no reference")
        self.assertRuleFails(result, "slh-dsa security[0]: 'CH-001' is not in references/algorithms.json")
        self.assertRuleFails(result, f"{classical['id']}: no security entry and no security_searched date")


class SmartWalletsTest(RuleCase):
    def sa_ids(self) -> set[str]:
        return {ref["id"] for ref in read_json("references/smart-wallets.json")}

    def test_every_cited_reference_is_a_smart_wallets_reference(self):
        self.assertRuleHolds(smart_wallet_refs(read_json("categories/smart-wallets.json"), self.sa_ids()))

    def test_every_smart_wallets_reference_carries_the_sa_prefix(self):
        self.assertTrue(self.sa_ids())
        self.assertEqual([ref_id for ref_id in self.sa_ids() if not ref_id.startswith("SA-")], [])

    def test_rule_catches_a_foreign_reference(self):
        category = copy.deepcopy(read_json("categories/smart-wallets.json"))
        category["entries"][0]["details"] = [{"text": "Borrowed [[CU-001]]", "refs": ["SA-999"]}]
        result = smart_wallet_refs(category, self.sa_ids())
        self.assertRuleFails(result, "'CU-001' is not in references/smart-wallets.json")
        self.assertRuleFails(result, "'SA-999' is not in references/smart-wallets.json")


if __name__ == "__main__":
    unittest.main()
