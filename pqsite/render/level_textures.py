"""A level's texture: the marks that identify it without colour, in a chart bar and in the legend's key.

Log D92 gave every level a pattern of marks over its band colour, so that colour is never the only cue. The tiles
live here, in one place, so that the bars `charts.py` draws and the key the page legend carries (`base.legend_line`)
show one texture for one level and can never drift apart (pq-plan74#D3).

A tile is 8 by 8 pixels of marks in the band's text colour, drawn over the segment's fill; `""` is a plain fill.
"""

from __future__ import annotations

from typing import Iterable

from ..sitedata import LEGEND

TILE = 8
_DOTS = '<rect x="3" y="3" width="2" height="2"/>'
_STRIPE_ACROSS = '<rect y="3" width="8" height="2"/>'
_STRIPE_UP = '<rect x="3" width="2" height="8"/>'
_GRID = _STRIPE_ACROSS + _STRIPE_UP
_CHECKER = '<rect width="4" height="4"/><rect x="4" y="4" width="4" height="4"/>'
_DASHES = '<rect y="3" width="4" height="2"/>'

# Every level a segment may take, in drawing order: the legend levels in legend order, then the two a bar may draw
# that the legend does not name. Each maps to the marks drawn over its colour in an 8 by 8 tile and the tile's
# rotation.
SEGMENT_MARKS: dict[str, tuple[str, int]] = {
    "production": ("", 0),
    "live": (_DOTS, 0),
    "partly-live": (_STRIPE_UP, 45),
    "testing": (_STRIPE_ACROSS, 0),
    "planned": (_STRIPE_UP, 0),
    "research": (_GRID, 0),
    "none": (_CHECKER, 0),
    "not-covered": (_STRIPE_UP, -45),
    "na": (_DASHES, 0),
    "not-recorded": (_GRID, 45),  # no level recorded for the row
    "count": ("", 0),  # the single-colour bar, which counts rather than grading
}
UNLEVELLED_SEGMENTS = ("not-recorded", "count")
# A level added to the legend with no texture would be drawn in colour alone, against D92, so the import stops here.
assert list(SEGMENT_MARKS) == [*LEGEND, *UNLEVELLED_SEGMENTS], "every legend level needs its texture, in legend order"

# The key's pattern ids. A page carries one legend (`base.legend_line`), so they need no per-chart prefix; the
# charts' own ids are per chart, and `chart-` keeps them away from these.
TEXTURE_KEY_PREFIX = "level-texture"
_WHOLE_SWATCH = 'width="100%" height="100%"'


def pattern_defs(prefix: str, levels: Iterable[str]) -> str:
    """The tiles `levels` need, as one hidden `<defs>` with `prefix`-ed ids; empty when none of them is patterned."""
    wanted = set(levels)
    tiles = "".join(
        f'<pattern id="{prefix}-{level}" width="{TILE}" height="{TILE}" patternUnits="userSpaceOnUse"'
        + (f' patternTransform="rotate({rotation})"' if rotation else "")
        + f'><g class="chart-mark lvl-{level}">{marks}</g></pattern>'
        for level, (marks, rotation) in SEGMENT_MARKS.items()
        if level in wanted and marks
    )
    return f'<svg class="chart-defs" aria-hidden="true" focusable="false"><defs>{tiles}</defs></svg>' if tiles else ""


def textured_rect(level: str, pattern_prefix: str, place: str) -> str:
    """A rect in the level's band colour and, when the level has marks, its tile over it: the one way a level is
    drawn, in a bar segment and in the key alike. `place` gives the rect its position and size."""
    rect = f'<rect class="chart-seg lvl-{level}" {place}/>'
    if SEGMENT_MARKS[level][0]:
        rect += f'<rect class="chart-seg-marks" {place} fill="url(#{pattern_prefix}-{level})"/>'
    return rect


def texture_key_defs() -> str:
    """The tiles the page legend's key needs: one per level the legend lists."""
    return pattern_defs(TEXTURE_KEY_PREFIX, LEGEND)


def texture_key_swatch(level: str) -> str:
    """The swatch shown with a level's shape and word in the legend: the texture that level's bars carry.

    An aria-hidden picture, like the bars: the word beside it is what a screen reader reads."""
    return (f'<svg class="level-texture" aria-hidden="true" focusable="false">'
            f"{textured_rect(level, TEXTURE_KEY_PREFIX, _WHOLE_SWATCH)}</svg>")
