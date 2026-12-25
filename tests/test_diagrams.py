"""The v3.1 diagrams (data/diagrams.json, static/diagrams/, sources in diagrams/).

Each SVG is self-contained: no script, no event handler, no foreign HTML, no external font, no reference to another
file or host; the only URLs are the SVG and XLink namespace names. It is loaded through `<img>`, so it is an image
document outside the page's CSP. Each diagram is on every page its placements name, as a figure with its image, a
caption with its title and an expandable `<details>` text description, and its references in the page's list.
"""

import copy
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.checks import svg_problems
from pqsite.render import algorithms, category, chain_pages, learn

ROOT = Path(__file__).resolve().parents[1]
SVG_DIR = ROOT / "static" / "diagrams"
SOURCE_DIR = ROOT / "diagrams"
FIGURE = re.compile(r'<figure class="diagram" id="fig-([a-z0-9-]+)">(.*?)</figure>', re.DOTALL)
FONT_FAMILY = re.compile(r'font-family="([^"]*)"')


def load_site():
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


class DiagramFilesTest(unittest.TestCase):
    def test_every_svg_is_self_contained(self):
        svgs = sorted(SVG_DIR.glob("*.svg"))
        self.assertEqual(len(svgs), 21)
        for path in svgs:
            with self.subTest(svg=path.name):
                content = path.read_text(encoding="utf-8")
                self.assertEqual(svg_problems(content), [])
                self.assertNotRegex(content, r"(?i)<script|\son[a-z]+\s*=|@font-face|@import|<foreignObject")
                urls = set(re.findall(r"https?://[^\s\"'<>)]*", content))
                self.assertLessEqual(urls, {"http://www.w3.org/2000/svg", "http://www.w3.org/1999/xlink"})
                for family in FONT_FAMILY.findall(content):
                    self.assertNotIn("url(", family)
                    self.assertTrue(family.rstrip().endswith("sans-serif"), f"no generic fallback in {family!r}")

    def test_svg_check_catches_unsafe_content(self):
        bad = (
            '<svg xmlns="http://www.w3.org/2000/svg"><script>x</script><rect onclick="x()"/>'
            '<image href="https://example.org/a.png"/><style>@font-face{src:url(//example.org/f.woff)}</style></svg>'
        )
        problems = " | ".join(svg_problems(bad))
        for expected in ("<script", "onclick", "https://example.org/a.png", "@font-face", "//example.org/f.woff"):
            self.assertIn(expected, problems)
        self.assertEqual(svg_problems('<svg xmlns="http://www.w3.org/2000/svg"><use href="#a"/></svg>'), [])

    def test_every_svg_belongs_to_a_diagram_with_its_source(self):
        site = load_site()
        expected = set()
        for diagram_id, diagram in site.diagrams.items():
            expected.add(f"{diagram_id}.svg")
            self.assertTrue((SOURCE_DIR / f"{diagram_id}.puml").is_file(), f"diagrams/{diagram_id}.puml missing")
            if diagram.get("portrait"):
                expected.add(f"{diagram_id}-portrait.svg")
                self.assertTrue((SOURCE_DIR / f"{diagram_id}-portrait.puml").is_file())
        self.assertEqual({path.name for path in SVG_DIR.glob("*.svg")}, expected)
        self.assertTrue((SOURCE_DIR / "_style.iuml").is_file())

    def test_svg_size_matches_the_data(self):
        site = load_site()
        for diagram_id, diagram in site.diagrams.items():
            with self.subTest(diagram=diagram_id):
                self.assertEqual(sitedata.svg_size(SVG_DIR / f"{diagram_id}.svg"), (diagram["width"], diagram["height"]))


class DiagramPagesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = {}
        # The dedicated chain pages take the `intro` slot as a category page does (D381), so a diagram
        # may be placed on one and this test has to be able to find it.
        for render_group in (algorithms.render, category.render, chain_pages.render, learn.render):
            cls.pages.update(render_group(cls.site))

    def test_nineteen_diagrams(self):
        self.assertEqual(len(self.site.diagrams), 19)

    def test_every_diagram_is_on_its_pages_with_caption_and_description(self):
        for diagram_id, diagram in self.site.diagrams.items():
            for place in diagram["placements"]:
                with self.subTest(diagram=diagram_id, page=place["page"]):
                    page_html = self.pages[place["page"]]
                    figures = dict(FIGURE.findall(page_html))
                    self.assertIn(diagram_id, figures)
                    body = figures[diagram_id]
                    self.assertRegex(body, rf'<img src="[./]*diagrams/{diagram_id}\.svg" width="\d+" height="\d+" alt="Diagram: [^"]+"')
                    self.assertIn("<figcaption>", body)
                    self.assertIn(f'<p class="fig-caption"><strong>', body)
                    self.assertRegex(body, r'<details class="fig-description"><summary>[^<]+</summary>\s*<(p|ul)')
                    if diagram.get("portrait"):
                        self.assertRegex(body, rf'<picture><source media="\(max-width: 40rem\)" srcset="[./]*diagrams/{diagram_id}-portrait\.svg"')

    def test_every_figure_cites_its_references_in_the_page_list(self):
        for diagram_id, diagram in self.site.diagrams.items():
            cited = set(sitedata.REF_MARKER.findall(sitedata.plain_join([diagram["caption"], *diagram["description"]])))
            self.assertTrue(cited, f"{diagram_id} cites no reference")
            for place in diagram["placements"]:
                page_html = self.pages[place["page"]]
                body = dict(FIGURE.findall(page_html))[diagram_id]
                for ref_id in cited:
                    with self.subTest(diagram=diagram_id, page=place["page"], ref=ref_id):
                        self.assertIn(f'href="#ref-{ref_id}"', body)
                        self.assertIn(f'<li id="ref-{ref_id}">', page_html)

    def test_no_figure_without_data(self):
        for path, page_html in self.pages.items():
            for diagram_id, _ in FIGURE.findall(page_html):
                with self.subTest(page=path, diagram=diagram_id):
                    pages = [place["page"] for place in self.site.diagrams[diagram_id]["placements"]]
                    self.assertIn(path, pages)

    def test_custody_caption_says_the_back_ends_are_not_exclusive(self):
        caption = self.site.diagrams["custody-dependencies"]["caption"]
        self.assertIn("not exclusive", caption)
        self.assertIn("[[CU-0006]]", caption)
        self.assertIn("[[CU-0041]]", caption)


class DiagramValidationTest(unittest.TestCase):
    def test_the_data_is_valid(self):
        problems = [problem for problem in sitedata._check_diagrams(load_site())]
        self.assertEqual(problems, [])

    def test_validation_catches_mistakes(self):
        site = load_site()
        site.diagrams = copy.deepcopy(site.diagrams)
        site.diagrams["slh-dsa-structure"]["height"] = 1
        site.diagrams["custody-dependencies"]["placements"] = [{"page": "custody.html", "slot": "entry:nobody"}]
        site.diagrams["harvest-vs-forgery"]["placements"] = [{"page": "learn/the-threat.html", "slot": "marker"}]
        site.diagrams["solana-pq-key-registry"]["description"] = []
        messages = " | ".join(str(problem) for problem in sitedata._check_diagrams(site))
        self.assertIn("slh-dsa-structure.svg is (309, 931), the data says 309 x 1", messages)
        self.assertIn("entry:nobody: no such page or entry", messages)
        self.assertIn("the lesson has no [[fig:harvest-vs-forgery]] marker", messages)
        self.assertIn("[[fig:harvest-vs-forgery]] without a 'marker' placement", messages)
        self.assertIn("solana-pq-key-registry: description missing", messages)


if __name__ == "__main__":
    unittest.main()
