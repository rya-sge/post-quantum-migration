"""The accent colour and the reference markers (plan #74, log #D208 and #D209).

Three things are held here, all read from `static/style.css` rather than restated:

- the accent `--link` carries at least 4.5:1 against the background and the panel it sits on, in both themes
  (WCAG 2.2 AA 1.4.3);
- the accent is not the hex of `--chart-post-quantum`, so blue means post-quantum data and nothing else;
- the reference markers read `--muted`, with an underline on hover and focus.

`contrast` and `relative_luminance` are the WCAG 2.2 formulas written out, so the guard computes the ratios instead
of trusting figures copied into a comment. `KNOWN_RATIOS` is the negative control: it holds pairs that must fail as
well as pairs that must pass, so a change that broke the formula in the passing direction would still be caught.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STYLE = ROOT / "static" / "style.css"

AA_TEXT = 4.5

# Each theme block of style.css, by the selector that opens it.
BLOCKS = {
    "light": r":root \{(.*?)\n\}",
    "dark (system)": r'@media \(prefers-color-scheme: dark\) \{\s*:root:not\(\[data-theme="light"\]\) \{(.*?)\n  \}',
    "dark (chosen)": r':root\[data-theme="dark"\] \{(.*?)\n\}',
}

# Colour pairs with their WCAG ratio, to the nearest hundredth: the control for the formula below. The failing ones
# are the shipped state of a link against the body text it sits in, which is under 3:1 by design -- see #D209.
KNOWN_RATIOS = [
    ("#000000", "#ffffff", 21.00),
    ("#ffffff", "#ffffff", 1.00),
    ("#0d6666", "#ffffff", 6.75),
    ("#69cbcb", "#15171b", 9.40),
    ("#5b616b", "#1d1f23", 2.65),
]

# The surfaces a link is drawn on. --band-in-use-bg is here because `.references li:target` paints it behind a
# reference the reader has just jumped to, and that surface is what decided the accent's exact hex (#D208): the
# lighter teal the plan opened with read 4.37:1 there, and the dark theme's old blue 4.36:1.
LINK_SURFACES = ("--bg", "--panel", "--band-in-use-bg")

# --muted is checked on fewer surfaces on purpose. On the dark --band-testing-bg, which `.entry li:target` paints
# behind an entry the reader has just jumped to, it reads 4.32:1, under AA. That shortfall predates plan #74 and
# holds for every piece of muted text, not only the markers; it is recorded in #D209 and is not this guard's to
# hide. Adding the band here before it is settled would turn an open finding into a failing suite.
MUTED_SURFACES = ("--bg", "--panel")


def relative_luminance(hex_colour: str) -> float:
    """WCAG 2.2 relative luminance of an #rrggbb colour."""
    raw = hex_colour.lstrip("#")
    channels = [int(raw[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(one: str, other: str) -> float:
    """WCAG 2.2 contrast ratio between two #rrggbb colours."""
    lighter, darker = sorted((relative_luminance(one), relative_luminance(other)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def variables(theme: str) -> dict[str, str]:
    """The custom properties declared in one theme block of style.css."""
    css = STYLE.read_text(encoding="utf-8")
    block = re.search(BLOCKS[theme], css, re.S)
    assert block is not None, f"no {theme} block in style.css"
    return dict(re.findall(r"(--[a-z-]+):\s*(#[0-9a-f]{6})\s*;", block.group(1)))


class ContrastFormulaTest(unittest.TestCase):
    """The formula, checked in both directions before it is trusted on the stylesheet."""

    def test_known_pairs_come_out_at_their_published_ratio(self) -> None:
        for one, other, ratio in KNOWN_RATIOS:
            with self.subTest(pair=f"{one} on {other}"):
                self.assertAlmostEqual(contrast(one, other), ratio, places=2)

    def test_a_pair_under_the_threshold_is_not_reported_as_passing(self) -> None:
        self.assertLess(contrast("#5b616b", "#1d1f23"), AA_TEXT)
        self.assertLess(contrast("#8ab4ff", "#ffffff"), AA_TEXT)


class AccentContrastTest(unittest.TestCase):
    """#D208: the accent reaches AA on the surfaces it is drawn on, in both themes."""

    def test_the_accent_passes_aa_on_every_surface_a_link_is_drawn_on(self) -> None:
        for theme in BLOCKS:
            declared = variables(theme)
            for surface in LINK_SURFACES:
                with self.subTest(theme=theme, surface=surface):
                    self.assertGreaterEqual(contrast(declared["--link"], declared[surface]), AA_TEXT)

    def test_the_muted_grey_passes_aa_on_the_background_and_the_panel(self) -> None:
        for theme in BLOCKS:
            declared = variables(theme)
            for surface in MUTED_SURFACES:
                with self.subTest(theme=theme, surface=surface):
                    self.assertGreaterEqual(contrast(declared["--muted"], declared[surface]), AA_TEXT)

    def test_the_accent_is_not_the_post_quantum_chart_colour(self) -> None:
        """Blue meant both "interactive" and "post-quantum data" until #D208 moved the accent off it."""
        for theme in BLOCKS:
            declared = variables(theme)
            with self.subTest(theme=theme):
                self.assertNotEqual(declared["--link"], declared["--chart-post-quantum"])


class ReferenceMarkerTest(unittest.TestCase):
    """#D209: the markers read the muted grey, and gain an underline on hover and focus."""

    def setUp(self) -> None:
        self.css = STYLE.read_text(encoding="utf-8")

    def test_the_markers_read_the_muted_grey(self) -> None:
        rule = re.search(r"^\.ref a \{([^}]*)\}", self.css, re.M)
        self.assertIsNotNone(rule)
        self.assertIn("color: var(--muted)", rule.group(1))
        self.assertNotIn("var(--link)", rule.group(1))

    def test_the_markers_underline_on_hover_and_on_focus(self) -> None:
        rule = re.search(r"^\.ref a:hover, \.ref a:focus-visible \{([^}]*)\}", self.css, re.M)
        self.assertIsNotNone(rule)
        self.assertIn("text-decoration: underline", rule.group(1))


if __name__ == "__main__":
    unittest.main()
