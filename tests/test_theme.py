"""The theme menu (2026-12-13): dark mode follows the system by default; Light or Dark picked in the menu is kept in
one localStorage key, "pq-theme", by theme.js only. Every other storage call stays refused."""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from pqsite import checks
from tests.test_checks import page_html
from tests.test_checks_v2 import built_site

REPO_DIR = Path(__file__).resolve().parent.parent
STYLE = REPO_DIR / "static" / "style.css"
THEME_SCRIPT = REPO_DIR / "static" / "theme.js"
SITE_SCRIPT = REPO_DIR / "static" / "site.js"


def _declarations(block: str) -> list[str]:
    return sorted(part.strip() for part in block.split(";") if part.strip())


class DarkValuesTest(unittest.TestCase):
    """The automatic dark block and the one the menu turns on hold the same values."""

    def test_both_dark_blocks_are_equal(self) -> None:
        css = STYLE.read_text(encoding="utf-8")
        auto = re.search(r'@media \(prefers-color-scheme: dark\) \{\s*:root:not\(\[data-theme="light"\]\) \{(.*?)\}', css, re.S)
        chosen = re.search(r':root\[data-theme="dark"\] \{(.*?)\}', css, re.S)
        self.assertIsNotNone(auto)
        self.assertIsNotNone(chosen)
        self.assertEqual(_declarations(auto.group(1)), _declarations(chosen.group(1)))
        self.assertIn("--bg: #15171b", _declarations(chosen.group(1)))

    def test_light_choice_overrides_the_system(self) -> None:
        self.assertIn(':root[data-theme="light"] { color-scheme: light; }', STYLE.read_text(encoding="utf-8"))


class ThemeStorageCheckTest(unittest.TestCase):
    """Only theme.js may touch storage, and only the "pq-theme" key of localStorage."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.out_dir = Path(self._tmp.name)
        (self.out_dir / "index.html").write_text(page_html(), encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def messages(self, name: str, source: str) -> list[str]:
        (self.out_dir / name).write_text(source, encoding="utf-8")
        return [problem.message for problem in checks.run(self.out_dir) if problem.where == name]

    def test_shipped_theme_script_passes(self) -> None:
        self.assertEqual(self.messages("theme.js", THEME_SCRIPT.read_text(encoding="utf-8")), [])

    def test_shipped_site_script_still_stores_nothing(self) -> None:
        self.assertIsNone(checks.STORAGE_CALL.search(SITE_SCRIPT.read_text(encoding="utf-8")))

    def test_other_storage_in_theme_script_is_flagged(self) -> None:
        shipped = THEME_SCRIPT.read_text(encoding="utf-8")
        for line, expected in (('localStorage.setItem("other", "x");', "localStorage"),
                               ('localStorage.clear();', "localStorage"),
                               ('sessionStorage.setItem("pq-theme", "dark");', "sessionStorage"),
                               ('document.cookie = "pq-theme=dark";', "document.cookie")):
            with self.subTest(line=line):
                self.assertIn(f"browser storage or cookie call: {expected}", self.messages("theme.js", f"{shipped}\n{line}\n"))

    def test_the_theme_key_is_refused_in_any_other_file(self) -> None:
        self.assertIn("browser storage or cookie call: localStorage",
                      self.messages("site.js", 'localStorage.setItem("pq-theme", "dark");\n'))


class ThemeOnPagesTest(unittest.TestCase):
    """Every built page loads theme.js in <head>, before the stylesheet and without defer; Privacy explains it."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out_dir = Path(cls._tmp.name) / "site"
        built_site(cls.out_dir)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_theme_script_loads_first(self) -> None:
        pages = sorted(self.out_dir.rglob("*.html"))
        self.assertTrue(pages)
        for path in pages:
            html = path.read_text(encoding="utf-8")
            with self.subTest(page=path.name):
                head = html.split("</head>", 1)[0]
                match = re.search(r'<script src="(?:\.\./)*theme\.js"></script>', head)
                self.assertIsNotNone(match)
                self.assertLess(match.start(), head.index('rel="stylesheet"'))
        self.assertEqual((self.out_dir / "theme.js").read_bytes(), THEME_SCRIPT.read_bytes())

    def test_privacy_page_names_the_key(self) -> None:
        privacy = (self.out_dir / "privacy.html").read_text(encoding="utf-8")
        self.assertIn('id="theme"', privacy)
        self.assertIn("<code>pq-theme</code>", privacy)
        self.assertNotIn("No browser storage of any kind", privacy)
