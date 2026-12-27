"""US8 of plan #73, Share a page: the canonical link and the preview tags on every page (#D29, #D30), `robots.txt`
naming the sitemap (#D16), "Privacy policy" in all three places (#D49), one date format (#D28, #D44), the legend's
note on the two levels readers confuse (#D31), and a "?" button a finger can hit (R6).

The acceptance of US8 is "tags present and equal to the sitemap's URL for the page; the static check passes with
the unchanged CSP". The tags are checked against `render.sitemap.page_url`, the one place the site's address is
written, so a move of the site moves the test with it; nothing here repeats a URL by hand.

Two things a reader sees that this file deliberately does **not** claim are in the one format, because D28 covers
the dates *the build writes* and these are neither:

- the `(searched YYYY-MM-DD)` suffix a "none" cell's text carries (`sitedata.SEARCHED_SUFFIX`), written in the data;
- the standards strip on `algorithms/index.html`, whose labels stay short ("13 Aug 2024", `charts._shown_date`).
  **D192** is the entry that allows it, and `render/base.py` cites D192 too; D176 records the strip's content and
  its build rules and makes no format choice, which is why this carve-out was reported before it was written down.

The carve-out is by name, for that one figure on that one page, so it cannot spread: the test below fails if any
other page writes a short label, and fails if the strip it is written for ever leaves the page.
"""

from __future__ import annotations

import html
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import SITE_SUBTITLE, human_date, in_use_levels_note
from pqsite.render.sitemap import ROBOTS_NAME, SITEMAP_NAME, SITE_URL, page_url, robots_txt
from pqsite.sitedata import LEGEND

ROOT = Path(__file__).resolve().parents[1]
STYLESHEET = ROOT / "static" / "style.css"
# R6, whole-site review §4.4: the target size WCAG 2.2 asks for, in the rem the stylesheet uses.
LEAST_TARGET_PIXELS = 24
REM_PIXELS = 16
# The one page whose dates keep short month labels, and the chart that writes them (base.human_date's docstring).
SHORT_LABEL_PAGE = "algorithms/index.html"
SHORT_LABEL_FIGURE = re.compile(r'<figure class="chart chart-strip">.*?</figure>', re.S)

CANONICAL = re.compile(r'<link rel="canonical" href="([^"]*)">')
META = re.compile(r'<meta (?:property|name)="([^"]+)" content="([^"]*)">')
TITLE = re.compile(r"<title>(.*?)</title>", re.S)
H1 = re.compile(r"<h1>(.*?)</h1>", re.S)
FOOTER_LINKS = re.compile(r'<ul class="footer-links">(.*?)</ul>', re.S)
LINK_TEXT = re.compile(r'<a href="([^"]*)"[^>]*>(.*?)</a>', re.S)
TIME_TAG = re.compile(r'<time datetime="([^"]*)">(.*?)</time>', re.S)
HEAD = re.compile(r"<head>(.*?)</head>", re.S)
TAGS = re.compile(r"<[^>]+>")


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def render_all(site: sitedata.Site) -> dict[str, str]:
    pages: dict[str, str] = {}
    for render_group in PAGES.values():
        pages.update(render_group(site))
    return pages


def words_of(fragment: str) -> str:
    return " ".join(html.unescape(TAGS.sub(" ", fragment)).split())


class RenderedSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = render_all(cls.site)


class CanonicalAndPreviewTagsTest(RenderedSite):
    """#D29, #D30: one canonical link and the Open Graph and Twitter card tags on every page, all pointing at the
    URL the sitemap publishes for that page."""

    def test_every_page_has_one_canonical_link_at_its_sitemap_url(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                found = CANONICAL.findall(page_html)
                self.assertEqual(found, [page_url(page_path)])

    def test_the_canonical_url_is_the_one_the_sitemap_publishes(self):
        """The sitemap and the pages cannot disagree: both read `page_url`, and the URL is under `SITE_URL`."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                url = CANONICAL.findall(page_html)[0]
                self.assertTrue(url.startswith(SITE_URL), url)
                self.assertNotIn("//", url[len("https://"):], "a doubled slash in the canonical URL")

    def test_the_preview_tags_say_what_the_page_is_and_where_it_lives(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                tags = dict(META.findall(page_html))
                title = html.unescape(TITLE.search(page_html).group(1))
                self.assertEqual(tags.get("og:type"), "website")
                self.assertEqual(html.unescape(tags.get("og:title", "")), title)
                self.assertEqual(html.unescape(tags.get("og:description", "")), SITE_SUBTITLE)
                self.assertEqual(tags.get("og:url"), page_url(page_path))
                self.assertEqual(tags.get("twitter:card"), "summary")
                self.assertEqual(html.unescape(tags.get("description", "")), SITE_SUBTITLE)

    def test_og_url_and_the_canonical_link_never_disagree(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                self.assertEqual(dict(META.findall(page_html))["og:url"], CANONICAL.findall(page_html)[0])

    def test_no_preview_image_is_promised(self):
        """The template says why: the icons this site ships are 192 px at most, and preview services ignore images
        under 200 px. A promised image that never shows is worse than none."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                tags = dict(META.findall(page_html))
                self.assertNotIn("og:image", tags)
                self.assertNotIn("twitter:image", tags)

    def test_the_new_tags_need_no_new_csp_source(self):
        """US8's acceptance: the static check passes with the **unchanged** CSP. The tags added here are text, so
        no `<head>` of any page asks for a third-party origin."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                head = HEAD.search(page_html).group(1)
                for url in re.findall(r'(?:href|src|content)="(https?://[^"]*)"', head):
                    self.assertTrue(url.startswith(SITE_URL), f"{page_path} head points at {url}")


class RobotsTxtTest(RenderedSite):
    """#D16: `robots.txt` closes nothing and names the sitemap, so a crawler finds it without being told."""

    def test_robots_txt_names_the_sitemap_under_the_sites_own_address(self):
        written = robots_txt()
        self.assertIn(f"Sitemap: {SITE_URL}{SITEMAP_NAME}\n", written)
        self.assertIn("User-agent: *\n", written)
        self.assertIn("Allow: /\n", written)
        self.assertNotIn("Disallow", written)

    def test_the_sitemap_line_moves_with_the_site(self):
        """`SITE_URL` is the one place the address is written; `robots.txt` must read it and not repeat it."""
        self.assertEqual(robots_txt().count(SITE_URL), 1)
        self.assertEqual(ROBOTS_NAME, "robots.txt")

    def test_the_build_writes_robots_txt_beside_the_sitemap(self):
        build = (ROOT / "build.py").read_text(encoding="utf-8")
        self.assertIn(f"(args.out / ROBOTS_NAME).write_text(robots_txt()", build)
        self.assertIn(f"(args.out / SITEMAP_NAME).write_text(sitemap_xml(site, pages)", build)


class PrivacyPolicyNameTest(RenderedSite):
    """#D49: the footer link, the page's tab title and its `<h1>` all read "Privacy policy" — one name, so a reader
    who clicks the footer link arrives on a page that says it is the page they asked for."""

    NAME = "Privacy policy"

    def test_the_page_title_and_heading_both_read_privacy_policy(self):
        page_html = self.pages["privacy.html"]
        self.assertEqual(words_of(H1.search(page_html).group(1)), self.NAME)
        self.assertTrue(words_of(TITLE.search(page_html).group(1)).startswith(self.NAME))

    def test_every_pages_footer_links_it_by_that_name(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                links = LINK_TEXT.findall(FOOTER_LINKS.search(page_html).group(1))
                named = [words_of(text) for href, text in links if href.endswith("privacy.html")]
                self.assertEqual(named, [self.NAME])

    def test_the_header_names_it_the_same_way_as_the_footer(self):
        """#D49 is about the name a reader is given to click. Prose may still read "see the privacy page"; a second
        *name* in the navigation would be the same page under two titles."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                bar = re.search(r'<nav class="site-nav" aria-label="Site">(.*?)</nav>', page_html, re.S).group(1)
                named = [words_of(text) for href, text in LINK_TEXT.findall(bar) if href.endswith("privacy.html")]
                self.assertEqual(named, [self.NAME])

    def test_nothing_gives_the_page_a_second_title(self):
        """A heading or a link that called it "Privacy notice" or "Privacy statement" would be a second title."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                words = words_of(page_html)
                for other in ("Privacy notice", "Privacy statement", "Privacy Policy"):
                    self.assertNotIn(other, words, f"{page_path} calls it {other!r}")


class OneDateFormatTest(RenderedSite):
    """#D28, #D44, R4: every date the build writes reads in one format and carries its machine value.

    `human_date` is that format. A `<time>` whose words are not `human_date` of its own `datetime` is a date written
    some other way, which is what R4 set out to remove.
    """

    def strip_removed(self, page_path: str) -> str:
        """The page without the standards strip, whose short labels D192 allows (see the module docstring). Named
        by page and by figure class, so the exception cannot reach a second page or a second figure."""
        page_html = self.pages[page_path]
        return SHORT_LABEL_FIGURE.sub(" ", page_html) if page_path == SHORT_LABEL_PAGE else page_html

    def test_every_date_the_build_writes_reads_in_the_one_format(self):
        checked = 0
        for page_path in self.pages:
            with self.subTest(page=page_path):
                for iso, shown in TIME_TAG.findall(self.strip_removed(page_path)):
                    checked += 1
                    self.assertEqual(words_of(shown), words_of(human_date(iso)), f"{page_path}: {iso}")
        self.assertGreater(checked, 1000, "the dates were not found; this test would pass on an empty site")

    def test_the_format_spells_the_month_and_keeps_a_partial_date_partial(self):
        self.assertEqual(human_date("2026-12-09"), "9 December 2026")
        self.assertEqual(human_date("2026-12"), "December 2026")
        self.assertEqual(human_date("2026"), "2026")

    def test_a_date_carries_its_machine_value_beside_its_words(self):
        """A `<time datetime>` is what a reader's tools read; the words beside it are for the reader."""
        for page_path in self.pages:
            with self.subTest(page=page_path):
                for iso, _ in TIME_TAG.findall(self.strip_removed(page_path)):
                    self.assertRegex(iso, r"^\d{4}(-\d{2}(-\d{2})?)?$", f"{page_path}: {iso!r} is not a date value")

    def test_the_standards_strip_is_the_only_page_writing_short_month_labels(self):
        """Named, so the carve-out cannot spread quietly: if a second page starts writing "13 Aug 2024", this fails
        and the question goes back to the orchestrator."""
        elsewhere = []
        for page_path in self.pages:
            for iso, shown in TIME_TAG.findall(self.strip_removed(page_path)):
                if words_of(shown) != words_of(human_date(iso)):
                    elsewhere.append((page_path, iso, words_of(shown)))
        self.assertEqual(elsewhere, [])
        found = TIME_TAG.findall(SHORT_LABEL_FIGURE.search(self.pages[SHORT_LABEL_PAGE]).group(0))
        self.assertTrue(found, f"{SHORT_LABEL_PAGE} no longer carries the strip this exception is written for")


class LegendNoteTest(RenderedSite):
    """#D31, R5: the legend tells apart the two levels readers confuse — "In production" and "Live (announced)" —
    in the words `LEGEND` already uses, so the note cannot drift from the level definitions and states no new rule."""

    def test_the_note_reads_both_levels_in_the_legends_own_words(self):
        note = in_use_levels_note()
        for level in ("production", "live"):
            with self.subTest(level=level):
                self.assertIn(LEGEND[level].word, words_of(note))
                self.assertIn(LEGEND[level].meaning, words_of(note))

    def test_the_note_states_no_criterion_of_its_own(self):
        """Every word of the note that is not boilerplate comes from `LEGEND`: remove both levels' words and
        meanings and what is left is the frame, with no condition in it."""
        left = words_of(in_use_levels_note())
        for level in ("production", "live"):
            left = left.replace(LEGEND[level].word, "").replace(LEGEND[level].meaning, "")
        self.assertEqual(" ".join(left.split()), "The two that are easiest to confuse: is , while is .")

    def test_the_note_stands_with_the_legend_on_every_category_page(self):
        note = words_of(in_use_levels_note())
        pages_with_legend = [path for path, page_html in self.pages.items() if '<div class="legend">' in page_html]
        # Every category page. The home page carried it too as the key to its stacked chart (log D211); the
        # status wall replaced that chart, and the wall's squares are keyed by `What each level means` instead
        # (log D394), which `tests/test_chart_texture_key_74.py` holds to all nine.
        self.assertEqual(set(pages_with_legend), {f"{category_id}.html" for category_id in sitedata.CATEGORY_TITLES})
        self.assertIn('<dl class="level-meanings">', self.pages["index.html"])
        for page_path in pages_with_legend:
            with self.subTest(page=page_path):
                self.assertIn(note, words_of(self.pages[page_path]))


class HelpButtonTargetTest(RenderedSite):
    """R6, whole-site review §4.4: the "?" that opens a term's explanation is at least 24 x 24 px, the target size
    WCAG 2.2 asks for. At 1.3rem it was hard to hit on a phone."""

    def size_rule(self) -> dict[str, str]:
        sheet = STYLESHEET.read_text(encoding="utf-8")
        rule = re.search(r"\.help, \.help-link \{(.*?)\}", sheet, re.S)
        self.assertIsNotNone(rule, "the .help button has no size rule")
        return dict(
            (name.strip(), value.strip())
            for name, _, value in (line.partition(":") for line in rule.group(1).split(";")) if name.strip()
        )

    def test_the_button_is_at_least_24_px_square(self):
        rule = self.size_rule()
        for side in ("width", "height"):
            with self.subTest(side=side):
                self.assertTrue(rule[side].endswith("rem"), rule[side])
                pixels = float(rule[side].removesuffix("rem")) * REM_PIXELS
                self.assertGreaterEqual(pixels, LEAST_TARGET_PIXELS, f"{side} is {pixels} px")

    def test_the_fallback_link_is_the_same_size_as_the_button(self):
        """Where `popover` is unsupported the `<a>` replaces the `<button>`; the target must not shrink with it."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        self.assertIn(".help, .help-link {", sheet, "the button and its fallback no longer share the size rule")
        fallback = re.search(r"(?m)^\.help-link \{([^}]*)\}", sheet)
        self.assertIsNotNone(fallback, ".help-link has no rule of its own")
        self.assertNotIn("width", fallback.group(1), ".help-link overrides the shared width")
        self.assertNotIn("height", fallback.group(1), ".help-link overrides the shared height")

    def test_each_button_says_which_term_it_explains(self):
        """A target big enough to hit still needs a name: the button is labelled with the term, not with "?"."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                for attributes in re.findall(r'<button type="button" class="help"([^>]*)>', page_html):
                    self.assertRegex(attributes, r'aria-label="What is [^"]+\?"')


if __name__ == "__main__":
    unittest.main()
