"""The overview page, `index.html`. Phase 1 stub: links to the status pages; the overview comes in phase 2."""

from __future__ import annotations

from ..sitedata import Site
from .base import STATUS_NAV, PageContext, coming_soon, esc, page


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("index.html")
    links = "".join(f'<li><a href="{ctx.link(target)}">{esc(label)}</a></li>' for target, label in STATUS_NAV)
    body = (
        "<p>Who is moving to post-quantum cryptography, with which algorithm, by when, and what is still missing.</p>\n"
        f"<ul>{links}</ul>\n{coming_soon('The overview')}"
    )
    return {ctx.path: page("Post-quantum roadmap", body, site, ctx)}
