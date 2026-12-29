"""Tests of the data loader and its validation rules (plan pq-roadmap-site §3.1, §3.6).

Each rule is tested twice: the minimal data passes it, and one change to that data breaks it.
The minimal data is built in a temporary folder by `write_minimal_site`, also used by test_render.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata

LESSON_HTML = "<h1>The threat</h1>\n<p>About {{ml-dsa}} [[LE-0001]].</p>\n"
# Every post-quantum algorithm needs one Security research entry (pq-roadmap-site-v2 §3.2, D9).
SECURITY_ENTRY = {"date": "2024-08", "kind": "standard", "finding": "Published as a standard.", "refs": ["AL-0001"]}


def minimal_data_files() -> dict[str, object]:
    """Data-folder path -> JSON value: one category with every level, refs and a term marker, and the other files."""
    entry_alpha = {
        "id": "alpha", "name": "Alpha", "url": "https://alpha.example/", "kind": "L1",
        "layers": {
            "accounts": {"level": "live", "text": "ML-DSA accounts {{ml-dsa}}", "short": "ML-DSA accounts", "refs": ["CH-0001"]},
            "consensus": {"level": "testing", "where": "testnet", "text": "testnet [[CH-0002]]", "short": "testnet", "refs": []},
        },
        "schemes": ["ml-dsa"], "today": ["ecdsa-secp256k1"], "params": "ML-DSA-65",
        "milestone": {"text": "Mainnet fork", "date": "2027-03", "refs": ["CH-0002"]},
        "details": [{"text": "A detail", "refs": ["CH-0001"]}],
        # Every Blockchains row but an n/a one answers Old keys (pq-improvement-report#D40, log D462).
        "legacy_keys": {"label": "Not stated", "text": "The plan does not say [[CH-0001]]", "refs": ["CH-0001"]},
        "as_of": "2026-12-08",
    }
    entry_beta = {
        "id": "beta", "name": "Beta", "url": "https://beta.example/",
        "layers": {
            "accounts": {"level": "planned", "text": "draft", "short": "draft", "refs": ["CH-0002"]},
            "consensus": {"level": "none", "text": "no published plan found (searched 2026-12-09)", "short": "None found (searched 2026-12-09)", "refs": []},
        },
        "schemes": [], "as_of": "2026-12-09",
        "legacy_keys": {"label": "Not stated", "text": "The draft does not say [[CH-0002]]", "refs": ["CH-0002"]},
    }
    entry_gamma = {
        "id": "gamma", "name": "Gamma",
        "layers": {
            "accounts": {"level": "not-covered", "text": "outside the plan", "short": "outside the plan", "refs": []},
            "consensus": {"level": "na", "text": "no consensus of its own", "short": "no consensus of its own", "refs": []},
        },
        "schemes": [], "as_of": "2026-12-09",
        "legacy_keys": {"label": "No migration yet", "text": "Nothing published [[CH-0002]]", "refs": ["CH-0002"]},
    }
    reference = {"publisher": "Example", "date": "2026-12-01", "kind": "official", "accessed": "2026-12-09"}
    return {
        "categories/chains.json": {
            "id": "chains", "title": "Blockchains", "intro": "Intro citing [[CH-0001]].", "as_of": "2026-12-09",
            # Every category carries the header menu's one-liner (pq-plan73#D82), checked like `short`.
            "nav_line": "What each chain has published on its account and consensus signatures.",
            "layers": ["accounts", "consensus"], "entries": [entry_alpha, entry_beta, entry_gamma],
            "gaps": [{"text": "A gap", "refs": ["CH-0002"]}], "takeaways": [{"text": "Check {{ml-dsa|keys}}", "refs": []}],
        },
        "references/chains.json": [
            {"id": "CH-0001", "title": "Alpha PQ", "url": "https://alpha.example/pq", **reference},
            {"id": "CH-0002", "title": "Alpha testnet", "url": "https://alpha.example/testnet", **reference},
        ],
        "references/algorithms.json": [{"id": "AL-0001", "title": "FIPS 204", "url": "https://al.example/", **reference}],
        "references/learn.json": [{"id": "LE-0001", "title": "A lesson source", "url": "https://learn.example/", **reference}],
        "references/timeline.json": [{"id": "TL-0001", "title": "An advisory", "url": "https://tl.example/", **reference}],
        "algorithms.json": [
            {"id": "ml-dsa", "name": "ML-DSA", "classical": False, "family": "lattice", "use": "signature",
             "sizes": {}, "summary": "", "refs": [], "security": [SECURITY_ENTRY]},
            {"id": "ecdsa-secp256k1", "name": "ECDSA (secp256k1)", "classical": True, "family": "", "use": "signature",
             "sizes": {}, "summary": "", "refs": [], "security_searched": "2026-12-11"},
        ],
        "terms.json": [{"id": "ml-dsa", "term": "ML-DSA", "short": "A lattice signature.", "long": "", "related": [], "refs": []}],
        "timeline.json": [{"date": "2026-12-02", "who": "NSA", "what": "Advisory", "refs": ["TL-0001"], "categories": ["chains"], "topic": "government"}],
        "guidance.json": [{"id": "nist", "authority": "NIST", "country": "US",
                           "latest": {"text": "Statement", "date": "2026-12-03", "refs": ["TL-0001"]},
                           "algorithms": "ML-DSA", "hybrid": "Allowed", "deadlines": "2035", "links": []}],
        "gaps.json": [],
    }


def write_minimal_site(root: Path, data_files: dict[str, object] | None = None,
                       lessons: dict[str, str] | None = None) -> tuple[Path, Path]:
    """Write the data and content folders under `root`; returns (data dir, content dir)."""
    data_dir, content_dir = root / "data", root / "content"
    for relative, value in (minimal_data_files() if data_files is None else data_files).items():
        path = data_dir / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
    learn_dir = content_dir / "learn"
    learn_dir.mkdir(parents=True, exist_ok=True)
    for name, html in ({"01-the-threat.html": LESSON_HTML} if lessons is None else lessons).items():
        (learn_dir / name).write_text(html, encoding="utf-8")
    return data_dir, content_dir


class SiteDataCase(unittest.TestCase):
    """Loads a variant of the minimal data in a temporary folder and returns its problems."""

    def setUp(self) -> None:
        self.files = copy.deepcopy(minimal_data_files())
        self.lessons = {"01-the-threat.html": LESSON_HTML}

    def load(self) -> sitedata.Site:
        with tempfile.TemporaryDirectory() as tmp:
            return sitedata.load(*write_minimal_site(Path(tmp), self.files, self.lessons))

    def problems(self, severity: str) -> list[str]:
        return [str(problem) for problem in self.load().validate() if problem.severity == severity]

    def assertNoErrors(self) -> None:
        self.assertEqual(self.problems("error"), [])

    def assertError(self, fragment: str) -> None:
        errors = self.problems("error")
        self.assertTrue(any(fragment in message for message in errors), f"no error containing {fragment!r} in {errors}")

    def assertWarning(self, fragment: str) -> None:
        warnings = self.problems("warning")
        self.assertTrue(any(fragment in message for message in warnings), f"no warning containing {fragment!r} in {warnings}")

    def entry(self, entry_id: str) -> dict:
        return next(e for e in self.files["categories/chains.json"]["entries"] if e["id"] == entry_id)

    def cell(self, entry_id: str, layer: str) -> dict:
        return self.entry(entry_id)["layers"][layer]


class LoadTest(SiteDataCase):
    def test_load_reads_every_file(self):
        site = self.load()
        self.assertEqual(list(site.categories), ["chains"])
        self.assertEqual(set(site.refs), {"AL-0001", "CH-0001", "CH-0002", "LE-0001", "TL-0001"})
        self.assertEqual(site.ref_files["LE-0001"], "learn")
        self.assertIn("ml-dsa", site.terms)
        self.assertEqual(set(site.algorithms), {"ml-dsa", "ecdsa-secp256k1"})
        self.assertEqual(len(site.timeline), 1)
        self.assertEqual(len(site.guidance), 1)
        self.assertEqual(site.snapshot, "2026-12-09")

    def test_minimal_data_has_no_error(self):
        self.assertNoErrors()

    def test_lesson_is_loaded_with_its_title_and_order(self):
        lesson = self.load().lessons[0]
        self.assertEqual((lesson["slug"], lesson["title"], lesson["order"]), ("the-threat", "The threat", 1))

    def test_invalid_json_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir, content_dir = write_minimal_site(Path(tmp))
            (data_dir / "terms.json").write_text("{not json", encoding="utf-8")
            errors = [p for p in sitedata.load(data_dir, content_dir).validate() if p.severity == "error"]
        self.assertTrue(any("invalid JSON" in p.message for p in errors))


class MissingFileTest(SiteDataCase):
    def test_missing_category_file_is_a_warning_not_an_error(self):
        self.assertNotIn("categories/oracles.json", " ".join(self.problems("error")))
        self.assertWarning("categories/oracles.json: file missing")

    def test_missing_timeline_is_a_warning_not_an_error(self):
        del self.files["timeline.json"]
        self.assertWarning("timeline.json: file missing")
        self.assertNotIn("timeline.json: file missing", " ".join(self.problems("error")))


class LevelTest(SiteDataCase):
    def test_every_legend_level_passes(self):
        levels = {cell["level"] for e in self.files["categories/chains.json"]["entries"] for cell in e["layers"].values()}
        # The fixture holds six levels; D61, D62 and the 2026-12-13 split add research, in production and partly live.
        self.assertEqual(levels | {"production", "research", "partly-live"}, set(sitedata.LEGEND))
        self.assertNoErrors()

    def test_partial_is_split_into_partly_live_and_testing(self):
        """The person's choice of 2026-12-13: partly live ranks above testing, both below live and above planned."""
        order = list(sitedata.LEGEND)
        self.assertNotIn("partial", order)
        self.assertEqual(order[:5], ["production", "live", "partly-live", "testing", "planned"])
        self.cell("alpha", "consensus")["level"] = "partly-live"
        self.cell("alpha", "consensus").pop("where")
        self.assertNoErrors()

    def test_a_testing_chain_cell_needs_a_known_where(self):
        self.cell("alpha", "consensus").pop("where")
        self.assertError("a testing cell needs where")
        self.cell("alpha", "consensus")["where"] = "mainnet-limited"
        self.assertError("where 'mainnet-limited' is not one of testnet, devnet, released-off")

    def test_where_only_on_a_testing_cell(self):
        self.cell("alpha", "accounts")["where"] = "testnet"
        self.assertError("where is only for a testing cell")

    def test_production_and_research_levels_pass_and_need_a_reference(self):
        self.cell("alpha", "accounts")["level"] = "production"
        self.cell("beta", "accounts")["level"] = "research"
        self.assertNoErrors()
        self.cell("beta", "accounts")["refs"] = []
        self.cell("beta", "accounts")["text"] = "a proof of concept"
        self.assertError("beta")

    def test_level_outside_the_legend_is_an_error(self):
        self.cell("gamma", "accounts")["level"] = "green"
        self.assertError("level 'green' is not one of")


class RefsRequiredTest(SiteDataCase):
    def test_inline_marker_counts_as_a_reference(self):
        self.assertEqual(self.cell("alpha", "consensus")["refs"], [])  # cites only through [[CH-0002]] in its text
        self.assertNoErrors()

    def test_live_partial_planned_without_reference_are_errors(self):
        for entry_id, layer, level in (("alpha", "accounts", "live"), ("alpha", "consensus", "testing"), ("beta", "accounts", "planned")):
            with self.subTest(level=level):
                self.setUp()
                cell = self.cell(entry_id, layer)
                cell["refs"], cell["text"] = [], "no source"
                self.assertError(f"a {level!r} cell must cite at least one reference")

    def test_none_not_covered_na_may_have_no_reference(self):
        self.assertEqual(self.cell("gamma", "consensus")["refs"], [])
        self.assertNoErrors()


class SearchedSuffixTest(SiteDataCase):
    def test_none_without_searched_date_is_an_error(self):
        self.cell("beta", "consensus")["text"] = "no published plan found"
        self.assertError("must end with \"(searched YYYY-MM-DD)\"")

    def test_none_with_malformed_date_is_an_error(self):
        self.cell("beta", "consensus")["text"] = "nothing (searched December 2026)"
        self.assertError("(searched YYYY-MM-DD)")


class UnknownIdTest(SiteDataCase):
    def test_unknown_reference_id_in_refs_is_an_error_naming_the_entry(self):
        self.entry("alpha")["details"][0]["refs"] = ["CH-0999"]
        self.assertError("categories/chains.json#alpha: unknown reference id 'CH-0999'")

    def test_unknown_reference_id_in_a_marker_is_an_error(self):
        self.files["categories/chains.json"]["intro"] = "See [[XX-404]]."
        self.assertError("unknown reference id 'XX-404'")

    def test_unknown_reference_id_in_a_lesson_is_an_error(self):
        self.lessons["01-the-threat.html"] = "<h1>T</h1><p>[[LE-404]]</p>"
        self.assertError("content/learn/01-the-threat.html: unknown reference id 'LE-404'")

    def test_unknown_term_id_is_an_error(self):
        self.entry("alpha")["details"][0]["text"] = "About {{no-such-term}}"
        self.assertError("unknown term id 'no-such-term'")

    def test_unknown_term_with_label_is_an_error(self):
        self.files["timeline.json"][0]["what"] = "About {{nope|a label}}"
        self.assertError("unknown term id 'nope'")

    def test_unknown_algorithm_in_schemes_or_today_is_an_error(self):
        for key in ("schemes", "today"):
            with self.subTest(key=key):
                self.setUp()
                self.entry("alpha")[key] = ["kyber"]
                self.assertError(f"unknown algorithm id 'kyber' in {key}")


class ClosedAlgorithmListTest(SiteDataCase):
    def test_every_closed_list_id_is_accepted(self):
        self.files["algorithms.json"] = [{"id": i, "name": i, "classical": False, "security": [SECURITY_ENTRY]}
                                         for i in sitedata.ALGORITHM_IDS]
        self.entry("alpha")["today"] = []
        self.assertNoErrors()

    def test_id_outside_the_closed_list_is_an_error(self):
        self.files["algorithms.json"].append({"id": "kyber", "name": "Kyber", "classical": False})
        self.assertError("algorithms.json#kyber: id not in the closed list")


class ReferenceEntryTest(SiteDataCase):
    def test_prefix_of_another_file_is_a_warning(self):
        self.files["references/learn.json"].append({"id": "CH-0900", "title": "Misfiled", "url": "https://m.example/",
                                                   "kind": "official"})
        self.files["categories/chains.json"]["intro"] += " [[CH-0900]]"
        self.assertWarning("id does not carry this file's prefix LE-")
        self.assertNoErrors()

    def test_unknown_kind_is_a_warning(self):
        self.files["references/chains.json"][0]["kind"] = "blog"
        self.assertWarning("kind 'blog' is not one of")

    def test_known_kinds_give_no_kind_warning(self):
        self.assertFalse(any("kind" in w for w in self.problems("warning")))

    def test_non_web_url_is_an_error(self):
        self.files["references/chains.json"][0]["url"] = "javascript:alert(1)"
        self.assertError("reference URL is not an http(s) URL")

    def test_same_id_in_two_files_is_an_error(self):
        self.files["references/timeline.json"].append(dict(self.files["references/chains.json"][0]))
        self.assertError("reference id also in references/")

    def test_same_url_in_two_files_is_only_a_warning(self):
        self.files["references/timeline.json"][0]["url"] = "https://alpha.example/pq"
        self.assertWarning("same URL as an entry of")
        self.assertNoErrors()

    def test_reference_never_cited_is_a_warning(self):
        self.files["references/chains.json"].append({"id": "CH-0003", "title": "Unused", "url": "https://u.example/",
                                                    "kind": "official"})
        self.assertWarning("references/chains.json#CH-0003: reference never cited")


class EntryShapeTest(SiteDataCase):
    def test_entry_without_as_of_is_an_error(self):
        del self.entry("beta")["as_of"]
        self.assertError("categories/chains.json#beta: entry without as_of")

    def test_category_id_must_match_its_file(self):
        self.files["categories/chains.json"]["id"] = "oracles"
        self.assertError("does not match the file name")


class LessonFileNameTest(SiteDataCase):
    def test_numbered_slug_file_is_a_lesson(self):
        self.lessons["02-what-is-exposed.html"] = "<h1>Exposed</h1>"
        self.assertEqual([lesson["slug"] for lesson in self.load().lessons], ["the-threat", "what-is-exposed"])

    def test_badly_named_file_is_skipped_with_a_warning(self):
        self.lessons["Lesson Two.html"] = "<h1>Two</h1>"
        self.assertWarning("not a lesson file name")
        self.assertEqual(len(self.load().lessons), 1)

    def test_lesson_without_h1_falls_back_to_its_slug(self):
        self.lessons["01-the-threat.html"] = "<p>No title</p>"
        self.assertWarning("no <h1> title")
        self.assertEqual(self.load().lessons[0]["title"], "the-threat")


class UsersOfTest(SiteDataCase):
    def test_post_quantum_id_is_found_through_schemes(self):
        users = self.load().users_of("ml-dsa")
        self.assertEqual([(category, entry["id"]) for category, entry in users], [("chains", "alpha")])

    def test_classical_id_is_found_through_today(self):
        users = self.load().users_of("ecdsa-secp256k1")
        self.assertEqual([(category, entry["id"]) for category, entry in users], [("chains", "alpha")])

    def test_classical_id_is_not_found_through_schemes(self):
        self.entry("alpha")["today"] = []
        self.entry("beta")["schemes"] = ["ecdsa-secp256k1"]
        self.assertEqual(self.load().users_of("ecdsa-secp256k1"), [])


if __name__ == "__main__":
    unittest.main()
