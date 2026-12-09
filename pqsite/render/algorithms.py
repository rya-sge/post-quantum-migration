"""The Algorithms section: `algorithms/index.html` and one page per algorithm id. Phase 1 stub."""

from __future__ import annotations

from ..sitedata import Site
from .base import PageContext, coming_soon, esc, page


def render(site: Site) -> dict[str, str]:
    pages = {}
    index_ctx = PageContext("algorithms/index.html")
    links = "".join(
        f'<li><a href="{index_ctx.link(f"algorithms/{esc(algo_id)}.html")}">{esc(algorithm.get("name", algo_id))}</a></li>'
        for algo_id, algorithm in site.algorithms.items()
    )
    pages[index_ctx.path] = page("Algorithms", f"<ul>{links}</ul>\n{coming_soon('The Algorithms section')}", site, index_ctx)
    for algo_id, algorithm in site.algorithms.items():
        ctx = PageContext(f"algorithms/{algo_id}.html")
        pages[ctx.path] = page(algorithm.get("name", algo_id), coming_soon("This page"), site, ctx)
    return pages
