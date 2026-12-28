"""Layout tests: every table on the built site scrolls inside its own box.

The stylesheet gives every table `min-width: 40rem`. A table that is not inside
a `.table-scroll` wrapper therefore widens the whole page, and on a phone
(390 px) the page scrolls sideways. These tests build the real site into a
temporary directory and check every `<table>` on every page.
"""

import contextlib
import io
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

import build
from tests.ci_fixtures import build_market_args


class _TableWrapperFinder(HTMLParser):
    """Record each <table> that has no enclosing <div class="table-scroll">.

    Only <div> elements are tracked, so unclosed <p> or <li> tags elsewhere in
    the page cannot upset the count.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self._divs = []  # one bool per open <div>: is it a .table-scroll?
        self.bare_tables = []  # (line, class attribute) of unwrapped tables

    def handle_starttag(self, tag, attrs):
        if tag == "div":
            classes = (dict(attrs).get("class") or "").split()
            self._divs.append("table-scroll" in classes)
        elif tag == "table" and not any(self._divs):
            line, _ = self.getpos()
            self.bare_tables.append((line, dict(attrs).get("class") or ""))

    def handle_endtag(self, tag):
        if tag == "div" and self._divs:
            self._divs.pop()


def bare_tables(html_text):
    """Return (line, class) for each table not inside a .table-scroll div."""
    finder = _TableWrapperFinder()
    finder.feed(html_text)
    finder.close()
    return finder.bare_tables


class TableWrapperHelperTest(unittest.TestCase):
    """The helper itself: a wrapped table passes, a bare one is reported."""

    def test_wrapped_table_passes(self):
        page = '<main><div class="table-scroll"><table class="x"></table></div></main>'
        self.assertEqual(bare_tables(page), [])

    def test_bare_table_is_reported(self):
        page = '<main><div class="note"><table class="facts"></table></div></main>'
        self.assertEqual(bare_tables(page), [(1, "facts")])

    def test_table_after_a_closed_wrapper_is_reported(self):
        page = ('<div class="table-scroll"><table class="a"></table></div>\n'
                '<table class="b"></table>')
        self.assertEqual(bare_tables(page), [(2, "b")])


class BuiltSiteTablesTest(unittest.TestCase):
    """Every table on every built page sits inside a .table-scroll wrapper."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls._tmp.name) / "site"
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            build.main(["--out", str(cls.out), *build_market_args()])

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_every_table_is_wrapped(self):
        pages = sorted(self.out.rglob("*.html"))
        self.assertTrue(pages, "the build produced no pages")
        problems = []
        for page in pages:
            for line, cls in bare_tables(page.read_text(encoding="utf-8")):
                rel = page.relative_to(self.out)
                problems.append(f"{rel}:{line} <table class=\"{cls}\">")
        self.assertEqual(problems, [], "tables without a .table-scroll wrapper:\n"
                         + "\n".join(problems[:20]))

    def test_every_wrapper_is_a_named_focusable_region(self):
        # A keyboard user must be able to reach and scroll a wide table on a phone
        # (axe-core rule scrollable-region-focusable, WCAG 2.1.1; log D162).
        wrapper = re.compile(r'<div class="table-scroll"([^>]*)>')
        problems = []
        for page in sorted(self.out.rglob("*.html")):
            text = page.read_text(encoding="utf-8")
            for m in wrapper.finditer(text):
                attrs = m.group(1)
                label = re.search(r'aria-label="([^"]*)"', attrs)
                if 'tabindex="0"' not in attrs or 'role="region"' not in attrs or not label or not label.group(1).strip():
                    line = text.count("\n", 0, m.start()) + 1
                    problems.append(f"{page.relative_to(self.out)}:{line} <div class=\"table-scroll\"{attrs}>")
        self.assertEqual(problems, [], "scroll wrappers without tabindex, role or a label:\n" + "\n".join(problems[:20]))

    def test_algorithm_pages_have_tables(self):
        # Guards the test above against passing because the pages lost their tables.
        # The index and the assumptions page (pq-roadmap-site-v3#D29) live in algorithms/ but are not algorithm pages.
        algo_pages = [p for p in (self.out / "algorithms").glob("*.html")
                      if p.name not in ("index.html", "assumptions.html")]
        self.assertTrue(algo_pages)
        self.assertTrue(all('class="facts"' in p.read_text(encoding="utf-8")
                            for p in algo_pages))

    def test_tab_titles_do_not_repeat_the_site_name(self):
        repeated = []
        for page in sorted(self.out.rglob("*.html")):
            m = re.search(r"<title>(.*?)</title>", page.read_text(encoding="utf-8"))
            if m and m.group(1).count("Post-quantum roadmap") > 1:
                repeated.append(f"{page.relative_to(self.out)}: {m.group(1)}")
        self.assertEqual(repeated, [])

    def test_facts_table_has_no_minimum_width(self):
        # The global table min-width (40rem) cuts the facts values off on a phone.
        css = (self.out / "style.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"table\.facts\s*\{[^}]*min-width:\s*0")

    def test_filtered_rows_stay_hidden_on_a_phone(self):
        # Under 40rem the rows become display: block cards, which overrides the hidden attribute
        # the filters set: the count changed but every row stayed on screen (seen 2026-12-15).
        css = (self.out / "style.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"table\.status-table tr\[hidden\]\s*\{\s*display:\s*none")


if __name__ == "__main__":
    unittest.main()
