"""The Gaps page, `gaps.html`. Phase 1 stub."""

from __future__ import annotations

from ..sitedata import Site
from .base import PageContext, coming_soon, page


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("gaps.html")
    return {ctx.path: page("Gaps", coming_soon("The Gaps page"), site, ctx)}
