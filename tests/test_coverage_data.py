"""Coverage-plan data tests (plan pq-tracker-coverage §10, P3 row; D13, D18, D19, log D120).

They pin the coverage counts and fail on a duplicate market id, a reference in the wrong file, or a code link that
follows a branch. Each rule returns (number of things checked, violations), as in `test_data.py`, so a failure names
every offending id at once.

Already asserted elsewhere, and reused rather than repeated here:
- every category's entry count: `test_data.EXPECTED_ENTRY_COUNTS` (this file checks that it still pins the coverage
  figures and adds the custody + MPC total and the gaps count);
- a reference id defined in two files: `test_data.test_no_reference_id_defined_twice` (and a build error);
- the smart-wallets prefix: `test_data_v2.SmartWalletsTest` (this file extends the prefix rule to every file).
"""

from __future__ import annotations

import copy
import json
import re
import unittest

from pqsite import sitedata

from .test_data import EXPECTED_ENTRY_COUNTS, category_files, read_json, reference_files

# The coverage figures of the plan (US2-US4): chains, custody and MPC wallets, Bitcoin layers, and the gaps page.
COVERAGE_COUNTS = {"chains": 101, "custody": 20, "mpc-wallets": 10, "bitcoin-layers": 6}
CUSTODY_AND_MPC = 30
GAPS = 19  # D334: transport runs ahead of signatures, and the two defend against different attacks

# A GitHub file or folder link: github.com/<owner>/<repo>/(blob|tree)/<ref>/...
GITHUB_LINK = re.compile(r"^https://github\.com/[^/]+/[^/]+/(?:blob|tree)/([^/?#]+)")
COMMIT = re.compile(r"^[0-9a-f]{7,40}$")

# V1-11: a dated "we found nothing" claim, and the announcement that would retire it.
ABSENCE_CLAIM = re.compile(r"no announcement of the activation[a-z ]*(?:found|published)[a-z ]*")
# The announcement's own reference ids, not a sentence: the first version of this rule keyed on the wording
# the fix happened to use ("had successfully activated") and so missed the real defect, where the corrected
# field said "has". A reference id survives any rewrite of the prose around it.
ANNOUNCED = re.compile(r"CH-0914|NL-0021")

Violations = list[str]


# --- rules -------------------------------------------------------------------------------------


def cmc_ids(categories: dict[str, dict]) -> tuple[int, Violations]:
    """Every `cmc_id` on a category row is an int (not a bool, not a string), and no two rows share one."""
    checked, bad, seen = 0, [], {}
    for category_id, category in categories.items():
        for entry in category.get("entries", []):
            if "cmc_id" not in entry:
                continue
            checked += 1
            where = f"{category_id}.json#{entry.get('id', '?')}"
            value = entry["cmc_id"]
            if not isinstance(value, int) or isinstance(value, bool):
                bad.append(f"{where}: cmc_id {value!r} is not an integer")
                continue
            if value in seen:
                bad.append(f"{where}: cmc_id {value} already used by {seen[value]}")
            else:
                seen[value] = where
    return checked, bad


def reference_prefixes(files: dict[str, list[dict]]) -> tuple[int, Violations]:
    """Every reference file has a prefix in `sitedata.REFERENCE_PREFIXES`, and each of its ids carries that prefix.

    The map's exceptions are about citing, not defining: MPC-wallet rows that moved from custody keep citing their
    CU- references, which stay defined in `custody.json`; so a file is checked against its own prefix only."""
    checked, bad = 0, []
    for name, refs in files.items():
        prefix = sitedata.REFERENCE_PREFIXES.get(name)
        if prefix is None:
            bad.append(f"references/{name}.json: no prefix in sitedata.REFERENCE_PREFIXES")
            continue
        for ref in refs:
            checked += 1
            if not str(ref.get("id", "")).startswith(prefix + "-"):
                bad.append(f"references/{name}.json#{ref.get('id', '?')}: id lacks the file's prefix {prefix}-")
    return checked, bad


def pinned_code_links(files: dict[str, list[dict]]) -> tuple[int, Violations]:
    """D19: a reference that links a GitHub file or folder names a commit (7 to 40 hex digits), never a
    branch such as main, master, dev, develop, HEAD or a release branch. A tag is refused too: D18 asks for the
    pinned commit that was read, and a tag can be moved.

    Every kind is held to this, not only `kind: "code"`. The narrower filter let a specification link slip: on
    2026-12-17 BEP-736 (`kind: "official"`, linked on `master`) was revised the same day the hard fork was
    announced, changing ML-DSA-44 to ML-DSA-65, so the row's parameter and "the spec" disagreed under one URL.
    A document that moves is the ordinary case for a living specification, not the exception."""
    checked, bad = 0, []
    for name, refs in files.items():
        for ref in refs:
            match = GITHUB_LINK.match(ref.get("url", ""))
            if not match:
                continue
            checked += 1
            if not COMMIT.match(match.group(1)):
                bad.append(f"references/{name}.json#{ref.get('id', '?')}: {ref['url']} is on {match.group(1)!r}, not a commit")
    return checked, bad


# --- tests -------------------------------------------------------------------------------------


def contradicted_absence_claims(files: dict[str, list[dict]]) -> tuple[int, Violations]:
    """A field saying no announcement was found, in a row that cites one (validator V1-11).

    The Zcash activation was announced by the project while three of the site's fields said no announcement
    had been found. Only the layer text was corrected, so chains, index, timeline and Node upgrades
    contradicted each other, and the decision log recorded a removal the data had not received. A claim that a
    search found nothing is a dated statement about the search, so it has to go when the thing is found -- in
    every field that carries it, not the one being edited. This reads the data as text: a field whose words
    deny an announcement is a contradiction as soon as the site cites that announcement anywhere, in this
    file or in another one. The scope matters and was wrong once: see the comment in the body.
    """
    checked = 0
    violations: Violations = []
    texts = {name: json.dumps(blob, ensure_ascii=False) for name, blob in files.items()}
    # The union, not each file on its own (validator V1-13). The first version asked whether one file both
    # denied and cited, and the real contradiction spanned two: the node-upgrades entry denied the
    # announcement while the chains data cited it, so reverting both fields named only one of them, and the
    # exact repeat -- the chain row corrected, its sibling entry forgotten -- passed green. A dated denial is
    # false as soon as the site cites the thing anywhere, whatever file the citation sits in.
    cited_anywhere = any(ANNOUNCED.search(text) for text in texts.values())
    for name, text in texts.items():
        checked += 1
        denies = ABSENCE_CLAIM.findall(text)
        if denies and cited_anywhere:
            violations.append(f"{name}: says {denies[0]!r} while the site cites the announcement")
    return checked, violations


class RuleCase(unittest.TestCase):
    def assertRuleHolds(self, result) -> None:
        checked, violations = result
        self.assertGreater(checked, 0, "the rule checked nothing")
        self.assertEqual(violations, [], f"{len(violations)} of {checked} break it:\n" + "\n".join(violations))

    def assertRuleFails(self, result, fragment: str) -> None:
        _, violations = result
        self.assertTrue(any(fragment in violation for violation in violations), f"{fragment!r} not in {violations}")


class CoverageCountsTest(unittest.TestCase):
    def test_expected_counts_pin_the_coverage_figures(self):
        pinned = {category_id: EXPECTED_ENTRY_COUNTS.get(category_id) for category_id in COVERAGE_COUNTS}
        self.assertEqual(pinned, COVERAGE_COUNTS)

    def test_custody_and_mpc_wallets_hold_30_rows(self):
        categories = category_files()
        total = sum(len(categories[category_id]["entries"]) for category_id in ("custody", "mpc-wallets"))
        self.assertEqual(total, CUSTODY_AND_MPC)

    def test_gaps_page_holds_18_gaps(self):
        self.assertEqual(len(read_json("gaps.json")), GAPS)


class CmcIdTest(RuleCase):
    def test_cmc_ids_are_integers_and_unique(self):
        self.assertRuleHolds(cmc_ids(category_files()))

    def test_rule_catches_a_string_a_bool_and_a_repeat(self):
        categories = {"chains": {"entries": [{"id": "a", "cmc_id": 1}, {"id": "b", "cmc_id": "2"},
                                             {"id": "c", "cmc_id": True}]},
                      "custody": {"entries": [{"id": "d", "cmc_id": 1}, {"id": "e"}]}}
        result = cmc_ids(categories)
        self.assertRuleFails(result, "chains.json#b: cmc_id '2' is not an integer")
        self.assertRuleFails(result, "chains.json#c: cmc_id True is not an integer")
        self.assertRuleFails(result, "custody.json#d: cmc_id 1 already used by chains.json#a")
        self.assertEqual(result[0], 4)


class ReferencePrefixTest(RuleCase):
    def test_every_reference_carries_its_file_prefix(self):
        self.assertRuleHolds(reference_prefixes(reference_files()))

    def test_rule_catches_a_wrong_prefix_and_an_unmapped_file(self):
        files = copy.deepcopy(reference_files())
        files["custody"].append({"id": "CH-9999", "url": "https://example.org/", "kind": "official"})
        files["not-a-category"] = [{"id": "XX-001"}]
        result = reference_prefixes(files)
        self.assertRuleFails(result, "references/custody.json#CH-9999: id lacks the file's prefix CU-")
        self.assertRuleFails(result, "references/not-a-category.json: no prefix")


class PinnedCodeLinkTest(RuleCase):
    def test_every_github_code_link_names_a_commit(self):
        self.assertRuleHolds(pinned_code_links(reference_files()))

    def test_rule_lists_every_branch_link(self):
        files = {"chains": [
            {"id": "CH-1", "kind": "code", "url": "https://github.com/o/r/blob/main/README.md"},
            {"id": "CH-2", "kind": "code", "url": "https://github.com/o/r/tree/master/src"},
            {"id": "CH-3", "kind": "code", "url": "https://github.com/o/r/blob/release-os-4.3/docs/a.rst"},
            {"id": "CH-4", "kind": "code", "url": "https://github.com/o/r/blob/v1.2.0/a.go#L1"},
            {"id": "CH-5", "kind": "code", "url": "https://github.com/o/r/blob/HEAD/a.go"},
            {"id": "CH-6", "kind": "code", "url": "https://github.com/o/r/blob/0123abc/a.go#L1-L2"},
            {"id": "CH-7", "kind": "code", "url": "https://github.com/o/r/blob/" + "a" * 40 + "/a.go"},
            # not `kind: "code"`, and held to the rule all the same: this is the shape that slipped, a
            # specification linked on a branch that was revised under the URL (BEP-736, 2026-12-17)
            {"id": "CH-8", "kind": "official", "url": "https://github.com/o/r/blob/master/BIP.md"},
            {"id": "CH-9", "kind": "code", "url": "https://gitlab.com/o/r/-/blob/main/a.go"},
        ]}
        checked, violations = pinned_code_links(files)
        self.assertEqual(checked, 8)
        flagged = sorted(violation.split(":")[0].split("#")[1] for violation in violations)
        self.assertEqual(flagged, ["CH-1", "CH-2", "CH-3", "CH-4", "CH-5", "CH-8"])
        self.assertRuleFails((checked, violations), "https://github.com/o/r/blob/main/README.md is on 'main'")


class ContradictedAbsenceTest(RuleCase):
    def test_no_file_denies_an_announcement_it_also_cites(self):
        self.assertRuleHolds(contradicted_absence_claims(
            {**category_files(), "node-upgrades/l1.json": read_json("node-upgrades/l1.json")}))

    def test_the_rule_catches_the_v1_11_shape(self):
        broken = {"chains.json": {"entries": [{"layers": {"accounts": {
            "text": "Zcash announced it activated [[CH-0914]]"}},
            "milestone": {"text": "the chain passed the height; no announcement of the activation found when checked"}}]}}
        self.assertRuleFails(contradicted_absence_claims(broken), "while the site cites the announcement")

    def test_the_rule_catches_a_denial_in_another_file_than_the_citation(self):
        """V1-13: the shape the first version waved through, with the citation in a different file.

        One field corrected and its sibling in another file forgotten is V1-11's own shape, and a per-file
        reading calls it clean: the forgotten file denies without citing, so nothing inside it contradicts.
        The validator built this exact state and the rule was green on it."""
        split = {"chains.json": {"entries": [{"layers": {"accounts": {"text": "announced [[CH-0914]]"}}}]},
                 "node-upgrades/l1.json": [{"enables": "past that height, with no announcement of the "
                                                       "activation published when this was checked."}]}
        self.assertRuleFails(contradicted_absence_claims(split), "node-upgrades/l1.json")


# Kept last on purpose (validator V1-14). It sat above `ContradictedAbsenceTest`, which was appended after
# it, so `python3 -m tests.test_coverage_data` defined nothing below the block: it ran 9 tests, silently
# dropped that class's three, and printed OK. `unittest discover` imports the module and runs them, so the
# suite count was right and only the by-hand run was blind -- the worst shape for this rule in particular,
# whose whole history is a check that passed in a direction nobody had tested.
if __name__ == "__main__":
    unittest.main()
