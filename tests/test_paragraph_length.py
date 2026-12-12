"""Shorter paragraphs (pq-roadmap-site-v2#D60): no paragraph of the built site runs over 80 words.

The rule is one idea per paragraph, at most about 3 sentences or 60 words; a paragraph that lists parallel items
becomes a lead sentence plus bullets. The test allows some slack (80 words) and counts the words a reader sees in
the paragraph itself: the "?" buttons, the term popovers (they open on demand), the "(opens in a new tab)" text for
screen readers and the paragraphs inside a quotation are not counted.
"""

import unittest
from html.parser import HTMLParser
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import PageContext, prose

ROOT = Path(__file__).resolve().parents[1]
MAX_WORDS = 80

# (page, the paragraph's first words) -> why it may run longer. Keep this short.
EXCEPTIONS: dict[tuple[str, str], str] = {}

VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
HIDDEN_CLASSES = {"help-pop", "visually-hidden", "new-tab", "help-link"}


class _Paragraphs(HTMLParser):
    """Collects the visible words of every `<p>` that is not inside a `<blockquote>`."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.open: list[tuple[str, bool]] = []  # (tag, hides its text)
        self.collecting: list[list[str]] = []
        self.paragraphs: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in VOID_TAGS:
            return
        classes = set((dict(attrs).get("class") or "").split())
        self.open.append((tag, tag == "button" or bool(classes & HIDDEN_CLASSES)))
        if tag == "p":
            self.collecting.append([])

    def handle_endtag(self, tag):
        if tag in VOID_TAGS or not any(name == tag for name, _ in self.open):
            return
        while self.open:
            name, _ = self.open.pop()
            if name == "p" and self.collecting:
                words = " ".join("".join(self.collecting.pop()).split())
                if not any(outer == "blockquote" for outer, _ in self.open):
                    self.paragraphs.append(words)
            if name == tag:
                break

    def handle_data(self, data):
        if any(hidden for _, hidden in self.open):
            return
        for words in self.collecting:
            words.append(data)


def paragraphs(page_html: str) -> list[str]:
    parser = _Paragraphs()
    parser.feed(page_html)
    parser.close()
    return parser.paragraphs


def render_all() -> dict[str, str]:
    site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
    pages: dict[str, str] = {}
    for render_group in PAGES.values():
        pages.update(render_group(site))
    return pages


class ParagraphLengthTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        cls.pages = render_all()

    def test_no_paragraph_over_the_limit(self):
        self.assertGreater(len(self.pages), 40)
        too_long = []
        for path, page_html in sorted(self.pages.items()):
            for words in paragraphs(page_html):
                count = len(words.split())
                if count > MAX_WORDS and not any(
                    path == page and words.startswith(start) for page, start in EXCEPTIONS
                ):
                    too_long.append(f"{path}: {count} words: {words[:80]}...")
        self.assertEqual(too_long, [], "split these paragraphs (D60): one idea per paragraph, lists as bullets")

    def test_every_exception_is_still_needed(self):
        for (path, start), reason in EXCEPTIONS.items():
            with self.subTest(page=path, start=start):
                self.assertTrue(reason.strip())
                matches = [words for words in paragraphs(self.pages[path]) if words.startswith(start)]
                self.assertTrue(matches, "no such paragraph any more: drop the exception")
                self.assertTrue(any(len(words.split()) > MAX_WORDS for words in matches), "short now: drop the exception")

    def test_counter_skips_popovers_and_quotes(self):
        page_html = (
            '<p>One <span class="term">two<button>?</button><span popover class="help-pop">many hidden words</span></span> '
            '<a href="x">three<span class="visually-hidden"> (opens in a new tab)</span></a></p>'
            "<blockquote><p>quoted words</p></blockquote>"
        )
        self.assertEqual(paragraphs(page_html), ["One two three"])

    def test_prose_field_renders_paragraphs_and_bullets(self):
        ctx = PageContext("terms.html")
        rendered = prose(["First paragraph.", ["Item one.", "Item two."], "Last paragraph."], self.site, ctx)
        self.assertEqual(
            rendered,
            '<p>First paragraph.</p>\n<ul class="prose-list"><li>Item one.</li><li>Item two.</li></ul>\n<p>Last paragraph.</p>',
        )
        self.assertEqual(prose("One paragraph.", self.site, ctx, css="note"), '<p class="note">One paragraph.</p>')

    def test_prose_field_keeps_trailing_refs_at_the_end(self):
        ref_id = next(iter(self.site.refs))
        ctx = PageContext("terms.html")
        rendered = prose(["First.", "Last."], self.site, ctx, refs=[ref_id])
        first, last = rendered.split("\n")
        self.assertEqual(first, "<p>First.</p>")
        self.assertIn(f'href="#ref-{ref_id}"', last)
        ctx = PageContext("terms.html")
        cited_inline = prose([f"First [[{ref_id}]].", "Last."], self.site, ctx, refs=[ref_id])
        self.assertEqual(cited_inline.count(f'href="#ref-{ref_id}"'), 1)

    def test_validator_accepts_prose_and_refuses_other_shapes(self):
        self.assertTrue(sitedata.is_prose("A paragraph."))
        self.assertTrue(sitedata.is_prose(["A lead:", ["one", "two"], "A close."]))
        self.assertFalse(sitedata.is_prose([]))
        self.assertFalse(sitedata.is_prose(["A lead:", []]))
        self.assertFalse(sitedata.is_prose(["A lead:", [3]]))
        self.assertFalse(sitedata.is_prose({"text": "no"}))


if __name__ == "__main__":
    unittest.main()
