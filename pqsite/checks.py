"""Checks on the built site, run by `build.py` after writing it (plan §3.4, the hard rule, pq-roadmap-site#D2).

Every page carries the CSP and referrer meta tags; internal links and their #fragments resolve; nothing is
loaded from another host (only a plain `<a href>` may point there, with rel="noopener noreferrer"); no
inline script, style or event handler; no cookie or browser-storage call in any shipped file, except the theme
choice that theme.js keeps under one localStorage key; the main script,
`site.js`, makes no network request and writes no HTML (pq-roadmap-site-v2 §3.1, #D2). Every level a chart draws is
identified by the page's legend key, so its texture names a level and not only a neighbour (log D92, D210). No page
carries a `[[`: a marker no pattern resolved is printed as its own source text rather than failing (log D237).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from posixpath import dirname, normpath
from urllib.parse import unquote, urlsplit

from .sitedata import LEGEND, Problem, error

URL_ATTRIBUTES = frozenset({"href", "src", "srcset", "action", "formaction", "poster", "data", "cite", "background", "manifest"})
TEXT_SUFFIXES = frozenset({".html", ".css", ".js", ".json", ".txt", ".svg", ".xml", ".webmanifest"})
STORAGE_CALL = re.compile(r"document\.cookie|localStorage|sessionStorage")
# The one exception (the person's choice, 2026-12-13): theme.js may read, write and delete the single localStorage key
# "pq-theme", which holds the theme picked in the menu. Any other storage call, in it or any other file, is refused.
THEME_SCRIPT = "theme.js"
THEME_STORAGE_CALL = re.compile(r'localStorage\.(?:getItem|setItem|removeItem)\("pq-theme"[,)]')
# What a shipped script must never call (pq-roadmap-site-v2 §3.1): network, indexedDB, code from strings, HTML writes;
# cookies and the other storage are refused in every shipped file by STORAGE_CALL.
SCRIPT_FORBIDDEN_CALL = re.compile(
    r"\bfetch\b|XMLHttpRequest|\bimport\s*\(|WebSocket|EventSource|sendBeacon|indexedDB|"
    r"\beval\b|new\s+Function\b|\binnerHTML\b|\bouterHTML\b|insertAdjacentHTML|document\.write"
)
# A shipped SVG (the v3.1 diagrams) is self-contained: no script, event handler, foreign HTML, external font or
# reference to another file or host; the only URLs it may name are the SVG and XLink namespace names.
SVG_NAMESPACES = frozenset({"http://www.w3.org/2000/svg", "http://www.w3.org/1999/xlink"})
SVG_URL = re.compile(r"[a-z][a-z0-9+.-]*://[^\s\"'<>)]*", re.IGNORECASE)
SVG_FORBIDDEN = re.compile(
    r"<script\b|<foreignObject\b|<iframe\b|<embed\b|<object\b|@import|@font-face|javascript:|\s(on[a-z]+)\s*=",
    re.IGNORECASE,
)
SVG_REFERENCE = re.compile(r"""\b(?:xlink:)?href\s*=\s*["']([^"']*)["']|url\(\s*['"]?([^)'"]*)""", re.IGNORECASE)
CSS_REMOTE = re.compile(r"url\(\s*['\"]?\s*(?:[a-z][a-z0-9+.-]*:)?//|@import", re.IGNORECASE)
# A chart bar and the legend's key swatch are drawn from the same tiles (render/level_textures.py), so a page that
# draws a level in a chart must also key it: the texture tells a reader nothing otherwise (log D92, D210).
CHART_SEGMENT_LEVEL = re.compile(r'<rect class="chart-seg lvl-([\w-]+)"')
KEY_SWATCH_LEVEL = re.compile(r'<svg class="level-texture"[^>]*><rect class="chart-seg lvl-([\w-]+)"')
PATTERN_FILL = re.compile(r'fill="url\(#([\w-]+)\)"')
PATTERN_ID = re.compile(r'<pattern id="([\w-]+)"')
# The single-colour bar counts rather than grading, so it names no level and the legend keys nothing for it.
# What a marker no pattern claimed leaves on a page: its own opening characters (log D237).
UNRESOLVED_MARKER = "[["
MARKER_SNIPPET = 48  # how much of it an error quotes back

UNKEYED_SEGMENTS = frozenset({"count"})
CHART_TRACK = '<svg class="chart-track"'  # a bar: the one thing on a page that needs the key
# A key the reader must open something to reach is not a key. These are the shapes the markup itself declares;
# what CSS hides is beyond a check on the built HTML, and a reader's eye is the only test for it.
SHUTTING_ATTRIBUTES = frozenset({"hidden", "popover"})
VOID_TAGS = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
                       "track", "wbr"})
# The page itself is not a key entry: its text holds every word, so a word in it says nothing about a texture.
PAGE_CONTAINERS = frozenset({"html", "body", "main"})
# The site's policy (templates/base.html); every page must carry exactly this one, directive by directive,
# so a policy weakened by an added source or directive fails (pq-roadmap-site#D2).
SITE_CONTENT_SECURITY_POLICY = (
    "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; base-uri 'none'; form-action 'none'"
)


@dataclass
class _Link:
    tag: str
    attribute: str
    url: str
    rel: str
    line: int


@dataclass
class _ParsedPage:
    ids: set[str] = field(default_factory=set)
    links: list[_Link] = field(default_factory=list)
    csp: str = ""
    referrer: str = ""
    problems: list[str] = field(default_factory=list)


class _PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parsed = _ParsedPage()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {name: value or "" for name, value in attrs}
        line = self.getpos()[0]
        self._note_meta(tag, attributes)
        self._note_inline_code(tag, attributes, line)
        if "id" in attributes:
            self.parsed.ids.add(attributes["id"])
        for name in URL_ATTRIBUTES & attributes.keys():
            for url in _urls_of(name, attributes[name]):
                self.parsed.links.append(_Link(tag, name, url, attributes.get("rel", ""), line))

    handle_startendtag = handle_starttag

    def _note_meta(self, tag: str, attributes: dict[str, str]) -> None:
        if tag != "meta":
            return
        if attributes.get("http-equiv", "").lower() == "content-security-policy":
            self.parsed.csp = attributes.get("content", "")
        if attributes.get("name", "").lower() == "referrer":
            self.parsed.referrer = attributes.get("content", "")

    def _note_inline_code(self, tag: str, attributes: dict[str, str], line: int) -> None:
        handlers = [name for name in attributes if name.startswith("on")]
        if handlers:
            self.parsed.problems.append(f"line {line}: inline event handler {', '.join(handlers)} on <{tag}>")
        if "style" in attributes:
            self.parsed.problems.append(f"line {line}: inline style attribute on <{tag}>")
        if tag == "style" or (tag == "script" and "src" not in attributes):
            self.parsed.problems.append(f"line {line}: inline <{tag}> element")


def _urls_of(attribute: str, value: str) -> list[str]:
    if attribute == "srcset":
        return [candidate.strip().split()[0] for candidate in value.split(",") if candidate.strip()]
    return [value.strip()]


def run(out_dir: Path) -> list[Problem]:
    out_dir = Path(out_dir)
    pages = {path.relative_to(out_dir).as_posix(): _parse(path) for path in sorted(out_dir.rglob("*.html"))}
    problems = []
    for relative, parsed in pages.items():
        problems += _check_page(relative, parsed, pages, out_dir)
        problems += _check_unresolved_markers(relative, (out_dir / relative).read_text(encoding="utf-8"))
    for path in sorted(out_dir.rglob("*")):
        problems += _check_shipped_file(path, out_dir)
    problems += _check_sitemap(out_dir, set(pages))
    return problems


def _check_unresolved_markers(relative: str, page_html: str) -> list[Problem]:
    """A built page carries no `[[` (log D237). Every marker form is written `[[…]]`, and the renderers replace
    only what their patterns match, leaving anything else as text: a marker no pattern claims is printed to the
    page as its own source, with a green build and a passing suite behind it. One assertion on the output covers
    every form, including ones invented after this was written, which no check on the data can do.

    The pages only: `site.js` holds a nested array literal that opens with `[[`, and the static files are written
    by hand rather than from the data, so they carry no markers to leave behind.
    """
    position = page_html.find(UNRESOLVED_MARKER)
    if position == -1:
        return []
    line = page_html.count("\n", 0, position) + 1
    spoilt = page_html[position:position + MARKER_SNIPPET].splitlines()[0]
    found = page_html.count(UNRESOLVED_MARKER)
    return [error(relative, f"line {line}: {spoilt!r} is a marker no pattern resolved, printed to the page as its "
                            f"own source text ({found} on this page); fix the marker in the data")]


def _check_sitemap(out_dir: Path, pages: set[str]) -> list[Problem]:
    """`sitemap.xml` lists every HTML page once and nothing else (D115)."""
    from .render.sitemap import SITEMAP_NAME, page_url

    sitemap = out_dir / SITEMAP_NAME
    if not sitemap.is_file():
        return [error(SITEMAP_NAME, "missing: the build writes it after the pages")]
    listed = re.findall(r"<loc>([^<]*)</loc>", sitemap.read_text(encoding="utf-8"))
    expected = {page_url(page) for page in pages}
    problems = [error(SITEMAP_NAME, f"listed twice: {url}") for url in sorted({u for u in listed if listed.count(u) > 1})]
    problems += [error(SITEMAP_NAME, f"page missing from the sitemap: {url}") for url in sorted(expected - set(listed))]
    problems += [error(SITEMAP_NAME, f"lists a page that was not built: {url}") for url in sorted(set(listed) - expected)]
    return problems


def _parse(path: Path) -> _ParsedPage:
    parser = _PageParser()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    return parser.parsed


def _check_page(relative: str, parsed: _ParsedPage, pages: dict[str, _ParsedPage], out_dir: Path) -> list[Problem]:
    problems = [error(relative, message) for message in parsed.problems]
    problems += [error(relative, message) for message in csp_problems(parsed.csp)]
    if parsed.referrer != "no-referrer":
        problems.append(error(relative, 'missing <meta name="referrer" content="no-referrer">'))
    for link in parsed.links:
        message = _link_problem(link, relative, pages, out_dir)
        if message:
            problems.append(error(relative, f"line {link.line}: <{link.tag} {link.attribute}=\"{link.url}\">: {message}"))
    return problems


def csp_directives(policy: str) -> dict[str, frozenset[str]]:
    """A CSP string as {directive: its sources}, names and sources lower-cased, order ignored."""
    directives = {}
    for part in policy.split(";"):
        words = part.lower().split()
        if words:
            directives[words[0]] = frozenset(words[1:])
    return directives


def csp_problems(policy: str) -> list[str]:
    """How a page's policy differs from the site's: a missing, changed or added directive is a problem."""
    if not policy.strip():
        return ["Content-Security-Policy meta tag missing"]
    expected, found = csp_directives(SITE_CONTENT_SECURITY_POLICY), csp_directives(policy)
    problems = []
    for name, sources in expected.items():
        if found.get(name) != sources:
            has = f"{name} {' '.join(sorted(found[name]))}" if name in found else "nothing"
            problems.append(f"Content-Security-Policy without {name} {' '.join(sorted(sources))} (has: {has})")
    problems += [f"Content-Security-Policy has an extra directive {name}" for name in found if name not in expected]
    return problems


def _link_problem(link: _Link, relative: str, pages: dict[str, _ParsedPage], out_dir: Path) -> str:
    parts = urlsplit(link.url)
    scheme = parts.scheme.lower()
    if scheme in ("http", "https") or link.url.startswith("//"):
        return "" if _is_own_canonical(link) else _remote_link_problem(link, parts.netloc)
    if scheme == "data":
        return "" if link.tag in ("img", "link") else "data: URL outside an image or icon"
    if scheme == "mailto":
        return "" if link.tag == "a" else "mailto: outside a link"
    if scheme:
        return f"URL scheme {scheme}: not allowed"
    return _internal_link_problem(parts.path, parts.fragment, relative, pages, out_dir)


def _is_own_canonical(link: _Link) -> bool:
    """`<link rel="canonical">` states the page's own public address (pq-plan73#D29): the browser loads nothing from
    it, so it is not a request to another host. It must be this site's own address; a canonical naming anywhere else
    would hand the pages to that site, and stays an error.

    `render/sitemap.py` is imported when called, as in `_check_sitemap`, so this module stays usable on its own."""
    from .render.sitemap import SITE_URL

    return link.tag == "link" and "canonical" in link.rel.lower().split() and link.url.startswith(SITE_URL)


def _remote_link_problem(link: _Link, host: str) -> str:
    if link.tag != "a" or link.attribute != "href":
        return f"loads from another host ({host})"
    rel = set(link.rel.lower().split())
    return "" if {"noopener", "noreferrer"} <= rel else 'link to another host without rel="noopener noreferrer"'


def _internal_link_problem(path: str, fragment: str, relative: str, pages: dict[str, _ParsedPage], out_dir: Path) -> str:
    if path.startswith("/"):
        return "root-absolute path; the site may be served under a sub-path, use a relative link"
    target = relative if not path else normpath(f"{dirname(relative)}/{unquote(path)}".lstrip("/"))
    if target.startswith(".."):
        return "points outside the site"
    if path.endswith("/") or (out_dir / target).is_dir():
        target = f"{target.rstrip('/')}/index.html"
    if not (out_dir / target).is_file():
        return f"internal link target {target} does not exist"
    if fragment and target in pages and unquote(fragment) not in pages[target].ids:
        return f"no element with id {fragment!r} in {target}"
    return ""


def _check_shipped_file(path: Path, out_dir: Path) -> list[Problem]:
    if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
        return []
    relative = path.relative_to(out_dir).as_posix()
    content = path.read_text(encoding="utf-8", errors="replace")
    scanned = THEME_STORAGE_CALL.sub("", content) if relative == THEME_SCRIPT else content
    problems = [error(relative, f"browser storage or cookie call: {match}") for match in sorted(set(STORAGE_CALL.findall(scanned)))]
    if path.suffix.lower() == ".css" and CSS_REMOTE.search(content):
        problems.append(error(relative, "CSS url() to another host, or an @import"))
    if path.suffix.lower() == ".svg":
        problems += [error(relative, message) for message in svg_problems(content)]
    if path.suffix.lower() == ".html":
        problems += [error(relative, message) for message in chart_texture_problems(content)]
    if path.suffix.lower() == ".js":
        problems += [error(relative, f"forbidden call in a shipped script: {match.group(0)}") for match in SCRIPT_FORBIDDEN_CALL.finditer(content)]
    return problems


def chart_texture_problems(page_html: str) -> list[str]:
    """Why a reader cannot read this page's chart textures: a level drawn with no entry in the legend's key, or a
    patterned fill whose tile is missing (log D92, D210).

    A texture that identifies no level separates the segments of a bar without naming any of them, which is what
    D92 asked the patterns to do. The levels drawn and the levels keyed are read from the same markup, so a chart
    added to a page with no legend, or a level added to the data and not to the legend, is reported here.

    The reader this protects reaches the page with a mouse, so a key is no key when it is behind something they
    must open first; the message says what to change, since the person who trips it wrote a level in the data and
    has no reason to know where the tiles live."""
    places = _read_key_swatches(page_html)
    unkeyed = sorted(set(CHART_SEGMENT_LEVEL.findall(page_html)) - places.named - UNKEYED_SEGMENTS)
    problems = []
    for level in unkeyed:
        if level in places.swatched:
            problems.append(f'the key for "{level}" shows a texture with no word beside it: a texture names a level '
                            "only next to the level's word, so the swatch and the word stay in one element "
                            "(log D92, D210)")
        else:
            problems.append(f'chart draws the level "{level}", which this page\'s legend does not key: add "{level}" '
                            f'to the legend and its tile to render/level_textures.py, or keep "{level}" out of the '
                            "data this chart counts (log D92, D210)")
    tiles = set(PATTERN_ID.findall(page_html))
    problems += [f'fill="url(#{wanted})" with no <pattern id="{wanted}"> on the page'
                 for wanted in sorted(set(PATTERN_FILL.findall(page_html)) - tiles)]
    if places.shut_away and CHART_TRACK in page_html:
        problems.append("the legend key is behind a disclosure or a popover the reader must open first, while the "
                        f"page draws bars in the open: {', '.join(sorted(places.shut_away))} (log D210)")
    return problems


def shut_away_key_levels(page_html: str) -> list[str]:
    """The levels whose key swatch sits inside a closed `<details>`, a popover or a hidden element.

    A markup check cannot see what CSS hides, so this covers what the HTML itself says: it is the one shape that
    would pass the key check above while leaving a reader with textures and nothing to read them by. The site's own
    way of writing a control the script switches on is that `hidden` attribute (`render/category.py`'s filter bar),
    so a key moved into one of those controls is caught here."""
    return sorted(_read_key_swatches(page_html).shut_away)


def key_swatch_levels(page_html: str) -> set[str]:
    """The levels this page really keys: a texture with the level's own word beside it, in the same element."""
    return _read_key_swatches(page_html).named


def _read_key_swatches(page_html: str) -> _KeySwatches:
    places = _KeySwatches()
    places.feed(page_html)
    places.close()
    return places


@dataclass
class _OpenElement:
    tag: str
    shuts_away: bool  # a closed <details>, a popover, or `hidden`: the reader must act before seeing inside
    is_swatch: bool
    words: list[str] = field(default_factory=list)  # the text of this element and everything inside it
    levels: set[str] = field(default_factory=set)  # the levels whose swatch sits directly in this element


class _KeySwatches(HTMLParser):
    """Where each key swatch sits and what stands beside it.

    A swatch counts as a key only when the level's own word is in the element that holds it: a texture alone names
    nothing, which is the whole of log D92. The word must be beside the texture and not merely somewhere on the
    page, so an icon-only control - a filter chip, say - is not mistaken for the key."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._open: list[_OpenElement] = []
        self.swatched: set[str] = set()  # every level drawn as a swatch, worded or not
        self.named: set[str] = set()  # the levels whose swatch has the level's word beside it
        self.shut_away: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {name: value or "" for name, value in attrs}
        self._note_swatch_rect(tag, attributes)
        if tag not in VOID_TAGS:
            shuts_away = (tag == "details" and "open" not in attributes) or bool(
                SHUTTING_ATTRIBUTES & set(attributes))
            self._open.append(_OpenElement(tag, shuts_away, "level-texture" in attributes.get("class", "").split()))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._note_swatch_rect(tag, {name: value or "" for name, value in attrs})

    def handle_data(self, data: str) -> None:
        if self._open:
            self._open[-1].words.append(data)

    def handle_endtag(self, tag: str) -> None:
        for position in range(len(self._open) - 1, -1, -1):
            if self._open[position].tag == tag:
                for closing in self._open[position:]:
                    self._close(closing, position)
                del self._open[position:]
                return

    def close(self) -> None:
        super().close()
        for position in range(len(self._open) - 1, -1, -1):  # an unclosed element still carries what it holds
            self._close(self._open[position], position)
        self._open.clear()

    def _close(self, closing: _OpenElement, position: int) -> None:
        text = "".join(closing.words)
        self.named.update(level for level in closing.levels if LEGEND[level].word in text)
        if position:
            self._open[position - 1].words.append(text)

    def _note_swatch_rect(self, tag: str, attributes: dict[str, str]) -> None:
        """A rect inside a key swatch names its level in a `lvl-` class; the element below the swatch holds it."""
        if tag != "rect" or not any(element.is_swatch for element in self._open):
            return
        levels = {name.removeprefix("lvl-") for name in attributes.get("class", "").split()
                  if name.startswith("lvl-") and name.removeprefix("lvl-") in LEGEND}
        self.swatched.update(levels)
        if any(element.shuts_away for element in self._open):
            self.shut_away.update(levels)
        holding = [element for element in self._open if not element.is_swatch]
        # A key entry is an element of its own, never the page: `<body>`'s text holds every word on it, which
        # would make the word beside the texture mean nothing.
        if holding and holding[-1].tag not in PAGE_CONTAINERS:
            holding[-1].levels.update(levels)


def svg_problems(content: str) -> list[str]:
    """Why an SVG is not self-contained: a script, an event handler, foreign HTML, an external font, a reference to
    anything but a fragment of itself, or a URL other than the SVG and XLink namespace names."""
    problems = [f"forbidden in a shipped SVG: {match.group(0).strip()}" for match in SVG_FORBIDDEN.finditer(content)]
    for match in SVG_REFERENCE.finditer(content):
        target = (match.group(1) or match.group(2) or "").strip()
        if target and not target.startswith("#"):
            problems.append(f"SVG reference to another file or host: {target}")
    problems += [f"URL in a shipped SVG: {url}" for url in sorted(set(SVG_URL.findall(content)) - SVG_NAMESPACES)]
    return problems
