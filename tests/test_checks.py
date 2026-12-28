"""Tests for the output checks of the built site (`pqsite.checks.run`): privacy and security rules (plan §3.4, D2)."""

from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import build
from pqsite import checks
from pqsite.render.sitemap import page_url
from tests.ci_fixtures import build_market_args

CSP_META = f'<meta http-equiv="Content-Security-Policy" content="{checks.SITE_CONTENT_SECURITY_POLICY}">'
REFERRER_META = '<meta name="referrer" content="no-referrer">'


def page_html(body: str = "<p>clean</p>", head: str | None = None) -> str:
    """A minimal page that passes every check, with `body` inside and `head` replacing the default meta tags."""
    head = f"{CSP_META}\n{REFERRER_META}" if head is None else head
    return f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">{head}<title>t</title></head>\n<body>{body}</body></html>\n'


SITEMAP_TEMPLATE = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{}</urlset>'


class OutputChecksTest(unittest.TestCase):
    """Each test writes a small site into a temporary folder and runs the checks on it."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.out_dir = Path(self._tmp.name)
        self.write("other.html", page_html('<h2 id="known">target</h2>'))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, relative: str, content: str) -> None:
        path = self.out_dir / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def messages_for(self, relative: str) -> list[str]:
        return [problem.message for problem in checks.run(self.out_dir) if problem.where == relative]

    def assert_flagged(self, body: str, expected: str, head: str | None = None) -> None:
        self.write("index.html", page_html(body, head))
        messages = self.messages_for("index.html")
        self.assertTrue(any(expected in message for message in messages), f"expected {expected!r} in {messages}")

    # --- a clean page --------------------------------------------------------------------------

    def test_clean_page_passes(self) -> None:
        body = (
            '<a href="other.html#known">internal</a> '
            '<a href="https://example.org/" rel="noopener noreferrer">external</a> '
            '<link rel="stylesheet" href="style.css">'
        )
        self.write("index.html", page_html(body))
        self.write("style.css", "body { color: black; }\n")
        self.write("sitemap.xml", SITEMAP_TEMPLATE.format("".join(
            f"<url><loc>{page_url(page)}</loc></url>" for page in ("index.html", "other.html"))))
        self.assertEqual(checks.run(self.out_dir), [])

    # --- resources loaded from another host ---------------------------------------------------

    def test_script_from_another_host(self) -> None:
        self.assert_flagged('<script src="https://cdn.example.com/x.js"></script>', "loads from another host (cdn.example.com)")

    def test_image_from_another_host(self) -> None:
        self.assert_flagged('<img src="https://img.example.com/a.png" alt="">', "loads from another host (img.example.com)")

    def test_stylesheet_from_another_host(self) -> None:
        self.assert_flagged('<link rel="stylesheet" href="https://fonts.example.com/f.css">', "loads from another host (fonts.example.com)")

    def test_iframe_from_another_host(self) -> None:
        self.assert_flagged('<iframe src="https://embed.example.com/post"></iframe>', "loads from another host (embed.example.com)")

    def test_srcset_from_another_host(self) -> None:
        self.assert_flagged('<img src="local.png" srcset="local.png 1x, https://cdn.example.com/b.png 2x" alt="">', "loads from another host (cdn.example.com)")

    def test_protocol_relative_url(self) -> None:
        self.assert_flagged('<img src="//cdn.example.com/c.png" alt="">', "loads from another host (cdn.example.com)")

    def test_form_action_to_another_host(self) -> None:
        self.assert_flagged('<form action="https://collect.example.com/submit"></form>', "loads from another host (collect.example.com)")

    # --- CSS ------------------------------------------------------------------------------------

    def test_css_url_to_another_host(self) -> None:
        self.write("index.html", page_html())
        self.write("style.css", "body { background: url(//tracker.example.com/p.gif); }\n")
        self.assertIn("CSS url() to another host, or an @import", self.messages_for("style.css"))

    def test_css_url_with_scheme_and_quotes(self) -> None:
        self.write("index.html", page_html())
        self.write("style.css", "body { background: url('https://tracker.example.com/p.gif'); }\n")
        self.assertIn("CSS url() to another host, or an @import", self.messages_for("style.css"))

    def test_css_import(self) -> None:
        self.write("index.html", page_html())
        self.write("style.css", '@import "other.css";\n')
        self.assertIn("CSS url() to another host, or an @import", self.messages_for("style.css"))

    def test_css_local_url_passes(self) -> None:
        self.write("index.html", page_html())
        self.write("style.css", "body { background: url(img/bg.png); }\n")
        self.assertEqual(self.messages_for("style.css"), [])

    # --- cookies and browser storage ---------------------------------------------------------

    def test_storage_calls_in_shipped_js(self) -> None:
        self.write("index.html", page_html())
        for call in ("document.cookie", "localStorage", "sessionStorage"):
            with self.subTest(call=call):
                self.write("app.js", f"var v = {call};\n")
                self.assertIn(f"browser storage or cookie call: {call}", self.messages_for("app.js"))

    def test_storage_call_in_a_page(self) -> None:
        self.write("index.html", page_html("<p>localStorage is never used</p>"))
        self.assertIn("browser storage or cookie call: localStorage", self.messages_for("index.html"))

    # --- inline code (CSP compatibility) ------------------------------------------------------

    def test_inline_script_style_and_handlers(self) -> None:
        cases = {
            "<script>var a = 1;</script>": "inline <script> element",
            "<style>p { color: red; }</style>": "inline <style> element",
            '<p style="color: red">x</p>': "inline style attribute on <p>",
            '<button onclick="go()">x</button>': "inline event handler onclick on <button>",
        }
        for body, expected in cases.items():
            with self.subTest(body=body):
                self.assert_flagged(body, expected)

    # --- the CSP and referrer meta tags -------------------------------------------------------

    def test_missing_csp(self) -> None:
        self.assert_flagged("<p>x</p>", "Content-Security-Policy meta tag missing", head=REFERRER_META)

    def test_weakened_csp_without_script_none(self) -> None:
        weakened = """<meta http-equiv="Content-Security-Policy" content="default-src 'self'">"""
        self.assert_flagged("<p>x</p>", "without script-src 'self'", head=f"{weakened}\n{REFERRER_META}")

    def test_weakened_csp_without_default_self(self) -> None:
        weakened = """<meta http-equiv="Content-Security-Policy" content="default-src *; script-src 'none'">"""
        self.assert_flagged("<p>x</p>", "without default-src 'self'", head=f"{weakened}\n{REFERRER_META}")

    def test_csp_weakened_by_an_added_source(self) -> None:
        cases = (
            ("default-src 'self' https://evil.example", "without default-src 'self'"),
            ("script-src 'self' 'unsafe-inline'", "without script-src 'self'"),
        )
        for weakened_part, expected in cases:
            directive = weakened_part.split()[0]
            policy = "; ".join(
                weakened_part if part.split()[0] == directive else part
                for part in checks.SITE_CONTENT_SECURITY_POLICY.split("; ")
            )
            with self.subTest(policy=policy):
                meta = f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
                self.assert_flagged("<p>x</p>", expected, head=f"{meta}\n{REFERRER_META}")

    def test_csp_with_an_extra_directive(self) -> None:
        policy = checks.SITE_CONTENT_SECURITY_POLICY + "; connect-src https://evil.example"
        meta = f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
        self.assert_flagged("<p>x</p>", "extra directive connect-src", head=f"{meta}\n{REFERRER_META}")

    def test_csp_directive_order_and_case_do_not_matter(self) -> None:
        policy = "; ".join(reversed(checks.SITE_CONTENT_SECURITY_POLICY.upper().split("; ")))
        self.assertEqual(checks.csp_problems(policy), [])

    def test_template_carries_the_site_policy(self) -> None:
        template = (Path(build.__file__).resolve().parent / "templates" / "base.html").read_text(encoding="utf-8")
        self.assertIn(f'content="{checks.SITE_CONTENT_SECURITY_POLICY}"', template)

    def test_missing_referrer_policy(self) -> None:
        self.assert_flagged("<p>x</p>", 'missing <meta name="referrer" content="no-referrer">', head=CSP_META)

    def test_weaker_referrer_policy(self) -> None:
        origin_only = '<meta name="referrer" content="origin">'
        self.assert_flagged("<p>x</p>", 'missing <meta name="referrer" content="no-referrer">', head=f"{CSP_META}\n{origin_only}")

    # --- internal links -------------------------------------------------------------------------

    def test_broken_internal_link(self) -> None:
        self.assert_flagged('<a href="nowhere.html">x</a>', "internal link target nowhere.html does not exist")

    def test_missing_fragment(self) -> None:
        self.assert_flagged('<a href="other.html#absent">x</a>', "no element with id 'absent' in other.html")

    def test_missing_fragment_on_same_page(self) -> None:
        self.assert_flagged('<a href="#absent">x</a>', "no element with id 'absent' in index.html")

    def test_root_absolute_link(self) -> None:
        self.assert_flagged('<a href="/other.html">x</a>', "root-absolute path")

    def test_link_outside_the_site(self) -> None:
        self.assert_flagged('<a href="../secret.html">x</a>', "points outside the site")

    def test_directory_link_resolves_to_its_index(self) -> None:
        self.write("learn/index.html", page_html())
        self.write("index.html", page_html('<a href="learn/">learn</a>'))
        self.assertEqual(self.messages_for("index.html"), [])

    # --- external links -------------------------------------------------------------------------

    def test_external_link_without_rel(self) -> None:
        self.assert_flagged('<a href="https://example.org/">x</a>', 'without rel="noopener noreferrer"')

    def test_external_link_with_only_noopener(self) -> None:
        self.assert_flagged('<a href="https://example.org/" rel="noopener">x</a>', 'without rel="noopener noreferrer"')

    def test_disallowed_url_scheme(self) -> None:
        self.assert_flagged('<a href="javascript:alert(1)">x</a>', "URL scheme javascript: not allowed")


class RealBuildChecksTest(unittest.TestCase):
    """The site built from the repository's own data passes every output check."""

    def test_real_build_has_no_problem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "site"
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                status = build.main(["--out", str(out_dir), *build_market_args()])
            self.assertEqual(status, 0, errors.getvalue()[-2000:])
            self.assertTrue((out_dir / "index.html").is_file())
            problems = checks.run(out_dir)
            self.assertEqual([f"{p.where}: {p.message}" for p in problems], [])


if __name__ == "__main__":
    unittest.main()
