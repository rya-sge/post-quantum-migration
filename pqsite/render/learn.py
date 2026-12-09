"""The Learn section: `learn/index.html` and one page per lesson. Phase 1 stub."""

from __future__ import annotations

from ..sitedata import Site
from .base import PageContext, coming_soon, esc, page


def render(site: Site) -> dict[str, str]:
    pages = {}
    index_ctx = PageContext("learn/index.html")
    links = "".join(
        f'<li><a href="{index_ctx.link(f"learn/{lesson["slug"]}.html")}">{esc(lesson["title"])}</a></li>'
        for lesson in site.lessons
    )
    pages[index_ctx.path] = page("Learn", (f"<ol>{links}</ol>\n" if links else "") + coming_soon("The Learn section"), site, index_ctx)
    for lesson in site.lessons:
        ctx = PageContext(f"learn/{lesson['slug']}.html")
        pages[ctx.path] = page(lesson["title"], coming_soon("This lesson"), site, ctx)
    return pages
