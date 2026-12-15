"""The Glossary page, `terms.html` (its URL kept, pq-readability-nav#D25): an alphabetical glossary; every "?" help links here by `#<term id>` (pq-roadmap-site#D6).

An A–Z letter bar leads to the first term of each letter (pq-plan73#D2, #D21); each entry shows its one-sentence
`short`, its long text, related terms and references folded under "More" (pq-plan73#D20); site.js adds a "Filter terms"
box to the list, the forgiving row filter generalised to any list (pq-plan73#D37).
"""

from __future__ import annotations

import string
import unicodedata

from ..sitedata import Site
from .base import PageContext, esc, page, plain_text, prose, ref_list, text
from .category import fold_for_filter

TITLE = "Glossary"  # pq-readability-nav#D25
LIST_ID = "glossary-terms"
OTHER_LETTER = "#"  # digits and symbols (pq-plan73#D21)
BAR_LETTERS = (OTHER_LETTER, *string.ascii_uppercase)


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("terms.html")
    ordered = sorted(site.terms.items(), key=lambda item: item[1].get("term", item[0]).lower())
    intro = (
        "<p>The words this site uses, in alphabetical order. Each \"?\" next to a term elsewhere on the site "
        "opens its one-sentence definition and links here. \"More\" under a definition opens its longer text, "
        "related terms and references.</p>"
    )
    entries = "\n".join(_entry(term_id, term, site, ctx) for term_id, term in ordered)
    glossary = f'<dl class="glossary" id="{LIST_ID}" data-filter-list data-filter-noun="terms">\n{entries}\n</dl>'
    body = "\n".join((intro, _letter_bar(ordered), glossary, ref_list(site, ctx)))
    return {ctx.path: page(TITLE, body, site, ctx)}


def _bar_letter(term_name: str) -> str:
    """The letter a term files under in the bar: its first letter, accents dropped; digits and symbols under "#"."""
    first = unicodedata.normalize("NFKD", term_name.strip()[:1]).upper()[:1]
    return first if first in string.ascii_uppercase else OTHER_LETTER


def _letter_bar(ordered: list[tuple[str, dict]]) -> str:
    """The A–Z bar (pq-plan73#D21): a letter with terms links to its first term; a letter without one is plain text."""
    first_term: dict[str, str] = {}
    for term_id, term in ordered:
        first_term.setdefault(_bar_letter(term.get("term", term_id)), term_id)
    items = "".join(
        f'<li><a href="#{esc(first_term[letter])}">{esc(letter)}</a></li>' if letter in first_term
        else f'<li><span class="letter-empty">{esc(letter)}</span></li>'
        for letter in BAR_LETTERS
    )
    return f'<nav class="letter-bar" aria-label="Glossary letters"><ul>{items}</ul></nav>'


def _entry(term_id: str, term: dict, site: Site, ctx: PageContext) -> str:
    """One term: its name and `short` shown, the rest under "More"; the name and `short`, folded, are what the filter
    matches (pq-plan73#D37)."""
    name = term.get("term", term_id)
    filter_text = fold_for_filter(f'{name} {plain_text(term.get("short", ""), site)}')
    short = f'<p class="term-short">{text(term.get("short", ""), site, ctx)}</p>'
    return (
        f'<div class="glossary-entry" data-filter-item data-filter-text="{esc(filter_text)}">'
        f'<dt id="{esc(term_id)}">{esc(name)}</dt>\n<dd>{short}{_more(term, site, ctx)}</dd></div>'
    )


def _more(term: dict, site: Site, ctx: PageContext) -> str:
    """The folded part of an entry (pq-plan73#D20): the long text with its references, then the related terms."""
    long = prose(term["long"], site, ctx, refs=term.get("refs", [])) if term.get("long") else ""
    folded = long + _related(term, site)
    return f'<details class="term-more"><summary>More</summary>{folded}</details>' if folded else ""


def _related(term: dict, site: Site) -> str:
    links = [
        f'<a href="#{esc(related_id)}">{esc(site.terms[related_id].get("term", related_id))}</a>'
        for related_id in term.get("related", [])
        if related_id in site.terms
    ]
    return f'<p class="term-related">Related: {", ".join(links)}</p>' if links else ""
