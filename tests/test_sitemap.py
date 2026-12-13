"""sitemap.xml (D115): every built page once, its public URL, lastmod only from the data, and a check that fails
when the sitemap and the pages disagree."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path

from pqsite import checks
from pqsite.render.sitemap import SITE_URL, page_url
from tests.test_checks_v2 import built_site

REPO_DIR = Path(__file__).resolve().parent.parent
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class SitemapTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.out_dir = Path(self._tmp.name)
        built_site(self.out_dir)
        self.tree = ElementTree.parse(self.out_dir / "sitemap.xml")
        self.urls = {
            url.find("s:loc", NS).text: (url.find("s:lastmod", NS).text if url.find("s:lastmod", NS) is not None else None)
            for url in self.tree.getroot().findall("s:url", NS)
        }

    def tearDown(self):
        self._tmp.cleanup()

    def test_lists_every_built_page_once(self):
        pages = {page_url(p.relative_to(self.out_dir).as_posix()) for p in self.out_dir.rglob("*.html")}
        self.assertEqual(set(self.urls), pages)
        self.assertEqual(len(self.tree.getroot().findall("s:url", NS)), len(pages))

    def test_urls_are_public_and_home_is_the_folder(self):
        self.assertIn(SITE_URL, self.urls)
        self.assertNotIn(SITE_URL + "index.html", self.urls)
        self.assertTrue(all(url.startswith("https://rya-sge.github.io/post-quantum-migration/") for url in self.urls))

    def test_category_lastmod_is_the_newest_as_of(self):
        chains = json.loads((REPO_DIR / "data/categories/chains.json").read_text(encoding="utf-8"))
        newest = max([chains["as_of"]] + [entry["as_of"] for entry in chains["entries"]])
        self.assertEqual(self.urls[SITE_URL + "chains.html"], newest)
        self.assertIsNone(self.urls[SITE_URL + "about.html"])
        for lastmod in filter(None, self.urls.values()):
            self.assertRegex(lastmod, r"^\d{4}-\d{2}-\d{2}$")

    def test_check_fails_when_a_page_is_missing_or_extra(self):
        sitemap = self.out_dir / "sitemap.xml"
        text = sitemap.read_text(encoding="utf-8")
        sitemap.write_text(re.sub(r"\s*<url>\s*<loc>[^<]*/about\.html</loc>\s*</url>", "", text), encoding="utf-8")
        self.assertIn("page missing from the sitemap", " ".join(p.message for p in checks.run(self.out_dir)))
        sitemap.write_text(text.replace("</urlset>", f"<url><loc>{SITE_URL}gone.html</loc></url></urlset>"), encoding="utf-8")
        self.assertIn("lists a page that was not built", " ".join(p.message for p in checks.run(self.out_dir)))


if __name__ == "__main__":
    unittest.main()
