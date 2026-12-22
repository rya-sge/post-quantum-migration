"""`sitemap.xml` for search engines (D115): one <url> per HTML page the build wrote, nothing else.

The build writes it after the pages, so a page added or removed is added to or removed from the sitemap by the
same build; `checks.run` fails when the two disagree. `<lastmod>` is given only where the data holds a real date
(a category page: the newest `as_of` of the category and its rows; the Node upgrades page: its newest entry's date,
pq-plan73#D12; the Bitcoin exposed-keys page: the day its figures were read from the chain, D258; the Changelog page:
the date of its newest release, D325); other pages leave it out rather than guess.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

from ..sitedata import Site
from .bitcoin_exposure import PAGE_PATH as BITCOIN_EXPOSURE_PAGE, as_of as bitcoin_exposure_as_of
from .changelog import PAGE_PATH as CHANGELOG_PAGE, newest_release_date
from .node_upgrades import PAGE_PATH as NODE_UPGRADES_PAGE, newest_entry_date

# Where GitHub Pages serves the site (the repository rya-sge/post-quantum-migration, folder docs/).
SITE_URL = "https://rya-sge.github.io/post-quantum-migration/"
SITEMAP_NAME = "sitemap.xml"
ROBOTS_NAME = "robots.txt"


def page_url(relative: str) -> str:
    """The public URL of a built page; `index.html` (top level or in a folder) is served as its folder."""
    if relative == "index.html":
        return SITE_URL
    if relative.endswith("/index.html"):
        return SITE_URL + relative[: -len("index.html")]
    return SITE_URL + relative


def _category_lastmod(site: Site) -> dict[str, str]:
    dates = {}
    for category_id, category in site.categories.items():
        found = [category.get("as_of", "")] + [entry.get("as_of", "") for entry in category.get("entries", [])]
        found = [date for date in found if isinstance(date, str) and len(date) == 10]
        if found:
            dates[f"{category_id}.html"] = max(found)
    return dates


def _node_upgrades_lastmod(site: Site) -> dict[str, str]:
    """The Node upgrades page's `<lastmod>`: its newest entry's date, and nothing while the data is empty
    (pq-plan73#D115 and the repository's CLAUDE.md: the date comes from the data, never from the build day)."""
    newest = newest_entry_date(site)
    return {NODE_UPGRADES_PAGE: newest} if newest else {}


def _bitcoin_exposure_lastmod(site: Site) -> dict[str, str]:
    """The Bitcoin exposed-keys page's `<lastmod>`: the day its figures were read from the chain (D258), and
    nothing while the data is absent. As everywhere, the date comes from the data and never from the build day."""
    when = bitcoin_exposure_as_of(site)
    return {BITCOIN_EXPOSURE_PAGE: when} if when else {}


def _changelog_lastmod(site: Site) -> dict[str, str]:
    """The changelog page's `<lastmod>`: the date of its newest numbered release (D325), and nothing before the
    first one. Entries not yet in a version carry no date, so they cannot move it: as everywhere, the date comes
    from the content and never from the build day."""
    newest = newest_release_date()
    return {CHANGELOG_PAGE: newest} if newest else {}


def robots_txt() -> str:
    """`robots.txt`: nothing on this site is closed to a crawler, and the sitemap is where to start (pq-plan73#D16).

    Written by the build, from `SITE_URL` like every other address, so a move of the site moves this line too."""
    return f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}{SITEMAP_NAME}\n"


def sitemap_xml(site: Site, pages: list[str]) -> str:
    """The sitemap for `pages`, paths relative to the output folder, in a stable order."""
    lastmod = (
        _category_lastmod(site) | _node_upgrades_lastmod(site) | _bitcoin_exposure_lastmod(site)
        | _changelog_lastmod(site)
    )
    entries = []
    for relative in sorted(page for page in pages if page.endswith(".html")):
        url = f"  <url>\n    <loc>{escape(page_url(relative))}</loc>\n"
        if relative in lastmod:
            url += f"    <lastmod>{lastmod[relative]}</lastmod>\n"
        entries.append(url + "  </url>\n")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(entries) + "</urlset>\n"
    )
