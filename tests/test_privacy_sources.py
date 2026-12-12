"""Privacy rows rest on the protocols' own sources (the person, 2026-12-12: "it seems you have taken a lot of
information from EthBeat instead of using protocol doc / code?", then "A media is OK/fine, but just don't dump all the
information from another aggregator."). An aggregator (ETHBEAT, DefiLlama, CertiK, or a site listed under "Other
trackers") may still be cited on a privacy row as an attributed detail, but never as the only basis of a layer cell,
a level, a scheme, a `today` entry, the parameters or a `uses` entry. Media refs pass."""

import copy
import json
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from pqsite.render.static_pages import OTHER_TRACKERS

DATA = Path(__file__).resolve().parents[1] / "data"
CATEGORY = DATA / "categories" / "privacy-protocols.json"
AGGREGATOR_PUBLISHERS = ("ETHBEAT", "L2BEAT", "DefiLlama", "CertiK")
TRACKER_HOSTS = {urlsplit(url).hostname for url, _, _ in OTHER_TRACKERS}
AGGREGATOR_HOSTS = TRACKER_HOSTS | {"ethbeat.org", "l2beat.com", "defillama.com", "www.certik.com", "certik.com"}


def load_refs() -> dict[str, dict]:
    refs: dict[str, dict] = {}
    for ref_file in sorted((DATA / "references").glob("*.json")):
        for ref in json.loads(ref_file.read_text(encoding="utf-8")):
            refs[ref["id"]] = ref
    return refs


def is_secondary(ref: dict) -> bool:
    """An aggregator: ETHBEAT (formerly L2BEAT), DefiLlama, CertiK or another site of the "Other trackers" list."""
    publisher = ref.get("publisher", "")
    host = (urlsplit(ref.get("url", "")).hostname or "").lower()
    return publisher.startswith(AGGREGATOR_PUBLISHERS) or host in AGGREGATOR_HOSTS


def problems(category: dict, refs: dict[str, dict]) -> list[str]:
    found = []
    for entry in category["entries"]:
        layer_refs: set[str] = set()
        for name, cell in entry.get("layers", {}).items():
            cited = list(cell.get("refs", []))
            layer_refs.update(cited)
            if cited and all(is_secondary(refs[ref_id]) for ref_id in cited):
                found.append(f"{entry['id']}/{name}: only aggregator refs {cited}")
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
                found.append(f"{entry['id']}/uses: only aggregator refs {cited}")
    return found


class PrivacySourcesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.refs = load_refs()
        cls.category = json.loads(CATEGORY.read_text(encoding="utf-8"))

    def test_no_privacy_claim_rests_only_on_an_aggregator(self):
        self.assertEqual(problems(self.category, self.refs), [])

    def test_a_cell_citing_only_ethbeat_is_refused(self):
        refs = dict(self.refs)
        refs["XX-ETHBEAT"] = {"id": "XX-ETHBEAT", "publisher": "ETHBEAT", "kind": "third-party"}
        refs["XX-LLAMA"] = {"id": "XX-LLAMA", "publisher": "Someone", "kind": "third-party",
                            "url": "https://defillama.com/quantum-readiness"}
        category = copy.deepcopy(self.category)
        entry = category["entries"][0]
        entry["layers"]["soundness"]["refs"] = ["XX-ETHBEAT", "XX-LLAMA"]
        entry["layers"]["privacy"]["refs"] = ["XX-ETHBEAT"]
        found = problems(category, refs)
        self.assertTrue(any("/soundness: only aggregator" in p for p in found), found)
        self.assertTrue(any("/today: no primary ref" in p for p in found), found)

    def test_a_media_only_cell_passes(self):
        refs = dict(self.refs)
        refs["XX-NEWS"] = {"id": "XX-NEWS", "publisher": "Some outlet", "kind": "media", "url": "https://news.example/a"}
        category = copy.deepcopy(self.category)
        category["entries"][0]["layers"]["privacy"]["refs"] = ["XX-NEWS"]
        self.assertEqual(problems(category, refs), [])

    def test_a_non_none_level_needs_a_primary_ref(self):
        refs = dict(self.refs)
        refs["XX-ETHBEAT"] = {"id": "XX-ETHBEAT", "publisher": "ETHBEAT (formerly L2BEAT)", "kind": "third-party"}
        category = copy.deepcopy(self.category)
        cell = category["entries"][0]["layers"]["privacy"]
        cell["level"], cell["refs"] = "partial", ["XX-ETHBEAT"]
        self.assertTrue(any("level partial without a primary ref" in p for p in problems(category, refs)))


if __name__ == "__main__":
    unittest.main()
