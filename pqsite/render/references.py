"""The global References page, `references.html`. Phase 1 stub."""

from __future__ import annotations

from ..sitedata import Site
from .base import PageContext, coming_soon, page


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("references.html")
    return {ctx.path: page("References", coming_soon("The global reference list"), site, ctx)}
