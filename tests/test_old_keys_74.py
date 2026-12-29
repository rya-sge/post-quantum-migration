"""The "Old keys" answer on chain rows (`legacy_keys`): do legacy keys still unlock funds after migration?

The question is PQ Tracker's, which carries it as one of its eight metrics; the About page credits it among the
"Ideas from others", and every answer here is built from the project's own sources, never from that tracker's cells.

Four things are tested:

- **the editorial rule**: every chain row whose accounts layer is at `testing` or above carries a labelled, cited
  answer, because those are the rows a reader can ask the question of. The rule self-maintains: a row that rises to
  `testing` without a surveyed answer fails here rather than shipping a silent gap;
- **each rule of `_check_legacy_keys`**, on a bad copy of a real row, with its message. "Not stated" still has to cite:
  a source that was read and does not answer the question is worth showing, and without a citation a reader cannot
  tell it from a row nobody looked at. `old_keys` was governed the opposite way for a few hours on 2026-12-21 and now
  matches, D15 having been amended for it (D276), so the identical phrase means the identical thing on both lines;
- **the rendered line**, once per row that has the field, as the label then the project's own answer;
- **the two fields stay apart**. `old_keys` belongs to a published upgrade path and says what the plan does with keys
  whose holder never moves them; `legacy_keys` says what the migration on offer does to the classical key of an
  account that does migrate. NEAR, Algorand and Flare answer "Not stated" to the first and carry a documented answer
  to the second, which is why a row must be able to hold the field with no path at all. The other direction is checked
  too: a row developed enough to publish an ordered upgrade path is developed enough to answer this question, so all
  nine path rows carry an answer even though four of them sit below `testing`.

Bad fixtures are built from a deep copy of a real row; nothing is written into `data/`.
"""

from __future__ import annotations

import copy
import json
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render import category as category_page
from pqsite.sitedata import LEGACY_KEYS_LABELS

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CHAIN_LAYERS = ["accounts", "consensus"]
NEAR_WHERE = "categories/chains.json#near"
# The accounts levels at which a chain has a migration a reader can ask the question of (the brief's scope).
ANSWERABLE_LEVELS = frozenset({"testing", "partly-live", "live", "production"})
OLD_KEYS_LINE = re.compile(
    r'<li class="old-keys" id="e-(?P<id>[a-z0-9-]+)-old-keys"><strong>Old keys:</strong> '
    r'<span class="old-keys-label">(?P<label>[^<]+)</span> \u2014 '
)


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


def chain_rows() -> dict[str, dict]:
    return {entry["id"]: entry for entry in read_json("categories/chains.json")["entries"]}


def load_site() -> sitedata.Site:
    return sitedata.load(DATA_DIR, ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def messages(problems: list) -> list[str]:
    return [problem.message for problem in problems]


def accounts_level(entry: dict) -> str:
    return ((entry.get("layers") or {}).get("accounts") or {}).get("level", "")


class OldKeysDataTest(unittest.TestCase):
    """Which rows answer, and what their answers are made of."""

    @classmethod
    def setUpClass(cls):
        cls.rows = chain_rows()
        cls.site = load_site()

    def answerable(self) -> list[str]:
        return [row_id for row_id, entry in self.rows.items() if accounts_level(entry) in ANSWERABLE_LEVELS]

    def test_there_are_rows_to_check(self):
        # A guard: if the levels or the scope ever change, the rules below must not pass by testing nothing.
        self.assertGreaterEqual(len(self.answerable()), 20)

    def test_every_row_with_a_migration_answers(self):
        # The editorial rule: accounts at testing or above means the question has an answer worth writing.
        for row_id in self.answerable():
            with self.subTest(row=row_id):
                self.assertIn("legacy_keys", self.rows[row_id],
                              f"{row_id} is at {accounts_level(self.rows[row_id])} and has no Old keys answer")

    def test_every_answer_has_a_label_from_the_vocabulary(self):
        # The label is unranked and drawn from a closed list, so two rows with the same answer read the same way.
        for row_id, entry in self.rows.items():
            cell = entry.get("legacy_keys")
            if cell is None:
                continue
            with self.subTest(row=row_id):
                self.assertIn(cell.get("label"), LEGACY_KEYS_LABELS)

    def test_every_answer_cites_a_reference_that_resolves(self):
        # Including the "Not stated" rows, which is where this differs from `old_keys`.
        for row_id, entry in self.rows.items():
            cell = entry.get("legacy_keys")
            if cell is None:
                continue
            with self.subTest(row=row_id):
                self.assertTrue(cell.get("refs"), f"{row_id} cites nothing")
                for ref_id in cell["refs"]:
                    self.assertIn(ref_id, self.site.refs, f"{row_id} cites {ref_id}")

    def test_not_stated_rows_still_cite(self):
        # The honest "not stated" is a source that was read and does not answer; it is not an empty cell.
        not_stated = [row_id for row_id, entry in self.rows.items()
                      if (entry.get("legacy_keys") or {}).get("label") == "Not stated"]
        self.assertTrue(not_stated)
        for row_id in not_stated:
            with self.subTest(row=row_id):
                self.assertTrue(self.rows[row_id]["legacy_keys"]["refs"])

    def test_no_classical_key_agrees_with_the_row_schemes(self):
        # A row that still signs with an elliptic-curve scheme cannot claim never to have had a classical key.
        for row_id, entry in self.rows.items():
            if (entry.get("legacy_keys") or {}).get("label") != "No classical key":
                continue
            with self.subTest(row=row_id):
                classical = [algo_id for algo_id in entry.get("today") or []
                             if self.site.algorithms.get(algo_id, {}).get("classical")]
                self.assertEqual(classical, [])

    def test_every_row_with_an_upgrade_path_answers(self):
        # A row whose project published ordered steps is developed enough to answer, whatever its accounts level:
        # four of the nine sit at `planned`, and Bitcoin's is the only published case of a consensus rule retiring
        # the key rather than a holder or an announcement.
        with_a_path = [row_id for row_id, entry in self.rows.items() if entry.get("path")]
        self.assertGreaterEqual(len(with_a_path), 9)
        for row_id in with_a_path:
            with self.subTest(row=row_id):
                self.assertIn("legacy_keys", self.rows[row_id])

    def test_a_row_may_answer_without_an_upgrade_path(self):
        # `legacy_keys` is not `old_keys`: most answering rows publish no ordered upgrade path at all.
        without_a_path = [row_id for row_id, entry in self.rows.items()
                          if "legacy_keys" in entry and not entry.get("path")]
        self.assertGreaterEqual(len(without_a_path), 15)

    def test_the_two_key_fields_are_not_the_same_answer(self):
        # Silent roadmap, documented account docs. If these ever matched, one of the two fields is redundant there.
        for row_id in ("near", "algorand", "flare"):
            with self.subTest(row=row_id):
                entry = self.rows[row_id]
                self.assertEqual(entry["old_keys"]["text"], sitedata.OLD_KEYS_NOT_STATED)
                self.assertNotEqual(entry["legacy_keys"]["label"], "Not stated")


class OldKeysCheckTest(unittest.TestCase):
    """Each rule of `_check_legacy_keys` rejects a bad copy of NEAR's answer with its message."""

    @classmethod
    def setUpClass(cls):
        cls.near = chain_rows()["near"]
        cls.site = load_site()

    def bad(self, change) -> dict:
        entry = copy.deepcopy(self.near)
        change(entry)
        return entry

    def assertRejected(self, entry: dict, message: str, where: str = NEAR_WHERE):
        problems = sitedata._check_legacy_keys(entry, where, self.site)
        self.assertIn(message, messages(problems))
        self.assertTrue(all(problem.severity == "error" for problem in problems), [str(p) for p in problems])

    def test_the_good_copy_passes(self):
        self.assertEqual(sitedata._check_legacy_keys(copy.deepcopy(self.near), NEAR_WHERE, self.site), [])

    def test_a_row_without_the_field_is_refused(self):
        # The field was optional until every Blockchains row answered it (pq-improvement-report#D40, log D462):
        # a chain with no migration now says "No migration yet", and a row with no answer is a fault.
        self.assertRejected(self.bad(lambda entry: entry.pop("legacy_keys")),
                            "no legacy_keys: every Blockchains row except an n/a one answers Old keys, "
                            "\"No migration yet\" where nothing is published")

    def test_the_field_outside_chains_is_refused(self):
        self.assertRejected(copy.deepcopy(self.near),
                            "legacy_keys on category 'permissioned-ledgers': only chains rows carry one",
                            where="categories/permissioned-ledgers.json#near")

    def test_a_label_outside_the_vocabulary_is_refused(self):
        self.assertRejected(self.bad(lambda entry: entry["legacy_keys"].update(label="Mostly gone")),
                            "legacy_keys label 'Mostly gone' is not one of "
                            + ", ".join(repr(label) for label in LEGACY_KEYS_LABELS))
        self.assertRejected(self.bad(lambda entry: entry["legacy_keys"].pop("label")),
                            "legacy_keys label None is not one of "
                            + ", ".join(repr(label) for label in LEGACY_KEYS_LABELS))

    def test_a_missing_text_is_refused(self):
        expected = "legacy_keys without a text: say what the migration does to the classical key"
        self.assertRejected(self.bad(lambda entry: entry["legacy_keys"].update(text="")), expected)
        self.assertRejected(self.bad(lambda entry: entry["legacy_keys"].update(text="   ")), expected)

    def test_an_answer_without_a_reference_is_refused(self):
        expected = "legacy_keys text must cite at least one reference"
        self.assertRejected(self.bad(lambda entry: entry["legacy_keys"].update(refs=[])), expected)
        self.assertRejected(self.bad(lambda entry: entry["legacy_keys"].update(refs="CH-0146")), expected)

    def test_a_field_that_is_not_an_object_is_refused(self):
        self.assertRejected(self.bad(lambda entry: entry.update(legacy_keys="Valid until removed")),
                            "legacy_keys is not an object {label, text, refs}")

    def test_no_classical_key_on_a_row_that_signs_with_one_is_refused(self):
        self.assertRejected(self.bad(lambda entry: entry["legacy_keys"].update(label="No classical key")),
                            "legacy_keys label 'No classical key' with classical schemes in today: "
                            "eddsa-ed25519, ecdsa-secp256k1")


class OldKeysPageTest(unittest.TestCase):
    """The line as a reader meets it on the chains page, and the credit on the About page."""

    @classmethod
    def setUpClass(cls):
        cls.rows = chain_rows()
        site = load_site()
        cls.page = category_page.render(site)["chains.html"]
        cls.about = PAGES["static"](site)["about.html"]

    def test_one_line_for_every_row_that_answers(self):
        rendered = {match.group("id"): match.group("label") for match in OLD_KEYS_LINE.finditer(self.page)}
        answered = {row_id: entry["legacy_keys"]["label"]
                    for row_id, entry in self.rows.items() if "legacy_keys" in entry}
        self.assertEqual(rendered, answered)

    def test_the_line_carries_the_rows_own_answer(self):
        # Spot-checks across seven labels, each the project's own wording.
        self.assertIn("only the Falcon key can authorize its transactions", self.page)
        self.assertIn("can&#x27;t be undone", self.page)
        self.assertIn("old addresses keep working, and the network does not fork", self.page)
        self.assertIn("no new account type, no address change, no balance migration", self.page)
        self.assertIn("abandoned keys that never migrate remain unspendable", self.page)
        self.assertIn("it can never be restored", self.page)
        self.assertIn("switch, only if needed", self.page)

    def test_a_row_with_no_answer_has_no_line(self):
        silent = [row_id for row_id, entry in self.rows.items() if "legacy_keys" not in entry]
        self.assertTrue(silent)
        for row_id in silent:
            with self.subTest(row=row_id):
                self.assertNotIn(f'id="e-{row_id}-old-keys"', self.page)

    def test_the_about_page_credits_pq_tracker_for_the_idea(self):
        ideas = self.about.split('id="ideas-from-others"', 1)[1].split("<h2", 1)[0]
        self.assertIn("Four features here were somebody", self.about)
        self.assertIn("pqtracker.xyz", ideas)
        self.assertIn("Old keys", ideas)
        self.assertEqual(ideas.count("<li>"), 4)


if __name__ == "__main__":
    unittest.main()
