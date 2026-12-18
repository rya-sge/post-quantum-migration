"""A cell's short line must not put a step in the future that its own level says has happened.

The short line is what a reader sees in the table; the full text is behind "more". So when a level moves and the
summary is left behind, the stale half is the visible one. That is how the Zcash accounts cell broke on 2026-12-17:
`7ef1fce` moved the level to `partly-live` and rewrote the text to "NU8 (ZIP 280) activated on Mainnet at the fixed
height 3,685,000", and left the short line reading "Mainnet height not yet set". One page then said the activation
had happened and the table said the height was not set. It was caught by hand, in the fourth expert review
(`0d8d478`), not by the suite.

`_check_short` (`pqsite/sitedata.py`) already compares the short line's **numbers** against the cell's text. It could
not see this one: the stale half carried no number. This rule closes that gap from the other side — not by reading
the text, which no rule can do reliably, but by holding the short line to the level the same cell declares.

Scope, deliberately narrow:

- only the three levels that say the thing is running (`production`, `live`, `partly-live`). A `testing` or `planned`
  cell may say "not yet" as much as it likes; that is what those levels mean.
- only phrases that defer a step, listed in `DEFERS_THE_STEP`. Not negation in general: "a negation word in `short`
  must occur in the cell's text" was tried first and flags ten legitimate paraphrases ("without naming" summarising
  "does not name"), so it is noise, not a rule.

It finds nothing in today's data, which is the right result for a guard against a regression that was fixed this
morning. It is pinned against `7ef1fce` and `0d8d478` in `AgainstTheCommitsTest`, so a later narrowing of the
phrases cannot quietly stop it catching the fault it exists for.

Its neighbours: the short line's own rules — length, markers, numbers — are `test_readability.ShortLineRulesTest`.
This file asks a different question, whether the short line and the level agree, and keeps its own name so a failure
says which question failed.
"""

from __future__ import annotations

import json
import re
import subprocess
import unittest
from pathlib import Path

from pqsite import sitedata

ROOT = Path(__file__).resolve().parents[1]

# The levels that say the thing is running, from `sitedata.LEGEND`; a short line on one of these describes something
# a reader can use today.
RUNNING_LEVELS = frozenset({"production", "live", "partly-live"})

# Phrases that put a step in the future. Each is matched on word boundaries, case ignored.
DEFERS_THE_STEP = (
    "not yet",
    "not set",
    "targeted for",
    "still ahead",
    "to come",
    "expected",
)
DEFERRAL = re.compile(r"\b(?:" + "|".join(re.escape(phrase) for phrase in DEFERS_THE_STEP) + r")\b", re.I)

# The two commits this rule exists for: the one that introduced the contradiction, and the one that fixed it.
CONTRADICTION_INTRODUCED = "7ef1fce"
CONTRADICTION_FIXED = "0d8d478"
ZCASH_CELL = ("zcash", "accounts")

Violations = list[str]


def short_line_defers_a_running_step(categories: dict[str, dict]) -> tuple[int, Violations]:
    """Every short line on a `production`, `live` or `partly-live` cell, against the phrases that defer a step.

    Returns (how many short lines were read, the violations), as the data rules of `test_data` and
    `test_coverage_data` do, so one failure names every offending cell at once.
    """
    checked, bad = 0, []
    for category_id, category in sorted(categories.items()):
        for entry in category.get("entries", []):
            for layer, cell in (entry.get("layers") or {}).items():
                short = cell.get("short")
                if cell.get("level") not in RUNNING_LEVELS or not isinstance(short, str):
                    continue
                checked += 1
                found = DEFERRAL.search(short)
                if found:
                    bad.append(
                        f"{category_id}/{entry.get('id', '?')}/{layer} [{cell['level']}]: the short line says "
                        f"{found.group(0)!r}, which puts the step ahead of a level that says it is running. "
                        f"Short line: {short!r}"
                    )
    return checked, bad


def categories_at(commit: str) -> dict[str, dict]:
    """`data/categories/chains.json` as one commit holds it, so this rule can be pinned against the fault it exists
    for rather than only against today's data. Returns {} when the repository cannot be read (a worktree without
    that history), and the test that needs it skips."""
    try:
        blob = subprocess.run(
            ["git", "-C", str(ROOT), "show", f"{commit}:data/categories/chains.json"],
            capture_output=True, text=True, timeout=30, check=True,
        ).stdout
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
        return {}
    return {"chains": json.loads(blob)}


class RuleCase(unittest.TestCase):
    def assertRuleHolds(self, result) -> None:
        checked, violations = result
        self.assertGreater(checked, 0, "the rule read no short line")
        self.assertEqual(violations, [], f"{len(violations)} of {checked} break it:\n" + "\n".join(violations))


class LevelAndShortAgreeTest(RuleCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")

    def test_no_running_cell_summarises_its_step_as_still_to_come(self):
        self.assertRuleHolds(short_line_defers_a_running_step(self.site.categories))

    def test_the_rule_reaches_every_category_that_has_a_running_short_line(self):
        """A rule that silently reads nothing passes for the wrong reason. No typed figure: the cells the rule
        should read are counted here from the data, and must be the cells it did read."""
        reachable = {
            category_id: sum(
                1 for entry in category.get("entries", [])
                for cell in (entry.get("layers") or {}).values()
                if cell.get("level") in RUNNING_LEVELS and isinstance(cell.get("short"), str)
            )
            for category_id, category in self.site.categories.items()
        }
        with_cells = {category_id for category_id, count in reachable.items() if count}
        checked, _ = short_line_defers_a_running_step(self.site.categories)
        self.assertEqual(checked, sum(reachable.values()), "the rule skipped short lines it should have read")
        self.assertGreater(len(with_cells), 1, f"only {with_cells} carry a running short line; the rule reads too little")
        self.assertIn("chains", with_cells)

    def test_the_three_levels_are_the_legends_own(self):
        self.assertEqual(RUNNING_LEVELS - set(sitedata.LEGEND), set())

    def test_a_deferring_short_line_on_a_running_cell_is_caught(self):
        categories = {"chains": {"entries": [{"id": "alpha", "layers": {
            "accounts": {"level": "live", "text": "Activated on mainnet at height 1 [[CH-0001]]",
                         "short": "Activated on Testnet; Mainnet height not yet set"},
        }}]}}
        _, violations = short_line_defers_a_running_step(categories)
        self.assertEqual(len(violations), 1, violations)
        self.assertIn("chains/alpha/accounts [live]", violations[0])
        self.assertIn("'not yet'", violations[0])

    def test_the_same_short_line_on_a_testing_cell_is_left_alone(self):
        """`testing` and `planned` mean the step is ahead, so deferring language is correct there."""
        categories = {"chains": {"entries": [{"id": "alpha", "layers": {
            "accounts": {"level": "testing", "where": "testnet", "text": "On the test network [[CH-0001]]",
                         "short": "Activated on Testnet; Mainnet height not yet set"},
        }}]}}
        self.assertEqual(short_line_defers_a_running_step(categories), (0, []))

    def test_every_listed_phrase_is_caught_on_a_running_cell(self):
        for phrase in DEFERS_THE_STEP:
            with self.subTest(phrase=phrase):
                categories = {"chains": {"entries": [{"id": "alpha", "layers": {
                    "accounts": {"level": "production", "text": "x", "short": f"Signing is live; mainnet {phrase}"},
                }}]}}
                _, violations = short_line_defers_a_running_step(categories)
                self.assertEqual(len(violations), 1, f"{phrase!r} is listed and not caught")


class AgainstTheCommitsTest(RuleCase):
    """The rule against the fault it exists for: red at the commit that introduced it, green at the fix.

    Without this, narrowing `DEFERS_THE_STEP` later would still leave every test above passing.
    """

    def test_the_rule_fires_on_the_commit_that_left_the_short_line_behind(self):
        categories = categories_at(CONTRADICTION_INTRODUCED)
        if not categories:
            self.skipTest(f"{CONTRADICTION_INTRODUCED} is not in this checkout's history")
        _, violations = short_line_defers_a_running_step(categories)
        self.assertTrue(
            any(f"{ZCASH_CELL[0]}/{ZCASH_CELL[1]}" in violation for violation in violations),
            f"the rule does not catch the Zcash cell at {CONTRADICTION_INTRODUCED}: {violations}",
        )

    def test_the_rule_is_quiet_on_the_commit_that_fixed_it(self):
        categories = categories_at(CONTRADICTION_FIXED)
        if not categories:
            self.skipTest(f"{CONTRADICTION_FIXED} is not in this checkout's history")
        self.assertRuleHolds(short_line_defers_a_running_step(categories))


if __name__ == "__main__":
    unittest.main()
