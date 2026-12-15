"""The Glossary page, `terms.html` (its URL kept, pq-readability-nav#D25): an alphabetical glossary; every "?" help links here by `#<term id>` (pq-roadmap-site#D6)."""

from __future__ import annotations

from ..sitedata import Site
from .base import PageContext, esc, page, prose, ref_list, text

TITLE = "Glossary"  # pq-readability-nav#D25


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("terms.html")
    ordered = sorted(site.terms.items(), key=lambda item: item[1].get("term", item[0]).lower())
    intro = (
        "<p>The words this site uses, in alphabetical order. Each \"?\" next to a term elsewhere on the site "
        "opens its one-sentence definition and links here.</p>"
    )
    index = " · ".join(f'<a href="#{esc(term_id)}">{esc(term.get("term", term_id))}</a>' for term_id, term in ordered)
    glossary = "\n".join(_definition(term_id, term, site, ctx) for term_id, term in ordered)
    body = "\n".join((intro, f'<nav class="term-index" aria-label="All terms">{index}</nav>', f'<dl class="glossary">\n{glossary}\n</dl>', ref_list(site, ctx)))
    return {ctx.path: page(TITLE, body, site, ctx)}


def _definition(term_id: str, term: dict, site: Site, ctx: PageContext) -> str:
    short = f'<p class="term-short">{text(term.get("short", ""), site, ctx)}</p>'
    long = prose(term["long"], site, ctx, refs=term.get("refs", [])) if term.get("long") else ""
    return f'<dt id="{esc(term_id)}">{esc(term.get("term", term_id))}</dt>\n<dd>{short}{long}{_related(term, site)}</dd>'


def _related(term: dict, site: Site) -> str:
    links = [
        f'<a href="#{esc(related_id)}">{esc(site.terms[related_id].get("term", related_id))}</a>'
        for related_id in term.get("related", [])
        if related_id in site.terms
    ]
    return f'<p class="term-related">Related: {", ".join(links)}</p>' if links else ""
