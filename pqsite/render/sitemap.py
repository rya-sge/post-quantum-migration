"""`sitemap.xml` for search engines (D115): one <url> per HTML page the build wrote, nothing else.

The build writes it after the pages, so a page added or removed is added to or removed from the sitemap by the
same build; `checks.run` fails when the two disagree. `<lastmod>` is given only where the data holds a real date
(a category page: the newest `as_of` of the category and its rows); other pages leave it out rather than guess.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

from ..sitedata import Site

# Where GitHub Pages serves the site (the repository rya-sge/post-quantum-migration, folder docs/).
SITE_URL = "https://rya-sge.github.io/post-quantum-migration/"
SITEMAP_NAME = "sitemap.xml"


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


def sitemap_xml(site: Site, pages: list[str]) -> str:
    """The sitemap for `pages`, paths relative to the output folder, in a stable order."""
    lastmod = _category_lastmod(site)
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
