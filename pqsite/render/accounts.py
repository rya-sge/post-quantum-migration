"""The Accounts page, `accounts.html`: X accounts per topic. Phase 1 stub."""

from __future__ import annotations

from ..sitedata import Site
from .base import PageContext, coming_soon, page


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("accounts.html")
    return {ctx.path: page("Accounts", coming_soon("The Accounts page"), site, ctx)}
