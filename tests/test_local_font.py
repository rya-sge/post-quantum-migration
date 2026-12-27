"""The site's font is served by the site (log D400): every file the stylesheet names is in the build, and no built
page, stylesheet or script names a font host.

The last test is the one that matters for accessibility, not privacy. The site's typeface sets the headings and
nothing else: in the running text it breaks the margin that puts 24 px between two reference markers (log D198,
WCAG 2.2 AA 2.5.8), and a scan of this build measured 54 failing element checks on chains.html and
node-upgrades.html. Naming it in the body font stack again would reintroduce them silently, so the stack is
asserted here.

The typeface is a glyph subset of Archivo, renamed to "PQ Tracker Sans" because a subset is a Modified Version
under the SIL Open Font License and clause 3 bars one from carrying the Reserved Font Name (log D400). Both names
are asserted out of the body stack: the new one because it is what the stylesheet now serves, the old one because
a file copied back from upstream would reintroduce the licence problem as well as the accessibility one.
"""

import re
import tempfile
import unittest
from pathlib import Path

from tests.test_checks_v2 import built_site

FONT_URL = re.compile(r'src: url\("([^"]+)"\)')
FONT_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com")
HTML_FONT_FAMILY = re.compile(r"^html \{[^}]*?font-family: ([^;]+);", re.S | re.M)


class LocalFontTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.out = Path(cls.folder.name)
        built_site(cls.out)
        cls.css = (cls.out / "style.css").read_text(encoding="utf-8")

    def test_every_font_file_is_in_the_build_with_its_licence(self):
        named = FONT_URL.findall(self.css)
        self.assertEqual(len(named), self.css.count("@font-face {"))
        for name in named:
            with self.subTest(font=name):
                self.assertNotIn("//", name)
                self.assertEqual((self.out / name).read_bytes()[:4], b"wOF2")
        self.assertIn("SIL OPEN FONT LICENSE", (self.out / "fonts" / "OFL.txt").read_text(encoding="utf-8").upper())

    def test_every_page_preloads_a_font_file_that_exists(self):
        for page in self.out.rglob("*.html"):
            with self.subTest(page=page.name):
                preload = re.search(r'<link rel="preload" href="([^"]+)" as="font"', page.read_text(encoding="utf-8"))
                self.assertIsNotNone(preload, "no font preload")
                self.assertTrue((page.parent / preload.group(1)).resolve().is_file())

    def test_no_built_file_names_a_font_host(self):
        for path in self.out.rglob("*"):
            if path.suffix in {".html", ".css", ".js"}:
                content = path.read_text(encoding="utf-8")
                self.assertFalse([host for host in FONT_HOSTS if host in content], path.name)

    def test_no_served_font_carries_the_reserved_font_name(self):
        """A glyph subset is a Modified Version, and OFL 1.1 clause 3 bars one from using the original's Reserved
        Font Name. The copyright notice (record 0) and the licence URL (record 14) must stay, and the description
        (record 10) may say what the font derives from, so those three are where "Archivo" is allowed to appear."""
        try:
            from fontTools.ttLib import TTFont
        except ImportError:
            self.skipTest("fontTools is not installed")
        named = FONT_URL.findall(self.css)
        self.assertTrue(named, "the stylesheet serves no font file")
        for name in named:
            with self.subTest(font=name):
                font = TTFont(self.out / name, lazy=True)
                offending = sorted({r.nameID for r in font["name"].names
                                    if "Archivo" in r.toUnicode() and r.nameID not in (0, 10, 14)})
                self.assertEqual(offending, [], f"name record(s) {offending} carry the Reserved Font Name")
                family = {r.toUnicode() for r in font["name"].names if r.nameID == 1}
                self.assertEqual(family, {"PQ Tracker Sans"}, family)

    def test_the_running_text_keeps_the_system_font(self):
        """The reference markers' 24 px target is calibrated against the system font's metrics (log D198)."""
        stack = HTML_FONT_FAMILY.search(self.css)
        self.assertIsNotNone(stack, "html { } sets no font-family")
        for named in ("PQ Tracker Sans", "Archivo"):
            self.assertNotIn(named, stack.group(1))
        self.assertTrue(stack.group(1).lstrip().startswith("system-ui"), stack.group(1))


if __name__ == "__main__":
    unittest.main()
