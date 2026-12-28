"""Tests for the checks the v2 site added (pq-roadmap-site-v2 §3.1, #D2, P2 seat1): the CSP keeps
`script-src 'self'` on every built page, the shipped `site.js` makes none of the forbidden calls, and every link
that opens a new tab says so in hidden text."""

from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

import build
from pqsite import checks
from tests.ci_fixtures import build_market_args
from tests.test_checks import REFERRER_META, page_html

REPO_DIR = Path(__file__).resolve().parents[1]
SHIPPED_SCRIPT = REPO_DIR / "static" / "site.js"
NEW_TAB_TEXT = "(opens in a new tab)"

# Each call §3.1 forbids in a shipped script, as a line of fixture code, with the match the check reports.
FORBIDDEN_SCRIPT_CALLS = {
    "fetch": ('fetch("https://example.org/");', "forbidden call in a shipped script: fetch"),
    "XHR": ("var r = new XMLHttpRequest();", "forbidden call in a shipped script: XMLHttpRequest"),
    "import()": ('import("./more.js");', "forbidden call in a shipped script: import("),
    "WebSocket": ('var s = new WebSocket("wss://example.org/");', "forbidden call in a shipped script: WebSocket"),
    "EventSource": ('var e = new EventSource("/events");', "forbidden call in a shipped script: EventSource"),
    "sendBeacon": ('navigator.sendBeacon("/b", "x");', "forbidden call in a shipped script: sendBeacon"),
    "indexedDB": ('indexedDB.open("db");', "forbidden call in a shipped script: indexedDB"),
    "eval": ('eval("1 + 1");', "forbidden call in a shipped script: eval"),
    "new Function": ('var f = new Function("return 1");', "forbidden call in a shipped script: new Function"),
    "innerHTML": ('document.body.innerHTML = "<p>x</p>";', "forbidden call in a shipped script: innerHTML"),
    "outerHTML": ('document.body.outerHTML = "<p>x</p>";', "forbidden call in a shipped script: outerHTML"),
    "insertAdjacentHTML": ('document.body.insertAdjacentHTML("beforeend", "<p>x</p>");',
                           "forbidden call in a shipped script: insertAdjacentHTML"),
    "document.write": ('document.write("<p>x</p>");', "forbidden call in a shipped script: document.write"),
    "cookie": ('var c = document.cookie;', "browser storage or cookie call: document.cookie"),
    "localStorage": ('localStorage.setItem("k", "v");', "browser storage or cookie call: localStorage"),
    "sessionStorage": ('sessionStorage.setItem("k", "v");', "browser storage or cookie call: sessionStorage"),
}


def built_site(out_dir: Path) -> None:
    """Build the repository's site into `out_dir`; fail loudly when the build does."""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
        status = build.main(["--out", str(out_dir), *build_market_args()])
    if status != 0:
        raise AssertionError(f"build failed: {errors.getvalue()[-2000:]}")


class _NewTabLinkParser(HTMLParser):
    """Each `<a target="_blank">` of a page, as (line, its text in a visually-hidden element)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.new_tab_links: list[tuple[int, str]] = []
        self._open_link: list[str] | None = None
        self._open_link_line = 0
        self._hidden_depth = 0  # open elements inside the link, counted from the first visually-hidden one

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {name: value or "" for name, value in attrs}
        if tag == "a" and attributes.get("target", "").lower() == "_blank":
            self._open_link, self._open_link_line, self._hidden_depth = [], self.getpos()[0], 0
            return
        if self._open_link is None:
            return
        if self._hidden_depth:
            self._hidden_depth += 1
        elif "visually-hidden" in attributes.get("class", "").split():
            self._hidden_depth = 1

    def handle_endtag(self, tag: str) -> None:
        if self._open_link is None:
            return
        if tag == "a":
            self.new_tab_links.append((self._open_link_line, "".join(self._open_link)))
            self._open_link = None
        elif self._hidden_depth:
            self._hidden_depth -= 1

    def handle_data(self, text: str) -> None:
        if self._open_link is not None and self._hidden_depth:
            self._open_link.append(text)


def new_tab_links_without_hidden_text(page_html_text: str) -> list[int]:
    """Lines of the `target="_blank"` links whose visually-hidden text does not say they open a new tab."""
    parser = _NewTabLinkParser()
    parser.feed(page_html_text)
    parser.close()
    return [line for line, hidden_text in parser.new_tab_links if NEW_TAB_TEXT not in hidden_text]


class BuiltSiteTest(unittest.TestCase):
    """The site built from the repository's own data, once for the class."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out_dir = Path(cls._tmp.name) / "site"
        built_site(cls.out_dir)
        cls.pages = {path.relative_to(cls.out_dir).as_posix(): path.read_text(encoding="utf-8")
                     for path in sorted(cls.out_dir.rglob("*.html"))}

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_every_page_has_script_src_self(self) -> None:
        self.assertTrue(self.pages)
        for relative in self.pages:
            with self.subTest(page=relative):
                parser = checks._PageParser()
                parser.feed(self.pages[relative])
                parser.close()
                directives = checks.csp_directives(parser.parsed.csp)
                self.assertEqual(directives.get("script-src"), frozenset({"'self'"}))
                self.assertEqual(checks.csp_problems(parser.parsed.csp), [])

    def test_shipped_site_js_has_no_forbidden_call(self) -> None:
        shipped = self.out_dir / "site.js"
        self.assertTrue(shipped.is_file())
        self.assertEqual(shipped.read_bytes(), SHIPPED_SCRIPT.read_bytes())
        source = shipped.read_text(encoding="utf-8")
        self.assertIsNone(checks.SCRIPT_FORBIDDEN_CALL.search(source))
        self.assertIsNone(checks.STORAGE_CALL.search(source))
        self.assertEqual(checks._check_shipped_file(shipped, self.out_dir), [])

    def test_every_new_tab_link_says_so_in_hidden_text(self) -> None:
        new_tab_links = 0
        for relative, page in self.pages.items():
            with self.subTest(page=relative):
                self.assertEqual(new_tab_links_without_hidden_text(page), [])
            new_tab_links += page.count('target="_blank"')
        self.assertGreater(new_tab_links, 0, "the built site has no target=\"_blank\" link to check")


class WeakerPolicyTest(unittest.TestCase):
    """A page whose policy loosens script-src is flagged, however it loosens it."""

    def test_weaker_script_src_is_flagged(self) -> None:
        site_policy = checks.csp_directives(checks.SITE_CONTENT_SECURITY_POLICY)
        weaker_script_sources = ("'self' 'unsafe-inline'", "'self' 'unsafe-eval'", "*", "'self' https:",
                                 "'self' https://cdn.example.com", "'self' data:")
        for sources in weaker_script_sources:
            policy = "; ".join(f"{name} {sources if name == 'script-src' else ' '.join(sorted(values))}"
                               for name, values in site_policy.items())
            with self.subTest(script_src=sources):
                self.assertTrue(any("without script-src 'self'" in problem for problem in checks.csp_problems(policy)))

    def test_policy_without_script_src_is_flagged(self) -> None:
        policy = "; ".join(part for part in checks.SITE_CONTENT_SECURITY_POLICY.split("; ") if not part.startswith("script-src"))
        self.assertIn("Content-Security-Policy without script-src 'self' (has: nothing)", checks.csp_problems(policy))

    def test_weaker_policy_on_a_written_page_is_flagged(self) -> None:
        policy = checks.SITE_CONTENT_SECURITY_POLICY.replace("script-src 'self'", "script-src 'self' 'unsafe-inline'")
        meta = f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            (out_dir / "index.html").write_text(page_html(head=f"{meta}\n{REFERRER_META}"), encoding="utf-8")
            messages = [problem.message for problem in checks.run(out_dir)]
        self.assertTrue(any("without script-src 'self'" in message for message in messages), messages)


class ForbiddenScriptCallTest(unittest.TestCase):
    """A shipped script with any one call §3.1 forbids is flagged; the shipped one with nothing added is not."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.out_dir = Path(self._tmp.name)
        (self.out_dir / "index.html").write_text(page_html(), encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def messages_for_script(self, source: str) -> list[str]:
        (self.out_dir / "site.js").write_text(source, encoding="utf-8")
        return [problem.message for problem in checks.run(self.out_dir) if problem.where == "site.js"]

    def test_shipped_script_passes(self) -> None:
        self.assertEqual(self.messages_for_script(SHIPPED_SCRIPT.read_text(encoding="utf-8")), [])

    def test_each_forbidden_call_is_flagged(self) -> None:
        shipped = SHIPPED_SCRIPT.read_text(encoding="utf-8")
        for call, (fixture_line, expected) in FORBIDDEN_SCRIPT_CALLS.items():
            with self.subTest(call=call):
                self.assertIn(expected, self.messages_for_script(f"{shipped}\n{fixture_line}\n"))


class NewTabHiddenTextTest(unittest.TestCase):
    """The new-tab scan used on the built site finds a link that lacks its hidden text."""

    def test_link_with_hidden_text_passes(self) -> None:
        link = ('<a href="https://example.org/" target="_blank" rel="noopener noreferrer">Example'
                '<span class="new-tab" aria-hidden="true">x</span><span class="visually-hidden"> (opens in a new tab)</span></a>')
        self.assertEqual(new_tab_links_without_hidden_text(page_html(link)), [])

    def test_link_without_hidden_text_is_flagged(self) -> None:
        cases = {
            "no mark": '<a href="https://example.org/" target="_blank" rel="noopener noreferrer">Example</a>',
            "visible text only": '<a href="https://example.org/" target="_blank" rel="noopener noreferrer">Example (opens in a new tab)</a>',
            "aria-hidden only": ('<a href="https://example.org/" target="_blank" rel="noopener noreferrer">Example'
                                 '<span class="new-tab" aria-hidden="true">x</span></a>'),
        }
        for case, link in cases.items():
            with self.subTest(case=case):
                self.assertEqual(len(new_tab_links_without_hidden_text(page_html(link))), 1)

    def test_link_in_same_tab_is_not_scanned(self) -> None:
        self.assertEqual(new_tab_links_without_hidden_text(page_html('<a href="other.html">same tab</a>')), [])


if __name__ == "__main__":
    unittest.main()
