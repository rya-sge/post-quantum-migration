"""An optional layer: a column whose cell is written only where a project has published something.

The Blockchains page records a TLS transport level where a chain has shipped a post-quantum key exchange, and leaves
the cell empty everywhere else. An empty cell shows "not recorded" and claims nothing, which is the point: a column
filled with "no published plan found" on ninety rows would be ninety absence claims that nobody searched for and that
would have to be re-searched to stay true.

So the rule has two halves, and both are tested here: a row without the cell is not a warning, and an absence level
(`none`, `not covered`, `n/a`) in such a column is an error.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from pqsite.render.category import SECONDARY_LAYERS
from pqsite.sitedata import ABSENCE_LEVELS, LEGEND, TRANSPORT_LAYER
from tests.test_sitedata import SiteDataCase

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CHAINS = json.loads((DATA_DIR / "categories" / "chains.json").read_text(encoding="utf-8"))


class OptionalLayerRuleTest(SiteDataCase):
    """The validation rule, on the minimal data: a third layer added to the fixture stands in for TLS transport."""

    def declare(self, *, optional: bool = True) -> None:
        category = self.files["categories/chains.json"]
        category["layers"].append(TRANSPORT_LAYER)
        if optional:
            category["optional_layers"] = [TRANSPORT_LAYER]

    def test_a_layer_every_row_leaves_empty_is_an_error_for_none_of_them(self):
        self.declare()
        self.assertNoErrors()

    def test_a_row_without_an_optional_cell_is_not_warned_about(self):
        self.declare()
        self.assertNotIn("no cell for layer 'transport'", " ".join(self.problems("warning")))

    def test_the_same_layer_not_declared_optional_warns_on_every_row(self):
        """The warning is what the declaration turns off, so a test that the warning exists comes first."""
        self.declare(optional=False)
        self.assertWarning("no cell for layer 'transport'")

    def test_a_filled_optional_cell_passes_like_any_other(self):
        self.declare()
        self.entry("alpha")["layers"][TRANSPORT_LAYER] = {
            "level": "live", "text": "Hybrid key exchange on its node links [[CH-0001]]", "refs": ["CH-0001"],
        }
        self.assertNoErrors()

    def test_an_absence_level_in_an_optional_layer_is_an_error(self):
        for level in sorted(ABSENCE_LEVELS):
            with self.subTest(level=level):
                self.setUp()
                self.declare()
                self.entry("alpha")["layers"][TRANSPORT_LAYER] = {
                    "level": level, "text": "nothing published (searched 2026-12-23)", "refs": [],
                }
                self.assertError(f"layer 'transport' is optional and holds {level!r}")

    def test_every_absence_level_is_a_level_of_the_legend(self):
        self.assertTrue(ABSENCE_LEVELS <= set(LEGEND))

    def test_an_optional_layer_the_category_does_not_show_is_an_error(self):
        self.files["categories/chains.json"]["optional_layers"] = ["nonsense"]
        self.assertError("optional_layers 'nonsense' is not one of the category's layers")

    def test_optional_layers_must_be_a_list_of_names(self):
        self.files["categories/chains.json"]["optional_layers"] = TRANSPORT_LAYER
        self.assertError("optional_layers is not a list of layer names")


class ChainsTransportColumnTest(unittest.TestCase):
    """The Blockchains page's own TLS transport column, as the data holds it."""

    def test_the_column_is_declared_and_declared_optional(self):
        self.assertIn(TRANSPORT_LAYER, CHAINS["layers"])
        self.assertIn(TRANSPORT_LAYER, CHAINS.get("optional_layers", []))

    def test_it_is_never_counted_in_a_row_s_summary(self):
        """D163's rule, which this column inherits: a key exchange protects a connection, not the keys."""
        self.assertIn(TRANSPORT_LAYER, SECONDARY_LAYERS)

    def test_the_cells_that_exist_claim_no_absence(self):
        """The safety property of the whole column: an unresearched row is an empty cell, never an absence claim."""
        for entry in CHAINS["entries"]:
            cell = (entry.get("layers") or {}).get(TRANSPORT_LAYER)
            if cell is not None:
                self.assertNotIn(cell.get("level"), ABSENCE_LEVELS, entry["id"])

    def test_at_least_one_chain_has_shipped_it(self):
        """Without this the column could quietly empty and every rule above would still pass."""
        filled = [entry["id"] for entry in CHAINS["entries"] if (entry.get("layers") or {}).get(TRANSPORT_LAYER)]
        self.assertTrue(filled)

    def test_every_cell_cites_a_source(self):
        for entry in CHAINS["entries"]:
            cell = (entry.get("layers") or {}).get(TRANSPORT_LAYER)
            if cell is not None:
                self.assertTrue(cell.get("refs"), entry["id"])


if __name__ == "__main__":
    unittest.main()
