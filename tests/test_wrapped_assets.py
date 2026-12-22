"""The Wrapped assets page (plan pq-readability-hw-staking D56, log D156): the category, its rows and references,
the references moved from Cross-chain bridges, the bridges page without WBTC or cbBTC, the sitemap entry, and no
link to the FBTC issuer's site.

The row counts (bridges 23, wrapped-assets 5) are also in tests/test_data.py (EXPECTED_ENTRY_COUNTS).
"""

from __future__ import annotations

import json
import re
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from urllib.parse import urlsplit

from pqsite import sitedata
from pqsite.render.sitemap import SITE_URL
from tests.test_checks_v2 import built_site

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CATEGORY_ID = "wrapped-assets"
ROWS = {"wbtc", "cbbtc", "btcb", "kbtc", "fbtc", "lombard"}
# The page's two key sets, one column each since 22 December. D156 created the category with a single
# `status` layer; the intro always defined two key sets, and the table now asks both questions.
LAYERS = ["reserve-keys", "token-keys"]
CITED_LEVELS = ("production", "live", "partly-live", "testing", "planned", "research")
# D56: each moved bridges reference and the WA id it became, with a piece of its source that must have moved with it.
MOVED_REFERENCES = {
    "BR-205": ("WA-0001", "/ethereum/contracts/factory/Factory.sol"),
    "BR-206": ("WA-0002", "https://wbtc.network/"),
    "BR-207": ("WA-0003", "https://www.coinbase.com/cbbtc"),
    "BR-220": ("WA-0004", "/ethereum/contracts/controller/Controller.sol"),
    "BR-221": ("WA-0005", "https://wbtc.network/articles/wbtc-reserve-security-update-on-quantum-computing"),
}
OLD_ID = re.compile(r"\b(" + "|".join(map(re.escape, MOVED_REFERENCES)) + r")\b")
# Where an old id could still be cited: the data, the lessons and the page templates (docs/ is rebuilt from them).
CITING_DIRS = ("data", "content", "templates")
# The FBTC issuer's domain, built from parts so this file holds no URL of it (log D156: never linked or fetched).
ISSUER_DOMAIN = ".".join(("fbtc", "com"))
URL = re.compile(r"https?://[^\s\"'<>)\]]+")
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


def on_issuer_domain(url: str) -> bool:
    host = (urlsplit(url).hostname or "").lower()
    return host == ISSUER_DOMAIN or host.endswith("." + ISSUER_DOMAIN)


class WrappedAssetsCategoryTest(unittest.TestCase):
    def setUp(self):
        self.category = read_json(f"categories/{CATEGORY_ID}.json")
        self.refs = {ref["id"]: ref for ref in read_json(f"references/{CATEGORY_ID}.json")}

    def test_registered_with_its_title_prefix_and_its_two_key_set_layers(self):
        self.assertEqual(sitedata.CATEGORY_TITLES[CATEGORY_ID], "Wrapped assets")
        self.assertEqual(self.category["title"], "Wrapped assets")
        self.assertEqual(sitedata.REFERENCE_PREFIXES[CATEGORY_ID], "WA")
        self.assertEqual(self.category["layers"], LAYERS)
        # This assertion used to read `== stablecoins["layers"]`, when both pages carried one `status`
        # layer. The split makes that equality false by design, so what it was guarding — that the
        # Stablecoins page is a single-status page and was not dragged along — is asserted directly.
        self.assertEqual(read_json("categories/stablecoins.json")["layers"], ["status"])

    def test_six_rows(self):
        self.assertEqual({entry["id"] for entry in self.category["entries"]}, ROWS)
        self.assertEqual(len(self.category["entries"]), 6)

    def test_every_row_answers_both_key_sets(self):
        """A missing cell for a declared layer is only a warning, so the count is asserted here."""
        for entry in self.category["entries"]:
            with self.subTest(entry=entry["id"]):
                self.assertEqual(sorted(entry["layers"]), sorted(LAYERS))

    def test_references_carry_the_wa_prefix(self):
        self.assertTrue(self.refs)
        for ref_id in self.refs:
            self.assertRegex(ref_id, r"^WA-\d{4,}$")

    def test_each_status_is_cited_or_a_dated_none(self):
        """D35: every row cites a source, at none with "(searched <date>)".

        Written against the single `status` layer; it now runs over both of the row's cells, so each
        assertion holds for every cell rather than for one of two. A `.get("status")` left in place
        would have passed an empty dict here and asserted nothing at all.
        """
        for entry in self.category["entries"]:
            for layer in LAYERS:
                cell = entry["layers"][layer]
                with self.subTest(entry=entry["id"], layer=layer):
                    self.assertTrue(cell["refs"])
                    self.assertTrue(set(cell["refs"]) <= set(self.refs), "the page cites its own WA references")
                    if cell["level"] not in CITED_LEVELS:
                        self.assertEqual(cell["level"], "none")
                        self.assertRegex(cell["text"], sitedata.SEARCHED_SUFFIX)

    def test_moved_references_keep_their_sources(self):
        for old_id, (new_id, source) in MOVED_REFERENCES.items():
            with self.subTest(old=old_id, new=new_id):
                self.assertIn(source, self.refs[new_id]["url"])


class MovedReferencesTest(unittest.TestCase):
    def test_old_ids_are_gone_from_the_references(self):
        site = sitedata.load(DATA_DIR, ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        self.assertFalse(set(MOVED_REFERENCES) & set(site.refs))

    def test_old_ids_are_cited_nowhere(self):
        found = []
        for folder in CITING_DIRS:
            for path in sorted((ROOT / folder).rglob("*")):
                if path.is_file() and path.suffix in (".json", ".html", ".md"):
                    text = path.read_text(encoding="utf-8")
                    found += [f"{path.relative_to(ROOT)}: {match}" for match in OLD_ID.findall(text)]
        self.assertEqual(found, [])


class BridgesWithoutCustodialBitcoinTest(unittest.TestCase):
    def test_no_wbtc_or_cbbtc_row_on_bridges(self):
        entries = read_json("categories/bridges.json")["entries"]
        ids = {entry["id"] for entry in entries}
        self.assertFalse(ids & {"wbtc", "cbbtc"})
        for entry in entries:
            self.assertNotRegex(entry["name"], re.compile(r"\b(wbtc|cbbtc)\b", re.IGNORECASE))
        self.assertIn("tbtc", ids, "tBTC stays on Cross-chain bridges (D56)")


class NoIssuerDomainLinkTest(unittest.TestCase):
    def test_no_url_in_the_data_is_on_the_issuer_domain(self):
        found = []
        for path in sorted(DATA_DIR.rglob("*.json")):
            text = path.read_text(encoding="utf-8")
            found += [f"{path.relative_to(ROOT)}: {url}" for url in URL.findall(text) if on_issuer_domain(url)]
            if ISSUER_DOMAIN in text.lower():
                found.append(f"{path.relative_to(ROOT)}: names the domain")
        self.assertEqual(found, [])

    def test_the_check_recognises_the_domain(self):
        self.assertTrue(on_issuer_domain(f"https://{ISSUER_DOMAIN}/robots.txt"))
        self.assertTrue(on_issuer_domain(f"https://www.{ISSUER_DOMAIN.upper()}/"))
        self.assertFalse(on_issuer_domain("https://repo.sourcify.dev/1/0xC96dE26018A54D51c097160568752c4E3BD6C364"))


class WrappedAssetsBuiltPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out_dir = Path(cls._tmp.name)
        built_site(cls.out_dir)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_the_sitemap_holds_the_page_with_its_newest_as_of(self):
        category = read_json(f"categories/{CATEGORY_ID}.json")
        newest = max([category["as_of"]] + [entry["as_of"] for entry in category["entries"]])
        urls = {
            url.find("s:loc", NS).text: getattr(url.find("s:lastmod", NS), "text", None)
            for url in ElementTree.parse(self.out_dir / "sitemap.xml").getroot().findall("s:url", NS)
        }
        self.assertEqual(urls.get(f"{SITE_URL}{CATEGORY_ID}.html"), newest)

    def test_the_page_is_built_and_in_the_menu(self):
        page = (self.out_dir / f"{CATEGORY_ID}.html").read_text(encoding="utf-8")
        for entry_id in ROWS:
            self.assertIn(f'id="row-{entry_id}"', page)
        home = (self.out_dir / "index.html").read_text(encoding="utf-8")
        navs = "".join(re.findall(r"<nav\b.*?</nav>", home, re.DOTALL))
        self.assertIn(f'href="{CATEGORY_ID}.html"', navs)


if __name__ == "__main__":
    unittest.main()
