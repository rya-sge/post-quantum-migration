"""Gaps that hold bullets (plan pq-guidance-bridges D57): a gap's `text` is a string or a prose list (paragraphs
and bulleted lists). A list-form gap renders its bullets as a `<ul>` inside its item, its references still resolve,
search reads it as plain words, and the admin-keys gap lists its bridge and wrapped-token examples one per bullet."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import category, gaps, search
from pqsite.render.base import PageContext, item_html

ROOT = Path(__file__).resolve().parents[1]
ADMIN_KEYS_LEAD = "Protocol admin keys and governance multisigs stay classical"
# WBTC moved to Wrapped assets with its reference, now WA-0004 (log D156).
BRIDGE_EXAMPLES = ("BR-0309", "BR-0229", "WA-0004", "BR-0219", "BR-0273", "BR-0170", "BR-0301")


def load_site():
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def admin_keys(site) -> dict:
    return next(gap for gap in site.gaps if sitedata.plain_join(gap["text"]).startswith(ADMIN_KEYS_LEAD))


class GapBulletsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.site = load_site()
        cls.page = gaps.render(cls.site)["gaps.html"]

    def test_a_list_form_gap_renders_a_list_inside_its_item(self):
        ref_id = next(iter(self.site.refs))
        gap = {"text": ["A lead:", ["one", f"two [[{ref_id}]]"], "A close."], "refs": [ref_id]}
        html = item_html(gap, self.site, PageContext("gaps.html"))
        self.assertTrue(html.startswith("<p>A lead:</p>"), html)
        self.assertIn('<ul class="prose-list"><li>one</li><li>two', html)
        self.assertEqual(html.count(f'href="#ref-{ref_id}"'), 1, "an inline ref is not repeated after the text")
        self.assertTrue(html.endswith("<p>A close.</p>"))
        self.assertEqual(item_html({"text": "Plain.", "refs": []}, self.site, PageContext("gaps.html")), "Plain.")

    def test_the_admin_keys_gap_lists_each_bridge_example(self):
        gap = admin_keys(self.site)
        self.assertIsInstance(gap["text"], list, "the admin-keys gap is a string again (D57)")
        bullets = [block for block in gap["text"] if isinstance(block, list)]
        bridge_list = next(block for block in bullets if any("[[BR-0309]]" in item for item in block))
        for ref_id in BRIDGE_EXAMPLES:
            with self.subTest(ref=ref_id):
                self.assertEqual(sum(f"[[{ref_id}]]" in item for item in bridge_list), 1)
        self.assertEqual(len(bridge_list), len(BRIDGE_EXAMPLES), "one bullet per bridge example")
        markers = set(sitedata.REF_MARKER.findall(sitedata.plain_join(gap["text"])))
        self.assertEqual(markers, set(gap["refs"]), "the markers and the refs list differ")

    def test_the_gaps_page_shows_the_bullets_and_resolves_their_refs(self):
        start = self.page.index(ADMIN_KEYS_LEAD)
        item = self.page[self.page.rindex("<li>", 0, start):self.page.index("</ul></li>", start)]
        self.assertIn('<ul class="prose-list">', item)
        self.assertEqual(item.count('<ul class="prose-list">'), 2, "the Arbitrum and Aave list, then the bridges")
        for ref_id in admin_keys(self.site)["refs"]:
            with self.subTest(ref=ref_id):
                self.assertIn(f'href="#ref-{ref_id}"', item)
                self.assertIn(f'id="ref-{ref_id}"', self.page, "the reference is not in the page's list")
        self.assertNotIn("[[", item)
        self.assertNotIn("{{", item)

    def test_search_and_the_validator_read_both_forms(self):
        snippets = [item.snippet for item in search._gap_items(self.site) if item.title == "Gap across categories"]
        admin = [snippet for snippet in snippets if snippet.startswith(ADMIN_KEYS_LEAD)]
        self.assertEqual(len(admin), 1, "the admin-keys gap is not in the search index as plain words")
        self.assertIn("accounts: an Arbitrum chain's owner", admin[0], "the lead and the first bullet are not joined")
        self.assertNotIn("['", " ".join(snippets), "a prose list was turned into its Python repr")
        self.assertEqual([p for p in self.site.validate() if "gap text" in p.message], [])
        broken = load_site()
        broken.gaps[0] = {**broken.gaps[0], "text": ["A lead:", []]}
        self.assertTrue(any("gap text" in p.message for p in broken.validate()), "an empty bullet list passes")

    def test_category_gaps_and_takeaways_accept_a_list(self):
        site = load_site()
        ref_id = next(iter(site.refs))
        site.categories["bridges"]["gaps"] = [{"text": ["Lead:", ["a", "b"]], "refs": [ref_id]}]
        page = category.render(site)["bridges.html"]
        gaps_section = re.search(r'<h2 id="gaps">.*?</ul></li></ul>', page, re.DOTALL)
        self.assertIsNotNone(gaps_section, "the category gap list did not render the bullets")
        self.assertIn("<li><p>Lead:</p>", gaps_section.group(0))


if __name__ == "__main__":
    unittest.main()
