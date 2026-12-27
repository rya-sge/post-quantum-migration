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
CHART_PAGES = 22  # the pages that draw a chart today: the 22 categories (plan #74 §4)
# The home page draws levels and keys them, but not as chart bars: the status wall replaced its stacked chart
# (log D394), so there is no texture to key. Its squares carry their level's shape, and `What each level
# means` names all nine. `HomeKeysItsLevelsTest` below holds it to that.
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


def key_of(*levels: str) -> str:
    """The key as the legend writes it: the tiles, then a badge per level, each a texture beside its word."""
    return level_textures.texture_key_defs() + "".join(status_badge(level, texture_key=True) for level in levels)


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

    def test_every_page_that_draws_a_level_keys_all_nine(self):
        drawing = {relative for relative, html in self.pages.items()
                   if self.drawn_levels(html) or checks.KEY_SWATCH_LEVEL.search(html)}
        self.assertEqual(len(drawing), CHART_PAGES, f"a page gained or lost a chart: {sorted(drawing)}")
        for relative in sorted(drawing):
            with self.subTest(page=relative):
                self.assertEqual(set(checks.KEY_SWATCH_LEVEL.findall(self.pages[relative])), set(LEGEND))

    def test_the_home_page_draws_no_chart_and_so_keys_no_texture(self):
        """D211 asked the home page to key its chart, and the status wall replaced that chart (log D394).

        A texture key answers a bar drawn in a texture. The wall has none, so the rule that applies is the one
        behind D211 rather than its letter: a page that draws levels must say what they mean, which is what
        `HomeKeysItsLevelsTest` asserts."""
        home = self.pages["index.html"]
        self.assertNotIn(checks.CHART_TRACK, home)
        self.assertEqual(self.drawn_levels(home), set())


    def test_a_single_colour_bar_needs_no_key(self):
        """The Timeline and Quantum bars count rather than grade, so they name no level (`count`)."""
        for relative in ("timeline.html", "quantum.html"):
            with self.subTest(page=relative):
                self.assertIn('class="chart-seg lvl-count"', self.pages[relative])
                self.assertIsNone(checks.KEY_SWATCH_LEVEL.search(self.pages[relative]))
                self.assertEqual(checks.chart_texture_problems(self.pages[relative]), [])

    def test_no_page_shuts_its_key_away(self):
        """A key behind a disclosure or a popover reads as a key to a DOM check and as nothing to a reader."""
        for relative, html in sorted(self.pages.items()):
            with self.subTest(page=relative):
                self.assertEqual(checks.shut_away_key_levels(html), [])


class TheCheckBitesTest(unittest.TestCase):
    """The guard, run against the state it exists to refuse: a page whose key does not cover what it draws."""

    def test_a_level_drawn_without_a_key_entry_is_refused(self):
        page = page_with(bar_of("planned"))
        self.assertEqual(checks.chart_texture_problems(page),
                         ['chart draws the level "planned", which this page\'s legend does not key: add "planned" '
                          'to the legend and its tile to render/level_textures.py, or keep "planned" out of the '
                          'data this chart counts (log D92, D210)'])

    def test_the_message_names_the_level_and_both_ways_out(self):
        """Whoever trips this wrote a level in the data, so the message says what to change, not what is wrong."""
        problem = checks.chart_texture_problems(page_with(bar_of("research")))[0]
        self.assertIn('"research"', problem)
        self.assertIn("add", problem)
        self.assertIn("keep", problem)
        self.assertIn("render/level_textures.py", problem)

    def test_the_same_page_with_the_key_passes(self):
        page = page_with(key_of("planned") + bar_of("planned"))
        self.assertEqual(checks.chart_texture_problems(page), [])

    def test_a_key_that_misses_one_level_names_that_level_only(self):
        page = page_with(key_of(*[level for level in LEGEND if level != "na"]) + bar_of("na") + bar_of("planned"))
        self.assertEqual([problem.split('"')[1] for problem in checks.chart_texture_problems(page)], ["na"])

    def test_a_level_the_legend_never_lists_is_refused_too(self):
        """"not-recorded" is a cell with no level, not a legend level: a bar may draw it, and then it needs a key."""
        page = page_with(key_of(*LEGEND) + bar_of("not-recorded"))
        self.assertEqual([problem.split('"')[1] for problem in checks.chart_texture_problems(page)], ["not-recorded"])

    def test_a_single_colour_bar_is_not_refused(self):
        self.assertEqual(checks.chart_texture_problems(page_with(bar_of("count"))), [])

    def test_a_fill_whose_tile_is_missing_is_refused(self):
        page = page_with('<rect class="chart-seg-marks" fill="url(#level-texture-live)"/>')
        self.assertEqual(checks.chart_texture_problems(page),
                         ['fill="url(#level-texture-live)" with no <pattern id="level-texture-live"> on the page'])


class AControlIsNotAKeyTest(unittest.TestCase):
    """A filter chip may wear a level's texture; that does not make it the key (plan #74, the legend rework).

    Two shapes are refused: a chip the script switches on, which the built page carries `hidden` as every filter
    on this site does (`render/category.py`), and a chip that shows the texture without the level's word."""

    def chips(self, attributes: str, worded: bool) -> str:
        texture = "".join(level_textures.texture_key_swatch(level)
                          + (f"<span>{LEGEND[level].word}</span>" if worded else "")
                          for level in LEGEND)
        return page_with(level_textures.texture_key_defs()
                         + f'<div class="table-filter"{attributes}><p>Show only:</p>{texture}</div>'
                         + bar_of("planned"))

    def test_a_chip_the_script_switches_on_is_not_the_key(self):
        problems = checks.chart_texture_problems(self.chips(" hidden", worded=True))
        self.assertTrue(any("behind a disclosure or a popover" in problem for problem in problems), problems)

    def test_a_chip_with_no_word_is_not_the_key_even_when_it_is_visible(self):
        problems = checks.chart_texture_problems(self.chips("", worded=False))
        self.assertEqual([problem for problem in problems if "planned" in problem],
                         ['the key for "planned" shows a texture with no word beside it: a texture names a level '
                          "only next to the level's word, so the swatch and the word stay in one element "
                          "(log D92, D210)"])

    def test_a_visible_chip_that_carries_the_word_does_key_its_level(self):
        """Not a loophole: a texture standing beside its word, in the open, is what the reader needs."""
        self.assertEqual(checks.chart_texture_problems(self.chips("", worded=True)), [])

    def test_the_word_must_be_beside_the_texture_not_merely_on_the_page(self):
        page = page_with(level_textures.texture_key_defs() + level_textures.texture_key_swatch("planned")
                         + "<p>Planned</p>" + bar_of("planned"))
        self.assertEqual(checks.key_swatch_levels(page), set())
        self.assertTrue(checks.chart_texture_problems(page))


class TheKeyMustBeInTheOpenTest(unittest.TestCase):
    """A legend folded away passes a check that only asks whether the key is in the markup (log D210).

    This is the one shape that hides the key from a reader while every level is keyed, so it is refused by name.
    What CSS hides is not visible to a check on the built HTML, and is not claimed here."""

    def key_and_bar(self, wrapper_open: str = "", wrapper_close: str = "") -> str:
        return page_with(wrapper_open + key_of(*LEGEND) + wrapper_close + bar_of("planned"))

    def test_a_key_in_a_closed_details_is_refused(self):
        problems = checks.chart_texture_problems(self.key_and_bar("<details><summary>Legend</summary>", "</details>"))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("behind a disclosure or a popover", problems[0])
        self.assertIn("planned", problems[0])

    def test_the_same_key_in_an_open_details_passes(self):
        self.assertEqual(checks.chart_texture_problems(
            self.key_and_bar("<details open><summary>Legend</summary>", "</details>")), [])

    def test_a_key_in_a_popover_is_refused(self):
        problems = checks.chart_texture_problems(self.key_and_bar('<div popover id="k">', "</div>"))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("behind a disclosure or a popover", problems[0])

    def test_a_key_marked_hidden_is_refused(self):
        self.assertEqual(checks.shut_away_key_levels(self.key_and_bar('<div hidden>', "</div>")), sorted(LEGEND))

    def test_a_key_in_the_open_beside_a_closed_fold_passes(self):
        """A page may fold anything else away; only the swatches themselves must stand in the open."""
        page = self.key_and_bar() + "<details><summary>What they mean</summary><p>prose</p></details>"
        self.assertEqual(checks.chart_texture_problems(page), [])
        self.assertEqual(checks.shut_away_key_levels(page), [])

    def test_a_folded_key_on_a_page_with_no_bar_is_not_refused(self):
        """Nothing to read: with no chart on the page the key explains nothing, so it may sit anywhere."""
        page = page_with("<details>" + key_of(*LEGEND) + "</details>")
        self.assertEqual(checks.chart_texture_problems(page), [])
        self.assertEqual(checks.shut_away_key_levels(page), sorted(LEGEND))


if __name__ == "__main__":
    unittest.main()


class HomeKeysItsLevelsTest(unittest.TestCase):
    """The home page draws every entry as a square, so it has to say what each level means (D211, log D394).

    The square's second channel is its shape, not a texture: at 22 px with the level's shape at 13 px inside it,
    read against a measured 4.79:1 to 10.39:1, colour is never the only thing carrying a level. What is asserted
    is that all nine are named and shaped, never the prose around them."""

    @classmethod
    def setUpClass(cls):
        site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=NO_RANK_FILE)
        cls.home = {relative: html for render in PAGES.values() for relative, html in render(site).items()}["index.html"]

    def test_every_level_the_wall_draws_is_named_with_its_shape(self):
        drawn = set(re.findall(r'class="tile tile-([a-z-]+)"', self.home)) & set(LEGEND)
        self.assertEqual(drawn, set(LEGEND), "the wall draws a level the legend does not hold, or misses one")
        meanings = re.search(r'<dl class="level-meanings">(.*?)</dl>', self.home, re.S)
        self.assertIsNotNone(meanings, "the home page names no level meanings")
        for level, entry in LEGEND.items():
            with self.subTest(level=level):
                self.assertIn(f"status-{level}", meanings.group(1))
                self.assertIn(f'>{entry.shape}</span>', meanings.group(1))

    def test_the_meanings_stand_after_the_squares_they_explain(self):
        self.assertLess(self.home.index('<div class="status-wall">'),
                        self.home.index('<dl class="level-meanings">'))
