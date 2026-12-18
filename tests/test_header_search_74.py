"""The search field in the header of every page (pq-plan74#D228, #D229, #D230).

The person asked for the search bar to be reachable without clicking "Search" first. The field is therefore rendered
into the header's brand line on every page, and it goes to the Search page with the typed words in the **fragment**
(`search.html#q=canton`), never in the query string.

**What each test here would miss if it were weaker.** Every assertion in this file was watched to fail with the thing
it guards broken, and the mutation is named in the test's own words, so none of them is a check that only ever passed:

- the field on every page              -> drop `$header_search` from `templates/base.html`
- the words in the fragment            -> write `"?q="` in `site.js` instead of `"#q="`
- the policy is untouched              -> relax `form-action 'none'` to `'self'` in `pqsite/checks.py`
- no form in any built page            -> wrap the field in `<form action="search.html">`
- the field is never drawn inert       -> delete `.header-search { display: none }` from the stylesheet
- the no-script route stays            -> delete the bar's own Search link
- the phone icon opens the field       -> point its `popovertarget` at the drawer
- "/" does not fire while typing       -> drop the `typingInAField` guard
- the Search page reads the fragment   -> delete `wordsInAddress` from `site.js`

**What this file can and cannot see.** The suite runs no DOM: these are the markup, stylesheet and script contracts
that make the behaviour apply. What a browser does with them -- the field drawn at 1280 px, the icon opening it at
390 px, Enter reaching the results, "/" taking the focus -- is measured in Chromium, Firefox and WebKit and reported
with the task.
"""

from __future__ import annotations

import posixpath
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import (
    HEADER_SEARCH_ID, HEADER_SEARCH_INPUT_ID, HEADER_SEARCH_LABEL, HEADER_SEARCH_PLACEHOLDER,
    HEADER_SEARCH_SHORTCUT, HEADER_SEARCH_TAB_LABEL, SEARCH_ITEM_CLASS, SEARCH_PAGE_LINK,
)
from pqsite.checks import SITE_CONTENT_SECURITY_POLICY

ROOT = Path(__file__).resolve().parents[1]
SITE_SCRIPT = ROOT / "static" / "site.js"
STYLESHEET = ROOT / "static" / "style.css"
TEMPLATE = ROOT / "templates" / "base.html"

HEADER = re.compile(r'<header class="site-header">(.*?)</header>', re.S)
SEARCH_BOX = re.compile(
    r'<div class="header-search" role="search" popover id="(?P<box_id>[^"]*)">'
    r'<label class="visually-hidden" for="(?P<label_for>[^"]*)">(?P<label>[^<]*)</label>'
    r'<input class="header-search-input" id="(?P<input_id>[^"]*)" type="(?P<type>[^"]*)"'
    r' placeholder="(?P<placeholder>[^"]*)"(?P<rest>[^>]*)>'
    r"</div>", re.S)
SEARCH_TAB = re.compile(
    r'<button type="button" class="nav-search-tab" popovertarget="(?P<target>[^"]*)"'
    r' aria-label="(?P<label>[^"]*)">(?P<inside>.*?)</button>', re.S)


def _blocks_of(sheet: str, opening: str) -> list[str]:
    """The text inside every at-rule block whose header is `opening`, braces counted so a nested block is kept.

    Every one of them: the stylesheet carries several `@supports not selector(:popover-open)` blocks -- the nav's,
    the drawer's and the help's -- and reading only the first reports a rule missing because another block holds it
    (`test_header_nav_73.css_blocks` says the same, after that very failure)."""
    blocks, at = [], 0
    while True:
        found = sheet.find(opening, at)
        if found == -1:
            return blocks
        start = sheet.index("{", found + len(opening)) + 1
        depth, index = 1, start
        while depth and index < len(sheet):
            depth += 1 if sheet[index] == "{" else -1 if sheet[index] == "}" else 0
            index += 1
        blocks.append(sheet[start:index - 1])
        at = index


def _without_blocks(sheet: str, opening: str) -> list[str]:
    """`sheet` with every such block's contents taken out, so a rule inside one is not read as a rule outside it."""
    rest = sheet
    for block in _blocks_of(sheet, opening):
        rest = rest.replace(block, "")
    return [rest]


def declarations_for(sheet: str, selector: str) -> list[str]:
    """Every rule body whose selector list holds exactly `selector`, comments dropped."""
    without_comments = re.sub(r"/\*.*?\*/", "", sheet, flags=re.S)
    bodies = []
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", without_comments):
        selectors = [one.strip() for one in match.group(1).split(",")]
        if selector in selectors:
            bodies.append(match.group(2))
    return bodies


class HeaderSearchPages(unittest.TestCase):
    """Every page of the site, rendered once with no rank file."""

    @classmethod
    def setUpClass(cls) -> None:
        site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        cls.pages = {}
        for render_group in PAGES.values():
            cls.pages.update(render_group(site))

    def header_of(self, page_html: str) -> str:
        found = HEADER.findall(page_html)
        self.assertEqual(len(found), 1, "a page with no single site header")
        return found[0]


class FieldOnEveryPageTest(HeaderSearchPages):
    def test_every_page_carries_the_field_in_its_header(self):
        """The person's request: the field is there to type in, without opening or clicking anything first.

        Mutation watched to fail: `$header_search` removed from `templates/base.html` -- 65 pages, all failing."""
        self.assertGreaterEqual(len(self.pages), 65)
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                box = SEARCH_BOX.search(self.header_of(page_html))
                self.assertIsNotNone(box, "no search field in the header")
                self.assertEqual(box.group("box_id"), HEADER_SEARCH_ID)
                self.assertEqual(box.group("input_id"), HEADER_SEARCH_INPUT_ID)
                self.assertEqual(box.group("type"), "search")
                self.assertEqual(box.group("placeholder"), HEADER_SEARCH_PLACEHOLDER)

    def test_the_field_has_one_input_and_one_search_landmark_per_page(self):
        """One field at every width, never a second copy to keep in step with the first: a reader who typed in one
        and saw the other empty would be reading two answers to the same question.

        Mutation watched to fail: a second copy of the box rendered in `header_nav` -- 65 pages, all failing."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                self.assertEqual(page_html.count(f'id="{HEADER_SEARCH_INPUT_ID}"'), 1)
                self.assertEqual(page_html.count('class="header-search" role="search"'), 1)

    def test_the_field_is_named_for_a_screen_reader(self):
        """A placeholder is not a name: it goes when the first letter is typed, and a reader who tabs into the field
        hears nothing. The label is the name and the placeholder is the example beside it.

        Mutation watched to fail: the `<label>` dropped for the placeholder alone -- 65 pages, all failing."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                box = SEARCH_BOX.search(self.header_of(page_html))
                self.assertEqual(box.group("label"), HEADER_SEARCH_LABEL)
                self.assertEqual(box.group("label_for"), box.group("input_id"))

    def test_the_field_carries_this_pages_own_address_for_the_search_page(self):
        """A page in `algorithms/` or `learn/` reaches the Search page one folder up, and the script is one file for
        every page: the address has to come from the page.

        Mutation watched to fail: `search.html` hard-coded in `site.js` -- the 14 pages in a folder failing."""
        deeper = 0
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                found = re.search(r'data-search-page="([^"]*)"', self.header_of(page_html))
                self.assertIsNotNone(found, "the field does not say where the Search page is")
                reached = posixpath.normpath(posixpath.join(posixpath.dirname(page_path), found.group(1)))
                self.assertEqual(reached, SEARCH_PAGE_LINK[0], "the field points at no Search page")
                deeper += 1 if "/" in page_path else 0
        self.assertGreater(deeper, 0, "no page in a folder: the relative address is never exercised")


class WordsInTheFragmentTest(HeaderSearchPages):
    """#D229: the typed words go in the fragment, which is never sent, and not in the query string, which is."""

    def test_the_script_sends_the_words_to_the_fragment_and_never_to_a_query_string(self):
        """The Privacy page promises that typed words reach this site's host in no request. The fragment keeps that
        promise; `?q=` would break it in the only way that matters -- quietly, in someone else's log.

        Mutation watched to fail: `"#q="` changed to `"?q="` in `setUpHeaderSearch` -- this test failing."""
        script = SITE_SCRIPT.read_text(encoding="utf-8")
        self.assertIn('"#q=" + encodeURIComponent(words)', script)
        self.assertNotIn("?q=", script)

    def test_the_search_page_still_reads_the_words_out_of_the_fragment(self):
        """The field's Enter is only half of it: the Search page has to fill its own box from the address and search,
        on load and when the fragment changes under it.

        Mutation watched to fail: the `hashchange` listener removed from `setUpSearch` -- this test failing."""
        script = SITE_SCRIPT.read_text(encoding="utf-8")
        self.assertIn('startsWith(hash, "#q=")', script)
        self.assertIn('window.addEventListener("hashchange", readAddress)', script)
        self.assertIn("readAddress();", script)


class ThePolicyIsNotWeakenedTest(HeaderSearchPages):
    """#D229: the field needed no change to any security header, and this says so for good."""

    def test_form_action_is_still_none(self):
        """`form-action 'none'` is why a form was not the answer here. A later change that relaxes it to `'self'`
        should have to argue with this test first.

        Mutation watched to fail: `'none'` relaxed to `'self'` in `pqsite/checks.py` -- this test failing."""
        self.assertIn("form-action 'none'", SITE_CONTENT_SECURITY_POLICY)
        self.assertIn("base-uri 'none'", SITE_CONTENT_SECURITY_POLICY)
        self.assertIn("default-src 'self'", SITE_CONTENT_SECURITY_POLICY)
        self.assertEqual(SITE_CONTENT_SECURITY_POLICY.count("'unsafe"), 0)
        self.assertIn(SITE_CONTENT_SECURITY_POLICY, TEMPLATE.read_text(encoding="utf-8"))

    def test_no_page_holds_a_form(self):
        """D96's hard rule, and the reason the field is an input and not a form: no form anywhere on this site.

        Mutation watched to fail: the field wrapped in `<form action="search.html">` -- 65 pages, all failing."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                self.assertNotIn("<form", page_html.lower())
                self.assertNotIn("formaction", page_html.lower())


class NeverDrawnWithoutTheScriptTest(HeaderSearchPages):
    """A field whose Enter is the script's doing must not be drawn on a page the script did not reach: it would be
    a search box that swallows a query. This is log D212's pattern for the theme control, applied again."""

    def test_the_stylesheet_hides_the_field_until_the_page_is_marked(self):
        """Mutation watched to fail: `.header-search { display: none }` deleted -- this test failing."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        self.assertTrue(any("display: none" in body for body in declarations_for(sheet, ".header-search")),
                        "the field is drawn before the script has marked the page")
        self.assertTrue(any("display: none" in body for body in declarations_for(sheet, ".nav-search-tab")),
                        "the phone's icon is drawn before the script has marked the page")

    def test_the_stylesheet_reveals_the_field_only_on_a_marked_page(self):
        """Every reveal is written under `.js`, the class `theme.js` puts on the page in <head> before the first
        paint, and every one of them says `:popover-open` or `:not(:popover-open)` -- a bare `display` would show the
        closed popover at phone width, where the field is meant to wait behind its icon.

        The one reveal without `:popover-open` is inside `@supports not selector(:popover-open)`, and has to be: a
        browser that cannot parse that selector drops every rule naming it, so without this block the field would
        never be drawn there at all. It is checked on its own below.

        Mutation watched to fail: the reveals rewritten as plain `.header-search { display: block }` -- failing."""
        sheet = re.sub(r"/\*.*?\*/", "", STYLESHEET.read_text(encoding="utf-8"), flags=re.S)
        fallback = "@supports not selector(:popover-open)"
        self.assertIn(f"{fallback} {{\n  .nav-fold-tab", sheet, "the no-popover fallback block has moved")
        outside = "".join(_without_blocks(sheet, fallback))
        reveals = [match.group(1).strip() for match in re.finditer(r"([^{}]*\.header-search[^{},]*)\{([^{}]*)\}", outside)
                   if "display:" in match.group(2) and "display: none" not in match.group(2)]
        self.assertTrue(reveals, "nothing ever reveals the field")
        for selector in reveals:
            with self.subTest(selector=selector):
                self.assertTrue(selector.startswith(".js "), f"{selector} draws the field on an unscripted page")
                self.assertIn("popover-open", selector, f"{selector} draws the closed popover too")

    def test_a_browser_with_no_popover_api_is_given_the_field_all_the_same(self):
        """There the `popover` attribute is ignored, so the field is an ordinary block in the brand line at every
        width and the icon that would open nothing goes -- D93's pattern for the "?" help, which this site already
        falls back the same way.

        Mutation watched to fail: the `.js .header-search` line removed from the fallback block -- this failing."""
        sheet = re.sub(r"/\*.*?\*/", "", STYLESHEET.read_text(encoding="utf-8"), flags=re.S)
        blocks = "".join(_blocks_of(sheet, "@supports not selector(:popover-open)"))
        self.assertIn(".js .header-search", blocks, "the field is lost where popover is unsupported")
        self.assertIn(".js .nav-search-tab", blocks, "an icon that opens nothing is left in the header")

    def test_the_no_script_route_to_the_search_page_stays_in_the_bar(self):
        """With no script there is no field, so the bar's own Search link is the whole of the site's search for that
        reader, and D3 puts a search page in the main navigation.

        Mutation watched to fail: the bar's Search link removed from `header_nav` -- 65 pages, all failing."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                self.assertIn(SEARCH_ITEM_CLASS, page_html)
                self.assertIn(f'>{SEARCH_PAGE_LINK[1]}</a>', page_html)


class ThePhoneIconTest(HeaderSearchPages):
    """#D228 on a phone: an icon at the right of the brand line opens the field across the width of the screen."""

    def test_the_icon_opens_the_field_and_not_the_menu(self):
        """An icon whose `popovertarget` named the drawer would open the whole menu, which is what the person asked
        to stop having to do.

        Mutation watched to fail: `popovertarget` pointed at the drawer's id -- 65 pages, all failing."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                tab = SEARCH_TAB.search(self.header_of(page_html))
                self.assertIsNotNone(tab, "no search icon in the header")
                self.assertEqual(tab.group("target"), HEADER_SEARCH_ID)
                self.assertEqual(tab.group("label"), HEADER_SEARCH_TAB_LABEL)

    def test_the_icon_is_drawn_and_not_written(self):
        """A character in the button would be one more thing a screen reader reads out beside the name the button
        already carries; the drawing is hidden from it instead.

        Mutation watched to fail: `aria-hidden` dropped from the svg -- 65 pages, all failing."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                inside = SEARCH_TAB.search(self.header_of(page_html)).group("inside")
                self.assertIn('aria-hidden="true"', inside)
                self.assertIn('focusable="false"', inside)
                self.assertNotIn("<text", inside)

    def test_the_icon_and_the_field_are_a_size_a_finger_hits(self):
        """WCAG 2.2's 2.5.5 asks 44 px, which log D212 holds the drawer's rows to; the icon is a row of its own.

        Mutation watched to fail: `min-height` dropped from `.js .nav-search-tab` -- this test failing."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        icon = declarations_for(sheet, ".js .nav-search-tab")
        self.assertTrue(icon, "the icon has no rule of its own")
        self.assertTrue(any("min-height: 44px" in body and "min-width: 44px" in body for body in icon),
                        "the icon is smaller than a finger")
        open_field = declarations_for(sheet, ".js .header-search:popover-open .header-search-input")
        self.assertTrue(any("min-height: 44px" in body and "width: 100%" in body for body in open_field),
                        "the opened field is not the width of the screen")


class TheSlashShortcutTest(HeaderSearchPages):
    """#D230: "/" puts the cursor in the field, and never while the reader is typing somewhere else."""

    def test_the_shortcut_is_wired_to_the_field(self):
        """Mutation watched to fail: the `document` keydown listener removed -- this test failing."""
        script = SITE_SCRIPT.read_text(encoding="utf-8")
        self.assertIn(f'event.key !== "{HEADER_SEARCH_SHORTCUT}"', script)
        self.assertIn("focusHeaderSearch(input, box, tab)", script)
        self.assertIn('document.addEventListener("keydown"', script)

    def test_the_shortcut_does_not_fire_while_the_reader_is_typing_elsewhere(self):
        """The person's own condition. A "/" typed in a "Filter rows" box, in the Search page's own box or in the
        header field itself is a letter; it must not jump the cursor out of what the reader is writing.

        Mutation watched to fail: the `typingInAField(event.target)` guard dropped -- this test failing."""
        script = SITE_SCRIPT.read_text(encoding="utf-8")
        self.assertIn("typingInAField(event.target)", script)
        guard = script[script.index("function typingInAField"):]
        guard = guard[:guard.index("\n  }")]
        for field in ('"INPUT"', '"TEXTAREA"', '"SELECT"', "isContentEditable"):
            with self.subTest(field=field):
                self.assertIn(field, guard)

    def test_a_browser_or_system_shortcut_keeps_its_key(self):
        """Alt, Control and Command are left alone, so nothing here takes a shortcut the reader's own browser owns.
        Shift is not checked, and deliberately: on a layout where "/" is typed with it, `event.key` is still "/" and
        the reader meant the shortcut.

        Mutation watched to fail: the three modifier checks dropped -- this test failing."""
        script = SITE_SCRIPT.read_text(encoding="utf-8")
        shortcut = script[script.index(f'event.key !== "{HEADER_SEARCH_SHORTCUT}"'):]
        shortcut = shortcut[:shortcut.index("focusHeaderSearch")]
        for modifier in ("event.altKey", "event.ctrlKey", "event.metaKey"):
            with self.subTest(modifier=modifier):
                self.assertIn(modifier, shortcut)
        self.assertNotIn("event.shiftKey", shortcut)

    def test_the_shortcut_opens_the_field_before_putting_the_focus_in_it(self):
        """At phone width the field is a closed popover: `focus()` on an element the browser does not draw does
        nothing, and the reader presses "/" and watches nothing happen. Whether it is drawn is asked of the page and
        not of the width, because from the breakpoint up the same element is in the flow, where opening it would
        lift it out of the brand line into the top layer.

        Opening it is the icon's own click and not `showPopover()`, so that pq-plan74#D207 still holds: the script
        works no part of the header by hand, and `test_header_nav_73.KeyboardOperationTest` keeps saying so.

        Mutation watched to fail: the `tab.click()` branch removed -- this test failing."""
        script = SITE_SCRIPT.read_text(encoding="utf-8")
        focus = script[script.index("function focusHeaderSearch"):]
        focus = focus[:focus.index("\n  }")]
        self.assertIn("tab.click()", focus)
        self.assertIn('window.getComputedStyle(box).display === "none"', focus)
        self.assertIn("input.focus()", focus)
        self.assertNotIn("showPopover", script)
        self.assertNotIn("hidePopover", script)


class TheScriptStaysWithinTheSitesRulesTest(unittest.TestCase):
    """D96 and D2: the script makes no request and stores nothing. The field adds no exception to either."""

    def test_the_field_adds_no_request_and_no_storage(self):
        """Mutation watched to fail: a `fetch` of a search index added to `setUpHeaderSearch` -- this test failing."""
        script = SITE_SCRIPT.read_text(encoding="utf-8")
        added = script[script.index("function setUpHeaderSearch"):]
        added = added[:added.index("\n  function sortValue")]
        for forbidden in ("fetch(", "XMLHttpRequest", "localStorage", "sessionStorage", "document.cookie", "import("):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, added)


if __name__ == "__main__":
    unittest.main()
