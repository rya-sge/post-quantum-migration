"""Privacy rows rest on the protocols' own sources (the person, 2026-12-12: "it seems you have taken a lot of
information from EthBeat instead of using protocol doc / code?"). ETHBEAT (an aggregator) and news outlets (kind
media) may still be cited on a privacy row as an attributed detail, but never as the only basis of a layer cell,
a level, a scheme, a `today` entry, the parameters or a `uses` entry."""

import copy
import json
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
CATEGORY = DATA / "categories" / "privacy-protocols.json"
AGGREGATOR_PUBLISHERS = ("ETHBEAT", "L2BEAT")


def load_refs() -> dict[str, dict]:
    refs: dict[str, dict] = {}
    for ref_file in sorted((DATA / "references").glob("*.json")):
        for ref in json.loads(ref_file.read_text(encoding="utf-8")):
            refs[ref["id"]] = ref
    return refs


def is_secondary(ref: dict) -> bool:
    """An aggregator (ETHBEAT, formerly L2BEAT) or a news outlet (kind media)."""
    publisher = ref.get("publisher", "")
    return ref.get("kind") == "media" or publisher.startswith(AGGREGATOR_PUBLISHERS)


def problems(category: dict, refs: dict[str, dict]) -> list[str]:
    found = []
    for entry in category["entries"]:
        layer_refs: set[str] = set()
        for name, cell in entry.get("layers", {}).items():
            cited = list(cell.get("refs", []))
            layer_refs.update(cited)
            if cited and all(is_secondary(refs[ref_id]) for ref_id in cited):
                found.append(f"{entry['id']}/{name}: only aggregator or media refs {cited}")
            if cell.get("level") != "none" and not any(not is_secondary(refs[r]) for r in cited):
                found.append(f"{entry['id']}/{name}: level {cell.get('level')} without a primary ref")
        primary = any(not is_secondary(refs[ref_id]) for ref_id in layer_refs)
        for field in ("schemes", "today", "params", "uses"):
            if entry.get(field) and not primary:
                found.append(f"{entry['id']}/{field}: no primary ref in the row's layer cells")
        uses = entry.get("uses")
        for use in uses if isinstance(uses, list) else []:
            cited = use.get("refs", []) if isinstance(use, dict) else []
            if cited and all(is_secondary(refs[ref_id]) for ref_id in cited):
                found.append(f"{entry['id']}/uses: only aggregator or media refs {cited}")
    return found


class PrivacySourcesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.refs = load_refs()
        cls.category = json.loads(CATEGORY.read_text(encoding="utf-8"))

    def test_no_privacy_claim_rests_only_on_an_aggregator_or_media(self):
        self.assertEqual(problems(self.category, self.refs), [])

    def test_a_cell_citing_only_ethbeat_is_refused(self):
        refs = dict(self.refs)
        refs["XX-ETHBEAT"] = {"id": "XX-ETHBEAT", "publisher": "ETHBEAT", "kind": "third-party"}
        refs["XX-NEWS"] = {"id": "XX-NEWS", "publisher": "Some outlet", "kind": "media"}
        category = copy.deepcopy(self.category)
        entry = category["entries"][0]
        entry["layers"]["soundness"]["refs"] = ["XX-ETHBEAT", "XX-NEWS"]
        entry["layers"]["privacy"]["refs"] = ["XX-ETHBEAT"]
        found = problems(category, refs)
        self.assertTrue(any("/soundness: only aggregator" in p for p in found), found)
        self.assertTrue(any("/today: no primary ref" in p for p in found), found)

    def test_a_non_none_level_needs_a_primary_ref(self):
        refs = dict(self.refs)
        refs["XX-ETHBEAT"] = {"id": "XX-ETHBEAT", "publisher": "ETHBEAT (formerly L2BEAT)", "kind": "third-party"}
        category = copy.deepcopy(self.category)
        cell = category["entries"][0]["layers"]["privacy"]
        cell["level"], cell["refs"] = "partial", ["XX-ETHBEAT"]
        self.assertTrue(any("level partial without a primary ref" in p for p in problems(category, refs)))


if __name__ == "__main__":
    unittest.main()
