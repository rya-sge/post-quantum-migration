"""The chart texture key (plan #74, D-74-3; log D210 and D211).

Log D92 gave every level a texture so that colour is never the only cue, but nothing on the site said which
texture meant which level: the textures told the segments of a bar apart without naming any of them. The page
legend now carries each level's texture beside the shape and the word it already had, and the output checks refuse
a page that draws a level the legend does not key.

The rendered pages are read here, not a fixture, so a page that gains a chart without a legend fails these tests,
and so does a level drawn with no key entry.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from pqsite import checks, sitedata
from pqsite.render import PAGES, charts, level_textures
from pqsite.render.base import status_badge
from pqsite.sitedata import LEGEND

ROOT = Path(__file__).resolve().parents[1]
NO_RANK_FILE = ROOT / "no-rank-file.json"  # absent on purpose: the pages build unranked, as tests/test_charts_72 does
CHART_PAGES = 20  # the pages that draw a level today: the 19 categories and the home page (plan #74 §4)
SWATCH = re.compile(r'<svg class="level-texture"[^>]*>(?P<rects>.*?)</svg>')
TILE = re.compile(r'<pattern id="(?P<id>[\w-]+)"(?P<attributes>[^>]*)><g[^>]*>(?P<marks>.*?)</g></pattern>')


def tiles_of(markup: str) -> dict[str, tuple[str, str]]:
    """Each pattern tile in `markup`, by its id: the attributes after the id, and the marks it draws."""
    return {match["id"]: (match["attributes"], match["marks"]) for match in TILE.finditer(markup)}


def key_tile_id(level: str) -> str:
    return f"{level_textures.TEXTURE_KEY_PREFIX}-{level}"


def page_with(body: str) -> str:
    return f"<html><body>{body}</body></html>"


def bar_of(level: str) -> str:
    return f'<svg class="chart-track"><rect class="chart-seg lvl-{level}" x="0%" width="100%" height="100%"/></svg>'


class KeyAndBarsAgreeTest(unittest.TestCase):
    """The key shows the tile the bars are drawn with, because both come from `level_textures` (D210)."""

    def test_the_key_tile_of_a_level_is_the_tile_its_bars_use(self):
        key_tiles = tiles_of(level_textures.texture_key_defs())
        for level in LEGEND:
            with self.subTest(level=level):
                chart = charts.stacked_chart("One level", [charts.Bar("Row", [charts.Segment(level, 2, "word")])], "rows")
                chart_tiles = tiles_of(chart)  # one bar of one level draws exactly the tile of that level
                if not level_textures.SEGMENT_MARKS[level][0]:
                    self.assertNotIn(key_tile_id(level), key_tiles, "a plain fill needs no tile")
                    self.assertEqual(chart_tiles, {})
                    continue
                self.assertEqual(len(chart_tiles), 1, chart_tiles)
                self.assertEqual(key_tiles[key_tile_id(level)], next(iter(chart_tiles.values())))

    def test_every_level_the_legend_lists_is_keyed(self):
        prefix = f"{level_textures.TEXTURE_KEY_PREFIX}-"
        keyed = {tile_id.removeprefix(prefix) for tile_id in tiles_of(level_textures.texture_key_defs())}
        plain = {level for level in LEGEND if not level_textures.SEGMENT_MARKS[level][0]}
        self.assertEqual(keyed | plain, set(LEGEND))

    def test_a_swatch_draws_the_level_and_points_at_its_own_tile(self):
        for level in LEGEND:
            with self.subTest(level=level):
                swatch = SWATCH.search(level_textures.texture_key_swatch(level))
                self.assertIsNotNone(swatch)
                self.assertIn(f'class="chart-seg lvl-{level}"', swatch["rects"])
                if level_textures.SEGMENT_MARKS[level][0]:
                    self.assertIn(f'fill="url(#{level_textures.TEXTURE_KEY_PREFIX}-{level})"', swatch["rects"])
                else:
                    self.assertNotIn("chart-seg-marks", swatch["rects"])

    def test_a_level_with_no_texture_would_stop_the_build(self):
        """The module asserts its own list against the legend, so a tenth level cannot be drawn in colour alone."""
        self.assertEqual(list(level_textures.SEGMENT_MARKS), [*LEGEND, *level_textures.UNLEVELLED_SEGMENTS])


class BadgeTest(unittest.TestCase):
    """The key lives in the legend, not in every badge (D-74-3): one key serves the table and every chart."""

    def test_only_a_legend_badge_carries_the_texture(self):
        self.assertNotIn("level-texture", status_badge("live"))
        self.assertIn("level-texture", status_badge("live", texture_key=True))

    def test_the_badge_keeps_its_shape_and_word(self):
        badge = status_badge("live", texture_key=True)
        self.assertIn(f'<span class="shape" aria-hidden="true">{LEGEND["live"].shape}</span> {LEGEND["live"].word}', badge)
        self.assertIn('aria-hidden="true"', SWATCH.search(badge).group(0))


class RenderedPagesTest(unittest.TestCase):
    """Every page of the site, rendered: a level drawn in a chart is identified by that page's key."""

    @classmethod
    def setUpClass(cls):
        site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=NO_RANK_FILE)
        cls.pages = {relative: html for render in PAGES.values() for relative, html in render(site).items()}

    def drawn_levels(self, html: str) -> set[str]:
        keyed = set(checks.KEY_SWATCH_LEVEL.findall(html))
        return set(checks.CHART_SEGMENT_LEVEL.findall(html)) - keyed - checks.UNKEYED_SEGMENTS

    def test_no_page_draws_a_level_its_legend_does_not_key(self):
        for relative, html in sorted(self.pages.items()):
            with self.subTest(page=relative):
                self.assertEqual(checks.chart_texture_problems(html), [])

    def test_the_twenty_pages_that_draw_a_level_key_all_nine(self):
        drawing = {relative for relative, html in self.pages.items()
                   if self.drawn_levels(html) or checks.KEY_SWATCH_LEVEL.search(html)}
        self.assertEqual(len(drawing), CHART_PAGES, f"a page gained or lost a chart: {sorted(drawing)}")
        for relative in sorted(drawing):
            with self.subTest(page=relative):
                self.assertEqual(set(checks.KEY_SWATCH_LEVEL.findall(self.pages[relative])), set(LEGEND))

    def test_the_home_page_keys_the_levels_of_its_overview_chart(self):
        """D211: the home page carried the only chart of the twenty whose page had no legend at all."""
        home = self.pages["index.html"]
        self.assertIn('<div class="legend">', home)
        self.assertEqual(self.drawn_levels(home), set())
        self.assertTrue(home.index('<div class="legend">') < home.index('<figure class="chart chart-stacked">'))

    def test_a_single_colour_bar_needs_no_key(self):
        """The Timeline and Quantum bars count rather than grade, so they name no level (`count`)."""
        for relative in ("timeline.html", "quantum.html"):
            with self.subTest(page=relative):
                self.assertIn('class="chart-seg lvl-count"', self.pages[relative])
                self.assertNotIn('<div class="legend">', self.pages[relative])
                self.assertEqual(checks.chart_texture_problems(self.pages[relative]), [])


class TheCheckBitesTest(unittest.TestCase):
    """The guard, run against the state it exists to refuse: a page whose key does not cover what it draws."""

    def test_a_level_drawn_without_a_key_entry_is_refused(self):
        page = page_with(bar_of("planned"))
        self.assertEqual(checks.chart_texture_problems(page),
                         ['chart draws the level "planned", which the legend key does not identify: '
                          'give it a key entry, or keep it out of the charts'])

    def test_the_same_page_with_the_key_passes(self):
        page = page_with(level_textures.texture_key_defs() + level_textures.texture_key_swatch("planned") + bar_of("planned"))
        self.assertEqual(checks.chart_texture_problems(page), [])

    def test_a_key_that_misses_one_level_names_that_level_only(self):
        keyed = "".join(level_textures.texture_key_swatch(level) for level in LEGEND if level != "na")
        page = page_with(level_textures.texture_key_defs() + keyed + bar_of("na") + bar_of("planned"))
        self.assertEqual([problem.split('"')[1] for problem in checks.chart_texture_problems(page)], ["na"])

    def test_a_level_the_legend_never_lists_is_refused_too(self):
        """"not-recorded" is a cell with no level, not a legend level: a bar may draw it, and then it needs a key."""
        page = page_with(level_textures.texture_key_defs() + bar_of("not-recorded"))
        self.assertEqual([problem.split('"')[1] for problem in checks.chart_texture_problems(page)], ["not-recorded"])

    def test_a_single_colour_bar_is_not_refused(self):
        self.assertEqual(checks.chart_texture_problems(page_with(bar_of("count"))), [])

    def test_a_fill_whose_tile_is_missing_is_refused(self):
        page = page_with('<rect class="chart-seg-marks" fill="url(#level-texture-live)"/>')
        self.assertEqual(checks.chart_texture_problems(page),
                         ['fill="url(#level-texture-live)" with no <pattern id="level-texture-live"> on the page'])


if __name__ == "__main__":
    unittest.main()
