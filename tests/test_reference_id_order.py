"""The references page lists ids by their number, not by their text (D252).

Sorting ids as text puts CH-1000 before CH-998. No section had passed 999 references, so nothing caught it;
these tests are what keeps it caught once one does."""

from __future__ import annotations

import pathlib
import re
import unittest

from pqsite import sitedata
from pqsite.render.references import _references_by_file, id_order
from tests.test_data import reference_files

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_site():
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


class IdOrderTest(unittest.TestCase):
    def test_a_four_digit_id_follows_the_three_digit_ones(self) -> None:
        ids = ["CH-1000", "CH-998", "CH-999", "CH-1001"]
        self.assertEqual(sorted(ids, key=id_order), ["CH-998", "CH-999", "CH-1000", "CH-1001"])

    def test_text_sorting_is_what_this_guards_against(self) -> None:
        # Without the key, CH-1000 lands before CH-998: the bug this test exists for.
        self.assertEqual(sorted(["CH-1000", "CH-998"]), ["CH-1000", "CH-998"])

    def test_ids_keep_their_prefix_apart(self) -> None:
        ids = ["NP-002", "CH-1000", "CH-003", "NP-1000"]
        self.assertEqual(sorted(ids, key=id_order), ["CH-003", "CH-1000", "NP-002", "NP-1000"])

    def test_an_id_that_is_not_prefix_number_still_sorts(self) -> None:
        self.assertEqual(sorted(["CH-007", "odd-one"], key=id_order), ["CH-007", "odd-one"])

    def test_leading_zeros_do_not_change_the_number(self) -> None:
        self.assertEqual(id_order("CH-007")[1], 7)
        self.assertEqual(id_order("CH-7")[1], 7)

    def test_every_reference_id_the_site_holds_is_prefix_and_number(self) -> None:
        # If this fails, an id was added in a shape id_order only sorts by text.
        for file_name, rows in reference_files().items():
            for row in rows:
                with self.subTest(file=file_name, ref=row["id"]):
                    self.assertRegex(row["id"], r"\A[A-Za-z]+-\d+\Z")

    # The file order is tested, in tests/test_reference_ids.py, since D256 padded every id to four digits and
    # reordered the five files that held an entry out of sequence (algorithms, bridges, node-upgrades-l1,
    # rollup-proofs, timeline). This file still tests only the page, the other end of the same defect: id_order
    # settles what a reader sees, the padding settles what the files hold, and neither replaces the other.
    # The ids written in this file stay unpadded on purpose. They are illustrations of the defect and of
    # id_order's tolerance of either width, not citations, so padding them would delete what they demonstrate.


class ReferencesPageOrderTest(unittest.TestCase):
    def test_the_page_lists_a_four_digit_id_after_the_nine_hundreds(self) -> None:
        for file_name, ids in _references_by_file(load_site()):
            numbers = [int(re.fullmatch(r"[A-Za-z]+-0*(\d+)", ref).group(1)) for ref in ids]
            with self.subTest(file=file_name):
                self.assertEqual(numbers, sorted(numbers))


if __name__ == "__main__":
    unittest.main()
