"""Tests of a reference's optional alternative links, `also` (v2.1, the person's request 2026-12-11): the
validation refuses a non-https URL, an unknown label and a repeat of the main url; the reference lists render
each link after the main one, with the new-tab arrow and the hidden text (D6)."""

import copy
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from tests.test_sitedata import minimal_data_files, write_minimal_site

DOI = {"url": "https://doi.org/10.1000/example", "label": "DOI"}
HAL = {"url": "https://hal.science/hal-00000001", "label": "HAL"}


class AlsoCase(unittest.TestCase):
    def setUp(self) -> None:
        self.files = copy.deepcopy(minimal_data_files())

    def ref(self) -> dict:
        return self.files["references/chains.json"][0]

    def load(self) -> sitedata.Site:
        with tempfile.TemporaryDirectory() as tmp:
            return sitedata.load(*write_minimal_site(Path(tmp), self.files))

    def errors(self) -> list[str]:
        return [str(p) for p in self.load().validate() if p.severity == "error"]

    def pages(self) -> dict[str, str]:
        site = self.load()
        out: dict[str, str] = {}
        for render_group in PAGES.values():
            out.update(render_group(site))
        return out


class AlsoValidationTest(AlsoCase):
    def test_good_also_list_passes(self):
        self.ref()["also"] = [DOI, HAL]
        self.assertEqual(self.errors(), [])

    def test_http_url_is_refused(self):
        self.ref()["also"] = [{"url": "http://hal.science/hal-00000001", "label": "HAL"}]
        self.assertTrue(any("also URL is not an https URL" in e for e in self.errors()))

    def test_unknown_label_is_refused(self):
        self.ref()["also"] = [{"url": "https://example.org/copy", "label": "Mirror"}]
        self.assertTrue(any("also label 'Mirror'" in e for e in self.errors()))

    def test_repeat_of_main_url_is_refused(self):
        self.ref()["also"] = [{"url": self.ref()["url"], "label": "Publisher"}]
        self.assertTrue(any("repeats the main url" in e for e in self.errors()))

    def test_also_must_be_a_list_of_objects(self):
        self.ref()["also"] = "https://doi.org/10.1000/example"
        self.assertTrue(any("also is not a list" in e for e in self.errors()))
        self.ref()["also"] = ["https://doi.org/10.1000/example"]
        self.assertTrue(any("not an object" in e for e in self.errors()))


class AlsoRenderingTest(AlsoCase):
    def test_page_reference_list_shows_also_links_after_the_main_link(self):
        self.ref()["also"] = [DOI, HAL]
        page = self.pages()["chains.html"]
        item = page[page.index(f'id="ref-{self.ref()["id"]}"'):]
        item = item[: item.index("</li>")]
        self.assertLess(item.index(self.ref()["url"]), item.index("Also:"))
        for link in (DOI, HAL):
            self.assertIn(f'<a href="{link["url"]}" target="_blank" rel="noopener noreferrer">{link["label"]}'
                          '<span class="new-tab" aria-hidden="true">↗</span>'
                          '<span class="visually-hidden"> (opens in a new tab)</span></a>', item)
        self.assertIn(" · ", item)

    def test_references_page_shows_also_links(self):
        self.ref()["also"] = [HAL]
        page = self.pages()["references.html"]
        item = page[page.index(f'id="ref-{self.ref()["id"]}"'):]
        item = item[: item.index("</li>")]
        self.assertIn('Also: <a href="https://hal.science/hal-00000001"', item)

    def test_no_also_line_without_also(self):
        page = self.pages()["chains.html"]
        self.assertNotIn("Also:", page)


if __name__ == "__main__":
    unittest.main()
