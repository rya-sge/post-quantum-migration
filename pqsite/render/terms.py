"""The Terms page, `terms.html`: every "?" help links here by `#<term id>`. Phase 1 stub: the short definitions."""

from __future__ import annotations

from ..sitedata import Site
from .base import PageContext, coming_soon, esc, page


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("terms.html")
    entries = "\n".join(
        f'<dt id="{esc(term_id)}">{esc(term.get("term", term_id))}</dt><dd>{esc(term.get("short", ""))}</dd>'
        for term_id, term in sorted(site.terms.items(), key=lambda item: item[1].get("term", item[0]).lower())
    )
    body = f"{coming_soon('The full glossary')}\n<dl>\n{entries}\n</dl>"
    return {ctx.path: page("Terms", body, site, ctx)}
