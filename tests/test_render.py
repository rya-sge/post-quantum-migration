"""Tests of the renderers: every page group renders, markers become links and popovers, text is escaped,
statuses carry a shape and a word, the footer carries what D9 and D15 require (plan pq-roadmap-site §3.2, §3.7)."""

import copy
import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES, render_site
from pqsite.render.base import PageContext, status_badge, text
from pqsite.render.static_pages import CORRECTION_FORM_URL
from tests.test_sitedata import minimal_data_files, write_minimal_site


def load_site(data_files: dict | None = None) -> sitedata.Site:
    with tempfile.TemporaryDirectory() as tmp:
        return sitedata.load(*write_minimal_site(Path(tmp), data_files))


class RenderCase(unittest.TestCase):
    def setUp(self) -> None:
        self.files = copy.deepcopy(minimal_data_files())

    def render_pages(self) -> dict[str, str]:
        site = load_site(self.files)
        pages: dict[str, str] = {}
        for render_group in PAGES.values():
            pages.update(render_group(site))
        return pages

    def chains_page(self) -> str:
        return self.render_pages()["chains.html"]


class EveryPageTest(RenderCase):
    def test_every_page_group_renders_a_full_page(self):
        site = load_site(self.files)
        for group, render_group in PAGES.items():
            with self.subTest(group=group):
                pages = render_group(site)
                self.assertTrue(pages, f"{group} rendered no page")
                for path, html in pages.items():
                    self.assertTrue(html.startswith("<!DOCTYPE html>"), path)
                    self.assertIn('http-equiv="Content-Security-Policy"', html, path)

    def test_render_site_writes_the_plan_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            written = {path.relative_to(tmp).as_posix() for path in render_site(load_site(self.files), Path(tmp))}
        expected = {
            "index.html", "chains.html", "oracles.html", "bridges.html", "hardware-wallets.html", "stablecoins.html",
            "software-wallets.html", "custody.html", "rollup-proofs.html", "guidance.html", "timeline.html",
            "learn/index.html", "learn/the-threat.html", "algorithms/index.html", "algorithms/ml-dsa.html",
            "terms.html", "gaps.html", "references.html", "privacy.html", "about.html",
        }
        self.assertLessEqual(expected, written)

    def test_no_raw_marker_is_left_in_any_page(self):
        for path, html in self.render_pages().items():
            with self.subTest(path=path):
                self.assertNotRegex(html, r"\[\[[A-Z]{2}-\d+\]\]|\{\{[a-z0-9-]+(\|[^}]*)?\}\}")


class ReferenceMarkerTest(RenderCase):
    def test_marker_links_to_an_item_of_the_page_reference_list(self):
        page = self.chains_page()
        self.assertIn('<a href="#ref-CH-0001" aria-label="Reference 1">[1]</a>', page)
        self.assertRegex(page, r'(?s)<section class="references" id="references">.*<li id="ref-CH-0001">')

    def test_every_marker_target_exists_on_the_page(self):
        page = self.chains_page()
        targets = set(re.findall(r'href="#(ref-[^"]+)"', page))
        self.assertTrue(targets)
        for target in targets:
            self.assertIn(f'id="{target}"', page)

    def test_same_reference_keeps_one_number(self):
        site = load_site(self.files)
        ctx = PageContext("chains.html")
        first, second = text("[[CH-0002]]", site, ctx), text("again [[CH-0002]]", site, ctx)
        self.assertIn("[1]", first)
        self.assertIn("[1]", second)
        self.assertEqual(ctx.cited, ["CH-0002"])


class TermHelpTest(RenderCase):
    def test_term_marker_becomes_popover_with_fallback_link(self):
        html = text("About {{ml-dsa}}.", load_site(self.files), PageContext("chains.html"))
        self.assertIn('<button type="button" class="help" popovertarget="t-ml-dsa-1" aria-label="What is ML-DSA?">?</button>', html)
        self.assertIn('<span popover id="t-ml-dsa-1" class="help-pop">', html)
        self.assertIn('<a class="help-link" href="terms.html#ml-dsa"', html)
        self.assertIn("A lattice signature.", html)

    def test_labelled_marker_shows_the_label(self):
        html = text("Check {{ml-dsa|your keys}}.", load_site(self.files), PageContext("chains.html"))
        self.assertIn('<span class="term">your keys<button', html)

    def test_fallback_link_is_relative_to_the_page_depth(self):
        html = text("{{ml-dsa}}", load_site(self.files), PageContext("learn/the-threat.html"))
        self.assertIn('href="../terms.html#ml-dsa"', html)

    def test_popover_ids_are_unique_on_a_page(self):
        ctx = PageContext("chains.html")
        html = text("{{ml-dsa}} and {{ml-dsa}}", load_site(self.files), ctx)
        ids = re.findall(r'popover id="([^"]+)"', html)
        self.assertEqual(len(ids), len(set(ids)))


class EscapingTest(RenderCase):
    def test_script_in_data_text_comes_out_escaped(self):
        self.entry_details("<script>alert(1)</script> & co")
        page = self.chains_page()
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt; &amp; co", page)

    def test_entry_name_is_escaped(self):
        self.files["categories/chains.json"]["entries"][0]["name"] = 'Alpha "<b>"'
        self.assertIn("Alpha &quot;&lt;b&gt;&quot;", self.chains_page())

    def entry_details(self, detail_text: str) -> None:
        self.files["categories/chains.json"]["entries"][0]["details"] = [{"text": detail_text, "refs": []}]


class StatusBadgeTest(unittest.TestCase):
    def test_every_level_shows_a_shape_and_a_word(self):
        for level, legend in sitedata.LEGEND.items():
            with self.subTest(level=level):
                badge = status_badge(level)
                self.assertIn(f'class="status status-{level}"', badge)
                self.assertIn(f'<span class="shape" aria-hidden="true">{legend.shape}</span>', badge)
                self.assertIn(legend.word, re.sub(r"<[^>]+>", "", badge))

    def test_shapes_and_words_are_distinct(self):
        self.assertEqual(len({legend.shape for legend in sitedata.LEGEND.values()}), len(sitedata.LEGEND))
        self.assertEqual(len({legend.word for legend in sitedata.LEGEND.values()}), len(sitedata.LEGEND))


class TodayCellTest(RenderCase):
    # The row's name links its details section, not the project's website (D378), so a row is found by its id.
    def row(self, entry_id: str) -> str:
        return re.search(rf'<tr id="row-{entry_id}"[^>]*>.*?</tr>', self.chains_page()).group(0)

    def test_empty_today_reads_not_stated(self):
        self.assertIn('<span class="muted">not stated</span>', self.row("beta"))

    def test_filled_today_links_the_algorithm(self):
        row = self.row("alpha")
        self.assertIn('href="algorithms/ecdsa-secp256k1.html"', row)
        self.assertNotIn("not stated", row)


class FooterTest(RenderCase):
    def footer(self, path: str = "chains.html") -> str:
        return re.search(r'<footer class="site-footer">(.*?)</footer>', self.render_pages()[path], re.S).group(1)

    def test_footer_has_snapshot_and_disclaimer(self):
        footer = self.footer()
        self.assertIn('<time datetime="2026-12-09">9 December 2026</time>', footer)
        self.assertIn("Prepared with Claude (Anthropic, one of the companies discussed on this site)", footer)
        self.assertIn("Not investment advice", footer)
        self.assertIn("Check the sources", footer)

    def test_footer_links_privacy_and_author_profiles(self):
        footer = self.footer("learn/the-threat.html")
        self.assertIn('href="../privacy.html"', footer)
        self.assertIn('<a href="https://x.com/ADCDIII" target="_blank" rel="noopener noreferrer">', footer)
        self.assertIn('<a href="https://www.linkedin.com/in/ryan-sge" target="_blank" rel="noopener noreferrer">', footer)

    def test_footer_links_the_github_profile_not_the_repository_on_every_page(self):
        pages = self.render_pages()
        for path in ("index.html", "chains.html", "learn/the-threat.html"):
            with self.subTest(path=path):
                footer = self.footer(path)
                self.assertIn('<a href="https://github.com/rya-sge" target="_blank" rel="noopener noreferrer">', footer)
        for path, html in pages.items():
            with self.subTest(path=path):
                if path == "about.html":  # the one exception: the correction form, on About alone (log D457)
                    html = html.replace(CORRECTION_FORM_URL, "", 1)
                self.assertNotIn("github.com/rya-sge/post-quantum-migration", html)



class NoAccountsPageTest(RenderCase):
    """The Accounts page is gone (the person, 2026-12-11): accounts stay in the x-twitter skill's graph, and the
    site shows an account only as the author of a cited reference."""

    def test_no_page_is_or_links_the_accounts_page(self):
        pages = self.render_pages()
        self.assertNotIn("accounts.html", pages)
        for path, html in pages.items():
            with self.subTest(path=path):
                self.assertNotIn('accounts.html"', html)

if __name__ == "__main__":
    unittest.main()
