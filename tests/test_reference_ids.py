"""The shape and the order of the reference ids in `data/references/` (D256).

A reference id is a string, and the files are kept in id order by hand, so the order is the
string order: `CH-1000` sorts before `CH-998` and the file silently stops being in the order it
claims to be kept in. Padding every id to a fixed width makes the string order the numeric order
again, and these tests are what stops the padding from being dropped by the next hand that adds a
reference.

Three rules, each over the repository's own `data/references/*.json`:

- every id is its file's prefix, a hyphen and digits, with no other shape;
- all the ids of one file have the same number of digits, and never fewer than four;
- the ids of a file ascend, with no repeat.

The same width twice over is what makes the second rule carry the first: a file that reaches its
last number (`CH-9999`) is widened to five digits for every one of its ids in the same change,
never for the new id alone, because one wider id in a file of narrower ones is the defect this
guards against.

These tests read the repository's data and never write to it.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from pqsite.sitedata import REFERENCE_PREFIXES

REPO_ROOT = Path(__file__).resolve().parents[1]
REFERENCES_DIR = REPO_ROOT / "data" / "references"

# The width every id is padded to today. Raising it is a decision, not a fix for one full file.
MINIMUM_DIGITS = 4
ID = re.compile(r"^([A-Z]+)-([0-9]+)$")


def reference_files() -> list[tuple[str, str, list[dict]]]:
    """(file name, its prefix, its entries) for each reference file that exists."""
    found = []
    for name, prefix in REFERENCE_PREFIXES.items():
        path = REFERENCES_DIR / f"{name}.json"
        if path.exists():
            found.append((name, prefix, json.loads(path.read_text(encoding="utf-8"))))
    return found


class ReferenceIdShapeTest(unittest.TestCase):
    """Every id is `<PREFIX>-<digits>`, padded, and every id of a file is padded the same way."""

    def test_a_reference_file_is_read_for_each_prefix(self):
        """The tests below say nothing if they read nothing, so count the files and the ids first."""
        files = reference_files()
        self.assertGreaterEqual(len(files), 20, "fewer reference files than expected")
        self.assertGreaterEqual(sum(len(entries) for _, _, entries in files), 1000)

    def test_every_id_is_a_prefix_and_digits(self):
        wrong = []
        for name, prefix, entries in reference_files():
            for entry in entries:
                ref_id = entry.get("id")
                match = ID.match(ref_id) if isinstance(ref_id, str) else None
                if match is None or match.group(1) != prefix:
                    wrong.append(f"references/{name}.json: {ref_id!r} is not {prefix}-<digits>")
        self.assertEqual(wrong, [])

    def test_every_id_of_a_file_has_the_same_width(self):
        """One wider id in a file of narrower ones is exactly the defect: `CH-1000` before `CH-998`."""
        wrong = []
        for name, _, entries in reference_files():
            widths = {len(ID.match(entry["id"]).group(2)) for entry in entries}
            if len(widths) > 1:
                shown = ", ".join(str(width) for width in sorted(widths))
                wrong.append(f"references/{name}.json: ids of {shown} digits in one file;"
                             " pad every id of the file to the widest")
        self.assertEqual(wrong, [])

    def test_no_id_is_narrower_than_the_padded_width(self):
        wrong = []
        for name, _, entries in reference_files():
            narrow = [entry["id"] for entry in entries
                      if len(ID.match(entry["id"]).group(2)) < MINIMUM_DIGITS]
            if narrow:
                wrong.append(f"references/{name}.json: {len(narrow)} id(s) under {MINIMUM_DIGITS}"
                             f" digits, first {narrow[0]!r}")
        self.assertEqual(wrong, [])


class ReferenceIdOrderTest(unittest.TestCase):
    """Each file ascends, so a reader and a merge both find a new id where the number says it is."""

    def test_each_file_is_in_ascending_id_order(self):
        wrong = []
        for name, _, entries in reference_files():
            ids = [entry["id"] for entry in entries]
            for earlier, later in zip(ids, ids[1:]):
                if earlier >= later:
                    wrong.append(f"references/{name}.json: {later!r} comes after {earlier!r}")
        self.assertEqual(wrong, [], "move the entries, do not renumber them")

    def test_no_id_is_repeated_inside_a_file(self):
        """The loader reports a repeat across two files; inside one file the order test needs it said here."""
        wrong = []
        for name, _, entries in reference_files():
            ids = [entry["id"] for entry in entries]
            repeated = sorted({ref_id for ref_id in ids if ids.count(ref_id) > 1})
            if repeated:
                wrong.append(f"references/{name}.json: repeated {', '.join(repeated)}")
        self.assertEqual(wrong, [])

    def test_string_order_and_number_order_agree(self):
        """What padding buys: sorting the ids as text gives the same list as sorting them as numbers."""
        for name, _, entries in reference_files():
            ids = [entry["id"] for entry in entries]
            by_text = sorted(ids)
            by_number = sorted(ids, key=lambda ref_id: int(ID.match(ref_id).group(2)))
            self.assertEqual(by_text, by_number, f"references/{name}.json")


if __name__ == "__main__":
    unittest.main()
